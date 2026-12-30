# Copyright 2004-2026 Tom Rothamel <pytom@bishoujo.us>
#
# Permission is hereby granted, free of charge, to any person
# obtaining a copy of this software and associated documentation files
# (the "Software"), to deal in the Software without restriction,
# including without limitation the rights to use, copy, modify, merge,
# publish, distribute, sublicense, and/or sell copies of the Software,
# and to permit persons to whom the Software is furnished to do so,
# subject to the following conditions:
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

import cython
from cpython.object cimport PyObject, PyTypeObject, newfunc
from typing import Any

import renpy

# Stabile FNV-1a-Hashes für .rpyc, Übersetzungs-IDs, SQLite-Keys und React-Diffing.

cpdef unsigned int hash32(s):
    cdef unsigned int rv = 0x811c9dc5
    cdef Py_UCS4 u

    if type(s) is not str:
        s = str(s)

    cdef str us = <str> s

    for u in us:
        rv ^= <unsigned int> u
        rv *= <unsigned int> 0x01000193

    return rv


cpdef unsigned long long hash64(s):
    cdef unsigned long long rv = 0xcbf29ce484222325
    cdef Py_UCS4 u

    if type(s) is not str:
        s = str(s)

    cdef str us = <str> s

    for u in us:
        rv ^= <unsigned int> u
        rv *= <unsigned long long> 0x100000001b3

    return rv


def hash64_hex(s) -> str:
    """Unsigned 64-bit FNV-1a als 16-stelliges Hex (sicher für JS/JSON & SQLite)."""
    return f"{hash64(s):016x}"


def hash64_bytes(s) -> bytes:
    """Unsigned 64-bit FNV-1a als 8-Byte Big-Endian-BLOB für SQLite."""
    return hash64(s).to_bytes(8, "big")


PY_STRICT = 0x80
"""
Flag in PyExpr.py: Syntaxfehler schon beim Laden statt erst beim Auswerten melden.
Die unteren Bits enthalten die Python-Version.
"""


@cython.no_gc
cdef class PyExpr(str):
    """
    Repräsentiert einen Python-Ausdruck als str-Unterklasse inkl. Quellort-Metadaten.
    """

    cdef public str filename
    cdef public unsigned int hashcode
    cdef public unsigned int linenumber
    cdef public unsigned short column
    cdef public unsigned char py

    @property
    def strict(self) -> bool:
        return bool(self.py & PY_STRICT)

    def __reduce__(self):
        return (PyExpr, (str(self), self.filename, self.linenumber, self.py, self.hashcode, self.column))

    # --- React / JSON-Serialisierung ---
    def to_react_payload(self) -> dict[str, Any]:
        """JSON-sicheres Payload für React-Komponenten (hash64 als Hex-String)."""
        source = str(self)
        return {
            "key": f"{hash64_hex(source)}:{self.hashcode:08x}",
            "source": source,
            "filename": self.filename,
            "linenumber": self.linenumber,
            "column": self.column,
            "py": self.py,
            "strict": self.strict,
            "hash32": self.hashcode,
            "hash64_hex": hash64_hex(source),
        }

    # --- SQLite-Row-Mapping ---
    def to_sqlite_row(self) -> tuple[bytes, str, int, str, int, int, int, int]:
        """Tuple passend zu SQLITE_SCHEMA (BLOB-Key + Metadaten)."""
        source = str(self)
        return (
            hash64_bytes(source),
            hash64_hex(source),
            self.hashcode,
            self.filename,
            self.linenumber,
            self.column,
            self.py,
            1 if self.strict else 0,
        )

    @classmethod
    def from_sqlite_row(cls, row) -> "PyExpr":
        """Rekonstruiert PyExpr aus einer SQLite-Zeile (source, filename, linenumber, py_flags, hash32, col_offset)."""
        source, filename, linenumber, py_flags, hash32_val, col_offset = row
        return cls(source, filename, linenumber, py_flags, hash32_val, col_offset)

    # --- Jupyter / IPython Rich Display ---
    def _repr_html_(self) -> str:
        import html
        src = html.escape(str(self))
        fn = html.escape(self.filename)
        h64 = hash64_hex(str(self))
        return (
            f"<div style='font-family:monospace;border-left:3px solid #4a90e2;padding:4px 8px;'>"
            f"<div><b>PyExpr</b> <code>{fn}:{self.linenumber}:{self.column}</code> "
            f"(strict={self.strict}, hash64=<code>{h64}</code>)</div>"
            f"<pre style='margin:4px 0 0 0;'>{src}</pre>"
            f"</div>"
        )


