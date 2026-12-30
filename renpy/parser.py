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

# Dieses Modul enthält den Parser für die Ren'Py-Skriptsprache. Es wird beim
# Parsen aufgerufen und erzeugt aus dem Skript einen AST.

import collections
import time
from ast import literal_eval

import renpy
from renpy import ast
from renpy.astsupport import PyExpr
from renpy.lexer import (
    ExpressionContext,
    Lexer,
    ParseError,
    group_logical_lines,
    list_logical_lines,
)
from renpy.parameter import EMPTY_ARGUMENTS, Parameter

# Für ältere Spiele weiterhin importiert.
if True:
    from renpy.lexer import SubParse, elide_filename, munge_filename, unelide_filename  # noqa: F401

# Liste von Parse-Fehlermeldungen.
parse_errors: list[str] = []

# Liste verzögerter Parser-Fehler, die bei der Fehlerausgabe freigegeben werden können.
deferred_parse_errors: collections.defaultdict[str, list[str]] = collections.defaultdict(list)

type ExpressionsList = list[tuple[PyExpr, ExpressionContext]]
parsed_expressions: ExpressionsList = []
"""
Liste von Tupeln aus einem `PyExpr`-Objekt und dessen Kontext
("eval", "exec", "hide" oder "unknown").
"""

################################################################################
# Parsen von Strukturen unterhalb einer vollständigen Anweisung.


def parse_image_name(l, string=False, nodash=False):
    """
    Parst einen Bildnamen und gibt ihn als Tupel zurück. Der Name muss vorhanden sein.
    """

    points = [l.checkpoint()]
    rv = [l.require(l.image_name_component)]

    while True:
        points.append(l.checkpoint())

        n = l.image_name_component()

        if not n:
            points.pop()
            break

        rv.append(n.strip())

    if string:
        points.append(l.checkpoint())

        s = l.simple_expression(image=True)

        if s is not None:
            rv.append(str(s))
        else:
            points.pop()

    if nodash:
        for i, p in zip(rv, points):
            if i and i[0] == "-":
                l.revert(p)
                l.skip_whitespace()
                l.error("Bildnamen-Komponenten dürfen nicht mit '-' beginnen.")

    return tuple(rv)


def parse_simple_expression_list(l, image=False):
    """
    Parst eine kommagetrennte Liste von `simple_expression`-Werten als Liste von Strings.
    Mindestens ein Ausdruck ist erforderlich.
    """

    rv = [l.require(l.simple_expression, image=image)]

    while True:
        if not l.match(","):
            break

        e = l.simple_expression(image=image)

        if not e:
            break

        rv.append(e)

    return rv


def parse_image_specifier(l):
    """
    Parst eine Bildspezifikation (Image Specifier).
    """

    tag = None
    layer = None
    at_list = []
    zorder = None
    behind = []

    if l.keyword("expression") or l.keyword("image"):
        expression = l.require(l.simple_expression, image=True)
        image_name = (expression.strip(),)
    else:
        image_name = parse_image_name(l, True)
        expression = None

    while True:
        if l.keyword("onlayer"):
            if layer:
                l.error("mehrere onlayer-Klauseln sind nicht zulässig.")
            else:
                layer = l.require(l.image_name_component)

            continue

        if l.keyword("at"):
            if at_list:
                l.error("mehrere at-Klauseln sind nicht zulässig.")
            else:
                at_list = parse_simple_expression_list(l, image=True)

            continue

        if l.keyword("as"):
            if tag:
                l.error("mehrere as-Klauseln sind nicht zulässig.")
            else:
                tag = l.require(l.name)

            continue

        if l.keyword("zorder"):
            if zorder is not None:
                l.error("mehrere zorder-Klauseln sind nicht zulässig.")
            else:
                zorder = l.require(l.simple_expression, image=True)

            continue

        if l.keyword("behind"):
            if behind:
                l.error("mehrere behind-Klauseln sind nicht zulässig.")

            while True:
                bhtag = l.require(l.name)
                behind.append(bhtag)
                if not l.match(","):
                    break

            continue

        break

    return image_name, expression, tag, at_list, layer, zorder, behind


