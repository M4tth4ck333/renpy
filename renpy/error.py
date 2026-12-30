# Copyright 2004-2026 Tom Rothamel <pytom@bishoujo.us>
#
# Genehmigung wird hiermit kostenlos jeder Person erteilt, die eine Kopie
# dieser Software und der zugehörigen Dokumentationsdateien (die „Software“)
# erhält, um ohne Einschränkung mit der Software zu handeln, einschließlich
# der Rechte zur Nutzung, zum Kopieren, Ändern, Zusammenführen, Veröffentlichen,
# Verteilen, Unterlizenzieren und/oder Verkaufen von Kopien der Software,
# vorbehaltlich der folgenden Bedingungen:
#
# Der obige Urheberrechtsvermerk und dieser Genehmigungsvermerk müssen in
# allen Kopien oder wesentlichen Teilen der Software enthalten sein.
#
# DIE SOFTWARE WIRD „WIE BESEHEN“ BEREITGESTELLT, OHNE JEGLICHE AUSDRÜCKLICHE
# ODER STILLSCHWEIGENDE GEWÄHRLEISTUNG, EINSCHLIESSLICH ABER NICHT BESCHRÄNKT
# AUF DIE GEWÄHRLEISTUNG DER MARKTGÄNGIGKEIT, DER EIGNUNG FÜR EINEN
# BESTIMMTEN ZWECK UND DER NICHTVERLETZUNG VON RECHTEN DRITTER. IN KEINEM
# FALL HAFTEN DIE AUTOREN ODER URHEBERRECHTSINHABER FÜR ANSPRÜCHE, SCHÄDEN
# ODER SONSTIGE HAFTUNG.

# Diese Datei enthält Code zum Formatieren von Tracebacks.

from typing import TYPE_CHECKING, NotRequired, TextIO, Iterator, Callable, Any, Protocol, TypedDict, Unpack

# Diese Typen können nicht gepickelt werden.
if TYPE_CHECKING:
    from types import TracebackType, FrameType

import io
import os
import abc
import sys
import html
import json
import sqlite3
import itertools
import textwrap
import dataclasses
import platform
import linecache
import time
import contextlib
import collections.abc

import renpy


class HasReportTraceback(Protocol):
    def report_traceback(self, name: str, last: bool, frame: "FrameType") -> list["FrameSummary"] | None:
        """
        Wandelt einen Frame für den Aufruf einer Methode `name` dieses Objekts in eine
        Liste von `FrameSummary`-Objekten um.

        `last` ist True, wenn dies der letzte Frame im Traceback ist.

        Diese Methode kann eine leere Liste zurückgeben, um den Frame auszublenden,
        oder None für die Standardumwandlung.

        Der Frame besitzt garantiert `self == frame.f_locals['self']`.

        Aus Kompatibilitätsgründen kann die Methode auch nur die ersten 2 Argumente
        akzeptieren und Tupel `(filename, linenumber, name, line)` liefern.
        """


class ExceptionPrintContextKwargs(TypedDict):
    filter_private: NotRequired[bool]
    max_group_width: NotRequired[int]
    max_group_depth: NotRequired[int]
    emit_context: NotRequired[bool]


class ExceptionPrintContext(abc.ABC):
    def __init__(self, **kwargs: Unpack[ExceptionPrintContextKwargs]):
        self.indent_depth = 0
        self.exception_group_depth = 0
        self.need_close = False

        self.filter_private = kwargs.get("filter_private", False)
        self.max_group_width = kwargs.get("max_group_width", 15)
        self.max_group_depth = kwargs.get("max_group_depth", 10)
        self.emit_context = kwargs.get("emit_context", True)

    def should_filter(self, filename: str) -> bool:
        """
        Gibt True zurück, wenn die `FrameSummary` mit dem angegebenen Dateinamen
        beim Ausgeben des Stacks übersprungen werden soll.

        Filtert standardmäßig Ren'Py-Common-Code, Bibliotheken und reinen Python-Code.
        """

        if not self.filter_private:
            return False

        if filename and filename[0] == "<" and filename[-1] == ">":
            return True

        if filename.endswith((".rpy", ".rpym", "_ren.py")):
            return filename.startswith(("renpy/common/", "game/libs/"))
        elif filename.endswith(".py"):
            return True
        else:
            return False

    @contextlib.contextmanager
    def indent(self):
        self.indent_depth += 1
        try:
            yield
        finally:
            self.indent_depth -= 1

    @abc.abstractmethod
    def getvalue(self) -> Any:
        """Gibt das Ergebnisobjekt der Formatierungsmethoden zurück."""

    @abc.abstractmethod
    def location(self, filename: str, lineno: int, name: str | None):
        """Gibt die Quellcode-Position des Frames aus."""

    @abc.abstractmethod
    def source_carets(self, line: str, carets: str | None):
        """Gibt Quellcodezeile und optionale Caret-Markierungen (`^`, `~`) aus."""

    @abc.abstractmethod
    def final_exception_line(self, exc_type: str, text: str | None):
        """Gibt die abschließende Exception-Zeile aus."""

    @abc.abstractmethod
    def string(self, text: str):
        """Gibt eine Textzeile aus."""

    @abc.abstractmethod
    def chain_cause(self):
        """Gibt den Hinweis auf eine direkte Fehlerursache (`__cause__`) aus."""

    @abc.abstractmethod
    def chain_context(self):
        """Gibt den Hinweis auf einen Fehlerkontext (`__context__`) aus."""

    @abc.abstractmethod
    def exceptions_separator(self, index: int, total: int):
        """Gibt das Trennzeichen zwischen Exceptions in einer Gruppe aus."""

    @abc.abstractmethod
    def exceptions_close(self):
        """Gibt den Abschlussrahmen für eine Exception-Gruppe aus."""


CAUSE_MESSAGE = "Die vorstehende Exception war die direkte Ursache für die folgende Exception:"
CONTEXT_MESSAGE = "Während der Behandlung der vorstehenden Exception trat eine weitere Exception auf:"


