# Copyright 2004-2026 Tom Rothamel <pytom@bishoujo.us>
#
# Permission is hereby granted, free of charge, to any person
# obtaining a copy of this software and associated documentation files
# (the "Software"), to deal in the Software without restriction,
# including without limitation the rights to use, copy, modify, merge,
# publish, distribute, sublicense, and/or sell copies of the Software,
# and to permit persons to whom the Software is furnished to do so,
# subject to following conditions:
#
# The above copyright notice and this permission notice shall be
# included in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
# LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
# OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
# WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

"""
Immediate cooperative tasks driven by generators, plus optional async/multi
execution, subprocess maintenance, and integrity hash verification.

Each yield (including a yield inside a ``yield from`` chain) gives another
ready task one turn. There are no timers, futures, or event loop: a generator
that needs to wait for an external condition must yield until it is ready.
"""

from __future__ import annotations

import asyncio
import hashlib
import inspect
import os
import subprocess
import sys
import threading
import time
from collections import deque
from collections.abc import Awaitable, Callable, Generator, Iterable, Sequence
from dataclasses import dataclass, field
from typing import Any


class CancelledError(Exception):
    """Raised when querying the result of a cancelled task."""


class HashMismatchError(RuntimeError):
    """Raised when an artifact or payload fails a hash integrity check."""


def compute_digest(data: bytes | bytearray | memoryview | str, algorithm: str = "sha256") -> str:
    """Compute a deterministic hex digest for bytes or text."""
    h = hashlib.new(algorithm)
    if isinstance(data, str):
        h.update(data.encode("utf-8"))
    else:
        h.update(data)
    return h.hexdigest()


def verify_digest(
    data: bytes | bytearray | memoryview | str,
    expected_hex: str,
    algorithm: str = "sha256",
    *,
    raise_on_mismatch: bool = True,
) -> bool:
    """Verify data against an expected hex digest in constant time."""
    actual = compute_digest(data, algorithm=algorithm)
    ok = hashlib.compare_digest(actual.lower(), expected_hex.strip().lower())
    if not ok and raise_on_mismatch:
        raise HashMismatchError(f"{algorithm} mismatch: expected {expected_hex}, got {actual}")
    return ok


def compute_file_digest(path: str | os.PathLike[str], algorithm: str = "sha256", chunk_size: int = 1 << 20) -> str:
    """Stream a file to compute its hex digest without loading it all into RAM."""
    h = hashlib.new(algorithm)
    with open(path, "rb") as fh:
        while chunk := fh.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


class Task[T]:
    """The status and eventual result of a scheduled generator."""

    def __init__(
        self,
        runner: Runner,
        generator: Generator[Any, None, T],
        name: str | None = None,
        expected_digest: str | None = None,
        digest_algorithm: str = "sha256",
    ) -> None:
        self._runner = runner
        self._generator = generator
        self._name = name if name is not None else getattr(generator, "__qualname__", repr(generator))
        self._done = False
        self._cancelled = False
        self._cancel_requested = False
        self._running = False
        self._result: T | None = None
        self._exception: BaseException | None = None
        self._expected_digest = expected_digest
        self._digest_algorithm = digest_algorithm
        self._verified_digest: str | None = None

    def get_name(self) -> str:
        return self._name

    def done(self) -> bool:
        return self._done

    def cancelled(self) -> bool:
        return self._cancelled

    def digest_verified(self) -> bool:
        return self._verified_digest is not None

    def result(self) -> T:
        if not self._done:
            raise RuntimeError("Task is not done")
        if self._cancelled:
            raise CancelledError()
        if self._exception is not None:
            raise self._exception
        return self._result  # type: ignore[return-value]

    def exception(self) -> BaseException | None:
        if not self._done:
            raise RuntimeError("Task is not done")
        if self._cancelled:
            raise CancelledError()
        return self._exception

    def cancel(self) -> bool:
        """Close a pending generator; its finally blocks run, but cannot yield."""
        if self._done:
            return False
        if self._running:
            self._cancel_requested = True
            return True
        self._runner._cancel(self)
        return True


