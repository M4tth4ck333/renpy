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

import time
import re
import sys
import collections
import textwrap
import builtins

import renpy

python_builtins = set(dir(builtins))
renpy_builtins = set()

image_prefixes = None

# Zu prüfende Punkte beim Lint:
#
# Bilddateien existieren und haben die richtige Groß-/Kleinschreibung.
# Sprung-/Aufrufziele (Jump/Call) sind definiert.
# Sprecher (Say who) lassen sich auswerten.
# Auf Call folgt Say.
# Show/Scene ist gültig.
# At ist gültig.
# With ist gültig.
# Hide ist möglicherweise gültig.
# Ausdrücke lassen sich kompilieren.

# Der Knoten, auf den sich die Meldung bezieht:
report_node = None

# Sammelt define-/default-Anweisungen zur Prüfung auf Duplikate
all_define_statements = {}
all_default_statements = {}

# True, wenn mindestens ein Fehler gemeldet wurde, sonst False.
error_reported = False


# Meldet eine Nachricht an den Benutzer.
def report(msg, *args):
    if report_node:
        out = "%s:%d " % (renpy.lexer.unicode_filename(report_node.filename), report_node.linenumber)
    else:
        out = ""

    out += (msg % args) if args else msg
    print("")
    print(out)

    global error_reported
    error_reported = True


added = {}


# Meldet Zusatzinformationen zu einer Nachricht beim ersten Auftreten.
def add(msg, *args):
    if msg not in added:
        added[msg] = True
        msg = str(msg) % args
        print(msg)


def problem_listing(header, problems):
    """
    Gibt eine kompakte Liste von Problemen sortiert nach Datei aus.
    """

    if not problems:
        return

    problems.sort()

    print()
    print()
    print(header)

    by_file = collections.defaultdict(list)

    for filename, line, message in problems:
        by_file[filename].append((line, message))

    for filename, file_problems in sorted(by_file.items()):
        print()
        print("{}:".format(filename))

        if args.all_problems:
            for line, message in file_problems:
                print("    * Zeile {:>5d} {}".format(line, message))

        else:
            for line, message in file_problems[:4]:
                print("    * Zeile {:>5d} {}".format(line, message))

            if len(file_problems) > 4:
                print("    * und {} weitere.".format(len(file_problems) - 4))

    global error_reported
    error_reported = True


# Versucht, einen Ausdruck auszuwerten, und meldet bei Fehler einen Lint-Hinweis.
def try_eval(where, expr, additional=None):
    """
    :doc: lint

    Versucht, einen Ausdruck auszuwerten, und schreibt bei Fehlschlag einen Fehler
    in lint.txt.

    `where`
        Zeichenkette mit dem Ort des Ausdrucks für die Fehlermeldung
        „Ausdruck `expr` konnte in `where` nicht ausgewertet werden.“

    `expr`
        Der auszuwertende Ausdruck.

    `additional`
        Optional eine zusätzliche Informationszeile für die Fehlermeldung.
    """

    # Sicherstellen, dass der Ausdruck kompiliert.
    try_compile(where, expr)

    # Prüft vereinfacht, ob der erste Teil des Python-Ausdrucks im Store existiert.
    m = re.match(r"\s*([a-zA-Z_]\w*)", expr)

    if not m:
        return

    if hasattr(renpy.store, m.group(1)):
        return

    if m.group(1) in __builtins__:
        return

    report("Ausdruck '%s' konnte in %s nicht ausgewertet werden.", expr, where)
    if additional:
        add(additional)


# Gibt True zurück, wenn der Ausdruck als Python-Ausdruck kompilierbar ist.
def try_compile(where, expr, additional=None):
    """
    :doc: lint

    Versucht, einen Ausdruck zu kompilieren, und schreibt bei Fehlschlag einen Fehler
    in lint.txt.

    `where`
        Zeichenkette mit dem Ort des Ausdrucks.

    `expr`
        Der zu kompilierende Ausdruck.

    `additional`
        Optional eine zusätzliche Informationszeile für die Fehlermeldung.
    """

    if expr is None:
        return

    try:
        renpy.python.py_compile(expr, "eval")
    except Exception:
        report("'%s' konnte nicht als Python-Ausdruck kompiliert werden (%s).", expr, where)
        if additional:
            add(additional)