class TextIOExceptionPrintContext(ExceptionPrintContext):
    def __init__(self, file: TextIO, **kwargs: Unpack[ExceptionPrintContextKwargs]):
        super().__init__(**kwargs)
        self.file = file

    def getvalue(self):
        try:
            return self.file.getvalue()  # type: ignore
        except AttributeError:
            return None

    def _print(self, text: str = ""):
        if text:
            text = f"{'  ' * self.indent_depth}{text}"
        print(text, file=self.file)

    def string(self, text: str):
        self._print(text)

    def chain_cause(self):
        self._print()
        self._print(CAUSE_MESSAGE)
        self._print()

    def chain_context(self):
        self._print()
        self._print(CONTEXT_MESSAGE)
        self._print()

    def exceptions_separator(self, index: int, total: int):
        truncated = index >= self.max_group_width
        title = f"{index + 1}" if not truncated else "..."
        self._print(("+-" if index == 0 else "  ") + f"+---------------- {title} ----------------")

    def exceptions_close(self):
        self._print("+------------------------------------")


class ANSIColors:
    RESET = "\x1b[0m"

    BLACK = "\x1b[30m"
    BLUE = "\x1b[34m"
    CYAN = "\x1b[36m"
    GREEN = "\x1b[32m"
    MAGENTA = "\x1b[35m"
    RED = "\x1b[31m"
    WHITE = "\x1b[37m"
    YELLOW = "\x1b[33m"

    BOLD_BLACK = "\x1b[1;30m"
    BOLD_BLUE = "\x1b[1;34m"
    BOLD_CYAN = "\x1b[1;36m"
    BOLD_GREEN = "\x1b[1;32m"
    BOLD_MAGENTA = "\x1b[1;35m"
    BOLD_RED = "\x1b[1;31m"
    BOLD_WHITE = "\x1b[1;37m"
    BOLD_YELLOW = "\x1b[1;33m"

    INTENSE_BLACK = "\x1b[90m"
    INTENSE_BLUE = "\x1b[94m"
    INTENSE_CYAN = "\x1b[96m"
    INTENSE_GREEN = "\x1b[92m"
    INTENSE_MAGENTA = "\x1b[95m"
    INTENSE_RED = "\x1b[91m"
    INTENSE_WHITE = "\x1b[97m"
    INTENSE_YELLOW = "\x1b[93m"

    BACKGROUND_BLACK = "\x1b[40m"
    BACKGROUND_BLUE = "\x1b[44m"
    BACKGROUND_CYAN = "\x1b[46m"
    BACKGROUND_GREEN = "\x1b[42m"
    BACKGROUND_MAGENTA = "\x1b[45m"
    BACKGROUND_RED = "\x1b[41m"
    BACKGROUND_WHITE = "\x1b[47m"
    BACKGROUND_YELLOW = "\x1b[43m"

    INTENSE_BACKGROUND_BLACK = "\x1b[100m"
    INTENSE_BACKGROUND_BLUE = "\x1b[104m"
    INTENSE_BACKGROUND_CYAN = "\x1b[106m"
    INTENSE_BACKGROUND_GREEN = "\x1b[102m"
    INTENSE_BACKGROUND_MAGENTA = "\x1b[105m"
    INTENSE_BACKGROUND_RED = "\x1b[101m"
    INTENSE_BACKGROUND_WHITE = "\x1b[107m"
    INTENSE_BACKGROUND_YELLOW = "\x1b[103m"


class ANSIColoredPrintContext(TextIOExceptionPrintContext):
    LOCATION_COLOR = ANSIColors.INTENSE_BLUE
    PRIMARY_CARET_COLOR = ANSIColors.RED
    SECONDARY_CARET_COLOR = ANSIColors.INTENSE_RED
    EXCEPTION_TYPE_COLOR = ANSIColors.INTENSE_WHITE
    EXCEPTION_VALUE_COLOR = ANSIColors.RESET

    def location(self, filename, lineno, name):
        name_str = "" if name is None else f", in {name}"
        self._print(f'{self.LOCATION_COLOR}Datei "{filename}", Zeile {lineno}{ANSIColors.RESET}{name_str}')

    def source_carets(self, line, carets):
        if carets is None:
            self._print(line)
            return

        zipped = zip(line, carets, strict=True)
        colorized_line_parts: list[str] = []
        for color, group in itertools.groupby(zipped, key=lambda x: x[1]):
            caret_group = list(group)
            line_part = "".join(char for char, _ in caret_group)
            if color == "^":
                line_part = f"{self.PRIMARY_CARET_COLOR}{line_part}{ANSIColors.RESET}"
            elif color == "~":
                line_part = f"{self.SECONDARY_CARET_COLOR}{line_part}{ANSIColors.RESET}"
            colorized_line_parts.append(line_part)

        self._print("".join(colorized_line_parts))

    def final_exception_line(self, exc_type: str, text: str | None):
        exc_type = f"{self.EXCEPTION_TYPE_COLOR}{exc_type}{ANSIColors.RESET}"
        if text is None:
            self._print(exc_type)
        else:
            text = f"{self.EXCEPTION_VALUE_COLOR}{text}{ANSIColors.RESET}"
            self._print(f"{exc_type}: {text}")


class NonColoredExceptionPrintContext(TextIOExceptionPrintContext):
    @staticmethod
    def _display_width(line: str) -> Iterator[int]:
        """Berechnet die Anzeigebreite einer Quellcodezeile (inkl. CJK/Emojis)."""
        if line.isascii():
            return itertools.repeat(1, len(line))

        from unicodedata import east_asian_width

        return (2 if east_asian_width(char) in "WF" else 1 for char in line)

    def location(self, filename, lineno, name):
        name_str = "" if name is None else f", in {name}"
        self._print(f'Datei "{filename}", Zeile {lineno}{name_str}')

    def source_carets(self, line, carets):
        self._print(line)
        if carets is not None:
            chars = [char * width for width, char in zip(self._display_width(line), carets)]
            self._print("".join(chars))

    def final_exception_line(self, exc_type, text):
        if text is None:
            self._print(exc_type)
        else:
            self._print(f"{exc_type}: {text}")


