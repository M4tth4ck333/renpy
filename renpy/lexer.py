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

import contextlib
import functools
import io
import linecache
import os
import re
import sys
from collections.abc import Callable
from typing import Any, Literal, NamedTuple

import renpy

try:
    from renpy.astsupport import PyExpr, make_pyexpr
    from renpy.lexersupport import match_logical_word, match_operator, match_string, match_whitespace
except ImportError:
    pass


type ExpressionContext = Literal["eval", "exec", "hide", "unknown"]


class ParseError(SyntaxError):
    """
    Spezieller Fehler für Syntaxfehler in Ren'Py.
    Enthält Syntaxfehler aus Python-Code im passenden Berichtsstil
    sowie eigene Ren'Py-Syntaxfehler in Nutzerskripten.
    """

    _message: str | None = None

    def __init__(
        self,
        message: str,
        filename: str,
        lineno: int,
        offset: int | None = None,
        text: str | None = None,
        end_lineno: int | None = None,
        end_offset: int | None = None,
    ):
        super().__init__(message, (unicode_filename(filename), lineno, offset, text, end_lineno, end_offset))

    @property
    def message(self) -> str:
        """
        Fertige Fehlermeldung, ähnlich wie bei
        `traceback.format_exception_only`.
        """
        if self._message is None:
            filename = self.filename or "<string>"
            lineno = self.lineno or 1
            message = f'File "{filename}", line {lineno}: {self.msg}'
            if self.text is not None:
                # Weder Python noch diese Klasse unterstützt mehrzeiligen Fehlercode.
                # Nur die erste Zeile nehmen.
                text = self.text.split("\n")[0]

                # Escapes am Ende entfernen.
                text = text.rstrip()

                # Escapes am Anfang einrücken.
                message += f"\n    {text.lstrip()}"

                if self.offset is not None:
                    from renpy.error import normalize_renpy_line_offset

                    offset = normalize_renpy_line_offset(
                        filename,
                        lineno,
                        self.offset,
                        self.text,
                    )

                    # Fallback auf ein ^, wenn end_offset vor offset liegt.
                    if self.end_offset is None or self.end_offset <= offset:
                        end_offset = offset + 1
                    else:
                        end_offset = normalize_renpy_line_offset(
                            filename,
                            self.end_lineno or lineno,
                            self.end_offset,
                            self.text,
                        )

                    left_spaces = len(text) - len(text.lstrip())
                    offset -= left_spaces
                    end_offset -= left_spaces

                    if offset >= 0:
                        caret_space = " " * (offset - 1)
                        carets = "^" * (end_offset - offset)
                        message += f"\n    {caret_space}{carets}"

            for note in getattr(self, "__notes__", ()):
                message += f"\n{note}"

            self._message = message

        return self._message

    def defer(self, queue):
        renpy.parser.deferred_parse_errors[queue].append(self.message)


# Merkt sich die erwartete Zeilennummer.
class LineNumberHolder:
    """
    Hält die erwartete Zeilennummer.
    """

    def __init__(self):
        self.line = 0


def unicode_filename(fn):
    """
    Wandelt den Dateinamen in Unicode um.
    """

    if isinstance(fn, str):
        return fn

    # Windows.
    try:
        return fn.decode("mbcs")
    except Exception:
        pass

    # Mac und normales Unix.
    try:
        return fn.decode("utf-8")
    except Exception:
        pass

    # Kaputte Systeme, Mojibake.
    return fn.decode("latin-1")


def munge_filename(fn):
    # Präfix, wenn __ im Dateinamen steht.
    rv = os.path.basename(fn)

    rv = rv.removesuffix("_ren.py")

    rv = os.path.splitext(rv)[0]
    rv = rv.replace(" ", "_")

    def munge_char(m):
        return hex(ord(m.group(0)))

    rv = re.sub(r"[^a-zA-Z0-9_]", munge_char, rv)

    return "_m1_" + rv + "__"


def elide_filename(fn):
    """
    Gibt fn relativ zum Basisverzeichnis oder zum Ren'Py-Verzeichnis zurück.
    """

    fn = fn.replace("\\", "/")

    basedir = os.path.abspath(renpy.config.basedir).replace("\\", "/") + "/"
    renpy_base = os.path.abspath(renpy.config.renpy_base).replace("\\", "/") + "/"

    # SDK liegt im Projekt oder ist derselbe Pfad.
    if renpy_base.startswith(basedir):
        dirs = [renpy_base, basedir]

    # Projekt liegt im SDK oder Pfade sind getrennt.
    else:
        dirs = [basedir, renpy_base]

    for d in dirs:
        if fn.startswith(d):
            rv = fn[len(d) :]
            break
    else:
        rv = fn

    return rv


def unelide_filename(fn: str) -> str:
    fn = os.path.normpath(fn)

    if renpy.config.alternate_unelide_path is not None:
        fn0 = os.path.join(renpy.config.alternate_unelide_path, fn)
        if os.path.exists(fn0):
            return fn0

    fn1 = os.path.join(renpy.config.basedir, fn)
    if os.path.exists(fn1):
        return fn1

    fn2 = os.path.join(renpy.config.renpy_base, fn)
    if os.path.exists(fn2):
        return fn2

    return fn