def _suspension_info(generator: Generator[Any, None, Any], done: bool) -> str:
    frames: list[tuple[str, int, str]] = []
    current: Any = generator
    while inspect.isgenerator(current):
        frame = current.gi_frame
        if frame is not None and current.gi_running is False:
            frames.append((frame.f_code.co_filename, frame.f_lineno, frame.f_code.co_name))
        current = current.gi_yieldfrom

    if frames:
        return "suspended at " + " -> ".join(
            f"{fn}:{line} in {name}" for fn, line, name in frames
        )
    return "completed" if done else ""


def _report_slow_task(task: Task[Any], dt_ns: int, threshold_ns: int) -> None:
    generator = task._generator
    code = generator.gi_code
    location = f" at {code.co_filename}:{code.co_firstlineno}"
    suspension = _suspension_info(generator, task.done())
    status = f", {suspension}" if suspension else ""
    sys.stdout.write(
        f"Slow generator task {task.get_name()!r} ({generator.__qualname__}{location}{status}) "
        f"took {dt_ns / 1_000_000:.2f} ms (threshold: {threshold_ns / 1_000_000:.2f} ms)\n"
    )
    sys.stdout.flush()


class Runner:
    """Run ready generators in round-robin order, one yield per turn."""

    def __init__(self) -> None:
        self.tasks: set[Task[Any]] = set()
        self._ready: deque[Task[Any]] = deque()
        self._debug_threshold_ns: int | None = None
        self._check_slow_task_threshold()

    def _check_slow_task_threshold(self) -> None:
        value = os.environ.get("RENPY_DEBUG_SLOW_ASYNC")
        try:
            self._debug_threshold_ns = None if value is None else max(0, int(float(value) * 1_000_000))
        except (ValueError, OverflowError):
            self._debug_threshold_ns = None

    def create_task[T](
        self,
        generator: Generator[Any, None, T],
        name: str | None = None,
        expected_digest: str | None = None,
        digest_algorithm: str = "sha256",
    ) -> Task[T]:
        """Queue a generator without executing it."""
        if not inspect.isgenerator(generator):
            raise TypeError("create_task requires a generator")
        task = Task(self, generator, name, expected_digest=expected_digest, digest_algorithm=digest_algorithm)
        self.tasks.add(task)
        self._ready.append(task)
        return task

    def _cancel(self, task: Task[Any]) -> None:
        try:
            task._generator.close()
        except BaseException as exc:
            task._exception = exc
            raise
        else:
            task._cancelled = True
        finally:
            task._done = True
            self.tasks.discard(task)
            if task in self._ready:
                self._ready.remove(task)

    def _verify_task_result(self, task: Task[Any], value: Any) -> None:
        if task._expected_digest is None:
            return
        if isinstance(value, (bytes, bytearray, memoryview, str)):
            payload = value
        else:
            payload = repr(value)
        digest = compute_digest(payload, algorithm=task._digest_algorithm)
        verify_digest(payload, task._expected_digest, algorithm=task._digest_algorithm, raise_on_mismatch=True)
        task._verified_digest = digest

    def run_for_ns(self, ns: int) -> bool:
        """
        Run at least one ready step, then check the elapsed-time budget after
        each step. Return whether tasks remain. Task exceptions propagate.
        """
        self._check_slow_task_threshold()
        if not self.tasks:
            return False
        deadline = time.perf_counter_ns() + ns
        while self.tasks:
            task = self._ready.popleft()
            if task.done():
                continue
            threshold = self._debug_threshold_ns
            start = time.perf_counter_ns() if threshold is not None else 0
            task._running = True
            failure: BaseException | None = None
            try:
                next(task._generator)
            except StopIteration as stop:
                try:
                    self._verify_task_result(task, stop.value)
                except BaseException as exc:
                    task._exception = exc
                    failure = exc
                else:
                    task._result = stop.value
                task._done = True
                self.tasks.discard(task)
            except BaseException as exc:
                task._exception = exc
                task._done = True
                self.tasks.discard(task)
                failure = exc
            finally:
                task._running = False
                if not task.done() and task._cancel_requested:
                    try:
                        self._cancel(task)
                    except BaseException as exc:
                        failure = exc
                elif not task.done():
                    self._ready.append(task)
                if threshold is not None:
                    dt = time.perf_counter_ns() - start
                    if dt >= threshold:
                        _report_slow_task(task, dt, threshold)
            if failure is not None:
                raise failure
            if not self.tasks:
                return False
            if time.perf_counter_ns() >= deadline:
                return True
        return False

    def reset(self) -> None:
        """Close every pending task, running finally blocks without yielding."""
        first_error: BaseException | None = None
        while True:
            task = next((task for task in self.tasks if not task._running), None)
            if task is None:
                break
            try:
                task.cancel()
            except BaseException as exc:
                if first_error is None:
                    first_error = exc
        for task in tuple(self.tasks):
            task._cancel_requested = True
        self._ready.clear()
        if first_error is not None:
            raise first_error

    def close(self) -> None:
        self.reset()