class HTMLExceptionPrintContext(ExceptionPrintContext):
    """HTML-Ausgabekontext für Jupyter-/IPython-Notebooks und Web-Frontends."""

    def __init__(self, **kwargs: Unpack[ExceptionPrintContextKwargs]):
        super().__init__(**kwargs)
        self._lines: list[str] = []

    def getvalue(self) -> str:
        body = "\n".join(self._lines)
        return (
            "<pre style='font-family:monospace;background:#11151c;color:#e6edf3;"
            "padding:10px;border-radius:6px;border:1px solid #30363d;overflow-x:auto;'>"
            f"{body}</pre>"
        )

    def _push(self, fragment: str) -> None:
        pad = "&nbsp;" * (self.indent_depth * 2)
        self._lines.append(f"{pad}{fragment}")

    def location(self, filename: str, lineno: int, name: str | None):
        name_str = "" if name is None else f", in <code>{html.escape(name)}</code>"
        self._push(
            f"<span style='color:#58a6ff;'>Datei \"{html.escape(filename)}\", Zeile {lineno}</span>{name_str}"
        )

    def source_carets(self, line: str, carets: str | None):
        self._push(f"<code>{html.escape(line)}</code>")
        if carets is not None:
            colored = []
            for ch in carets:
                if ch == "^":
                    colored.append("<span style='color:#ff7b72;font-weight:bold;'>^</span>")
                elif ch == "~":
                    colored.append("<span style='color:#d29922;'>~</span>")
                else:
                    colored.append("&nbsp;" if ch == " " else html.escape(ch))
            self._push("".join(colored))

    def final_exception_line(self, exc_type: str, text: str | None):
        exc_html = f"<b style='color:#f85149;'>{html.escape(exc_type)}</b>"
        if text is None:
            self._push(exc_html)
        else:
            self._push(f"{exc_html}: {html.escape(text)}")

    def string(self, text: str):
        self._push(html.escape(text))

    def chain_cause(self):
        self._push(f"<br><i>{html.escape(CAUSE_MESSAGE)}</i><br>")

    def chain_context(self):
        self._push(f"<br><i>{html.escape(CONTEXT_MESSAGE)}</i><br>")

    def exceptions_separator(self, index: int, total: int):
        title = f"{index + 1}" if index < self.max_group_width else "..."
        self._push(f"<span style='color:#8b949e;'>+-- Gruppe {title}/{total} --</span>")

    def exceptions_close(self):
        self._push("<span style='color:#8b949e;'>+-------------------</span>")


def MaybeColoredExceptionPrintContext(
    file: TextIO | None = None, **kwargs: Unpack[ExceptionPrintContextKwargs]
) -> ExceptionPrintContext:
    """Gibt einen ANSI- oder Plain-Text-Kontext je nach TTY und Umgebungsvariablen zurück."""
    if file is None:
        file = sys.stdout
        if file is None:
            file = io.StringIO()

    if os.environ.get("NO_COLOR"):
        return NonColoredExceptionPrintContext(file, **kwargs)
    if os.environ.get("FORCE_COLOR"):
        return ANSIColoredPrintContext(file, **kwargs)
    if os.environ.get("TERM") == "dumb":
        return NonColoredExceptionPrintContext(file, **kwargs)

    try:
        fileno = file.fileno()
    except Exception:
        return NonColoredExceptionPrintContext(file, **kwargs)

    if sys.platform == "win32":
        import ctypes
        import ctypes.wintypes

        FILE_TYPE_CHAR = 0x0002
        FILE_TYPE_REMOTE = 0x8000
        ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004

        kernel32 = ctypes.windll.kernel32
        if fileno == 1:
            h = kernel32.GetStdHandle(-11)
        elif fileno == 2:
            h = kernel32.GetStdHandle(-12)
        else:
            return NonColoredExceptionPrintContext(file, **kwargs)

        if h is None or h == ctypes.wintypes.HANDLE(-1):
            return NonColoredExceptionPrintContext(file, **kwargs)

        if (kernel32.GetFileType(h) & ~FILE_TYPE_REMOTE) != FILE_TYPE_CHAR:
            return NonColoredExceptionPrintContext(file, **kwargs)

        mode = ctypes.wintypes.DWORD()
        if not kernel32.GetConsoleMode(h, ctypes.byref(mode)):
            return NonColoredExceptionPrintContext(file, **kwargs)

        if mode.value & ENABLE_VIRTUAL_TERMINAL_PROCESSING == 0:
            return NonColoredExceptionPrintContext(file, **kwargs)
        return ANSIColoredPrintContext(file, **kwargs)

    try:
        try:
            isatty = file.isatty()
        except Exception:
            isatty = os.isatty(fileno)
    except Exception:
        isatty = False

    return ANSIColoredPrintContext(file, **kwargs) if isatty else NonColoredExceptionPrintContext(file, **kwargs)


def normalize_renpy_line_offset(filename: str, linenumber: int, offset: int, line: str):
    """Wandelt einen Byte-Offset in `line` in einen Zeichen-Offset um und korrigiert Munging."""
    if filename.endswith("_ren.py"):
        from renpy.lexer import ren_py_to_rpy_offsets, unelide_filename

        try:
            with open(unelide_filename(filename), "r", encoding="utf-8") as f:
                lines = f.readlines()
        except Exception:
            lines = []

        offsets = ren_py_to_rpy_offsets(lines, filename)
        for i, base_offset in enumerate(offsets, start=1):
            if base_offset is not None and i == linenumber:
                offset -= base_offset
                break

    if not line.isascii():
        as_utf8 = line.encode("utf-8")
        offset = len(as_utf8[:offset].decode("utf-8", errors="replace"))

    from renpy.lexer import munge_filename, get_string_munger

    munge_prefix = munge_filename(filename)
    if munge_prefix in line:
        munged_line = get_string_munger(munge_prefix)(line)
        len_prefix = len(munge_prefix) - 2

        idx = 0
        while True:
            idx = munged_line.find(munge_prefix, idx, offset + len_prefix)
            if idx == -1:
                break
            offset -= len_prefix
            idx += len_prefix

    return offset