def parse_with(l, node):
    """
    Versucht, eine zugehörige `with`-Klausel zu parsen und den Knoten ggf. in ein
    Paar aus `With`-Knoten einzubetten.
    """

    loc = l.get_location()

    if not l.keyword("with"):
        return node

    expr = l.require(l.simple_expression)

    return [ast.With(loc, None, expr), node, ast.With(loc, expr)]


def parse_menu(stmtl, loc, arguments):
    l = stmtl.subblock_lexer()

    has_choice = False

    say_ast = None
    has_caption = False

    with_ = None
    set = None

    # Tupel aus (label, condition, block)
    items = []
    item_arguments = []

    while l.advance():
        if l.keyword("with"):
            with_ = l.require(l.simple_expression)
            l.expect_eol()
            l.expect_noblock("with-Klausel")

            continue

        if l.keyword("set"):
            set = l.require(l.simple_expression)
            l.expect_eol()
            l.expect_noblock("set-Menüpunkt")

            continue

        # Versuch, einen Say-Menüpunkt zu parsen.
        state = l.checkpoint()

        who = l.simple_expression()

        attributes = say_attributes(l)

        if l.match(r"\@"):
            temporary_attributes = say_attributes(l)
        else:
            temporary_attributes = None

        what = l.triple_string() or l.string()

        if who is not None and what is not None:
            if has_caption:
                l.error("Say-Menüpunkte und Captions dürfen nicht im selben Menü stehen.")

            if say_ast:
                l.error("Pro Menü ist nur ein Say-Menüpunkt zulässig.")

            say_ast = finish_say(l, l.get_location(), who, what, attributes, temporary_attributes, interact=False)

            if isinstance(say_ast, list):
                if len(say_ast) == 1:
                    say_ast = say_ast[0]
                else:
                    l.error("Der Monolog-Modus kann in einem Menü nicht verwendet werden.")

            l.expect_eol()
            l.expect_noblock("Say-Menüpunkt")
            continue

        l.revert(state)

        label = l.string()

        if label is None:
            l.error("Menüpunkt erwartet")

        # Eine einzelne Zeichenkette in der Zeile ist eine Caption.
        if l.eol():
            if l.subblock:
                l.error(
                    "Auf die Zeile folgt ein Block, obwohl es keine Menüauswahl ist. Doppelpunkt am Zeilenende vergessen?"
                )

            if label and say_ast:
                l.error("Captions und Say-Menüpunkte dürfen nicht im selben Menü stehen.")

            # Nur setzen, wenn die Caption nicht leer ist.
            if label:
                has_caption = True

            items.append((label, "True", None))
            item_arguments.append(None)

            continue

        # Andernfalls liegt eine Auswahloption vor.
        has_choice = True

        condition = "True"

        item_arguments.append(parse_arguments(l))

        if l.keyword("if"):
            condition = l.require(l.python_expression)

        l.require(":")
        l.expect_eol()
        l.expect_block("Auswahl-Menüpunkt")

        block = parse_block(l.subblock_lexer())

        items.append((label, condition, block))

    if not has_choice:
        stmtl.error("Das Menü enthält keine Auswahlmöglichkeiten.")

    rv = []
    if say_ast:
        rv.append(say_ast)

    rv.append(ast.Menu(loc, items, set, with_, say_ast is not None or has_caption, arguments, item_arguments))

    for index, i in enumerate(rv):
        if index:
            i.rollback = "normal"
        else:
            i.rollback = "force"

    return rv