def get_string_munger(prefix: str) -> Callable[[str], str]:
    if renpy.config.munge_in_strings:
        return functools.partial(re.sub, NEED_MUNGE_PATTERN, rf"{prefix}\1")

    else:

        def munge_string(m: re.Match[str]):
            brackets = m.group(1)

            if len(brackets) % 2 == 0:
                return m.group(0)

            if "__" in m.group(2):
                return m.group(0)

            return brackets + prefix + m.group(2)

        return functools.partial(re.sub, r"(\.|\[+)__(\w+)", munge_string)


# Dateiname für Start- und Endpositionen.
original_filename = ""

# Leerzeilen, Kommentarzeilen und Backslash-Zeilenumbrüche.
IGNORE_PATTERN = re.compile(r"(?:\ *+(?:#[^\n]*+)?(?:\\)?\n)*+")

# Wort, das gemungt werden soll.
NEED_MUNGE_PATTERN = re.compile(r"\b__([a-zA-Z0-9\u0080-\U0010FFFF]+(?:_[a-zA-Z0-9\u0080-\U0010FFFF]+)*_?)\b")


def list_logical_lines(
    filename: str,
    filedata: str | None = None,
    linenumber: int = 1,
) -> list[tuple[str, int, str]]:
    """
    Liest `filename` und zerlegt es in logische Zeilen.

    Gibt eine Liste aus (Dateiname, Zeilennummer, Zeilentext) zurück.

    Mit `filedata` wird direkt der String gelesen und `filename` muss nicht existieren.
    """

    global original_filename

    original_filename = filename

    filename = elide_filename(filename)
    prefix = munge_filename(filename)

    munge_string = get_string_munger(prefix)

    # Windows- und Mac-Zeilenumbrüche auf \n vereinheitlichen.
    if filedata is not None:
        data_io = io.StringIO(filedata, None)
    else:
        data_io = open(original_filename, "r", encoding="utf-8")

    with data_io:
        data = data_io.read()

    if filename.endswith("_ren.py"):
        data = ren_py_to_rpy(data, filename)

    # Zwei Leerzeilen anhängen, damit pos + 2 bei Triple-Strings passt.
    data += "\n\n"

    # Aktuelle Position im Puffer.
    pos = 0

    # BOM überspringen.
    if data[0] == "\ufeff":
        pos += 1

    # Ergebnisliste aus (Dateiname, Zeilennummer, Zeile).
    result: list[tuple[str, int, str]] = []

    # Zeilennummer in der Datei.
    number = linenumber

    len_data = len(data)

    # Startzeile der aktuellen logischen Zeile.
    start_number = 0

    # Teile der aktuellen Zeile.
    line: list[str] = []

    # Offene Klammern: (Zeichen, Zeile, Spalte).
    open_parens: list[tuple[str, int, int]] = []

    # Anfang der aktuellen physischen Zeile für Spaltenversätze.
    physical_line_start = pos

    # Häufig genutzte Muster lokal binden.
    ignore_pattern = IGNORE_PATTERN
    need_munge_pattern = NEED_MUNGE_PATTERN

    # Letzte Append-Position für schnelleres join.
    last_append_pos = pos

    # True am Anfang einer neuen logischen Zeile.
    new_logical_line = True

    # Datei nach logischen Zeilen durchsuchen.
    while pos < len_data:
        if new_logical_line:
            if match := ignore_pattern.match(data, pos):
                pos = match.end()
                number += match[0].count("\n")

            start_number = number
            physical_line_start = pos
            last_append_pos = pos
            line.clear()
            new_logical_line = False
            continue

        # Teile einer logischen Zeile durchgehen.

        # Leerzeichen inklusive Einrückung überspringen.
        if spaces_pos := match_whitespace(data, pos):
            pos = spaces_pos

        # Wörter kommen am häufigsten vor, also zuerst prüfen.
        word_pos = match_logical_word(data, pos)

        # String-Präfixe sind Wörter, daher auf String-Literal prüfen.
        if string_match := match_string(data, pos, word_pos or pos):
            if string_match == -1:
                raise ParseError(
                    "unterminated string literal",
                    filename,
                    start_number,
                    text=linecache.getline(filename, start_number),
                )

            (
                string_endpos,
                need_munge,
                newlines,
                new_line_startpos,
            ) = string_match

            if newlines:
                number += newlines

            if new_line_startpos is not None:
                physical_line_start = new_line_startpos

            if need_munge:
                # `__` im String mungen.
                line.append(data[last_append_pos:pos])
                line.append(munge_string(data[pos:string_endpos]))
                last_append_pos = pos = string_endpos
            else:
                pos = string_endpos

            continue

        elif word_pos is not None:
            if data[pos] == "_" and (m := need_munge_pattern.match(data, pos)):
                line.append(data[last_append_pos:pos])
                line.append(f"{prefix}{m[1]}")
                last_append_pos = pos = word_pos

            else:
                pos = word_pos

            continue

        c = data[pos]

        # Kommentare.
        if c == "#":
            # Kommentare aus der Zeile werfen, damit Regexes nicht stören.
            line.append(data[last_append_pos:pos])
            pos = data.find("\n", pos)
            if pos == -1:
                pos = len_data

            last_append_pos = pos
            c = "\n"

        # Zeilenumbruch.
        if c == "\n":
            if open_parens:
                pos += 1
                number += 1
                physical_line_start = pos
                continue

            if last_append_pos != pos:
                line.append(data[last_append_pos:pos])

            rv_line = "".join(line)

            assert rv_line.strip(), f"Got empty logical line in {filename}:{start_number}:{physical_line_start}."

            # Zeile speichern.
            result.append((filename, start_number, rv_line))
            new_logical_line = True
            continue

        # Klammern auf.
        if c in "([{":
            open_parens.append((c, number, pos - physical_line_start))
            pos += 1
            continue

        elif c in "}])":
            if not open_parens:
                raise ParseError(
                    f"unmatched '{c}'",
                    filename,
                    number,
                    pos - physical_line_start + 1,
                    linecache.getline(filename, number),
                )

            open_c, _, _ = open_parens.pop()

            if not (c == ")" and open_c == "(" or c == "]" and open_c == "[" or c == "}" and open_c == "{"):
                raise ParseError(
                    f"closing parenthesis '{c}' does not match opening parenthesis '{open_c}'",
                    filename,
                    number,
                    pos - physical_line_start + 1,
                    linecache.getline(filename, number),
                )

            pos += 1
            continue

        # Operator.
        if op_pos := match_operator(data, pos):
            pos = op_pos
            continue

        # Backslash-Zeilenumbruch.
        if c == "\\":
            if data[pos + 1] != "\n":
                raise ParseError(
                    "unexpected character after line continuation character.",
                    filename,
                    number,
                    pos - physical_line_start + 1,
                    text=linecache.getline(filename, number),
                )

            physical_line_start = pos
            number += 1
            pos += 2
            continue

        assert ord(c) < 32 or ord(c) == 127, f"Got printable character {c!r} at {pos} in {filename}."

        if c == "\t":
            name = "Tab character"

        # Sonstiges Steuerzeichen im ASCII-Bereich.
        else:
            name = f"ASCII control character '{c}'"

        raise ParseError(
            f"{name} is not allowed in Ren'Py scripts.",
            filename,
            number,
            text=linecache.getline(filename, number),
        )

    if open_parens:
        c, lineno, column = open_parens[-1]
        raise ParseError(
            f"'{c}' was never closed",
            filename,
            lineno,
            column + 1,
            linecache.getline(filename, lineno),
        )

    return result