def _calculate_anchors(frame_summary: "FrameSummary"):
    """Berechnet 4 Ankerpunkte `(lineno, colno)` für sekundäre (`~`) und primäre (`^`) Carets."""
    if frame_summary.colno is None or frame_summary.end_colno is None:
        return None

    all_lines = list(frame_summary.lines)
    end_lineno = frame_summary.end_lineno - frame_summary.lineno
    first_line = all_lines[0]
    last_line = all_lines[end_lineno]

    start_offset = normalize_renpy_line_offset(
        frame_summary.filename, frame_summary.lineno, frame_summary.colno, first_line
    )
    end_offset = normalize_renpy_line_offset(
        frame_summary.filename, frame_summary.end_lineno, frame_summary.end_colno, last_line
    )

    default_anchors = [(0, start_offset), (0, start_offset), (end_lineno, end_offset), (end_lineno, end_offset)]

    segment = "\n".join(all_lines)
    segment = segment[start_offset : len(segment) - (len(last_line) - end_offset)]

    from ast import parse, expr, BinOp, Expr, Subscript, Call

    tree = parse(f"(\n{segment}\n)")
    if len(tree.body) != 1:
        return default_anchors

    lines = segment.splitlines()

    def normalize(lineno: int, offset: int):
        as_utf8 = lines[lineno].encode("utf-8")
        return len(as_utf8[:offset].decode("utf-8", errors="replace"))

    def next_valid_char(lineno: int, col: int):
        while lineno < len(lines) and col >= len(lines[lineno]):
            col = 0
            lineno += 1
        assert lineno < len(lines) and col < len(lines[lineno])
        return lineno, col

    def increment(lineno: int, col: int):
        col += 1
        return next_valid_char(lineno, col)

    def next_line(lineno: int, col: int):
        return next_valid_char(lineno + 1, 0)

    def increment_until(lineno: int, col: int, stop: Callable[[str], bool]):
        while True:
            ch = lines[lineno][col]
            if ch in "\\#":
                lineno, col = next_line(lineno, col)
            elif not stop(ch):
                lineno, col = increment(lineno, col)
            else:
                break
        return lineno, col

    def setup_positions(expr: expr, force_valid=True):
        if expr.end_lineno is None or expr.end_col_offset is None:
            raise Exception("Präzise Positionen nicht verfügbar.")
        lineno = expr.end_lineno - 2
        col = normalize(lineno, expr.end_col_offset)
        return next_valid_char(lineno, col) if force_valid else (lineno, col)

    match tree.body[0]:
        case Expr(value=expression):
            pass
        case _:
            return default_anchors

    match expression:
        case BinOp(left=left, right=right):
            left_lineno, left_col = setup_positions(left)
            left_lineno, left_col = increment_until(left_lineno, left_col, lambda x: not x.isspace() and x != ")")
            right_lineno = left_lineno
            right_col = left_col + 1
            if (
                right_col < len(lines[right_lineno])
                and (
                    right.lineno - 2 > right_lineno or right_col < normalize(right.lineno - 2, right.col_offset)
                )
                and not (ch := lines[right_lineno][right_col]).isspace()
                and ch not in "\\#"
            ):
                right_col += 1
            if left_lineno == 0:
                left_col += start_offset
            if right_lineno == 0:
                right_col += start_offset
            return [(0, start_offset), (left_lineno, left_col), (right_lineno, right_col), (end_lineno, end_offset)]

        case Subscript(value=value):
            left_lineno, left_col = setup_positions(value)
            left_lineno, left_col = increment_until(left_lineno, left_col, lambda x: x == "[")
            right_lineno, right_col = setup_positions(expression, force_valid=False)
            if left_lineno == 0:
                left_col += start_offset
            if right_lineno == 0:
                right_col += start_offset
            return [(0, start_offset), (left_lineno, left_col), (right_lineno, right_col), (end_lineno, end_offset)]

        case Call(func=func):
            left_lineno, left_col = setup_positions(func)
            left_lineno, left_col = increment_until(left_lineno, left_col, lambda x: x == "(")
            right_lineno, right_col = setup_positions(expression, force_valid=False)
            if left_lineno == 0:
                left_col += start_offset
            if right_lineno == 0:
                right_col += start_offset
            return [(0, start_offset), (left_lineno, left_col), (right_lineno, right_col), (end_lineno, end_offset)]

        case _:
            return default_anchors


