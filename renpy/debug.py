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

# This file contains debugging code that isn't enabled in normal Ren'Py
# operation.

from __future__ import division, absolute_import, with_statement, print_function, unicode_literals
from renpy.compat import PY2, basestring, bchr, bord, chr, open, pystr, range, round, str, tobytes, unicode  # *

import builtins
import collections
import datetime
import html
import os
import threading
import traceback
from dataclasses import dataclass
from typing import Any

import renpy

real_open = builtins.open

report = True


@dataclass(frozen=True)
class OpenEvent:
    timestamp: str
    args_repr: str
    thread_name: str
    stack: str | None = None


class MainThreadOpenTracer:
    """Thread-sicherer Ringpuffer + IPython/Jupyter-Ansicht fuer Main-Thread-`open()`-Calls."""

    def __init__(self, maxlen: int = 256) -> None:
        self._lock = threading.Lock()
        self._events: collections.deque[OpenEvent] = collections.deque(maxlen=maxlen)
        self.enabled: bool = False
        self.capture_stack: bool = False
        self.print_stdout: bool = True

    def record(self, args: tuple[Any, ...], stack: str | None = None) -> OpenEvent:
        ev = OpenEvent(
            timestamp=datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3],
            args_repr=repr(args),
            thread_name=threading.current_thread().name,
            stack=stack,
        )
        with self._lock:
            self._events.append(ev)
        return ev

    def clear(self) -> None:
        with self._lock:
            self._events.clear()

    def events(self) -> list[OpenEvent]:
        with self._lock:
            return list(self._events)

    def __len__(self) -> int:
        with self._lock:
            return len(self._events)

    def __enter__(self) -> "MainThreadOpenTracer":
        self.enabled = True
        install_main_thread_open(tracer=self, force=True)
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.enabled = False
        uninstall_main_thread_open()

    def _repr_html_(self) -> str:
        items = self.events()
        status = "ACTIVE" if self.enabled else "IDLE"
        rows = "".join(
            f"<tr>"
            f"<td><code>{html.escape(ev.timestamp)}</code></td>"
            f"<td><code>{html.escape(ev.thread_name)}</code></td>"
            f"<td><code>{html.escape(ev.args_repr)}</code></td>"
            f"</tr>"
            for ev in reversed(items[-50:])
        )
        table = (
            f"<table style='border-collapse:collapse;width:100%;font-size:12px;'>"
            f"<thead><tr><th align='left'>Zeit</th><th align='left'>Thread</th><th align='left'>args</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>"
            if rows
            else "<em>keine Main-Thread-Opens erfasst</em>"
        )
        return (
            f"<div style='font-family:monospace;border:1px solid #666;border-radius:4px;padding:8px;'>"
            f"<b>MainThreadOpenTracer</b> [{status}] | count={len(items)} | stack={self.capture_stack}"
            f"<div style='margin-top:6px;max-height:260px;overflow:auto;'>{table}</div>"
            f"</div>"
        )


tracer = MainThreadOpenTracer()


def _in_ipython() -> bool:
    ip = getattr(builtins, "get_ipython", None)
    if callable(ip):
        return ip() is not None
    return False


def replacement_open(*args, **kwargs):
    global report

    rv = real_open(*args, **kwargs)

    if not tracer.enabled and "RENPY_DEBUG_MAIN_THREAD_OPEN" not in os.environ:
        return rv

    if not renpy.game.contexts:
        return rv

    if renpy.game.context().init_phase:
        return rv

    if threading.current_thread().name != "MainThread":
        return rv

    if not report:
        return rv

    env_mode = os.environ.get("RENPY_DEBUG_MAIN_THREAD_OPEN", "")
    want_stack = env_mode == "stack" or tracer.capture_stack
    stack_text = None

    if want_stack:
        report = False
        try:
            stack_text = "".join(traceback.format_stack())
            if env_mode == "stack":
                print()
                print(stack_text, end="")
        finally:
            report = True

    ev = tracer.record(args, stack=stack_text)
    if tracer.print_stdout and not _in_ipython():
        print(ev.timestamp[:8], "In main thread: open" + ev.args_repr)
    return rv


def install_main_thread_open(tracer_obj: MainThreadOpenTracer | None = None, force: bool = False):
    global tracer
    if tracer_obj is not None:
        tracer = tracer_obj
    if not force and "RENPY_DEBUG_MAIN_THREAD_OPEN" not in os.environ:
        return
    tracer.capture_stack = os.environ.get("RENPY_DEBUG_MAIN_THREAD_OPEN") == "stack"
    tracer.enabled = True
    builtins.open = replacement_open


def uninstall_main_thread_open():
    tracer.enabled = False
    builtins.open = real_open


def init_main_thread_open():
    install_main_thread_open(force=False)