# Mengen von Namen + Attributen, die als gültig bekannt sind.
imprecise_cache = set()


def image_exists_imprecise(name):
    """
    Gibt True zurück, wenn das Bild für eine show-Anweisung plausibel ist
    (gleicher Tag, alle erforderlichen Attribute vorhanden, keine verbotenen).
    """

    if name in imprecise_cache:
        return True

    nametag = name[0]

    required = set()
    banned = set()

    for i in name[1:]:
        if i[0] == "-":
            banned.add(i[1:])
        else:
            required.add(i)

    for im, d in renpy.display.image.images.items():
        if im[0] != nametag:
            continue

        attrs = set(im[1:])

        if [i for i in banned if i in attrs]:
            continue

        try:
            li = getattr(d, "_list_attributes", None)

            if li is not None:
                attrs = attrs | set(li(im[0], required))

            if [i for i in required if i not in attrs]:
                continue

        except Exception:
            pass

        imprecise_cache.add(name)
        return True

    return False


precise_cache = set()


def image_exists_precise(name):
    """
    Gibt True zurück, wenn ein Bild mit demselben Tag und denselben Attributen
    wie `name` existiert (Reihenfolge der Attribute egal).
    """

    if name in precise_cache:
        return True

    nametag = name[0]

    required = set()
    banned = set()

    for i in name[1:]:
        if i[0] == "-":
            banned.add(i[1:])
        else:
            required.add(i)

    for im, d in renpy.display.image.images.items():
        if im[0] != nametag:
            continue

        attrs = set(im[1:])

        if attrs - required:
            continue

        rest = required - attrs

        if rest:
            try:
                da = renpy.display.displayable.DisplayableArguments()
                da.name = (im[0],) + tuple(i for i in name[1:] if i in attrs)
                da.args = tuple(i for i in name[1:] if i in rest)
                da.lint = True
                d._duplicate(da)
            except Exception:
                continue

        precise_cache.add(name)

        return True

    return False


# Meldet einen Fehler, wenn das Bild mit dem angegebenen Namen sicher nicht existiert.
def image_exists(name, expression, tag, precise=True):
    """
    Prüft eine scene- oder show-Anweisung auf Existenz des Bildes.
    """

    orig = name
    f = renpy.config.adjust_attributes.get(name[0], None) or renpy.config.adjust_attributes.get(None, None)
    if f is not None:
        name = f(name)

    # Tag zur Menge bekannter Tags hinzufügen.
    tag = tag or name[0]
    image_prefixes[tag] = True

    if expression:
        return

    if not precise:
        if image_exists_imprecise(name):
            return

    if image_exists_precise(name):
        return

    report("'%s' ist kein Bild.", " ".join(orig))


# Jede Datei nur einmal prüfen.
check_file_cache = {}


def check_file(what, fn, directory=None):
    if not isinstance(fn, str):
        return

    present = check_file_cache.get(fn, None)
    if present is True:
        return

    if present is False:
        report("%s verwendet die Datei '%s', die nicht ladbar ist.", what.capitalize(), fn)
        return

    if not renpy.loader.loadable(fn, directory=directory):
        report("%s verwendet die Datei '%s', die nicht ladbar ist.", what.capitalize(), fn)
        check_file_cache[fn] = False
        return

    check_file_cache[fn] = True


def check_displayable(what, d):
    def predict_image(img):
        files.extend(img.predict_files())

    renpy.display.predict.image = predict_image

    files = []

    try:
        if isinstance(d, renpy.display.displayable.Displayable):
            d.visit_all(lambda a: a.predict_one())
    except Exception:
        pass

    for fn in files:
        check_file(what, fn, directory="images")