@dataclasses.dataclass(init=False, repr=False, slots=True)
class FrameSummary:
    """Informationen über einen einzelnen Stack-Frame."""

    name: str
    filename: str
    lineno: int
    colno: int | None
    end_lineno: int
    end_colno: int | None
    locals: dict[str, Any] | None = dataclasses.field(default=None, compare=False)

    _lines: list[str] | None = dataclasses.field(default=None, compare=False)
    _carets: list[str] | None = dataclasses.field(default=None, compare=False)
    _anchors_value: list[tuple[int, int]] | None = dataclasses.field(default=None, compare=False)

    def __init__(
        self,
        name: str,
        filename: str,
        lineno: int,
        colno: int | None = None,
        end_lineno: int | None = None,
        end_colno: int | None = None,
        text: str | None = None,
        locals: dict[str, Any] | None = None,
    ):
        self.name = name
        from renpy.lexer import elide_filename

        self.filename = elide_filename(filename)
        self.lineno = lineno
        self.colno = colno
        self.end_lineno = end_lineno or lineno
        self.end_colno = end_colno
        self.locals = locals

        if text is not None:
            self._lines = [text]
            self._anchors_value = []
            self._carets = []
        else:
            self._lines = None
            self._anchors_value = None
            self._carets = None

    def __repr__(self):
        return f"<FrameSummary Datei {self.filename}, Zeile {self.lineno} in {self.name}>"

    @property
    def line(self):
        return next(self.lines)

    @property
    def lines(self) -> Iterator[str]:
        lines = self._lines
        if lines is None:
            self._lines = lines = []
            for lineno in range(self.lineno, self.end_lineno + 1):
                lines.append(linecache.getline(self.filename, lineno).rstrip())
        yield from lines

    @property
    def _anchors(self) -> list[tuple[int, int]] | None:
        if self._anchors_value is None:
            try:
                anchors = _calculate_anchors(self)
            except Exception:
                anchors = None
            self._anchors_value = anchors or []
        return self._anchors_value or None

    @property
    def carets(self) -> Iterator[str]:
        if self._carets is not None:
            yield from self._carets
            return

        if (anchors := self._anchors) is None:
            self._carets = []
            return

        result = []
        for lineno, line in enumerate(self.lines):
            carets: list[str] = []
            whitespace = True
            for colno, char in enumerate(line):
                pos = (lineno, colno)
                if not char.isspace():
                    whitespace = False
                if whitespace:
                    carets.append(" ")
                elif pos >= anchors[3]:
                    carets.append(" ")
                elif pos >= anchors[2]:
                    carets.append("~")
                elif pos >= anchors[1]:
                    carets.append("^")
                elif pos >= anchors[0]:
                    carets.append("~")
                else:
                    carets.append(" ")
            result.append("".join(carets))
            yield result[-1]

        self._carets = result

    @property
    def significant_lines(self):
        yield 0
        len_lines = len(list(self.lines))
        seen = {-1, 0, len_lines}
        if (anchors := self._anchors) is not None and (anchors[0] != anchors[1] or anchors[2] != anchors[3]):
            for lineno, _ in anchors:
                for i in range(lineno - 1, lineno + 2):
                    if i not in seen:
                        seen.add(i)
                        yield i
        if len_lines - 1 not in seen:
            yield len_lines - 1

    def format(self, ctx: ExceptionPrintContext, /):
        ctx.location(self.filename, self.lineno, self.name)
        original_lines = list(self.lines)
        if not any(l.strip() for l in original_lines):
            return

        dedent_lines = textwrap.dedent("\n".join(original_lines)).split("\n")
        dedent_amount = len(original_lines[0]) - len(dedent_lines[0])
        carets = [c[dedent_amount:] for c in self.carets] if [*self.carets] else [None] * len(dedent_lines)

        sig_lines_list = list(self.significant_lines)
        with ctx.indent():
            for i, lineno in enumerate(self.significant_lines):
                if i:
                    line_diff = lineno - sig_lines_list[i - 1]
                    if line_diff == 2:
                        ctx.source_carets(dedent_lines[lineno - 1], carets[lineno - 1])
                    elif line_diff > 2:
                        ctx.string(f"...<{line_diff - 1} Zeilen>...")
                ctx.source_carets(dedent_lines[lineno], carets[lineno])


