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

from typing import Any

def hash32(s: Any) -> int:
    """
    Macht aus `s` eine feste 32-Bit-Prüfzahl (Hash).

    `s`
        Ein Text. Andere Dinge werden zuerst in Text umgewandelt.
    """

def hash64(s: Any) -> int:
    """
    Macht aus `s` eine feste 64-Bit-Prüfzahl (Hash).

    `s`
        Ein Text. Andere Dinge werden zuerst in Text umgewandelt.
    """

PY_STRICT: int
"""
Ein Merker für PyExpr.py. Wenn er an ist, wird ein Tippfehler im Code
schon beim Laden gemeldet und nicht erst beim Ausführen.
Die unteren Bits speichern die Python-Version.
"""

class PyExpr(str):
    """
    Ein Text, der ein Stück Python-Code darstellt.
    """

    filename: str
    linenumber: int
    py: int
    "Die Python-Version des Codes zusammen mit PY_STRICT."
    hashcode: int
    column: int

    @property
    def strict(self) -> bool:
        """
        True: Tippfehler werden schon beim Laden gemeldet.
        False: Tippfehler werden erst beim Ausführen gemeldet.
        """

    def __new__(
        cls, s: str, filename: str, linenumber: int, py: int = 3, hashcode: int | None = None, column: int = 0, /
    ) -> PyExpr: ...
    @staticmethod
    def checkpoint() -> Any:
        """
        Speichert den aktuellen Stand der PyExpr-Liste (für späteres Zurücksetzen).
        """

    @staticmethod
    def revert(opaque: Any):
        """
        Setzt die PyExpr-Liste auf den gespeicherten Stand zurück.
        """

def make_pyexpr(
    s: str, filename: str, linenumber: int, column: int, text: str, pos: int, strict: bool = False
) -> PyExpr:
    """
    Hilfsfunktion für den Lexer, um schnell ein PyExpr mit Zeile und Spalte zu bauen.

    `s`
        Der Code als Text.

    `filename`
        Name der Datei.

    `linenumber`
        Zeilennummer, wo die Zeile anfängt.

    `column`
        Spalte, wo die Zeile anfängt.

    `text`
        Der ganze Text der Zeile.

    `pos`
        Stelle in `text`, wo der Code anfängt.

    `strict`
        Wenn True, wird PY_STRICT gesetzt.
    """