# Prüft ast.Image-Knoten.
def check_image(node):
    name = " ".join(node.imgname)

    check_displayable("Bild %s" % name, renpy.display.image.images[node.imgname])


def imspec(t):
    if len(t) == 3:
        return t[0], None, None, t[1], t[2], 0, None
    if len(t) == 6:
        return t[0], t[1], t[2], t[3], t[4], t[5], None
    else:
        return t


# Prüft ast.Show- und ast.Scene-Knoten.
def check_show(node, precise):
    # Eine Scene kann ein leeres imspec haben.
    if not node.imspec:
        return

    name, expression, tag, at_list, layer, _zorder, _behind = imspec(node.imspec)

    layer = renpy.exports.default_layer(layer, tag or name)

    if layer not in renpy.display.scenelists.layers:
        report("Verwendet den Layer '%s', der nicht definiert ist.", layer)

    image_exists(name, expression, tag, precise=precise)

    for i in at_list:
        try_eval(
            "der at-Liste einer scene- oder show-Anweisung",
            i,
            "Möglicherweise wurde eine Transform nicht definiert oder falsch geschrieben.",
        )


def precheck_show(node):
    # Eine Scene kann ein leeres imspec haben.
    if not node.imspec:
        return

    tag = imspec(node.imspec)[2]
    image_prefixes[tag] = True


# Prüft ast.Hide-Knoten.
def check_hide(node):
    name, _expression, tag, _at_list, layer, _zorder, _behind = imspec(node.imspec)

    tag = tag or name[0]

    layer = renpy.exports.default_layer(layer, tag)

    if layer not in renpy.display.scenelists.layers:
        report("Verwendet den Layer '%s', der nicht definiert ist.", layer)

    if tag not in image_prefixes:
        report(
            "Der Bild-Tag '%s' ist kein Präfix eines deklarierten Bildes und wurde vor dieser hide-Anweisung auch nicht in show verwendet.",
            tag,
        )


def check_with(node):
    if node.expr is None:
        return

    try_eval(
        "einer with-Anweisung oder -Klausel",
        node.expr,
        "Möglicherweise wurde eine Transition nicht deklariert oder falsch geschrieben?",
    )


def check_user(node):
    def error(msg):
        report("%s", msg)

    renpy.exports.push_error_handler(error)
    try:
        node.call("lint")
    finally:
        renpy.exports.pop_error_handler()

    try:
        node.get_next()
    except Exception as e:
        report("Die nächste Anweisung wurde nicht korrekt gemeldet: {!r}".format(e))


def quote_text(s):
    s = s.replace("\\", "\\\\")
    s = s.replace('"', '\\"')
    s = s.replace("\t", "\\t")
    s = s.replace("\n", "\\n")

    return '"' + s + '"'


def text_checks(s, menu_text=False):
    if (not menu_text) or renpy.config.use_menu_text_filter:
        if renpy.config.say_menu_text_filter is not None:
            s = renpy.config.say_menu_text_filter(s)

        for f in renpy.config.say_menu_text_filters:
            s = f(s)

    msg = renpy.text.extras.check_text_tags(s, check_unclosed=args.check_unclosed_tags)
    if msg:
        report("%s (in %s)", msg, quote_text(s))

    if "%" in s and renpy.config.old_substitutions:
        state = 0
        pos = 0
        fmt = ""
        while pos < len(s):
            c = s[pos]
            pos += 1

            # Nicht in einem Format.
            if state == 0:
                if c == "%":
                    state = 1
                    fmt = "%"

            # In einem Format.
            elif state == 1:
                fmt += c
                if c == "(":
                    state = 2
                elif c in "#0123456780- +hlL":
                    state = 1
                elif c in "diouxXeEfFgGcrs%":
                    state = 0
                else:
                    report("Unbekannter Formatcode '%s' (in %s)", fmt, quote_text(s))
                    state = 0

            # In einem Mapping-Schlüssel.
            elif state == 2:
                fmt += c
                if c == ")":
                    state = 1

        if state != 0:
            report("Unvollständiger Formatcode '%s' (in %s)", fmt, quote_text(s))