# CPython-spezifischer tp_new-Hook (bei Sub-Interpretern/Reloads ggf. kapseln).
cdef PyTypeObject *PyExprType = <PyTypeObject *> PyExpr
cdef newfunc old_pyexpr_newfunc = PyExprType.tp_new


cdef object PyExpr_new(type cls, PyObject *args, PyObject *kwargs):
    if not args:
        raise Exception("PyExpr.__new__ called incorrectly.")

    cdef tuple cargs = <tuple> args

    if len(cargs) == 6:
        s, filename, linenumber, py, hashcode, column = cargs
    elif len(cargs) == 5:
        s, filename, linenumber, py, hashcode = cargs
        column = 0
    elif len(cargs) == 4:
        s, filename, linenumber, py = cargs
        hashcode = None
        column = 0
    elif len(cargs) == 3:
        s, filename, linenumber = cargs
        py = 2
        hashcode = None
        column = 0
    else:
        raise Exception("PyExpr.__new__ called with invalid arguments.", str(<object> args))

    new_args = (s, )
    cdef PyExpr rv = old_pyexpr_newfunc(cls, <PyObject *> new_args, kwargs)

    if (py & ~PY_STRICT) != 3 and (py & ~PY_STRICT) != 2:
        raise ValueError("PyExpr was given an invalid value for its py argument. Did you put the column in the py argument?")

    if <PyObject *> rv:
        rv.filename = filename
        rv.linenumber = linenumber
        rv.column = column
        rv.py = py

        if hashcode is not None:
            rv.hashcode = hashcode
        else:
            rv.hashcode = hash32(s)

    return rv

PyExprType.tp_new = <newfunc> PyExpr_new


def make_pyexpr(s, str filename, int linenumber, int column, str text, int pos, bint strict=False):
    cdef Py_UCS4 c
    cdef int i = 0

    for c in text:
        if i >= pos:
            break
        i += 1
        if c == 10:
            linenumber += 1
            column = 0
        else:
            column += 1

    return PyExpr(s, filename, linenumber, (3 | PY_STRICT) if strict else 3, hash32(s), column)


# --- SQLite-Persistenz-Helfer ---
SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS py_exprs (
    hash64_blob BLOB PRIMARY KEY,
    hash64_hex  TEXT NOT NULL UNIQUE,
    hash32      INTEGER NOT NULL,
    filename    TEXT NOT NULL,
    linenumber  INTEGER NOT NULL,
    col_offset  INTEGER NOT NULL,
    py_flags    INTEGER NOT NULL,
    strict      INTEGER NOT NULL,
    source      TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_py_exprs_loc ON py_exprs (filename, linenumber);
"""


def init_sqlite_store(db_path: str):
    """Öffnet/erstellt eine SQLite-DB und legt das Schema für PyExpr an."""
    import sqlite3
    conn = sqlite3.connect(db_path)
    conn.executescript(SQLITE_SCHEMA)
    return conn


def upsert_pyexpr_sqlite(conn, expr: PyExpr):
    """Speichert oder aktualisiert einen PyExpr-Eintrag in SQLite."""
    h64_blob, h64_hex, h32_val, fn, line, col, py_flags, strict_flag = expr.to_sqlite_row()
    conn.execute(
        """
        INSERT INTO py_exprs (
            hash64_blob, hash64_hex, hash32, filename, linenumber, col_offset, py_flags, strict, source
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(hash64_blob) DO UPDATE SET
            filename=excluded.filename,
            linenumber=excluded.linenumber,
            col_offset=excluded.col_offset,
            py_flags=excluded.py_flags,
            strict=excluded.strict,
            source=excluded.source
        """,
        (h64_blob, h64_hex, h32_val, fn, line, col, py_flags, strict_flag, str(expr)),
    )
    conn.commit()


def load_pyexprs_by_file_sqlite(conn, filename: str) -> list[PyExpr]:
    """Lädt alle PyExpr-Einträge einer Datei aus SQLite."""
    cur = conn.execute(
        """
        SELECT source, filename, linenumber, py_flags, hash32, col_offset
        FROM py_exprs
        WHERE filename = ?
        ORDER BY linenumber ASC, col_offset ASC
        """,
        (filename,),
    )
    return [PyExpr.from_sqlite_row(row) for row in cur.fetchall()]