def parse_parameters(l):
    """
    Parst eine Parameterliste nach PEP-570-Semantik, falls vorhanden.
    """

    if not l.match(r"\("): return None      parameters = collections.OrderedDict() got_slash = False now_kwonly = False kind = Parameter.POSITIONAL_OR_KEYWORD missing_kwonly = False now_default = False      def name_parsed(name): if name in parameters: l.error(f"doppelter Parametername {name!r}")      while not l.match(r"\)"):
        if l.match(r"\*\*"):
            extrakw = l.require(l.name)
            name_parsed(extrakw)
            parameters[extrakw] = Parameter(extrakw, Parameter.VAR_KEYWORD)

            if l.match(r"="):
                l.error(f"ein var-keyword-Parameter (**{extrakw}) darf keinen Standardwert haben")

            l.match(r",")

            if not l.match(r"\)"):
                l.error(f"nach einem var-keyword-Parameter (**{extrakw}) darf kein weiterer Parameter folgen")

            break

        elif l.match(r"\*"):
            if now_kwonly:
                l.error("* darf nur einmal vorkommen")

            now_kwonly = True
            kind = Parameter.KEYWORD_ONLY
            now_default = False

            extrapos = l.name()

            if extrapos is not None:
                name_parsed(extrapos)
                parameters[extrapos] = Parameter(extrapos, Parameter.VAR_POSITIONAL)

                if l.match(r"="):
                    l.error(f"ein var-positional-Parameter (*{extrapos}) darf keinen Standardwert haben")

            else:
                missing_kwonly = True

        elif l.match(r"/\*"):
            l.error("Komma zwischen / und * erwartet")

        elif l.match("/"):
            if now_kwonly:
                l.error("/ muss vor * stehen")

            elif got_slash:
                l.error("/ darf nur einmal vorkommen")

            elif not parameters:
                l.error("vor / muss mindestens ein Parameter stehen")

            parameters = collections.OrderedDict((k, p.replace(kind=p.POSITIONAL_ONLY)) for k, p in parameters.items())

            got_slash = True

        else:
            name = l.require(l.name)

            missing_kwonly = False

            default = Parameter.empty

            if l.match(r"="):
                l.skip_whitespace()
                default = l.delimited_python("),").strip()
                now_default = True

                if not default:
                    l.error(f"leerer Standardwert für Parameter {name!r}")

            elif now_default and not now_kwonly:
                l.error(f"Pflichtparameter {name!r} nach Parameter mit Standardwert")

            name_parsed(name)
            parameters[name] = Parameter(name, kind=kind, default=default)

        if l.match(r"\)"):
            break

        l.require(r",")

    if missing_kwonly:
        l.error("auf ein alleinstehendes * muss ein Parameter folgen")

    return renpy.parameter.Signature(parameters.values())


def parse_arguments(l):
    """
    Parst eine Argumentliste nach PEP-448-Semantik, falls vorhanden.
    """

    if not l.match(r"\("): return None      if l.match(r"\)"):
        return EMPTY_ARGUMENTS

    arguments = []
    starred_indexes = set()
    doublestarred_indexes = set()

    index = 0
    keyword_parsed = False
    names = set()

    while True:
        expect_starred = False
        expect_doublestarred = False
        name = None

        if l.match(r"\)"):
            break

        if l.match(r"\*\*"):
            expect_doublestarred = True
            doublestarred_indexes.add(index)

        elif l.match(r"\*"):
            expect_starred = True
            starred_indexes.add(index)

        state = l.checkpoint()

        if not (expect_starred or expect_doublestarred):
            name = l.word()

            if name and l.match(r"=") and not l.match("="):
                if name in names:
                    l.error(f"Keyword-Argument doppelt angegeben: '{name}'")
                else:
                    names.add(name)
                keyword_parsed = True

            elif keyword_parsed:
                l.error("Positionsargument nach Keyword-Argument")

            else:
                l.revert(state)
                name = None

        l.skip_whitespace()
        arguments.append((name, l.delimited_python("),")))

        if l.match(r"\)"):
            break

        l.require(r",")
        index += 1

    return renpy.parameter.ArgumentInfo(arguments, starred_indexes, doublestarred_indexes)


##############################################################################
# Parse-Trie.


class ParseTrie:
    """
    Wort-Trie zur Auswahl der passenden Parser-Funktion.
    """

    def __init__(self):
        self.default = None
        self.words = {}

    def add(self, name, function):
        if not name:
            self.default = function
            return

        first = name[0]
        rest = name[1:]

        if first not in self.words:
            self.words[first] = ParseTrie()

        self.words[first].add(rest, function)

    def parse(self, l):
        old_pos = l.pos

        word = l.word() or l.match(r"\$")

        if word not in self.words:
            l.pos = old_pos
            return self.default

        return self.words[word].parse(l)


