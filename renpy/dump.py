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

# Dieses Modul erzeugt den reflect.json-Dump mit Metadaten zu Labels,
# Definitionen, Screens, Transforms und Callables des Spiels.

from __future__ import division, absolute_import, with_statement, print_function, unicode_literals
from renpy.compat import PY2, basestring, bchr, bord, chr, open, pystr, range, round, str, tobytes, unicode  # *

from dataclasses import dataclass
import html
import inspect
import json
import os
import sqlite3
import sys
from typing import Any

import renpy

# Listen von (name, filename, linenumber)-Tupeln für verschiedene Definitionstypen.
definitions: list[tuple[str, str, int]] = []
transforms: list[tuple[str, str, int]] = []
screens: list[tuple[str, str, int]] = []

# Cache für Existenzprüfungen von Dateien.
file_exists_cache: dict[str, bool] = {}

REFLECT_SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS reflect_dumps (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    error_flag  INTEGER NOT NULL,
    game_name   TEXT,
    game_version TEXT,
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reflect_locations (
    dump_id     INTEGER NOT NULL,
    kind        TEXT NOT NULL,
    symbol      TEXT NOT NULL,
    filename    TEXT NOT NULL,
    linenumber  INTEGER NOT NULL,
    PRIMARY KEY (dump_id, kind, symbol),
    FOREIGN KEY (dump_id) REFERENCES reflect_dumps(id) ON DELETE CASCADE
);
"""


def file_exists(fn: str) -> bool:
    rv = file_exists_cache.get(fn, None)

    if rv is None:
        fullfn = renpy.lexer.unelide_filename(fn)
        rv = os.path.exists(fullfn)
        file_exists_cache[fn] = rv

    return rv


# Merkt sich, ob bereits ein Dump geschrieben wurde.
completed_dump = False
last_result: dict[str, Any] | None = None


def _in_ipython() -> bool:
    if "IPython" not in sys.modules:
        return False
    get_ip = getattr(sys.modules["IPython"], "get_ipython", None)
    return callable(get_ip) and get_ip() is not None


def _name_filter(name: str, filename: str, *, include_private: bool = False, include_common: bool = False) -> bool:
    """Prüft, ob ein Symbol im Reflexions-Dump enthalten sein soll."""
    norm_fn = filename.replace("\\", "/")

    if name.startswith("_") and not include_private:
        if not (name.startswith("__") and name.endswith("__")):
            return False

    if not file_exists(norm_fn):
        return False

    if norm_fn.startswith("common/") or norm_fn.startswith("renpy/common/"):
        return include_common

    if not norm_fn.startswith("game/"):
        return False

    return True


def build_reflection_data(
    error: bool = False,
    *,
    include_private: bool | None = None,
    include_common: bool | None = None,
) -> dict[str, Any]:
    """Baut die Reflexionsdaten unabhängig von CLI-Flags (auch für Jupyter/PyPy3/Headless)."""
    args = getattr(renpy.game, "args", None)
    priv = bool(getattr(args, "json_dump_private", False)) if include_private is None else include_private
    common = bool(getattr(args, "json_dump_common", False)) if include_common is None else include_common

    result: dict[str, Any] = {
        "error": error,
        "size": [renpy.config.screen_width, renpy.config.screen_height],
        "name": renpy.config.name,
        "version": renpy.config.version,
        "runtime": {
            "implementation": getattr(sys.implementation, "name", "unknown"),
            "ipython": _in_ipython(),
        },
    }

    location: dict[str, dict[str, list[Any]]] = {
        "label": {},
        "define": {},
        "screen": {},
        "transform": {},
        "callable": {},
    }
    result["location"] = location

    # Labels aus der Script-Namemap.
    script = getattr(renpy.game, "script", None)
    namemap = getattr(script, "namemap", {}) if script is not None else {}
    for name, node in namemap.items():
        filename = getattr(node, "filename", "")
        line = getattr(node, "linenumber", 0)

        if isinstance(name, renpy.ast.Node):
            name = name.name

        if not isinstance(name, str):
            continue

        if not _name_filter(name, filename, include_private=priv, include_common=common):
            continue

        location["label"][name] = [filename, line]

    # Definitionen, Screens und Transforms.
    for name, filename, line in definitions:
        if _name_filter(name, filename, include_private=priv, include_common=common):
            location["define"][name] = [filename, line]

    for name, filename, line in screens:
        if _name_filter(name, filename, include_private=priv, include_common=common):
            location["screen"][name] = [filename, line]

    for name, filename, line in transforms:
        if _name_filter(name, filename, include_private=priv, include_common=common):
            location["transform"][name] = [filename, line]

    # Callables aus store und store.*.
    def get_line(obj: Any) -> tuple[str | None, int | None]:
        if inspect.isfunction(obj):
            return inspect.getfile(obj), obj.__code__.co_firstlineno
        if inspect.ismethod(obj):
            return get_line(obj.__func__)
        return None, None

    for modname, mod in sys.modules.copy().items():
        if mod is None:
            continue

        if modname == "store":
            prefix = ""
        elif modname.startswith("store."):
            prefix = modname[6:] + "."
        else:
            continue

        mod_dict = getattr(mod, "__dict__", {})
        for name, obj in mod_dict.items():
            if inspect.isfunction(obj):
                try:
                    if inspect.getmodule(obj) != mod:
                        continue
                    filename, line = get_line(obj)
                    if filename is None or not _name_filter(name, filename, include_private=priv, include_common=common):
                        continue
                    location["callable"][prefix + name] = [filename, line]
                except Exception:
                    continue

            if inspect.isclass(obj):
                for methname, method in obj.__dict__.items():
                    try:
                        if inspect.getmodule(method) != mod:
                            continue
                        filename, line = get_line(method)
                        if filename is None:
                            continue
                        if not _name_filter(name, filename, include_private=priv, include_common=common):
                            continue
                        if not _name_filter(methname, filename, include_private=priv, include_common=common):
                            continue
                        location["callable"][prefix + name + "." + methname] = [filename, line]
                    except Exception:
                        continue

    # Build-Info falls vorhanden.
    try:
        result["build"] = renpy.store.build.dump()  # type: ignore
    except Exception:
        pass

    # Test-Status falls vorhanden.
    try:
        result["test"] = {
            "has_default_testcase": renpy.test.testexecution.has_default_testcase(),
        }
    except Exception:
        result["test"] = {"has_default_testcase": False}

    return result


def save_reflection_sqlite(conn: sqlite3.Connection, result: dict[str, Any]) -> int:
    """Speichert einen Reflexions-Dump inklusive normalisierter Symbol-Orte in SQLite."""
    conn.executescript(REFLECT_SQLITE_SCHEMA)
    payload_json = json.dumps(result, ensure_ascii=False)

    with conn:
        cur = conn.execute(
            """
            INSERT INTO reflect_dumps (error_flag, game_name, game_version, payload_json)
            VALUES (?, ?, ?, ?)
            """,
            (
                1 if result.get("error") else 0,
                result.get("name"),
                result.get("version"),
                payload_json,
            ),
        )
        dump_id = int(cur.lastrowid)

        rows: list[tuple[int, str, str, str, int]] = []
        loc = result.get("location", {})
        for kind, entries in loc.items():
            if not isinstance(entries, dict):
                continue
            for symbol, meta in entries.items():
                if isinstance(meta, (list, tuple)) and len(meta) >= 2:
                    rows.append((dump_id, str(kind), str(symbol), str(meta[0]), int(meta[1])))

        if rows:
            conn.executemany(
                """
                INSERT OR REPLACE INTO reflect_locations (dump_id, kind, symbol, filename, linenumber)
                VALUES (?, ?, ?, ?, ?)
                """,
                rows,
            )

    return dump_id


def to_react_manifest(result: dict[str, Any]) -> dict[str, Any]:
    """Wandelt den Reflexions-Dump in ein kompaktes JSON-/React-Manifest um."""
    loc = result.get("location", {})
    counts = {k: len(v) for k, v in loc.items() if isinstance(v, dict)}
    return {
        "name": result.get("name") or "",
        "version": result.get("version") or "",
        "size": result.get("size") or [0, 0],
        "error": bool(result.get("error")),
        "runtime": result.get("runtime", {}),
        "counts": counts,
        "test": result.get("test", {}),
    }


@dataclass
class ReflectionReport:
    """Wrapper für Jupyter-/IPython-Anzeige und Export eines Reflexions-Dumps."""

    data: dict[str, Any]

    def to_react_payload(self) -> dict[str, Any]:
        return to_react_manifest(self.data)

    def to_sqlite(self, conn: sqlite3.Connection) -> int:
        return save_reflection_sqlite(conn, self.data)

    def _repr_html_(self) -> str:
        loc = self.data.get("location", {})
        rows = "".join(
            f"<tr><td><code>{html.escape(kind)}</code></td><td align='right'>{len(items)}</td></tr>"
            for kind, items in sorted(loc.items())
            if isinstance(items, dict)
        )
        name = html.escape(str(self.data.get("name") or "unbenannt"))
        version = html.escape(str(self.data.get("version") or ""))
        size = self.data.get("size") or [0, 0]
        impl = html.escape(str(self.data.get("runtime", {}).get("implementation", "python")))
        return (
            f"<div style='font-family:monospace;border:1px solid #666;border-radius:4px;padding:8px;'>"
            f"<b>reflect</b> — {name} {version} ({size[0]}x{size[1]}) [{impl}]"
            f"<table style='border-collapse:collapse;margin-top:6px;font-size:12px;'>"
            f"<thead><tr><th align='left'>Kategorie</th><th align='right'>Anzahl</th></tr></thead>"
            f"<tbody>{rows}</tbody></table></div>"
        )


def dump(error: bool) -> ReflectionReport | None:
    """
    Schreibt den JSON-Reflexions-Dump, falls `args.json_dump` gesetzt ist.
    Gibt im Erfolgsfall ein `ReflectionReport`-Objekt (IPython-fähig) zurück.
    """
    global completed_dump, last_result

    args = renpy.game.args

    if completed_dump:
        return ReflectionReport(last_result) if last_result is not None else None

    completed_dump = True

    if not getattr(args, "json_dump", None):
        return None

    result = build_reflection_data(error=error)
    last_result = result

    filename = args.json_dump  # type: ignore

    if filename != "-":
        new = filename + ".new"

        with open(new, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False)

        if os.path.exists(filename):
            os.unlink(filename)

        os.rename(new, filename)
    else:
        json.dump(result, sys.stdout, indent=2, ensure_ascii=False)

    return ReflectionReport(result)