default_runner = Runner()


def create_task[T](
    generator: Generator[Any, None, T],
    name: str | None = None,
    expected_digest: str | None = None,
    digest_algorithm: str = "sha256",
) -> Task[T]:
    """Queue a task on the default runner."""
    return default_runner.create_task(
        generator,
        name=name,
        expected_digest=expected_digest,
        digest_algorithm=digest_algorithm,
    )


def run_for_ns(ns: int) -> bool:
    """Run the default runner for at least one step, up to the time budget."""
    return default_runner.run_for_ns(ns)


def reset() -> None:
    """Close all pending tasks on the default runner."""
    default_runner.reset()


def has_tasks() -> bool:
    """Return whether the default runner has pending work."""
    return bool(default_runner.tasks)


_sync_state = threading.local()


def run_sync[T](generator: Generator[Any, None, T]) -> T:
    """Drain a generator immediately, ignoring yields, and return its value."""
    if getattr(_sync_state, "running", False):
        generator.close()
        raise RuntimeError("run_sync cannot be called recursively")
    _sync_state.running = True
    try:
        while True:
            try:
                next(generator)
            except StopIteration as stop:
                return stop.value
    finally:
        try:
            generator.close()
        finally:
            _sync_state.running = False


async def run_runner_async(
    runner: Runner = default_runner,
    *,
    slice_ns: int = 5_000_000,
    poll_interval: float = 0.001,
) -> None:
    """Drive a cooperative Runner inside an asyncio event loop without blocking."""
    while True:
        has_more = await asyncio.to_thread(runner.run_for_ns, slice_ns)
        if not has_more:
            return
        await asyncio.sleep(poll_interval)


async def gather_generators_async(
    generators: Iterable[Generator[Any, None, Any]],
    *,
    return_exceptions: bool = False,
) -> list[Any]:
    """Run multiple generator tasks concurrently via asyncio.gather."""
    local_runner = Runner()
    tasks = [local_runner.create_task(gen, name=f"gather-{i}") for i, gen in enumerate(generators)]

    async def _await_task(task: Task[Any]) -> Any:
        while not task.done():
            await asyncio.to_thread(local_runner.run_for_ns, 2_000_000)
            await asyncio.sleep(0)
        return task.result()

    if return_exceptions:
        return list(await asyncio.gather(*(_await_task(t) for t in tasks), return_exceptions=True))
    return list(await asyncio.gather(*(_await_task(t) for t in tasks)))


async def gather_multi_async(
    *items: Awaitable[Any] | Callable[[], Any],
    return_exceptions: bool = False,
) -> list[Any]:
    """Run a mix of awaitables and sync callables concurrently in asyncio."""
    coroutines = []
    for item in items:
        if inspect.isawaitable(item):
            coroutines.append(item)
        elif callable(item):
            coroutines.append(asyncio.to_thread(item))
        else:
            raise TypeError(f"Unsupported multi-task item: {item!r}")
    return list(await asyncio.gather(*coroutines, return_exceptions=return_exceptions))