# Wurzel des Parse-Tries.
statements = ParseTrie()


def statement(keywords):
    """
    Dekorator zum Registrieren einer Anweisung anhand ihrer Schlüsselwörter.
    """

    keywords = keywords.split()

    def wrap(f):
        statements.add(keywords, f)
        return f

    return wrap


##############################################################################
# Anweisungs-Parser.


@statement("if")
def if_statement(l, loc):
    entries = []

    condition = l.require(l.python_expression)
    l.require(":")
    l.expect_eol()
    l.expect_block("if-Anweisung")

    block = parse_block(l.subblock_lexer())

    entries.append((condition, block))

    l.advance()

    while l.keyword("elif"):
        condition = l.require(l.python_expression)
        l.require(":")
        l.expect_eol()
        l.expect_block("elif-Klausel")

        block = parse_block(l.subblock_lexer())

        entries.append((condition, block))

        l.advance()

    if l.keyword("else"):
        l.require(":")
        l.expect_eol()
        l.expect_block("else-Klausel")

        block = parse_block(l.subblock_lexer())

        entries.append(("True", block))

        l.advance()

    return ast.If(loc, entries)


@statement("IF")
def IF_statement(l, loc):
    rv = None

    condition = l.require(l.python_expression)
    l.require(":")
    l.expect_eol()
    l.expect_block("IF-Anweisung")

    if renpy.python.py_eval(condition):
        rv = parse_block(l.subblock_lexer())

    l.advance()

    while l.keyword("ELIF"):
        condition = l.require(l.python_expression)
        l.require(":")
        l.expect_eol()
        l.expect_block("ELIF-Klausel")

        if (rv is None) and renpy.python.py_eval(condition):
            rv = parse_block(l.subblock_lexer())

        l.advance()

    if l.keyword("ELSE"):
        l.require(":")
        l.expect_eol()
        l.expect_block("ELSE-Klausel")

        if rv is None:
            rv = parse_block(l.subblock_lexer())

        l.advance()

    if rv is None:
        rv = []

    return rv


@statement("while")
def while_statement(l, loc):
    condition = l.require(l.python_expression)
    l.require(":")
    l.expect_eol()
    l.expect_block("while-Anweisung")
    block = parse_block(l.subblock_lexer())
    l.advance()

    return ast.While(loc, condition, block)


@statement("pass")
def pass_statement(l, loc):
    l.expect_noblock("pass-Anweisung")
    l.expect_eol()
    l.advance()

    return ast.Pass(loc)


@statement("menu")
def menu_statement(l, loc):
    l.expect_block("menu-Anweisung")
    label = l.label_name()
    l.set_global_label(label)

    arguments = parse_arguments(l)

    l.require(":")
    l.expect_eol()

    menu = parse_menu(l, loc, arguments)

    l.advance()

    rv = []

    if label:
        rv.append(ast.Label(loc, label, [], None))

    rv.extend(menu)

    for i in rv:
        if isinstance(i, renpy.ast.Menu):
            i.statement_start = rv[0]

    return rv


@statement("return")
def return_statement(l, loc):
    l.expect_noblock("return-Anweisung")

    rest = l.rest()
    if not rest:
        rest = None

    l.expect_eol()
    l.advance()

    return ast.Return(loc, rest)


@statement("jump")
def jump_statement(l, loc):
    l.expect_noblock("jump-Anweisung")

    if l.keyword("expression"):
        expression = True
        target = l.require(l.simple_expression)
    else:
        expression = False
        target = l.require(l.label_name)

    l.expect_eol()
    l.advance()

    return ast.Jump(loc, target, expression, (expression and l.global_label or ""))