def check_say(node):
    if node.who:
        try:
            char = renpy.ast.eval_who(node.who)
        except Exception:
            report("'%s' im who-Teil einer say-Anweisung konnte nicht ausgewertet werden.", node.who)
            add("Möglicherweise wurde ein Charakter nicht definiert?")
            char = None
    else:
        char = None

    if node.with_:
        try_eval(
            "der with-Klausel einer say-Anweisung",
            node.with_,
            "Möglicherweise wurde eine Transition nicht deklariert oder falsch geschrieben?",
        )

    text_checks(node.what)

    if not node.who_fast:
        return

    if node.who is None:
        return

    if not isinstance(char, renpy.character.ADVCharacter):
        return

    if char.image_tag is None:
        return

    for attributes in (node.attributes, node.temporary_attributes):
        if attributes is None:
            continue

        name = (char.image_tag,) + attributes

        orig = name
        f = renpy.config.adjust_attributes.get(name[0], None) or renpy.config.adjust_attributes.get(None, None)
        if f is not None:
            name = f(name)

        if image_exists_imprecise(name):
            continue

        if image_exists_imprecise(("side",) + name):
            continue

        report("Kein Bild (%s) passend zu den Attributen der say-Anweisung gefunden.", " ".join(orig))


def check_menu(node):
    if node.with_:
        try_eval(
            "der with-Klausel einer menu-Anweisung",
            node.with_,
            "Möglicherweise wurde eine Transition nicht deklariert oder falsch geschrieben?",
        )

    if not [(l, c, b) for l, c, b in node.items if b]:
        report("Das Menü enthält keine wählbaren Optionen.")

    for l, c, b in node.items:
        if c:
            try_compile("in der if-Klausel eines Menüpunkts", c)

        text_checks(l, menu_text=True)


def check_jump(node):
    if node.expression:
        return

    if not renpy.game.script.has_label(node.target):
        report("Der Sprung (jump) zeigt auf ein nicht existierendes Label '%s'.", node.target)


def check_call(node):
    if node.expression:
        return

    if not renpy.game.script.has_label(node.label):
        report("Der Aufruf (call) zeigt auf ein nicht existierendes Label '%s'.", node.label)


def check_while(node):
    try_compile("in der Bedingung der while-Anweisung", node.condition)


def check_if(node):
    for condition, _block in node.entries:
        try_compile("in einer Bedingung der if-Anweisung", condition)


def check_define(node, kind):
    if node.store == "store.persistent" and kind == "define":
        report(
            "define sollte nicht mit einer persistenten Variable verwendet werden. Nutze stattdessen default persistent.%s = ...",
            node.varname,
        )
        return

    if node.store != "store":
        return

    if node.varname in renpy.config.lint_ignore_replaces:
        return

    if node.varname in python_builtins:
        report("'%s %s' überschreibt einen Python-Built-in-Namen, was Probleme verursachen kann.", kind, node.varname)

    if node.varname in renpy_builtins:
        report("'%s %s' überschreibt einen Ren'Py-Built-in-Namen, was Probleme verursachen kann.", kind, node.varname)


def check_redefined(node, kind):
    """
    Prüft, ob eine define- oder default-Anweisung bereits angelegt wurde.
    """
    if kind == "default":
        scanned = all_default_statements
    elif kind == "define":
        scanned = all_define_statements

        if not (node.operator == "=" and node.index is None):
            return
    else:
        return

    store_name = node.store
    if store_name.startswith("store."):
        store_name = store_name[6:]

    if store_name:
        full_name = "{}.{}".format(store_name, node.varname)
    else:
        full_name = node.varname

    if full_name in renpy.config.lint_ignore_redefine:
        return

    original_node = scanned.get(full_name)
    if original_node:
        report(
            "{} {} ist bereits definiert unter {}:{}".format(
                kind,
                full_name,
                original_node.filename,
                original_node.linenumber,
            )
        )
    scanned[full_name] = node


