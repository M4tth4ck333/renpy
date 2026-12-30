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

from typing import Any, final, overload

import colorsys
import html
import re
import sqlite3


_SHORT_COLOR_STRING_RE = re.compile(
    r"#?([0-9a-fA-F]{1})([0-9a-fA-F]{1})([0-9a-fA-F]{1})([0-9a-fA-F]{1})?",
)
_LONG_COLOR_STRING_RE = re.compile(
    r"#?([0-9a-fA-F]{2})([0-9a-fA-F]{2})([0-9a-fA-F]{2})([0-9a-fA-F]{2})?",
)

type ColorLike = "Color" | tuple[int, int, int, int] | tuple[int, int, int] | str
"""
The color, in one of the standard formats Ren'Py understands. These are:
- A Color object.
- An (r, g, b) or (r, g, b, a) tuple, in which all the numbers are between 0 and 255.
- A string giving a hexadecimal color, in the form "#rgb", "#rgba", "#rrggbb", or "#rrggbbaa".
"""

COLOR_SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS color_palette (
    name        TEXT PRIMARY KEY,
    hexcode     TEXT NOT NULL,
    r           INTEGER NOT NULL,
    g           INTEGER NOT NULL,
    b           INTEGER NOT NULL,
    a           INTEGER NOT NULL
);
"""


@final
class Color(tuple[int, int, int, int]):
    """
    :doc: color class
    :args: (color=None, hls=None, hsv=None, rgb=None, alpha=1.0)
    :name: Color
    """

    _rgb: tuple[float, float, float] | None = None
    _hls: tuple[float, float, float] | None = None
    _hsv: tuple[float, float, float] | None = None
    _alpha: float | None = None
    _rgba: tuple[float, float, float, float] | None = None

    @overload
    def __new__(cls, color: "Color") -> "Color": ...

    @overload
    def __new__(cls, color: tuple[int, int, int, int]) -> "Color": ...

    @overload
    def __new__(cls, color: tuple[int, int, int] | str, *, alpha: float = 1.0) -> "Color": ...

    @overload
    def __new__(cls, *, hls: tuple[float, float, float], alpha: float = 1.0) -> "Color": ...

    @overload
    def __new__(cls, *, hsv: tuple[float, float, float], alpha: float = 1.0) -> "Color": ...

    @overload
    def __new__(cls, *, rgb: tuple[float, float, float], alpha: float = 1.0) -> "Color": ...

    @overload
    def __new__(cls, *, alpha: float = 1.0) -> None: ...

    def __new__(
        cls,
        color: ColorLike | None = None,
        hls: tuple[float, float, float] | None = None,
        hsv: tuple[float, float, float] | None = None,
        rgb: tuple[float, float, float] | None = None,
        alpha: float = 1.0,
    ) -> "Color | None":
        if isinstance(color, str):
            if m := re.fullmatch(_SHORT_COLOR_STRING_RE, color):
                r, g, b, a = m.groups()
                r = int(r, 16) * 0x11
                g = int(g, 16) * 0x11
                b = int(b, 16) * 0x11
                a = int(alpha * 255) if a is None else int(a, 16) * 0x11

            elif m := re.fullmatch(_LONG_COLOR_STRING_RE, color):
                r, g, b, a = m.groups()
                r = int(r, 16)
                g = int(g, 16)
                b = int(b, 16)
                a = int(alpha * 255) if a is None else int(a, 16)

            else:
                raise Exception(f"Color string {color!r} must be 3, 4, 6, or 8 hex digits long.")

            return super().__new__(cls, (r, g, b, a))

        elif isinstance(color, Color):
            return color

        elif color is not None:
            c = tuple(color)
            lenc = len(c)

            if lenc == 3:
                return super().__new__(cls, (*c, int(alpha * 255)))
            elif lenc == 4:
                return super().__new__(cls, c)
            else:
                raise Exception(f"Color tuple {color!r} must be 3 or 4 elements long.")

        elif hsv is not None:
            hls = None
            rgb = colorsys.hsv_to_rgb(*hsv)

        elif hls is not None:
            hsv = None
            rgb = colorsys.hls_to_rgb(*hls)

        elif rgb is not None:
            hls = None
            hsv = None

        else:
            return None

        r = int(rgb[0] * 255)
        g = int(rgb[1] * 255)
        b = int(rgb[2] * 255)
        a = int(alpha * 255)

        rv = super().__new__(cls, (r, g, b, a))
        rv._rgb = rgb
        rv._hls = hls
        rv._hsv = hsv
        rv._alpha = alpha
        rv._rgba = (*rgb, alpha)
        return rv

    @property
    def hexcode(self) -> str:
        r, g, b, a = self
        if a == 255:
            return f"#{r:02x}{g:02x}{b:02x}"
        return f"#{r:02x}{g:02x}{b:02x}{a:02x}"

    @property
    def css_rgba(self) -> str:
        """CSS-kompatibler rgba()-String für React/Web-Styles."""
        r, g, b, a = self
        return f"rgba({r}, {g}, {b}, {a / 255.0:.4f})"

    def __repr__(self):
        return f"renpy.color.Color({self.hexcode!r})"

    def __getnewargs__(self):
        return (tuple(self),)

    # --- Jupyter / IPython Rich Display ---
    def _repr_html_(self) -> str:
        hex_esc = html.escape(self.hexcode)
        swatch = html.escape(self.css_rgba)
        r, g, b, a = self
        return (
            f"<span style='display:inline-flex;align-items:center;gap:8px;font-family:monospace;'>"
            f"<span style='display:inline-block;width:18px;height:18px;border-radius:3px;"
            f"border:1px solid #888;background:{swatch};'></span>"
            f"<span>{hex_esc} ({r}, {g}, {b}, {a})</span>"
            f"</span>"
        )

    # --- React / JSON-Serialisierung ---
    def to_react_payload(self, name: str | None = None) -> dict[str, Any]:
        r, g, b, a = self
        payload: dict[str, Any] = {
            "hex": self.hexcode,
            "rgba": [r, g, b, a],
            "cssRgba": self.css_rgba,
            "alpha": self.alpha,
        }
        if name is not None:
            payload["name"] = name
            payload["key"] = f"{name}:{self.hexcode}"
        else:
            payload["key"] = self.hexcode
        return payload

    # --- SQLite-Persistenz ---
    def to_sqlite_row(self, name: str) -> tuple[str, str, int, int, int, int]:
        r, g, b, a = self
        return (name, self.hexcode, r, g, b, a)

    @classmethod
    def from_sqlite_row(cls, row: tuple[str, str, int, int, int, int]) -> tuple[str, "Color"]:
        name, _hexcode, r, g, b, a = row
        return name, cls((r, g, b, a))

    @property
    def rgb(self) -> tuple[float, float, float]:
        if self._rgb is None:
            self._rgb = (self[0] / 255.0, self[1] / 255.0, self[2] / 255.0)
        return self._rgb

    @property
    def rgba(self):
        if self._rgba is None:
            self._rgba = (self[0] / 255.0, self[1] / 255.0, self[2] / 255.0, self[3] / 255.0)
        return self._rgba

    @property
    def premultiplied(self):
        r, g, b, a = self.rgba
        return (r * a, g * a, b * a, a)

    @property
    def hls(self):
        if self._hls is None:
            self._hls = colorsys.rgb_to_hls(*self.rgb)
        return self._hls

    @property
    def hsv(self):
        if self._hsv is None:
            self._hsv = colorsys.rgb_to_hsv(*self.rgb)
        return self._hsv

    @property
    def alpha(self):
        if self._alpha is None:
            self._alpha = self[3] / 255.0
        return self._alpha

    def normalize(self):
        return Color((
            max(min(self[0], 255), 0),
            max(min(self[1], 255), 0),
            max(min(self[2], 255), 0),
            max(min(self[3], 255), 0),
        ))

    def __add__(self, other: ColorLike):
        r1, g1, b1, a1 = self
        try:
            r2, g2, b2, a2 = Color(other)
        except Exception:
            return NotImplemented
        return Color((r1 + r2, g1 + g2, b1 + b2, a1 + a2))

    __radd__ = __add__

    def __sub__(self, other: ColorLike):
        r1, g1, b1, a1 = self
        try:
            r2, g2, b2, a2 = Color(other)
        except Exception:
            return NotImplemented
        return Color((r1 - r2, g1 - g2, b1 - b2, a1 - a2))

    def __rsub__(self, other: ColorLike):
        r1, g1, b1, a1 = self
        try:
            r2, g2, b2, a2 = Color(other)
        except Exception:
            return NotImplemented
        return Color((r2 - r1, g2 - g1, b2 - b1, a2 - a1))

    def __mul__(self, other: ColorLike):
        r1, g1, b1, a1 = self
        try:
            r2, g2, b2, a2 = Color(other)
        except Exception:
            return NotImplemented
        return Color((r1 * r2, g1 * g2, b1 * b2, a1 * a2))

    __rmul__ = __mul__  # type: ignore

    def _interpolate_tuple[T: tuple](self, a: T, b: T, fraction: float) -> T:
        i = self._interpolate_num
        return type(a)(tuple(i(ac, bc, fraction) for ac, bc in zip(a, b)))

    def _interpolate_num[T: (float, int)](self, a: T, b: T, fraction: float) -> T:
        return type(a)(a + (b - a) * fraction)

    def interpolate(self, other: ColorLike, fraction: float) -> "Color":
        return self._interpolate_tuple(self, Color(other), fraction)

    def interpolate_hsv(self, other: "str | Color | tuple[float, float, float]", fraction: float) -> "Color":
        if isinstance(other, str):
            other = Color(other, alpha=self.alpha)
        elif not isinstance(other, Color):
            other = Color(hsv=other, alpha=self.alpha)
        hsv = self._interpolate_tuple(self.hsv, other.hsv, fraction)
        alpha = self._interpolate_num(self.alpha, other.alpha, fraction)
        return Color(hsv=hsv, alpha=alpha)

    def interpolate_hls(self, other: "str | Color | tuple[float, float, float]", fraction: float) -> "Color":
        if isinstance(other, str):
            other = Color(other, alpha=self.alpha)
        elif not isinstance(other, Color):
            other = Color(hls=other, alpha=self.alpha)
        hls = self._interpolate_tuple(self.hls, other.hls, fraction)
        alpha = self._interpolate_num(self.alpha, other.alpha, fraction)
        return Color(hls=hls, alpha=alpha)

    def tint(self, fraction: float) -> "Color":
        return self._interpolate_tuple(self, Color((255, 255, 255, self[3])), (1.0 - fraction))

    def shade(self, fraction: float) -> "Color":
        return self._interpolate_tuple(self, Color((0, 0, 0, self[3])), (1.0 - fraction))

    def opacity(self, opacity: float) -> "Color":
        r, g, b, a = self
        return Color((r, g, b, int(a * opacity)))

    def rotate_hue(self, rotation: float) -> "Color":
        h, l, s = self.hls  # noqa: E741
        return Color(hls=((h + rotation) % 1.0, l, s), alpha=self.alpha)

    def replace_hue(self, hue: float) -> "Color":
        _, l, s = self.hls  # noqa: E741
        return Color(hls=(hue, l, s), alpha=self.alpha)

    def multiply_hls_saturation(self, saturation: float) -> "Color":
        h, l, s = self.hls  # noqa: E741
        return Color(hls=(h, l, min(s * saturation, 1.0)), alpha=self.alpha)

    def multiply_hsv_saturation(self, saturation: float) -> "Color":
        h, s, v = self.hsv
        return Color(hsv=(h, min(s * saturation, 1.0), v), alpha=self.alpha)

    def multiply_value(self, value: float) -> "Color":
        h, s, v = self.hsv
        return Color(hsv=(h, s, min(v * value, 1.0)), alpha=self.alpha)

    def replace_hls_saturation(self, saturation: float) -> "Color":
        h, l, _ = self.hls  # noqa: E741
        return Color(hls=(h, l, saturation), alpha=self.alpha)

    def replace_hsv_saturation(self, saturation: float) -> "Color":
        h, _, v = self.hsv
        return Color(hsv=(h, saturation, v), alpha=self.alpha)

    def replace_value(self, value: float) -> "Color":
        h, s, _ = self.hsv
        return Color(hsv=(h, s, value), alpha=self.alpha)

    def replace_lightness(self, lightness: float) -> "Color":
        h, _, s = self.hls
        return Color(hls=(h, lightness, s), alpha=self.alpha)

    def replace_opacity(self, opacity: float) -> "Color":
        alpha = min(max(opacity, 0.0), 1.0)
        return Color((self[0], self[1], self[2]), alpha=alpha)


def save_palette_sqlite(conn: sqlite3.Connection, palette: dict[str, Color]) -> None:
    """Speichert eine Farbpalette atomar in SQLite."""
    conn.executescript(COLOR_SQLITE_SCHEMA)
    rows = [color.to_sqlite_row(name) for name, color in palette.items()]
    with conn:
        conn.executemany(
            """
            INSERT INTO color_palette (name, hexcode, r, g, b, a)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(name) DO UPDATE SET
                hexcode=excluded.hexcode,
                r=excluded.r,
                g=excluded.g,
                b=excluded.b,
                a=excluded.a
            """,
            rows,
        )


def load_palette_sqlite(conn: sqlite3.Connection) -> dict[str, Color]:
    """Lädt eine gespeicherte Farbpalette aus SQLite."""
    conn.executescript(COLOR_SQLITE_SCHEMA)
    cur = conn.execute("SELECT name, hexcode, r, g, b, a FROM color_palette ORDER BY name ASC")
    palette: dict[str, Color] = {}
    for row in cur.fetchall():
        name, color = Color.from_sqlite_row(row)
        palette[name] = color
    return palette