class GroupedLine(NamedTuple):
    # Dateiname der Zeile.
    filename: str
    number: int
    indent: int
    text: str
    block: list["GroupedLine"]


def group_logical_lines(lines: list[tuple[str, int, str]]) -> list[GroupedLine]:
    """
    Baut aus logischen Zeilen eine Baumstruktur aus Blöcken.
    Jeder Eintrag enthält Dateiname, Zeile, Einrückung, Text und Unterblock.
    """

    if not lines:
        return []

    filename, number, text = lines[0]

    if text.startswith(" "):
        raise ParseError(
            "Unexpected indentation at start of file.",
            filename,
            number,
            text=text,
        )

    stack: list[tuple[int, list[GroupedLine]]] = [(0, [])]
    block_indent, block = stack[-1]

    for filename, number, text in lines:
        rest = text.lstrip(" ")
        indent = len(text) - len(rest)

        # Einrücken.
        if indent > block_indent:
            block_indent = indent
            block = block[-1].block
            stack.append((block_indent, block))

        # Ausrücken.
        elif indent < block_indent:
            stack.pop()  # Stack ist nie leer, weil indent >= 0.
            while stack:
                block_indent, block = stack[-1]
                if indent == block_indent:
                    break

                stack.pop()

            else:
                raise ParseError(
                    "unindent does not match any outer indentation level",
                    filename,
                    number,
                    indent + 1,
                    rest,
                )

        block.append(GroupedLine(filename, number, indent, rest, []))

    return stack[0][1]


# Schlüsselwörter, die nicht als Namen geparst werden sollen.
# Vorsicht: In simple_expressions verboten, wo manche davon erlaubt sein sollen.
KEYWORDS = {
    "as",
    "if",
    "in",
    "return",
    "with",
    "while",
}

IMAGE_KEYWORDS = {
    "behind",
    "at",
    "onlayer",
    "with",
    "zorder",
    "transform",
}

OPERATORS = [
    "<>",
    "<<",
    "<=",
    "<",
    ">>",
    ">=",
    ">",
    "!=",
    "==",
    "|",
    "^",
    "&",
    "+",
    "-",
    "**",
    "*",
    "//",
    "/",
    "%",
    "~",
    "@",
    ":=",
]

ESCAPED_OPERATORS = [
    r"\bor\b",
    r"\band\b",
    r"\bnot\b",
    r"\bin\b",
    r"\bis\b",
]

operator_regexp = "|".join([re.escape(i) for i in OPERATORS] + ESCAPED_OPERATORS)

word_regexp = r"[a-zA-Z_\u00a0-\ufffd][0-9a-zA-Z_\u00a0-\ufffd]*"
image_word_regexp = r"[-0-9a-zA-Z_\u00a0-\ufffd][-0-9a-zA-Z_\u00a0-\ufffd]*"