def check_style_property_displayable(name, property, d):
    if not d._duplicatable:
        check_displayable("{}, Eigenschaft {}".format(name, property), d)
        return

    renpy.style.init_inspect()

    def sort_short(l):
        l = list(l)
        l.sort(key=len)
        return l

    alts = sort_short(renpy.style.prefix_alts)

    for p in sort_short(renpy.style.affects.get(property, [])):
        for prefix in alts:
            rest = p[len(prefix) :]
            if rest in renpy.style.all_properties:
                args = d._args.copy(prefix=prefix)
                dd = d._duplicate(args)
                dd._unique()

                check_displayable("{}, Eigenschaft {}".format(name, prefix + property), dd)

                break


def check_style(name, s):
    for p in s.properties:
        for k, v in p.items():
            if k.endswith("font"):
                if isinstance(v, renpy.text.font.FontGroup):
                    for f in set(v.map.values()):
                        check_file(name, f, directory="fonts")
                elif v is None and k.endswith("emoji_font"):
                    pass
                elif v in renpy.config.font_name_map.keys():
                    check_file(name, renpy.config.font_name_map[v], directory="fonts")
                else:
                    check_file(name, v, directory="fonts")

            if isinstance(v, renpy.display.displayable.Displayable):
                check_style_property_displayable(name, k, v)


def check_parameters(kind, node_name, parameter_info):
    """
    `kind`
        Art des Elements für die Fehlermeldung („screen“, „label“, „function“, „ATL transform“ …).

    `node_name`
        Name des definierten Elements.

    `parameter_info`
        `ParameterInfo` oder None.
    """

    if parameter_info is None:
        return

    names = set(parameter_info.parameters)

    for cat, builtins_set in (("Python", python_builtins), ("Ren'Py", renpy_builtins)):
        rv = names & builtins_set

        if len(rv) == 1:
            name = rv.pop()
            report(
                "In {0} {1!r} überschreibt der Parameter {2!r} einen {3}-Built-in-Namen, was Probleme verursachen kann.".format(
                    kind, node_name, name, cat
                )
            )
            if "_" not in name:
                add("Das lässt sich beheben, indem du ihn '{}_' nennst.".format(name))
        elif rv:
            last = rv.pop()
            prettyprevious = ", ".join(repr(name) for name in rv)
            report(
                "In {0} {1!r} überschreiben die Parameter {2} und {3!r} {4}-Built-in-Namen, was Probleme verursachen kann.".format(
                    kind, node_name, prettyprevious, last, cat
                )
            )


def check_label(node):
    if args.reserved_parameters:
        check_parameters("label", node.name, node.parameters)

    def add_arg(n):
        if n is None:
            return

        if not hasattr(renpy.store, n):
            setattr(renpy.store, n, None)

    pi = node.parameters

    if pi is not None:
        for i in pi.parameters:
            add_arg(i)


def check_screen(node):
    if (node.screen.parameters is None) and renpy.config.lint_screens_without_parameters:
        report("Der Screen %s hat keine Parameterliste.", node.screen.name)
        add("Das lässt sich beheben, indem du 'screen %s():' schreibst.", node.screen.name)

    if args.reserved_parameters:
        check_parameters("screen", node.screen.name, node.screen.parameters)


def check_styles():
    for full_name, s in renpy.style.styles.items():
        name = "style." + full_name[0]
        for i in full_name[1:]:
            name += "[{!r}]".format(i)

        check_style("Style " + name, s)


def check_init(node):
    if not (-999 <= node.priority <= 999):
        report("Die init-Priorität ({}) liegt nicht im Bereich von -999 bis 999.".format(node.priority))


def check_transform(node):
    if args.reserved_parameters:
        check_parameters("ATL transform", node.varname, node.parameters)


def humanize(n):
    s = str(n)

    rv = []

    for i, c in enumerate(reversed(s)):
        if i and not (i % 3):
            rv.insert(0, ",")

        rv.insert(0, c)

    return "".join(rv)