class StackSummary(list[FrameSummary]):
    """Liste von `FrameSummary`-Objekten für einen Call-Stack."""

    def __init__(self, traceback: "TracebackType | None", /):
        tb = traceback
        filenames = set()

        while tb is not None:
            try:
                if (frames := self._report_traceback(tb)) is not None:
                    self.extend(frames)
                    tb = tb.tb_next
                    continue
            except Exception:
                renpy.display.log.write("Fehler bei report_traceback:")
                renpy.display.log.exception()

            frame = tb.tb_frame
            code = frame.f_code
            filename = code.co_filename
            co_positions = getattr(code, "co_positions", None)
            if tb.tb_lasti < 0 or not callable(co_positions):
                lineno = tb.tb_lineno
                colno = end_lineno = end_colno = None
            else:
                pos_iter = itertools.islice(co_positions(), tb.tb_lasti // 2, None)
                lineno, end_lineno, colno, end_colno = next(pos_iter, (tb.tb_lineno, tb.tb_lineno, None, None))
                if lineno is None:
                    lineno = tb.tb_lineno

            tb = tb.tb_next
            filenames.add(filename)
            linecache.lazycache(filename, frame.f_globals)
            self.append(FrameSummary(code.co_name, filename, lineno, colno, end_lineno, end_colno))

        for filename in filenames:
            linecache.checkcache(filename)

    @staticmethod
    def _report_traceback(tb: "TracebackType"):
        if renpy.config.raw_tracebacks:
            return None

        try:
            obj = tb.tb_frame.f_locals["self"]
            report_traceback = obj.report_traceback
        except Exception:
            return None

        name = tb.tb_frame.f_code.co_name
        last = tb.tb_next is None

        import inspect

        try:
            inspect.signature(report_traceback).bind(obj, name, last, tb.tb_frame)
        except TypeError:
            frames = report_traceback(name, last)
            if frames is None:
                return None
            return [FrameSummary(n, fn, ln, text=txt) for fn, ln, n, txt in frames]
        else:
            return report_traceback(name, last, tb.tb_frame)

    def should_filter(self, ctx: ExceptionPrintContext, /) -> bool:
        return all(ctx.should_filter(f.filename) for f in self)

    def format(self, ctx: ExceptionPrintContext, /):
        RECURSIVE_CUTOFF = 3
        last_file = last_line = last_name = None
        count = 0
        for frame_summary in self:
            if ctx.should_filter(frame_summary.filename):
                continue

            if (
                last_file != frame_summary.filename
                or last_line != frame_summary.lineno
                or last_name != frame_summary.name
            ):
                if count > RECURSIVE_CUTOFF:
                    count -= RECURSIVE_CUTOFF
                    ctx.string(f"[Vorherige Zeile {count}x wiederholt]")
                last_file = frame_summary.filename
                last_line = frame_summary.lineno
                last_name = frame_summary.name
                count = 0
            count += 1
            if count > RECURSIVE_CUTOFF:
                continue

            with ctx.indent():
                frame_summary.format(ctx)

        if count > RECURSIVE_CUTOFF:
            count -= RECURSIVE_CUTOFF
            ctx.string(f"[Vorherige Zeile {count}x wiederholt]")


def _safe_string(value, what, func: Callable[..., str] = str):
    try:
        return func(value)
    except Exception:
        return f"<{what}: {func.__name__}() fehlgeschlagen>"


def compute_closest_value(value: str, values: list[str]) -> str | None:
    """Berechnet den nächsten lexikografischen Treffer für Tippfehler-Vorschläge."""
    MAX_CANDIDATE_ITEMS = 1200
    MAX_STRING_SIZE = 40
    MOVE_COST = 2
    CASE_COST = 1

    def substitution_cost(ch_a: str, ch_b: str):
        if ch_a == ch_b:
            return 0
        return CASE_COST if ch_a.lower() == ch_b.lower() else MOVE_COST

    def levenshtein_distance(a, b, max_cost):
        if a == b:
            return 0
        pre = 0
        while a[pre:] and b[pre:] and a[pre] == b[pre]:
            pre += 1
        a, b = a[pre:], b[pre:]
        post = 0
        while a[: post or None] and b[: post or None] and a[post - 1] == b[post - 1]:
            post -= 1
        a, b = a[: post or None], b[: post or None]
        if not a or not b:
            return MOVE_COST * (len(a) + len(b))
        if len(a) > MAX_STRING_SIZE or len(b) > MAX_STRING_SIZE:
            return max_cost + 1
        if len(b) < len(a):
            a, b = b, a
        if (len(b) - len(a)) * MOVE_COST > max_cost:
            return max_cost + 1

        row = list(range(MOVE_COST, MOVE_COST * (len(a) + 1), MOVE_COST))
        result = 0
        for bindex, bchar in enumerate(b):
            distance = result = bindex * MOVE_COST
            minimum = sys.maxsize
            for index in range(len(a)):
                substitute = distance + substitution_cost(bchar, a[index])
                distance = row[index]
                result = min(min(result, distance) + MOVE_COST, substitute)
                row[index] = result
                if result < minimum:
                    minimum = result
            if minimum > max_cost:
                return max_cost + 1
        return result

    if len(values) > MAX_CANDIDATE_ITEMS or len(value) > MAX_STRING_SIZE:
        return None

    best_distance = len(value)
    suggestion = None
    for possible_name in values:
        if possible_name == value:
            continue
        max_distance = min((len(possible_name) + len(value) + 3) * MOVE_COST // 6, best_distance - 1)
        current_distance = levenshtein_distance(value, possible_name, max_distance)
        if current_distance > max_distance:
            continue
        if not suggestion or current_distance < best_distance:
            suggestion = possible_name
            best_distance = current_distance
    return suggestion


def handle_attribute_error(exception: AttributeError):
    if exception.name is None:
        return None
    try:
        d = dir(exception.obj)
    except Exception:
        return None

    hide_underscored = not exception.name.startswith("_")
    if hide_underscored and exception.__traceback__ is not None:
        tb = exception.__traceback__
        while tb.tb_next is not None:
            tb = tb.tb_next
        frame = tb.tb_frame
        if "self" in frame.f_locals and frame.f_locals["self"] is exception.obj:
            hide_underscored = False

    if hide_underscored:
        d = [x for x in d if not x.startswith("_")]

    if suggestion := compute_closest_value(exception.name, d):
        return f" Meinten Sie: '{suggestion}'?"


def handle_name_error(exception: NameError):
    if exception.name is None or exception.__traceback__ is None:
        return None
    tb = exception.__traceback__
    while tb.tb_next is not None:
        tb = tb.tb_next
    frame = tb.tb_frame
    names = {}
    names |= frame.f_locals
    names |= frame.f_globals
    names |= frame.f_builtins

    if "self" in frame.f_locals and hasattr(frame.f_locals["self"], exception.name):
        return f" Meinten Sie: 'self.{exception.name}'?"

    stdlib_names = getattr(sys, "stdlib_module_names", frozenset())
    is_stdlib_module_name = exception.name in stdlib_names
    if suggestion := compute_closest_value(exception.name, list(names)):
        if is_stdlib_module_name:
            return f" Meinten Sie: '{suggestion}' oder fehlt ein Import für '{exception.name}'?"
        return f" Meinten Sie: '{suggestion}'?"
    if is_stdlib_module_name:
        return f" Import für '{exception.name}' vergessen?"


def handle_import_error(exception: ImportError):
    wrong_name = exception.name_from
    mod_name = exception.name
    if wrong_name is None or mod_name is None:
        return None
    try:
        mod = __import__(mod_name)
        d = dir(mod)
    except Exception:
        return None
    if not wrong_name.startswith("_"):
        d = [x for x in d if not x.startswith("_")]
    if suggestion := compute_closest_value(wrong_name, d):
        return f" Meinten Sie: '{suggestion}'?"


class TracebackException:
    """Aufbereitete Exception für Text-, HTML-, JSON- und SQLite-Ausgabe."""

    def __init__(self, exception: BaseException, /, _seen=None):
        self.stack = StackSummary(exception.__traceback__)
        self._str = _safe_string(exception, "exception")

        self.__notes__: list[str]
        try:
            notes = getattr(exception, "__notes__", None)
        except Exception as e:
            err = _safe_string(e, "__notes__", repr)
            self.__notes__ = [f"Hinweis beim Lesen von __notes__ ignoriert: {err}"]
        else:
            if isinstance(notes, collections.abc.Sequence) and not isinstance(notes, (str, bytes)):
                self.__notes__ = [_safe_string(note, "note") for note in notes]
            elif notes is not None:
                self.__notes__ = [_safe_string(notes, "__notes__")]
            else:
                self.__notes__ = []

        self._is_syntax_error = False
        self._exc_type = type(exception)
        self._exc_type_qualname = type(exception).__qualname__
        self._exc_type_module = type(exception).__module__

        if isinstance(exception, SyntaxError):
            self.filename = exception.filename
            self.lineno = exception.lineno
            self.end_lineno = exception.end_lineno
            self.text = exception.text
            self.offset = exception.offset
            self.end_offset = exception.end_offset
            self.msg = exception.msg
            self._is_syntax_error = True
        elif handlers := renpy.config.error_suggestion_handlers:
            suggestion = None
            for typ, handler in reversed(handlers.items()):
                if isinstance(exception, typ):
                    try:
                        suggestion = handler(exception)
                    except Exception:
                        suggestion = None
                    if suggestion:
                        break
            if suggestion:
                suggestion = suggestion.lstrip()
                self._str += f" {suggestion}" if self._str.endswith(".") else f". {suggestion}"

        self.__suppress_context__ = exception.__suppress_context__
        self.__cause__: TracebackException | None = None
        self.__context__: TracebackException | None = None
        self.exceptions: list[TracebackException] | None = None
        self.simple: str | None = None
        self.full: str | None = None
        self.traceback_fn: str | None = None

        is_recursive_call = _seen is not None
        if _seen is None:
            _seen = set()
        _seen.add(id(exception))

        if not is_recursive_call:
            queue: list[tuple[TracebackException, BaseException | None]] = [(self, exception)]
            while queue:
                te, e = queue.pop()
                if e and e.__cause__ is not None and id(e.__cause__) not in _seen:
                    te.__cause__ = TracebackException(e.__cause__, _seen=_seen)
                    queue.append((te.__cause__, e.__cause__))
                if e and e.__context__ is not None and id(e.__context__) not in _seen:
                    te.__context__ = TracebackException(e.__context__, _seen=_seen)
                    queue.append((te.__context__, e.__context__))
                if e and isinstance(e, BaseExceptionGroup):
                    exceptions = []
                    for exc in e.exceptions:
                        child = TracebackException(exc, _seen=_seen)
                        exceptions.append(child)
                        queue.append((child, exc))
                    te.exceptions = exceptions

    @property
    def exc_type_str(self):
        s_type = self._exc_type_qualname
        s_mod = self._exc_type_module
        if s_mod not in ("__main__", "builtins"):
            if not isinstance(s_mod, str):
                s_mod = "<unbekannt>"
            s_type = s_mod + "." + s_type
        return s_type

    def __eq__(self, other):
        return self.__dict__ == other.__dict__ if isinstance(other, TracebackException) else NotImplemented

    def __str__(self):
        return self._str

    def format_exception_only(self, ctx: ExceptionPrintContext | None = None, /, *, show_group=False) -> Any:
        if ctx is None:
            ctx = NonColoredExceptionPrintContext(io.StringIO())
        if self._is_syntax_error:
            self._format_syntax_error(ctx)
        else:
            ctx.final_exception_line(self.exc_type_str, self._str or None)
        for note in self.__notes__:
            ctx.string(note)
        if show_group and self.exceptions:
            with ctx.indent():
                for ex in self.exceptions:
                    ex.format_exception_only(ctx, show_group=show_group)
        return ctx.getvalue()

    def _format_syntax_error(self, ctx: ExceptionPrintContext):
        with ctx.indent():
            filename = self.filename or "<string>"
            if self.lineno is not None:
                ctx.location(filename, self.lineno, None)
            with ctx.indent():
                text = self.text
                if isinstance(text, str):
                    rtext = text.rstrip("\n")
                    ltext = rtext.lstrip(" \n\f")
                    spaces = len(rtext) - len(ltext)
                    if self.offset is None:
                        ctx.source_carets(ltext, None)
                    elif isinstance(self.offset, int):
                        offset = (
                            normalize_renpy_line_offset(filename, self.lineno, self.offset, rtext)
                            if self.lineno is not None
                            else self.offset
                        )
                        end_offset = (self.end_offset or offset) if self.lineno == self.end_lineno else len(rtext) + 1
                        if self.end_lineno is not None:
                            end_offset = normalize_renpy_line_offset(filename, self.end_lineno, end_offset, rtext)
                        if self.text and offset > len(self.text):
                            offset = len(rtext) + 1
                        if self.text and end_offset > len(self.text):
                            end_offset = len(rtext) + 1
                        if offset >= end_offset or end_offset < 0:
                            end_offset = offset + 1
                        colno = offset - 1 - spaces
                        end_colno = end_offset - 1 - spaces
                        if colno >= 0:
                            carets = "".join(
                                "^" if colno <= i < end_colno else (c if c.isspace() else " ")
                                for i, c in enumerate(ltext)
                            )
                            ctx.source_carets(ltext, carets)
                        else:
                            ctx.source_carets(ltext, None)
        ctx.final_exception_line(self.exc_type_str, self.msg or "<kein Detail verfügbar>")

    def format(self, ctx: ExceptionPrintContext | None = None, /, *, chain=True, show_group=False) -> Any:
        if ctx is None:
            ctx = NonColoredExceptionPrintContext(io.StringIO())

        output: list[tuple[Callable[[], None] | None, TracebackException]] = []
        exc = self
        if chain:
            while exc:
                if exc.__cause__ is not None:
                    chained_method, chained_exc = ctx.chain_cause, exc.__cause__
                elif exc.__context__ is not None and not exc.__suppress_context__:
                    chained_method, chained_exc = ctx.chain_context, exc.__context__
                else:
                    chained_method = chained_exc = None
                output.append((chained_method, exc))
                exc = chained_exc
        else:
            output.append((None, exc))

        for meth, exc in reversed(output):
            if meth is not None:
                meth()
                ctx.emit_context = True

            if exc.exceptions is None:
                if not exc.stack.should_filter(ctx):
                    if ctx.emit_context:
                        ctx.string("Traceback (letzter Aufruf zuletzt):")
                    exc.stack.format(ctx)
                exc.format_exception_only(ctx)
            elif ctx.exception_group_depth > ctx.max_group_depth:
                ctx.string(f"... (maximale Gruppentiefe {ctx.max_group_depth} erreicht)")
            else:
                is_toplevel = ctx.exception_group_depth == 0
                if is_toplevel:
                    ctx.exception_group_depth += 1
                if not exc.stack.should_filter(ctx):
                    if ctx.emit_context:
                        ctx.string("Exception-Group-Traceback (letzter Aufruf zuletzt):")
                    exc.stack.format(ctx)
                    exc.format_exception_only(ctx)

                num_exceptions = len(exc.exceptions)
                n = num_exceptions if num_exceptions <= ctx.max_group_width else ctx.max_group_width + 1
                ctx.need_close = False
                for i in range(n):
                    last_exc = i == n - 1
                    if last_exc:
                        ctx.need_close = True
                    truncated = i >= ctx.max_group_width
                    with ctx.indent():
                        ctx.exceptions_separator(i, n)
                        ctx.exception_group_depth += 1
                        if not truncated:
                            exc.exceptions[i].format(ctx, chain=chain)
                        else:
                            remaining = num_exceptions - ctx.max_group_width
                            ctx.string(f"und {remaining} weitere Exception(s)")
                        if last_exc and ctx.need_close:
                            ctx.exceptions_close()
                            ctx.need_close = False
                    ctx.exception_group_depth -= 1
                if is_toplevel:
                    ctx.exception_group_depth = 0

        return ctx.getvalue()

    def _repr_html_(self) -> str:
        return self.format(HTMLExceptionPrintContext(filter_private=True))

    def to_react_payload(self) -> dict[str, Any]:
        return {
            "excType": self.exc_type_str,
            "message": self._str,
            "notes": list(self.__notes__),
            "frames": [
                {
                    "filename": f.filename,
                    "lineno": f.lineno,
                    "endLineno": f.end_lineno,
                    "colno": f.colno,
                    "endColno": f.end_colno,
                    "name": f.name,
                }
                for f in self.stack
            ],
            "hasCause": self.__cause__ is not None,
            "hasContext": self.__context__ is not None,
            "groupCount": len(self.exceptions) if self.exceptions else 0,
        }

    def save_sqlite(self, conn: sqlite3.Connection) -> None:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS traceback_events (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at   TEXT NOT NULL DEFAULT (datetime('now')),
                exc_type     TEXT NOT NULL,
                message      TEXT NOT NULL,
                payload_json TEXT NOT NULL
            );
            """
        )
        with conn:
            conn.execute(
                "INSERT INTO traceback_events (exc_type, message, payload_json) VALUES (?, ?, ?)",
                (self.exc_type_str, self._str, json.dumps(self.to_react_payload(), ensure_ascii=False)),
            )

    def __getitem__(self, pos):
        return (self.simple, self.full, self.traceback_fn)[pos]

    def __iter__(self):
        return iter([self.simple, self.full, self.traceback_fn])

    def __len__(self):
        return 3


def open_error_file(fn, mode) -> tuple[TextIO, str]:
    """Öffnet eine Fehler-/Logdatei mit Fallbacks auf aktuelles Verzeichnis und Temp."""
    for candidate in (
        os.path.join(renpy.config.logdir, fn) if renpy.config.logdir else None,  # type: ignore
        fn,
    ):
        if not candidate:
            continue
        try:
            return open(candidate, mode), candidate
        except Exception:
            pass

    import tempfile

    new_fn = os.path.join(tempfile.gettempdir(), "renpy-" + fn)
    return open(new_fn, mode), new_fn


def report_exception(e: Exception, editor=True) -> TracebackException:
    if not isinstance(e, Exception):  # type: ignore
        e = Exception(e)

    if e.__traceback__ is None:
        from types import TracebackType

        f = sys._getframe().f_back  # type: ignore
        assert f is not None
        e.__traceback__ = TracebackType(None, f, f.f_lasti, f.f_lineno)

    if not int(os.environ.get("RENPY_REPORT_EXCEPTIONS", "1")):
        raise

    renpy.config.debug_sound = False
    te = TracebackException(e)

    simple = io.StringIO()
    full = io.StringIO()

    print(str(renpy.game.exception_info), file=simple)
    te.format(NonColoredExceptionPrintContext(simple, filter_private=True, emit_context=False))
    te.format(NonColoredExceptionPrintContext(full, filter_private=False))

    try:
        print(file=sys.stdout)
        print("Vollständiger Traceback:", file=sys.stdout)
        te.format(MaybeColoredExceptionPrintContext(sys.stdout, filter_private=False, emit_context=False))

        print(file=sys.stdout)
        print(str(renpy.game.exception_info), file=sys.stdout)
        te.format(MaybeColoredExceptionPrintContext(sys.stdout, filter_private=True, emit_context=False))
    except Exception:
        pass

    print(file=full)
    try:
        print(str(platform.platform()), str(platform.machine()), file=full)
        print(renpy.version, file=full)
        print(renpy.config.name + " " + renpy.config.version, file=full)
        print(str(time.ctime()), file=full)
    except Exception:
        pass

    te.simple = simple.getvalue()
    te.full = full.getvalue()

    try:
        f, te.traceback_fn = open_error_file("traceback.txt", "w")
        with f:
            f.write("\ufeff")
            print("Es ist eine unbehandelte Exception aufgetreten.", file=f)
            print("", file=f)
            f.write(te.simple)
            print("", file=f)
            print("-- Vollständiger Traceback ---------------------------------------------------", file=f)
            print("", file=f)
            f.write(te.full)

        try:
            renpy.util.expose_file(te.traceback_fn)
        except Exception:
            pass

        try:
            if editor and ((renpy.game.args.command == "run") or (renpy.game.args.errors_in_editor)):
                renpy.editor.launch_editor([te.traceback_fn], 1, transient=True)
        except Exception:
            pass

        try:
            if not renpy.session.get("traceback_load", False):
                renpy.loadsave.cycle_saves("_tracesave-", 10)
                renpy.loadsave.save(
                    "_tracesave-1",
                    extra_json={"_traceback": te.full},
                    include_screenshot=renpy.config.tracesave_screenshot,
                )
        except Exception:
            pass

    except Exception:
        te.traceback_fn = os.path.join(renpy.config.basedir, "traceback.txt")

    return te
