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

"""Hilfsfunktionen, die den Umgang mit Displayables, Listen und Callbacks vereinfachen."""

from collections.abc import Callable, Iterable
import contextlib
import html
import json
import sqlite3
import sys
import time
from typing import Any

import renpy

from renpy.types import Displayable, DisplayableLike

# Aus Kompatibilitätsgründen beibehalten.
from renpy.color import Color as Color, Color as color  # noqa: F401

EASY_SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS displayable_trace (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    kind        TEXT NOT NULL,
    spec_json   TEXT NOT NULL,
    duration_ms REAL
);
"""


def _in_ipython() -> bool:
    """Prüft, ob eine aktive IPython-/Jupyter-Umgebung läuft."""
    if "IPython" not in sys.modules:
        return False
    get_ip = getattr(sys.modules["IPython"], "get_ipython", None)
    return callable(get_ip) and get_ip() is not None


class TimingRecord:
    """Zeitmessung mit IPython-/Jupyter-HTML-Ansicht und React-/SQLite-Export."""

    def __init__(self, name: str, duration_ms: float) -> None:
        self.name = name
        self.duration_ms = duration_ms

    def to_react_payload(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "durationMs": round(self.duration_ms, 3),
            "runtime": getattr(sys.implementation, "name", "unknown"),
        }

    def to_sqlite_row(self) -> tuple[str, str, float]:
        return ("timing", json.dumps(self.to_react_payload(), ensure_ascii=False), self.duration_ms)

    def _repr_html_(self) -> str:
        return (
            f"<span style='font-family:monospace;border:1px solid #666;border-radius:4px;padding:2px 6px;'>"
            f"<b>{html.escape(self.name)}</b>: {self.duration_ms:.2f} ms"
            f"</span>"
        )

    def __repr__(self) -> str:
        return f"TimingRecord(name={self.name!r}, duration_ms={self.duration_ms:.2f})"


def lookup_displayable_prefix(d: str) -> Displayable | None:
    """
    Wandelt einen String mit Präfix (z. B. ``"prefix:arg"``) in ein Displayable um
    oder gibt ``None`` zurück, wenn kein Präfix registriert ist.
    """

    prefix, colon, arg = d.partition(":")

    if not colon:
        return None

    fn = renpy.config.displayable_prefix.get(prefix, None)
    if fn is None:
        return None

    return displayable(fn(arg))


def _resolve_displayable_common(
    d: Any,
    scope: dict[str, Any] | None = None,
    dynamic: bool = True,
    *,
    allow_none: bool = False,
) -> Displayable | None:
    """Gemeinsame Logik für ``displayable`` und ``displayable_or_none`` (CPython & PyPy3)."""
    if isinstance(d, renpy.display.displayable.Displayable):
        return d

    if d is None:
        if allow_none:
            return None
        raise Exception(f"Not a displayable: {d!r}")

    if isinstance(d, str):
        if not d:
            raise Exception("Ein leerer String kann nicht als Displayable verwendet werden.")
        if ("[" in d) and renpy.config.dynamic_images and dynamic:
            return renpy.display.image.DynamicImage(d, scope=scope)

        rv = lookup_displayable_prefix(d)

        if rv is not None:
            return rv
        if d[0] == "#":
            return renpy.store.Solid(d)
        if "." in d:
            return renpy.store.Image(d)
        return renpy.store.ImageReference(tuple(d.split()))

    if isinstance(d, Color):
        return renpy.store.Solid(d)

    if isinstance(d, list):
        return renpy.display.image.DynamicImage(d, scope=scope)

    # In diesem Fall wird angenommen, dass der Aufrufer weiß, was er tut.
    if hasattr(d, "_duplicate"):
        return d

    if d is True or d is False:
        return d  # type: ignore

    raise Exception(f"Not a displayable: {d!r}")


def displayable_or_none(
    d: DisplayableLike | None,
    scope: dict[str, Any] | None = None,
    dynamic: bool = True,
) -> Displayable | None:
    """Wandelt ``d`` in ein Displayable um oder gibt ``None`` zurück."""
    return _resolve_displayable_common(d, scope=scope, dynamic=dynamic, allow_none=True)


def displayable(d: DisplayableLike, scope: dict[str, Any] | None = None) -> Displayable:
    """
    :doc: udd_utility
    :name: renpy.displayable

    Wandelt ``d`` (Displayable oder String nach den üblichen Ren'Py-Regeln)
    in ein Displayable-Objekt um.
    """
    rv = _resolve_displayable_common(d, scope=scope, dynamic=True, allow_none=False)
    assert rv is not None
    return rv


def dynamic_image(
    d: Any,
    scope: dict[str, Any] | None = None,
    prefix: str | None = None,
    search: list[str] | None = None,
) -> Displayable | None:
    """
    Setzt ``scope`` in ``d`` ein und liefert ein passendes Displayable.

    Falls ``prefix`` angegeben ist, wird eine Präfix-Suche durchgeführt, bis
    eine ladbare Datei gefunden wird.
    """

    if not isinstance(d, list):
        d = [d]

    def find(name: str) -> bool:
        if renpy.exports.image_exists(name):
            return True

        if renpy.loader.loadable(name, directory="images"):
            return True

        if lookup_displayable_prefix(name):
            return True

        if (len(d) == 1) and (renpy.config.missing_image_callback is not None):
            if renpy.config.missing_image_callback(name):
                return True

        return False

    for i in d:
        if not isinstance(i, str):
            continue

        if (prefix is not None) and ("[prefix_" in i):
            local_scope = dict(scope) if scope else {}

            for p in renpy.styledata.stylesets.prefix_search[prefix]:
                local_scope["prefix_"] = p

                rv = renpy.substitutions.substitute(i, scope=local_scope, force=True, translate=False)[0]

                if find(rv):
                    return displayable_or_none(rv)

                if search is not None:
                    search.append(rv)

        else:
            rv = renpy.substitutions.substitute(i, scope=scope, force=True, translate=False)[0]

            if find(rv):
                return displayable_or_none(rv)

            if search is not None:
                search.append(rv)

    rv = d[-1]

    if find(rv):
        return displayable_or_none(rv, dynamic=False)

    return None


def predict(d: Any) -> None:
    """Stößt die Predictive-Loading-Analyse für ``d`` an, falls vorhanden."""
    resolved = displayable_or_none(d)

    if resolved is not None:
        renpy.display.predict.displayable(resolved)


@contextlib.contextmanager
def timed(
    name: str,
    *,
    sqlite_conn: sqlite3.Connection | None = None,
    sink: list[TimingRecord] | None = None,
):
    """Misst die Ausführungszeit eines Blocks und gibt sie aus (inkl. optionalem SQLite-/Notebook-Sink)."""
    start = time.perf_counter()
    try:
        yield
    finally:
        duration_ms = (time.perf_counter() - start) * 1000.0
        record = TimingRecord(name=name, duration_ms=duration_ms)
        if sink is not None:
            sink.append(record)
        if sqlite_conn is not None:
            sqlite_conn.executescript(EASY_SQLITE_SCHEMA)
            with sqlite_conn:
                sqlite_conn.execute(
                    "INSERT INTO displayable_trace (kind, spec_json, duration_ms) VALUES (?, ?, ?)",
                    record.to_sqlite_row(),
                )
        if _in_ipython():
            try:
                from IPython.display import display as ip_display  # type: ignore

                ip_display(record)
                return
            except Exception:
                pass
        print(f"{name}: {duration_ms:.2f} ms")


def split_properties(properties: dict[str, Any], *prefixes: str) -> list[dict[str, Any]]:
    """
    :doc: other

    Teilt ``properties`` anhand der angegebenen ``prefixes`` in mehrere Dictionaries auf.
    Passt kein Präfix, wird eine Exception ausgelöst. Ein leerer String ``""`` am Ende
    fängt alle übrigen Schlüssel ab.
    """

    rv: list[dict[str, Any]] = [{} for _ in prefixes]
    if not properties:
        return rv

    prefix_d = list(zip(prefixes, rv))

    for k, v in properties.items():
        for prefix, d in prefix_d:
            if k.startswith(prefix):
                d[k.removeprefix(prefix)] = v
                break
        else:
            raise Exception(f"Property {k} begins with an unknown prefix.")

    return rv


def to_list[T](value: T | Iterable[T], copy: bool = False) -> list[T]:
    """Wandelt ``value`` in eine Liste um; Strings werden als Einzelelement behandelt."""

    if isinstance(value, list):
        return list(value) if copy else value

    if isinstance(value, str):
        return [value]  # type: ignore

    if isinstance(value, Iterable):
        return list(value)

    return [value]


def to_tuple[T](value: T | Iterable[T]) -> tuple[T, ...]:
    """Wie ``to_list``, liefert aber ein Tupel."""

    if isinstance(value, tuple):
        return value

    if isinstance(value, str):
        return (value,)  # type: ignore

    if isinstance(value, Iterable):
        return tuple(value)

    return (value,)


def run_callbacks[**P, R](
    cb: Callable[P, R] | list[Callable[P, R]] | None,
    *args: P.args,
    **kwargs: P.kwargs,
) -> R | None:
    """
    Führt einen Callback oder eine Liste von Callbacks aus und gibt den letzten
    Nicht-None-Rückgabewert zurück.
    """

    if cb is None:
        return None

    callbacks = list(cb) if isinstance(cb, (list, tuple)) else [cb]
    rv: R | None = None

    for fn in callbacks:
        new_rv = fn(*args, **kwargs)
        if new_rv is not None:
            rv = new_rv

    return rv


def describe_displayable_react(d: DisplayableLike | None) -> dict[str, Any]:
    """Erzeugt ein JSON-/React-taugliches Metadaten-Objekt für ein Displayable-Ziel."""
    if isinstance(d, Color):
        return {"kind": "color", **d.to_react_payload()}
    if isinstance(d, str):
        return {"kind": "string", "value": d, "hasPrefix": ":" in d, "isDynamic": "[" in d}
    if isinstance(d, list):
        return {"kind": "dynamic_list", "length": len(d)}
    if d is None:
        return {"kind": "none"}
    return {
        "kind": type(d).__name__,
        "module": type(d).__module__,
        "duplicable": hasattr(d, "_duplicate"),
    }