@statement("call")
def call_statement(l, loc):
    l.expect_noblock("call-Anweisung")

    if l.keyword("expression"):
        expression = True
        target = l.require(l.simple_expression)

    else:
        expression = False
        target = l.require(l.label_name)

    # Optionales pass, z. B.: call expression foo pass (bar, baz)
    l.keyword("pass")

    arguments = parse_arguments(l)

    rv = [ast.Call(loc, target, expression, arguments, (expression and l.global_label or ""))]  # type: list[ast.Call|ast.Label|ast.Pass]

    if l.keyword("from"):
        name = l.require(l.label_name)
        rv.append(ast.Label(loc, name, [], None))
    else:
        if expression:
            renpy.add_from.report_missing("expression", renpy.lexer.original_filename, loc)
        else:
            renpy.add_from.report_missing(target, renpy.lexer.original_filename, loc)

    rv.append(ast.Pass(loc))

    l.expect_eol()
    l.advance()

    return rv


@statement("scene")
def scene_statement(l, loc):
    layer = None
    if l.keyword("onlayer"):
        layer = l.require(l.image_name_component)
        l.expect_eol()

    if layer or l.eol():
        l.advance()
        return ast.Scene(loc, None, layer)

    imspec = parse_image_specifier(l)
    stmt = ast.Scene(loc, imspec, imspec[4])
    rv = parse_with(l, stmt)

    if l.match(":"):
        l.expect_block("scene-Anweisung")
        stmt.atl = renpy.atl.parse_atl(l.subblock_lexer())
    else:
        l.expect_noblock("scene-Anweisung")

    l.expect_eol()
    l.advance()

    return rv


@statement("show")
def show_statement(l, loc):
    imspec = parse_image_specifier(l)
    stmt = ast.Show(loc, imspec)
    rv = parse_with(l, stmt)

    if l.match(":"):
        l.expect_block("show-Anweisung")
        stmt.atl = renpy.atl.parse_atl(l.subblock_lexer())
    else:
        l.expect_noblock("show-Anweisung")

    l.expect_eol()
    l.advance()

    return rv


@statement("show layer")
def show_layer_statement(l, loc):
    layer = l.require(l.image_name_component)

    if l.keyword("at"):
        at_list = parse_simple_expression_list(l)
    else:
        at_list = []

    if l.match(":"):
        l.expect_block("show layer-Anweisung")
        atl = renpy.atl.parse_atl(l.subblock_lexer())
    else:
        atl = None
        l.expect_noblock("show layer-Anweisung")

    l.expect_eol()
    l.advance()

    rv = ast.ShowLayer(loc, layer, at_list, atl)

    return rv


@statement("camera")
def camera_statement(l, loc):
    layer = l.image_name_component() or "master"

    if l.keyword("at"):
        at_list = parse_simple_expression_list(l)
    else:
        at_list = []

    if l.match(":"):
        l.expect_block("camera-Anweisung")
        atl = renpy.atl.parse_atl(l.subblock_lexer())
    else:
        atl = None
        l.expect_noblock("camera-Anweisung")

    l.expect_eol()
    l.advance()

    rv = ast.Camera(loc, layer, at_list, atl)

    return rv


@statement("hide")
def hide_statement(l, loc):
    imspec = parse_image_specifier(l)
    rv = parse_with(l, ast.Hide(loc, imspec))

    l.expect_eol()
    l.expect_noblock("hide-Anweisung")
    l.advance()

    return rv


@statement("with")
def with_statement(l, loc):
    expr = l.require(l.simple_expression)
    l.expect_eol()
    l.expect_noblock("with-Anweisung")
    l.advance()

    # Sonderfall zur Speicherersparnis.
    if expr == "None":
        expr = None

    return ast.With(loc, expr)


@statement("image")
def image_statement(l, loc):
    name = parse_image_name(l, nodash=True)

    if l.match(":"):
        l.expect_eol()
        l.expect_block("image-Anweisung")
        expr = None
        atl = renpy.atl.parse_atl(l.subblock_lexer())
    else:
        l.require("=")

        expr = l.rest()

        if not expr:
            l.error("Ausdruck erwartet")

        atl = None
        l.expect_noblock("image-Anweisung")

    rv = ast.Image(loc, name, expr, atl)

    if not l.init:
        rv = ast.Init(loc, [rv], 500 + l.init_offset)

    l.advance()

    return rv