@dataclass
class SubprocessRecord:
    """Tracked subprocess state for maintenance, reaping, and hash checks."""

    pid: int
    cmd: Sequence[str]
    started_at: float
    process: asyncio.subprocess.Process | subprocess.Popen[bytes]
    expected_stdout_digest: str | None = None
    digest_algorithm: str = "sha256"
    stdout_digest: str | None = None
    returncode: int | None = None
    timed_out: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)


class SubprocessSupervisor:
    """Maintains child processes: bounded concurrency, timeouts, reaping, and digests."""

    def __init__(self, max_concurrency: int = 4, default_timeout: float = 30.0) -> None:
        self.max_concurrency = max(1, max_concurrency)
        self.default_timeout = default_timeout
        self._semaphore = asyncio.Semaphore(self.max_concurrency)
        self._records: dict[int, SubprocessRecord] = {}
        self._lock = threading.Lock()

    def active_count(self) -> int:
        with self._lock:
            return sum(1 for r in self._records.values() if r.returncode is None)

    def records(self) -> list[SubprocessRecord]:
        with self._lock:
            return list(self._records.values())

    async def run_async(
        self,
        cmd: Sequence[str],
        *,
        cwd: str | os.PathLike[str] | None = None,
        env: dict[str, str] | None = None,
        timeout: float | None = None,
        expected_stdout_digest: str | None = None,
        digest_algorithm: str = "sha256",
        verify_stdout: bool = False,
        metadata: dict[str, Any] | None = None,
    ) -> SubprocessRecord:
        effective_timeout = self.default_timeout if timeout is None else timeout
        async with self._semaphore:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                cwd=os.fspath(cwd) if cwd is not None else None,
                env=env,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            record = SubprocessRecord(
                pid=proc.pid,
                cmd=list(cmd),
                started_at=time.monotonic(),
                process=proc,
                expected_stdout_digest=expected_stdout_digest,
                digest_algorithm=digest_algorithm,
                metadata=dict(metadata or {}),
            )
            with self._lock:
                self._records[proc.pid] = record

            try:
                stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=effective_timeout)
            except asyncio.TimeoutError:
                record.timed_out = True
                proc.kill()
                stdout, stderr = await proc.communicate()
                record.returncode = proc.returncode
                record.metadata["stderr_tail"] = stderr[-2048:].decode("utf-8", errors="replace")
                raise TimeoutError(f"Subprocess {cmd!r} (pid={proc.pid}) timed out after {effective_timeout}s")

            record.returncode = proc.returncode
            record.stdout_digest = compute_digest(stdout, algorithm=digest_algorithm)
            record.metadata["stderr_tail"] = stderr[-2048:].decode("utf-8", errors="replace")

            if verify_stdout and expected_stdout_digest is not None:
                verify_digest(stdout, expected_stdout_digest, algorithm=digest_algorithm, raise_on_mismatch=True)

            return record

    def reap_finished(self) -> int:
        """Reap any non-async Popen children that have already exited."""
        reaped = 0
        with self._lock:
            for rec in self._records.values():
                if rec.returncode is None and isinstance(rec.process, subprocess.Popen):
                    rc = rec.process.poll()
                    if rc is not None:
                        rec.returncode = rc
                        reaped += 1
        return reaped

    async def terminate_all(self, grace_period: float = 2.0) -> None:
        """Gracefully terminate all running subprocesses, escalating to SIGKILL."""
        with self._lock:
            running = [r for r in self._records.values() if r.returncode is None]

        for rec in running:
            proc = rec.process
            if isinstance(proc, asyncio.subprocess.Process):
                proc.terminate()
            else:
                proc.terminate()

        deadline = time.monotonic() + grace_period
        for rec in running:
            proc = rec.process
            remaining = max(0.0, deadline - time.monotonic())
            if isinstance(proc, asyncio.subprocess.Process):
                try:
                    await asyncio.wait_for(proc.wait(), timeout=remaining)
                except asyncio.TimeoutError:
                    proc.kill()
                    await proc.wait()
                rec.returncode = proc.returncode
            else:
                try:
                    proc.wait(timeout=remaining)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
                rec.returncode = proc.returncode