def check_filename_encodings():
    """
    Prüft Dateien auf anzeigbare Unicode-/ASCII-Namen.
    """

    for _dirname, filename in renpy.loader.listdirfiles():
        try:
            filename.encode("ascii")
            continue
        except Exception:
            pass

        report("%s enthält Nicht-ASCII-Zeichen im Dateinamen.", filename)
        add("(ZIP-Distributionen können Dateinamen nur mit ASCII-Zeichen zuverlässig enthalten.)")


class Count(object):
    """
    Speichert Statistiken zu Blöcken, Wörtern und Zeichen.
    """

    def __init__(self):
        self.blocks = 0
        self.words = 0
        self.characters = 0

    def add(self, s):
        self.blocks += 1
        self.words += len(s.split())
        self.characters += len(s)

    def tuple(self):
        return (self.blocks, self.words, self.characters)


def common(n):
    """
    Gibt True zurück, wenn der Knoten im common-Verzeichnis liegt.
    """

    filename = n.filename.replace("\\", "/")

    return filename.startswith(("common/", "renpy/common/"))


def report_character_stats(charastats):
    """
    Liefert Statistikzeilen pro Charakter für die Standardsprache.
    """

    rv = [
        "",
        "Charakterstatistiken (für Standardsprache):",
    ]  # type: list[str|list[str]]

    bullets = []

    for char in sorted(charastats, key=lambda char: charastats[char].tuple(), reverse=True):
        count = charastats[char]
        bullets.append(
            " * "
            + char
            + " hat "
            + humanize(count.blocks)
            + (" Dialogblock " if count.blocks == 1 else " Dialogblöcke ")
            + "mit "
            + humanize(count.words)
            + " Wörtern und "
            + humanize(count.characters)
            + " Zeichen."
        )

    rv.append(bullets)

    return rv


def check_image_manipulators():
    problems = []

    for filename, linenumber, classname in renpy.display.im.ImageBase.obsolete_list:
        problems.append((filename, linenumber, "im.%s" % classname))

    if problems:
        problem_listing("Veraltete Image-Manipulatoren:", problems)


def check_unreachables(all_nodes):
    from renpy.ast import (
        get_reachable_nodes,
        Node,
        Label,
        Init,
        TranslateBlock,
        UserStatement,
        EarlyPython,
        Translate,
        TranslateSay,
        Return,
        EndTranslate,
        Testcase,
        RPY,
    )

    all_nodes = [node for node in all_nodes if not common(node)]

    unreachable = set[Node](all_nodes)
    weakly_reachable = set[Node]()
    to_check = []

    for node in all_nodes:
        if isinstance(node, Label):
            to_check.append(node)

        elif isinstance(node, (Init, TranslateBlock)):
            if node.block:
                to_check.append(node.block[0])
            weakly_reachable.add(node)

        elif isinstance(node, EarlyPython):
            weakly_reachable.add(node)

        elif isinstance(node, (Translate, TranslateSay)):
            if node.language is not None:
                weakly_reachable.add(node)

                if isinstance(node, Translate):
                    for n in node.block:
                        weakly_reachable.add(n)

        elif isinstance(node, (Return, EndTranslate)):
            weakly_reachable.add(node)

        elif isinstance(node, UserStatement):
            for name in node.reachable(False):
                if name is None:
                    continue

                if name is True:
                    weakly_reachable.add(node)
                    continue

                if isinstance(name, renpy.lexer.SubParse):
                    if name.block:
                        to_check.append(name.block[0])
                    continue

                target_node = renpy.game.script.lookup(name)

                if target_node is None:
                    continue

                if target_node in unreachable:
                    to_check.append(target_node)

        elif isinstance(node, Testcase):
            weakly_reachable.add(node)

        elif isinstance(node, RPY):
            weakly_reachable.add(node)

    reachable = get_reachable_nodes(to_check)

    unreachable -= set(reachable)
    unreachable -= weakly_reachable

    locations = sorted({(node.filename, node.linenumber) for node in unreachable})
    problems = [(filename, linenumber, "") for filename, linenumber in locations]
    problem_listing("Nicht erreichbare Anweisungen:", problems)