class SubParse:
    """
    Daten eines Unterblocks für selbst definierte Statements.
    """

    def __init__(self, block):
        self.block = block

    def __repr__(self):
        if not self.block:
            return "<SubParse empty>"
        else:
            return f"<SubParse {self.block[0].filename}:{self.block[0].linenumber}>"


class Lexer:
    """
    Lexer für Ren'Py-Skripte.
    Jede Zeile wird einzeln gelext, Unterblöcke bekommen eigene Lexer.
    """

    block: list[GroupedLine]

    strict_expression: bool = True
    "Standard für alte gepickelte Lexer ohne strict_expression."

    def __init__(
        self,
        block,
        init=False,
        init_offset=0,
        global_label=None,
        monologue_delimiter="\n\n",
        subparses=None,
        strict_expression: bool = True,
    ):
        # Alte Lexer hatten Tupel statt GroupedLine in block.
        if block and not isinstance(block[0], GroupedLine):
            block = [GroupedLine(filename, line, 0, text, subblock) for filename, line, text, subblock in block]

        # Liegt das unter einem init-Block?
        self.init = init

        # Priorität des init-Blocks.
        self.init_priority = 0

        # Versatz für automatisch erzeugte init-Statements.
        self.init_offset = init_offset

        self.block = block
        self.eob = False

        self.line = -1

        # Wird durch advance gesetzt.
        self.filename = ""
        self.text: str = ""
        self.number = 0
        self.subblock = []
        self.global_label = global_label
        self.pos: int = 0
        self.word_cache_pos = -1
        self.word_cache_newpos = -1
        self.word_cache = ""

        # Startspalte der Zeile.
        self.column = 0

        self.monologue_delimiter = monologue_delimiter

        self.subparses = subparses

        self.strict_expression: bool = strict_expression
        """
        Standard-Strenge für Ausdrücke. Fehler in strikten Ausdrücken kommen beim Laden,
        sonst erst beim Auswerten. Argumente in Methoden überschreiben diesen Wert.
        """

    def advance(self):
        """
        Geht zur nächsten Zeile im Block. Muss vor dem ersten Matchen aufgerufen werden.
        Gibt True bei Erfolg zurück, sonst False. Nach False ist der Zustand undefiniert.
        """

        self.line += 1

        if self.line >= len(self.block):
            self.eob = True
            return False

        self.filename, self.number, self.column, self.text, self.subblock = self.block[self.line]
        self.pos = 0
        self.word_cache_pos = -1

        return True

    def unadvance(self):
        """
        Setzt die Position ans Ende der vorherigen Zeile.
        Wird nach renpy_statement genutzt, um doppeltes advance zu vermeiden.
        """

        self.line -= 1
        self.eob = False
        self.filename, self.number, self.column, self.text, self.subblock = self.block[self.line]
        self.pos = len(self.text)
        self.word_cache_pos = -1

    def match_regexp(self, regexp):
        """
        Prüft den Regex an der aktuellen Position.
        Bei Treffer wird der Text zurückgegeben und pos verschoben, sonst None.
        """

        if self.eob:
            return None

        if self.pos >= len(self.text):
            return None

        m = re.compile(regexp, re.DOTALL).match(self.text, self.pos)

        if not m:
            return None

        self.pos = m.end()

        return m.group(0)

    def skip_whitespace(self):
        """
        Überspringt zusammenhängende Leerzeichen und Zeilenumbrüche.
        """

        pos = self.pos
        text = self.text
        text_len = len(text)

        if pos >= text_len:
            return

        if text[pos] not in " \\\n":
            return

        try:
            while pos < text_len:
                if spaces_pos := match_whitespace(text, pos):
                    pos = spaces_pos

                elif text[pos] == "\n":
                    pos += 1

                elif text[pos] == "\\" and text[pos + 1] == "\n":
                    pos += 2

                else:
                    break

            self.pos = pos

        except IndexError:
            self.pos = text_len

    def match(self, regexp):
        """
        Überspringt Leerzeichen und prüft den Regex.
        """

        self.skip_whitespace()
        return self.match_regexp(regexp)

    def match_multiple(self, *regexps):
        """
        Prüft mehrere Regexes hintereinander. Bei Fehlschlag wird pos zurückgesetzt.
        """

        oldpos = self.pos

        rv = tuple(self.match(i) for i in regexps)
        if None in rv:
            self.pos = oldpos
            return None

        return rv

    def keyword(self, word):
        """
        Prüft ein Schlüsselwort als ganzes Wort.
        """

        oldpos = self.pos
        if self.word() == word:
            return word

        self.pos = oldpos
        return ""

    @contextlib.contextmanager
    def catch_error(self):
        """
        Fängt ParseErrors ab und legt sie in renpy.parser.parse_errors ab.
        """

        try:
            yield
        except ParseError as e:
            renpy.parser.parse_errors.append(e.message)

    def error(self, msg):
        """
        Meldet einen ParseError an der aktuellen Position.
        """

        if (self.line == -1) and self.block:
            self.filename, self.number, self.column, self.text, self.subblock = self.block[0]

        raise ParseError(msg, self.filename, self.number, self.pos + 1, self.text)

    def deferred_error(self, queue, msg):
        """
        Legt einen verzögerten Fehler in `queue` ab (für Kompatibilitätsfälle).
        """

        if (self.line == -1) and self.block:
            self.filename, self.number, self.column, self.text, self.subblock = self.block[0]

        ParseError(
            msg,
            self.filename,
            self.number,
            self.pos + 1,
            self.text,
        ).defer(queue)

    def eol(self):
        """
        True, wenn nach Leerzeichen das Zeilenende erreicht ist.
        """

        self.skip_whitespace()
        return self.pos >= len(self.text)

    def expect_eol(self):
        """
        Wirft einen Fehler, wenn noch Text in der Zeile steht.
        """

        if not self.eol():
            self.error("end of line expected.")

    def expect_noblock(self, stmt):
        """
        Wirft einen Fehler, falls ein unerwarteter Unterblock vorhanden ist.
        """

        if self.subblock:
            ll = self.subblock_lexer()
            ll.advance()
            ll.error(
                f"Line is indented, but the preceding {stmt} statement does not expect a block. "
                "Please check this line's indentation. You may have forgotten a colon (:)."
            )

    def expect_block(self, stmt):
        """
        Wirft einen Fehler, wenn kein Unterblock vorhanden ist.
        """

        if not self.subblock:
            self.error(f"{stmt} expects a non-empty block.")

    def has_block(self):
        """
        True, wenn ein nicht-leerer Unterblock da ist.
        """
        return bool(self.subblock)

    def subblock_lexer(self, init=False):
        """
        Gibt einen neuen Lexer für den Unterblock zurück.
        """

        init = self.init or init

        return Lexer(
            self.subblock,
            init=init,
            init_offset=self.init_offset,
            global_label=self.global_label,
            monologue_delimiter=self.monologue_delimiter,
            subparses=self.subparses,
            strict_expression=self.strict_expression,
        )

    def string(self):
        """
        Liest einen einfachen String (ohne Dreifachanführungszeichen) oder None.
        Expandiert Escapes und fasst Leerzeichen zusammen.
        """

        s = self.match(r'r?"([^\\"]|\\.)*"')

        if s is None:
            s = self.match(r"r?'([^\\']|\\.)*'")

        if s is None:
            s = self.match(r"r?`([^\\`]|\\.)*`")

        if s is None:
            return None

        if s[0] == "r":
            raw = True
            s = s[1:]
        else:
            raw = False

        # Begrenzer entfernen.
        s = s[1:-1]

        def dequote(m):
            c = m.group(1)

            if c == "{":
                return "{{"
            elif c == "[":
                return "[["
            elif c == "%":
                return "%%"
            elif c == "n":
                return "\n"
            elif c[0] == "u":
                group2 = m.group(2)

                if group2:
                    return chr(int(m.group(2), 16))
            else:
                return c

        if not raw:
            # Mehrfache Leerzeichen und Umbrüche zu einem Leerzeichen machen.
            s = re.sub(r"[ \n]+", " ", s)

            s = re.sub(r"\\(u([0-9a-fA-F]{1,4})|.)", dequote, s)  # type: ignore

        return s

    def triple_string(self):
        """
        Liest einen Dreifach-String für den Monolog-Modus.
        Gibt (Offset, Text)-Paare pro Absatz zurück oder bei Raw-Strings den Text.
        """

        s = self.match(r'r?"""([^\\"]|\\.|"(?!""))*"""')

        if s is None:
            s = self.match(r"r?'''([^\\']|\\.|'(?!''))*'''")

        if s is None:
            s = self.match(r"r?```([^\\`]|\\.|`(?!``))*```")

        if s is None:
            return None

        if s[0] == "r":
            raw = True
            s = s[1:]
        else:
            raw = False

        # Begrenzer entfernen.
        s = s[3:-3]

        def dequote(m):
            c = m.group(1)

            if c == "{":
                return "{{"
            elif c == "[":
                return "[["
            elif c == "%":
                return "%%"
            elif c == "n":
                return "\n"
            elif c[0] == "u":
                group2 = m.group(2)

                if group2:
                    return chr(int(m.group(2), 16))
            else:
                return c

        if not raw:
            s = re.sub(r" *\n *", "\n", s)

            mondel = self.monologue_delimiter

            if mondel:
                sl = s.split(mondel)
            else:
                sl = [s]

            rv = []
            pos = 0

            for part in sl:
                leading_ws = len(part) - len(part.lstrip())
                line_offset = s.count("\n", 0, pos) + part.count("\n", 0, leading_ws)
                pos += len(part) + len(mondel)

                part = part.strip()

                if not part:
                    continue

                # Mehrfache Leerzeichen/Umbrüche zu einem Leerzeichen machen.
                if mondel:
                    part = re.sub(r"[ \n]+", " ", part)
                else:
                    part = re.sub(r" +", " ", part)

                part = re.sub(r"\\(u([0-9a-fA-F]{1,4})|.)", dequote, part)  # type: ignore

                rv.append((line_offset, part))

            return rv

        return s

    def integer(self):
        """
        Liest eine Ganzzahl als String oder None.
        """

        return self.match(r"(\+|\-)?\d+")

    def float(self):
        """
        Liest eine Gleitkommazahl als String oder None.
        """

        return self.match(r"(\+|\-)?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?")

    def hash(self):
        """
        Liest Zeichen aus einem Hash (und mehr).
        """

        return self.match(r"\w+")

    def word(self):
        """
        Liest einen Namen (kann auch ein Schlüsselwort sein).
        """

        if self.pos == self.word_cache_pos:
            self.pos = self.word_cache_newpos
            return self.word_cache

        self.word_cache_pos = self.pos

        self.skip_whitespace()

        if new_pos := match_logical_word(self.text, self.pos):
            rv = self.text[self.pos : new_pos]
            if rv.isidentifier():
                self.pos = new_pos
            else:
                rv = None
        else:
            rv = None

        self.word_cache = rv
        self.word_cache_newpos = self.pos

        if rv:
            rv = sys.intern(rv)

        return rv

    def name(self):
        """
        Liest einen Namen oder None.
        """

        oldpos = self.pos
        rv = self.word()

        if rv is None:
            return None

        if rv in ("r", "u", "ur") and self.text[self.pos : self.pos + 1] in ('"', "'", "`"):
            self.pos = oldpos
            return None

        if rv in KEYWORDS:
            self.pos = oldpos
            return None

        return rv

    def set_global_label(self, label):
        """
        Setzt das aktuelle global_label für label_name.
        """
        if label and label[0] != ".":
            self.global_label = label.split(".")[0]

    def label_name(self, declare=False):
        """
        Liest einen Label-Namen ("global.local" oder "global") oder None.

        `declare`
            Unbenutzt, bleibt wegen API-Kompatibilität.
        """

        old_pos = self.pos
        local_name = None
        global_name = self.name()

        if not global_name:
            # .local-Label.
            if not self.match(r"\.") or not self.global_label:
                self.pos = old_pos
                return None
            global_name = self.global_label
            local_name = self.name()
            if not local_name:
                self.pos = old_pos
                return None
        else:
            if self.match(r"\."):
                local_name = self.name()
                if not local_name:
                    self.pos = old_pos
                    return None

        if not local_name:
            return global_name

        return global_name + "." + local_name

    def image_name_component(self):
        """
        Liest einen Teil eines Bildnamens.
        """

        oldpos = self.pos
        rv = self.match(image_word_regexp)

        if rv is None:
            return None

        if rv in ("r", "u", "ur") and self.text[self.pos : self.pos + 1] in ('"', "'", "`"):
            self.pos = oldpos
            return None

        if (rv in KEYWORDS) or (rv in IMAGE_KEYWORDS):
            self.pos = oldpos
            return None

        return rv

    def python_string(self):
        """
        Liest einen Python-String inklusive Anführungszeichen oder None.
        """

        if self.eol():
            return False

        start_pos = self.pos

        delim_pos = match_logical_word(self.text, start_pos)

        if (delim_pos or start_pos) >= len(self.text):
            return None

        # Backtick-Strings nicht als Python-String matchen.
        if self.text[delim_pos or start_pos] not in "\"'":
            return None

        if m := match_string(self.text, self.pos, delim_pos or start_pos):
            if m == -1:
                self.error("end of line reached while parsing string.")

            self.pos = m[0]

        return self.text[start_pos : self.pos]

    def dotted_name(self):
        """
        Liest einen Namen mit Punkten (z. B. a.b.c) oder None.
        """

        rv = self.name()

        if not rv:
            return None

        while self.match(r"\."):
            n = self.name()
            if not n:
                self.error("expecting name.")

            rv += "." + n

        return rv

    def expr(self, s: str, expr: bool) -> str:
        """
        Gibt `s` unverändert zurück, sonst als nicht-strikten PyExpr.
        Bleibt für Kompatibilität mit eigenen Statements.
        """

        if not expr:
            return s

        rv = PyExpr(s, self.filename, self.number)

        # Leere Ausdrücke nicht kompilieren.
        if rv:
            renpy.parser.parsed_expressions.append((rv, "unknown"))

        return rv

    def _resolve_strict(self, strict: bool | None) -> bool:
        """
        Legt fest, ob ein Ausdruck strikt geprüft wird.
        """

        if strict is None:
            return self.strict_expression

        return strict

    def _expr_from_range(
        self,
        start: int,
        end: int,
        context: ExpressionContext = "unknown",
        strict: bool | None = None,
    ) -> PyExpr:
        """
        Macht aus dem Bereich `start`..`end` einen PyExpr und merkt ihn zum Kompilieren vor.
        """

        if context == "eval":
            start, s = self._strip_eval(start, end)
        else:
            s = self.text[start:end]

        expr = make_pyexpr(
            s,
            self.filename,
            self.number,
            self.column,
            self.text,
            start,
            self._resolve_strict(strict),
        )

        # Leere Ausdrücke nicht kompilieren.
        if expr:
            renpy.parser.parsed_expressions.append((expr, context))

        return expr

    def _strip_eval(self, start: int, end: int) -> tuple[int, str]:
        """
        Entfernt Leerzeichen außen und hängende Backslashes am Zeilenende.
        """

        s = self.text[start:end].lstrip()
        start = end - len(s)

        # Nach dem Trimmen darf kein Backslash am Ende bleiben.
        s = s.rstrip()

        while s.endswith("\\"):
            s = s[:-1].rstrip()

        return start, s

    def delimited_python(self, delim, expr: bool | None = None):
        """
        Liest Python-Code bis zu einem Zeichen in `delim`.
        """

        start = self.pos

        while not self.eol():
            c = self.text[self.pos]

            if c in delim:
                if expr is False:
                    return self.text[start : self.pos]

                return self._expr_from_range(start, self.pos, "eval", expr)

            if self.python_string():
                continue

            if self.parenthesised_python():
                continue

            self.pos += 1

        self.error(f"reached end of line when expecting '{delim}'.")

    def python_expression(self, expr: bool | None = None):
        """
        Liest einen Python-Ausdruck bis zum Doppelpunkt.
        """

        start = self.pos
        pe = self.delimited_python(":", False)

        if not pe:
            self.error("expected python_expression")

        if expr is False:
            return pe

        return self._expr_from_range(start, self.pos, "eval", expr)

    def parenthesised_python(self):
        """
        Liest einen eingeklammerten Python-Ausdruck und rückt pos dahinter.
        """

        c = self.text[self.pos]

        if c == "(":
            self.pos += 1
            self.delimited_python(")", False)
            self.pos += 1
            return True

        if c == "[":
            self.pos += 1
            self.delimited_python("]", False)
            self.pos += 1
            return True

        if c == "{":
            self.pos += 1
            self.delimited_python("}", False)
            self.pos += 1
            return True

        return False

    def simple_expression(
        self, comma=False, operator=True, image=False, expr: bool | None = None
    ) -> PyExpr | str | None:
        """
        Liest einen einfachen Ausdruck (optional mit Kommas, Operatoren oder Bild-Regeln).
        """

        start = self.pos

        if image:

            def lex_name():
                oldpos = self.pos
                n = self.name()
                if n in IMAGE_KEYWORDS:
                    self.pos = oldpos
                    return None

                return n

        else:
            lex_name = self.name

        # Operator.
        while True:
            while self.match(operator_regexp):
                pass

            if self.eol():
                break

            # Startet mit Name, String, Zahl oder geklammertem Python.
            if not (self.python_string() or lex_name() or self.float() or self.parenthesised_python()):
                break

            while True:
                self.skip_whitespace()

                if self.eol():
                    break

                # Nach einem Punkt muss ein Name folgen.
                if self.match(r"\."):
                    n = self.word()
                    if not n:
                        self.error("expecting name after dot.")

                    continue

                # Sonst geklammertes Python prüfen.
                if self.parenthesised_python():
                    continue

                break

            if operator and self.match(operator_regexp):
                continue

            if comma and self.match(r","):
                continue

            break

        if expr is False:
            return self._strip_eval(start, self.pos)[1] or None

        return self._expr_from_range(start, self.pos, "eval", expr) or None

    def comma_expression(self, expr: bool | None = None):
        """
        Ein oder mehrere einfache Ausdrücke, durch Kommas getrennt.
        """

        return self.simple_expression(comma=True, expr=expr)

    def say_expression(self, expr: bool | None = None):
        """
        Liest den Namensteil eines say-Statements.
        """
        return self.simple_expression(operator=False, expr=expr)

    type LexerCheckpoint = Any
    "Gespeicherter Zustand des Lexers für revert."

    def checkpoint(self) -> LexerCheckpoint:
        """
        Gibt einen Zustand zurück, zu dem revert wieder springen kann.
        """

        return (
            self.line,
            self.filename,
            self.number,
            self.text,
            self.subblock,
            self.pos,
            self.column,
            len(renpy.parser.parsed_expressions),
        )

    def revert(self, state: LexerCheckpoint):
        """
        Setzt den Lexer auf einen früheren Checkpoint zurück.
        """

        (
            self.line,
            self.filename,
            self.number,
            self.text,
            self.subblock,
            self.pos,
            self.column,
            pyexpr_checkpoint,
        ) = state

        renpy.parser.parsed_expressions[pyexpr_checkpoint:] = []

        self.word_cache_pos = -1
        if self.line < len(self.block):
            self.eob = False
        else:
            self.eob = True

    def get_location(self):
        """
        Gibt (Dateiname, Zeilennummer) der aktuellen Zeile zurück.
        """

        return self.filename, self.number

    def require(self, thing, name=None, **kwargs):
        """
        Erwartet `thing` (Regex oder Lexer-Methode) und wirft sonst einen Fehler.
        """

        if isinstance(thing, str):
            rv = self.match(thing)
        else:
            rv = thing(**kwargs)

        if rv is None:
            if isinstance(thing, str):
                name = name or thing
            else:
                name = name or thing.__func__.__name__

            self.error(f"expected '{name}' not found.")

        return rv

    def rest(self, strict: bool | None = None):
        """
        Überspringt Leerzeichen und gibt den Rest der Zeile als Ausdruck zurück.
        """

        self.skip_whitespace()

        pos = self.pos
        self.pos = len(self.text)
        return self._expr_from_range(pos, self.pos, "exec", strict)

    rest_statement = rest

    def raw_rest(self) -> str:
        """
        Wie `rest`, gibt aber den Rohtext ohne PyExpr zurück.
        """

        self.skip_whitespace()

        rv = self.text[self.pos :]
        self.pos = len(self.text)
        return rv

    def _process_python_block(self, block, rv, line_holder):
        for _fn, ln, indent, text, subblock in block:
            prefix = " " * indent

            while line_holder.line < ln:
                rv.append(prefix + "\n")
                line_holder.line += 1

            linetext = prefix + text + "\n"

            rv.append(linetext)
            line_holder.line += linetext.count("\n")

            self._process_python_block(subblock, rv, line_holder)

    def python_block(self):
        """
        Gibt den Unterblock als eingerückten Python-Code mit passenden Zeilennummern zurück.
        """

        rv = []

        line_holder = LineNumberHolder()
        line_holder.line = self.number

        self._process_python_block(self.subblock, rv, line_holder)
        return "".join(rv)

    def arguments(self):
        """
        Gibt ein Argument-Objekt oder None zurück.
        """

        return renpy.parser.parse_arguments(self)

    def renpy_statement(self):
        """
        Parst den Rest der Zeile als Ren'Py-Statement und gibt ein SubParse zurück.
        """

        if self.subparses is None:
            raise Exception("A renpy_statement can only be parsed inside a creator-defined statement.")

        # Statements immer strikt prüfen.
        old_strict = self.strict_expression

        try:
            self.strict_expression = True
            block = renpy.parser.parse_statement(self)
        finally:
            self.strict_expression = old_strict

        self.unadvance()

        if not isinstance(block, list):
            block = [block]

        sp = SubParse(block)
        self.subparses.append(sp)

        return sp

    def renpy_block(self, empty=False):
        if self.subparses is None:
            raise Exception("A renpy_block can only be parsed inside a creator-defined statement.")

        if self.line < 0:
            self.advance()

        block = []

        # Statements immer strikt prüfen.
        old_strict = self.strict_expression
        self.strict_expression = True

        try:
            while not self.eob:
                try:
                    stmt = renpy.parser.parse_statement(self)

                    if isinstance(stmt, list):
                        block.extend(stmt)
                    else:
                        block.append(stmt)

                except ParseError as e:
                    renpy.parser.parse_errors.append(e.message)
                    self.advance()
        finally:
            self.strict_expression = old_strict

        if not block:
            if empty:
                block.append(renpy.ast.Pass(self.get_location()))
            else:
                self.error("At least one Ren'Py statement is expected.")

        sp = SubParse(block)
        self.subparses.append(sp)

        return sp