@statement("define")
def define_statement(l, loc):
    create_init = not l.init
    priority = l.integer()
    if priority:
        priority = int(priority)
        create_init = True
    else:
        priority = 0

    store = "store"
    name = l.require(l.word)

    while l.match(r"\."):
        store = store + "." + name
        name = l.require(l.word)

    if l.match(r"\["):
        index = l.delimited_python(r"]", True)
        l.require(r"]")
    else:
        index = None

    if l.match(r"\+="):
        operator = "+="
    elif l.match(r"\|="):
        operator = "|="
    else:
        l.require("=")
        operator = "="

    expr = l.rest()

    if not expr:
        l.error("Ausdruck erwartet")

    l.expect_noblock("define-Anweisung")

    rv = ast.Define(loc, store, name, index, operator, expr)

    if create_init:
        rv = ast.Init(loc, [rv], priority + l.init_offset)

    l.advance()

    return rv


@statement("default")
def default_statement(l, loc):
    create_init = not l.init
    priority = l.integer()
    if priority:
        priority = int(priority)
        create_init = True
    else:
        priority = 0

    store = "store"
    name = l.require(l.word)

    while l.match(r"\."):
        store = store + "." + name
        name = l.require(l.word)

    l.require("=")
    expr = l.rest()

    if not expr:
        l.error("Ausdruck erwartet")

    l.expect_noblock("default-Anweisung")

    rv = ast.Default(loc, store, name, expr)

    if create_init:
        rv = ast.Init(loc, [rv], priority + l.init_offset)

    l.advance()

    return rv


@statement("transform")
def transform_statement(l, loc):
    create_init = not l.init
    priority = l.integer()
    if priority:
        priority = int(priority)
        create_init = True
    else:
        priority = 0

    store = "store"
    name = l.require(l.name)

    while l.match(r"\."):
        store = store + "." + name
        name = l.require(l.word)

    parameters = parse_parameters(l)

    if parameters:
        found_pos_only = False
        for p in parameters.parameters.values():
            if p.kind == p.POSITIONAL_ONLY and not found_pos_only:
                found_pos_only = True
                l.deferred_error(
                    "atl_pos_only",
                    f"die transform-Anweisung unterstützt keine reinen Positionsargumente ({p} ist nicht zulässig)",
                )
            elif p.kind == p.VAR_POSITIONAL:
                l.error(f"die transform-Anweisung unterstützt kein *args ({p} ist nicht zulässig)")
            elif p.kind == p.VAR_KEYWORD:
                l.error(f"die transform-Anweisung unterstützt kein **kwargs ({p} ist nicht zulässig)")
            elif (p.kind == p.KEYWORD_ONLY) and (p.default is p.empty):
                l.error(
                    f"die transform-Anweisung unterstützt keine verpflichtenden Keyword-only-Parameter ({p} ist nicht zulässig)"
                )

    l.require(":")
    l.expect_eol()
    l.expect_block("transform-Anweisung")

    atl = renpy.atl.parse_atl(l.subblock_lexer())

    rv = ast.Transform(loc, store, name, atl, parameters)  # type: ignore

    if create_init:
        rv = ast.Init(loc, [rv], priority + l.init_offset)

    l.advance()

    return rv


@statement("$")
def one_line_python(l, loc):
    python_code = l.rest()

    if not python_code:
        l.error("Python-Code erwartet")

    l.expect_noblock("einzeilige Python-Anweisung")
    l.advance()

    return ast.Python(loc, python_code, store="store")


@statement("python")
def python_statement(l, loc):
    hide = False
    early = False
    store = "store"

    if l.keyword("early"):
        early = True

    if l.keyword("hide"):
        hide = True

    if l.keyword("in"):
        store = "store." + l.require(l.dotted_name)

    l.require(":")
    l.expect_eol()

    l.expect_block("Python-Block")

    python_code = l.python_block()

    l.advance()

    if early:
        return ast.EarlyPython(loc, python_code, hide, store=store)
    else:
        return ast.Python(loc, python_code, hide, store=store)