def check_orphan_translations(none_lang_identifiers, translation_identifiers):
    problems = []

    for ident, nodes in translation_identifiers.items():
        if ident not in none_lang_identifiers:
            for node in nodes:
                problems.append((node.filename, node.linenumber, "(ID {})".format(ident)))

    files = {filename for filename, _line, _message in problems}
    header = "Verwaiste Übersetzungen ({} {}):".format(len(files), "Datei" if len(files) == 1 else "Dateien")
    problem_listing(header, problems)


def check_python_warnings():
    """
    Meldet Python-Warnungen.
    """

    warnings = [w for value in renpy.python.compile_cache.warnings.values() for w in value]
    if not warnings:
        return

    print("\n\nPython-Warnungen:")

    warnings.sort()

    for _filename, _line, text in warnings:
        print("\n" + text, end="")


def lint():
    """
    Hauptfunktion für den Lint-Lauf über das Skript.
    """

    ap = renpy.arguments.ArgumentParser(
        description="Prüft das Skript auf Fehler und gibt Skriptstatistiken aus.", require_command=False
    )
    ap.add_argument("filename", nargs="?", action="store", help="Zieldatei für die Ausgabe.")

    ap.add_argument(
        "--error-code",
        action="store_true",
        help="Exit-Code 0 ohne Lint-Fehler, 1 bei Lint-Fehlern.",
    )

    ap.add_argument(
        "--no-orphan-tl",
        dest="orphan_tl",
        action="store_false",
        help="Wenn gesetzt, werden verwaiste Übersetzungen nicht gemeldet.",
    )
    ap.add_argument(
        "--reserved-parameters",
        action="store_true",
        help="Meldet reservierte Ren'Py- oder Python-Namen in Parametern.",
    )
    ap.add_argument(
        "--by-character",
        action="store_true",
        help="Gibt Blöcke, Wörter und Zeichen je Charakter aus.",
    )
    ap.add_argument("--check-unclosed-tags", action="store_true", help="Meldet nicht geschlossene Text-Tags.")

    ap.add_argument(
        "--all-problems",
        action="store_true",
        help="Gibt alle Probleme eines Typs aus statt nur die ersten Einträge.",
    )

    global args
    args = ap.parse_args()

    if args.filename:
        f = open(args.filename, "w", encoding="utf-8")
        sys.stdout = f

    renpy.game.lint = True

    print("\ufeff" + renpy.version + " Lint-Bericht, erstellt am: " + time.ctime())

    renpy.exports.execute_default_statement(True)
    renpy.exports.call_in_new_context("_start_store")

    global image_prefixes
    image_prefixes = {}

    for k in renpy.display.image.images:
        image_prefixes[k[0]] = True

    all_stmts = list(renpy.game.script.all_stmts)
    all_stmts.sort(key=lambda n: n.filename)

    counts = collections.defaultdict(Count)
    charastats = collections.defaultdict(Count)
    language = None

    menu_count = 0
    screen_count = 0
    image_count = 0

    global report_node

    none_language_ids = set()
    translated_ids = collections.defaultdict(list)

    for node in all_stmts:
        if isinstance(node, (renpy.ast.Show, renpy.ast.Scene)):
            precheck_show(node)

    for node in all_stmts:
        if common(node):
            continue

        report_node = node

        if isinstance(node, renpy.ast.Image):
            image_count += 1
            check_image(node)

        elif isinstance(node, renpy.ast.Show):
            check_show(node, False)

        elif isinstance(node, renpy.ast.Scene):
            check_show(node, True)

        elif isinstance(node, renpy.ast.Hide):
            check_hide(node)

        elif isinstance(node, renpy.ast.With):
            check_with(node)

        elif isinstance(node, renpy.ast.Say):
            check_say(node)

            if isinstance(node, renpy.ast.TranslateSay):
                if node.language is None:
                    none_language_ids.add(node.trans_id)
                else:
                    translated_ids[node.trans_id].append(node)
