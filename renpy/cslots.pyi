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

from __future__ import annotations

import html
import sys
from typing import Generic, TypeVar, overload

T = TypeVar("T")


def _in_jupyter_or_ipython() -> bool:
    """Erkennt eine aktive IPython-/Jupyter-Umgebung."""
    if "IPython" not in sys.modules:
        return False
    get_ip = getattr(sys.modules["IPython"], "get_ipython", None)
    return callable(get_ip) and get_ip() is not None


class Slot(Generic[T]):
    """Slot-Descriptor mit In-Memory-Fallback für Jupyter/Headless-Tests."""

    number: int
    default_value: T
    intern: bool

    def __init__(self, default_value: T | None = None, intern: bool = False) -> None:
        self.number = -1
        self.default_value = default_value  # type: ignore[assignment]
        self.intern = intern
        self._attr_name = ""

    def __set_name__(self, owner: type[object], name: str) -> None:
        self._attr_name = f"_slot_{name}"

    @overload
    def __get__(self, instance: None, owner: type[object]) -> Slot[T]: ...

    @overload
    def __get__(self, instance: Object, owner: type[object]) -> T: ...

    def __get__(self, instance: Object | None, owner: type[object]) -> Slot[T] | T:
        if instance is None:
            return self
        return instance._slots.get(self._attr_name, self.default_value)

    def __set__(self, instance: Object, value: T) -> None:
        if self.intern and isinstance(value, str):
            value = sys.intern(value)  # type: ignore[assignment]
        instance._slots[self._attr_name] = value


class IntegerSlot(Slot[int]):
    """Spezialisierter Integer-Slot mit Default 0."""

    def __init__(self, default_value: int = 0) -> None:
        super().__init__(default_value=default_value, intern=False)


class Object:
    """Jupyter-fähige Basis mit Slot-Fallback, Lifecycle-Hooks und HTML-Anzeige."""

    linenumber: int = 0
    col_offset: int = 0
    _cslot_count: int = 0

    def __init__(self, linenumber: int = 0, col_offset: int = 0) -> None:
        self.linenumber = linenumber
        self.col_offset = col_offset
        self._slots: dict[str, object] = {}
        self._compressed: bool = False

    def _compress(self) -> None:
        """Komprimiert die Slots dieses Objekts (No-op/Flag im Fallback)."""
        self._compressed = True

    def _decompress(self) -> None:
        """Entpackt die Slots dieses Objekts (No-op/Flag im Fallback)."""
        self._compressed = False

    def _kill(self) -> None:
        """Entfernt Slot-Referenzen, um Zyklen im Fallback aufzubrechen."""
        self._slots.clear()
        self._compressed = False

    def to_dict(self) -> dict[str, object]:
        return {
            "type": type(self).__name__,
            "linenumber": self.linenumber,
            "col_offset": self.col_offset,
            "compressed": self._compressed,
            "slots": {k.removeprefix("_slot_"): repr(v) for k, v in self._slots.items()},
        }

    def _repr_html_(self) -> str:
        """Kompakte HTML-Darstellung für Jupyter-/IPython-Ausgaben."""
        cls_name = html.escape(type(self).__name__)
        loc = f"L{self.linenumber}:C{self.col_offset}"
        state = "compressed" if self._compressed else "uncompressed"
        rows = "".join(
            f"<tr><td style='padding:2px 6px;'><code>{html.escape(k.removeprefix('_slot_'))}</code></td>"
            f"<td style='padding:2px 6px;'><code>{html.escape(repr(v))}</code></td></tr>"
            for k, v in sorted(self._slots.items())
        )
        table = (
            f"<table style='border-collapse:collapse;margin-top:4px;font-size:12px;'>{rows}</table>"
            if rows
            else "<div style='opacity:0.7;font-size:12px;'>keine Slots gesetzt</div>"
        )
        return (
            f"<div style='font-family:monospace;border:1px solid #555;border-radius:4px;padding:8px;'>"
            f"<div><b>{cls_name}</b> <span style='opacity:0.75;'>({loc}, {state})</span></div>"
            f"{table}"
            f"</div>"
        )