@statement("label")
def label_statement(l, loc, init=False):
    name = l.require(l.label_name)
    l.set_global_label(name)
    parameters = parse_parameters(l)

    if l.keyword("hide"):
        hide = True
    else:
        hide = False

    l.require(":")
    l.expect_eol()

    block = parse_block(l.subblock_lexer(init))

    l.advance()
    return ast.Label(loc, name, block, parameters, hide=hide)


@statement("init offset")
def init_offset_statement(l, loc):
    l.require("=")
    offset = l.require(l.integer)

    l.expect_eol()
    l.expect_noblock("init-offset-Anweisung")
    l.advance()

    l.init_offset = int(offset)
    return []


@statement("init label")
def init_label_statement(l, loc):
    return label_statement(l, loc, init=True)


@statement("init")
def init_statement(l, loc):
    p = l.integer()

    if p:
        priority = int(p)
    else:
        priority = 0

    if l.match(":"):
        l.expect_eol()
        l.expect_block("init-Anweisung")

        block = parse_block(l.subblock_lexer(True))

        l.advance()

    else:
        old_init = l.init
        old_init_priority = l.init_priority

        try:
            l.init = True
            l.init_priority = priority + l.init_offset

            checkpoint = l.checkpoint()

            stmt = parse_statement(l)

            if not isinstance(stmt, ast.Node):
                l.revert(checkpoint)
                l.error("init erwartet einen Block oder eine Anweisung")

            block = [stmt]

        finally:
            l.init = old_init
            l.init_priority = old_init_priority

    return ast.Init(loc, block, priority + l.init_offset)


@statement("rpy monologue")
def rpy_statement(l, loc):
    if l.keyword("double"):
        l.monologue_delimiter = "\n\n"
    elif l.keyword("single"):
        l.monologue_delimiter = "\n"
    elif l.keyword("none"):
        l.monologue_delimiter = ""
    else:
        l.error("rpy monologue erwartet none, single oder double.")

    l.expect_eol()
    l.expect_noblock("rpy monologue")
    l.advance()

    return []


@statement("screen")
def screen_statement(l, loc):
    slver = l.integer()
    if slver is not None:
        screen_language = int(slver)
        if screen_language < 0 or screen_language > 2:
            l.error("Ungültige Screen-Sprachversion.")

    screen = renpy.sl2.slparser.parse_screen(l, loc)

    l.advance()

    rv = ast.Screen(loc, screen)

    if not l.init:
        rv = ast.Init(loc, [rv], -500 + l.init_offset)

    return rv


@statement("testcase")
def testcase_statement(l, loc):
    test = renpy.test.testparser.testcase_statement(l, loc)

    rv = renpy.ast.Testcase(loc, test)

    return rv


@statement("testsuite")
def testsuite_statement(l, loc):
    test = renpy.test.testparser.testsuite_statement(l, loc)

    rv = renpy.ast.Testcase(loc, test)

    return rv


def translate_strings(init_loc, language, l):
    l.require(":")
    l.expect_eol()
    l.expect_block("translate strings-Anweisung")

    ll = l.subblock_lexer()

    block = []

    old = None
    loc = None

    def parse_string(s):
        s = s.strip()

        try:
            rv = literal_eval(s)
        except Exception:
            ll.error("Zeichenkette konnte nicht geparst werden")

        if not isinstance(rv, str):
            ll.error("Zeichenkette erwartet")

        return rv

    while ll.advance():
        if ll.keyword("old"):
            if old is not None:
                ll.error("für die vorherige Zeichenkette fehlt eine Übersetzung")

            loc = ll.get_location()

            old = parse_string(ll.raw_rest())

        elif ll.keyword("new"):
            if old is None:
                ll.error("keine Zeichenkette zum Übersetzen vorhanden")

            newloc = ll.get_location()

            new = parse_string(ll.raw_rest())

            block.append(renpy.ast.TranslateString(loc, language, old, new, newloc))

            old = None
            new = None
            loc = None
            newloc = None

        else:
            ll.error("unbekannte Anweisung")

    if old:
        ll.error("für