def ren_py_to_rpy_offsets(lines: list[str], filename: str):
    """
    Liefert für Zeilen einer _ren.py-Datei None (ignorieren) oder die extra Einrückung.
    """

    current_offset = 0

    # Zustände.
    IGNORE = 0
    RENPY = 1
    PYTHON = 2

    state = IGNORE

    open_linenumber = 0

    # BOM entfernen.
    if lines and lines[0] and lines[0][0] == "\ufeff":
        lines[0] = lines[0][1:]

    for linenumber, line in enumerate(lines, start=1):
        if state != RENPY and line.startswith('"""renpy'):
            state = RENPY
            open_linenumber = linenumber
            yield None
            continue

        if state == RENPY:
            if line.strip() == '"""':
                yield None

                state = PYTHON
                continue

            # Leerzeilen und Kommentare ignorieren.
            sl = line.strip()
            if not sl or sl[0] == "#":
                yield 0
                continue

            # Einrückung ermitteln.
            current_offset = 0
            for i in line:
                if i != " ":
                    break
                current_offset += 1

            # Nach ":" 4 Leerzeichen addieren.
            # XXX: Klappt nicht bei 'init python: # Comment'...
            if sl[-1] == ":":
                current_offset += 4

            yield 0
            continue

        if state == PYTHON:
            if line == "\n":
                # Leerzeilen nicht einrücken, damit Mehrzeilen-Strings passen.
                yield 0
            else:
                yield current_offset
            continue

        if state == IGNORE:
            yield None
            continue

    if state == IGNORE:
        raise ParseError(
            'There are no \'"""renpy\' blocks, so every line is ignored.',
            filename,
            open_linenumber,
        )

    if state == RENPY:
        raise ParseError(
            '\'"""renpy\' block was not terminated by """.',
            filename,
            open_linenumber,
        )


def ren_py_to_rpy(text: str, filename: str | None) -> str:
    """
    Wandelt _ren.py-Text in passenden .rpy-Text um und behält Zeilennummern.
    """

    lines = text.splitlines()

    result = []

    # Möglichst viel verarbeiten.
    try:
        for offset, line in zip(ren_py_to_rpy_offsets(lines, filename or "<string>"), lines):
            if offset is None:
                result.append("")
            else:
                result.append(f"{' ' * offset}{line}")

    except Exception:
        if filename is not None:
            raise

    rv = "\n".join(result)

    return rv


def lex_string(text: str, filename: str = "<string>", linenumber: int = 1, advance: bool = True) -> Lexer:
    """
    :doc: lexer

    Gibt einen Lexer für `text` zurück.

    `text`
        Der zu lexende Text.

    `filename`
        Dateiname für Fehlermeldungen.

    `linenumber`
        Startzeile für Fehlermeldungen.

    `advance`
        Wenn True, wird `.advance()` direkt aufgerufen.
    """

    lines = list_logical_lines(filename, text, linenumber)
    nested = group_logical_lines(lines)

    rv = Lexer(nested)

    if advance:
        rv.advance()

    return rv
