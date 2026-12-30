from __future__ import print_function, unicode_literals

import collections
import hashlib
import inspect
import io
import keyword
import os
import pprint
import re
import shutil
import sqlite3
import textwrap

import renpy.sl2

try:
    import builtins
except ImportError:
    import __builtin__ as builtins

DB_PATH = "docs.sqlite3"

# Eine Liste von Aktionsnamen. Wird beim Ausführen aktualisiert.
actions = set()


# Zusätzliche Schlüsselwörter in der Ren'Py-Skriptsprache.
SCRIPT_KEYWORDS = """\
$
as
at
behind
expression
onlayer
zorder
strings
take
nointeract
elif
old
new
"""

# ATL-Schlüsselwörter.
ATL_KEYWORDS = """\
repeat
block
contains
parallel
choice
on
time
function
event
animation
inherit
clockwise
counterclockwise
circles
knot
warp
"""

# SL2-Schlüsselwörter (keine Statements).
SL2_KEYWORDS = """\
tag
has
index
"""

# LayerImage-Schlüsselwörter.
LI_KEYWORDS = """\
layeredimage
attribute
group
always
"""


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


class DocHashDB:
    """Schlanke SQLite-Ablage für Hashes generierter Doku- und Keyword-Dateien."""

    def __init__(self, db_path=DB_PATH):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def init_schema(self):
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS doc_artifacts (
                    path TEXT PRIMARY KEY,
                    kind TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def record(self, path, kind, digest):
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO doc_artifacts (path, kind, sha256)
                VALUES (?, ?, ?)
                ON CONFLICT(path) DO UPDATE SET
                    kind = excluded.kind,
                    sha256 = excluded.sha256,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (path, kind, digest),
            )

    def close(self):
        self.conn.close()


def script_keywords():
    tries = [renpy.parser.statements]
    rv = set()

    while tries:
        trie = tries.pop(0)
        for k, v in trie.words.items():
            rv.add(k)
            tries.append(v)

    rv.discard("layer")
    return rv


def sl2_keywords():
    rv = set()

    for i in sorted(renpy.sl2.slparser.statements):
        if i.startswith("_"):
            continue
        rv.add(i)

    rv.discard("icon")
    rv.discard("iconbutton")
    return rv


def sl2_regexps():
    rv = []
    groups = collections.defaultdict(set)
    has_style = {}

    for k, v in renpy.sl2.slparser.properties.items():
        prefix, style = k
        has_style[prefix] = style

        if prefix == "icon_":
            continue

        props = tuple(sorted(v))
        groups[props, style].add(prefix)

    style_part2 = "(?:" + "|".join(sorted(renpy.sl2.slparser.STYLE_PREFIXES)) + ")"

    items = list(groups.items())
    items.sort(key=lambda a: (tuple(sorted(a[1])), a[0][1]))

    for k, prefixes in items:
        names, style = k
        part1 = "(?:" + "|".join(sorted(prefixes)) + ")" if len(prefixes) > 1 else next(iter(prefixes))
        part2 = style_part2 if style else ""
        part3 = "(?:" + "|".join(sorted(names)) + ")"
        rv.append(part1 + part2 + part3)

    return rv


def expanded_sl2_properties():
    rv = set()

    for k, v in renpy.sl2.slparser.properties.items():
        prefix, style = k
        if prefix == "icon_":
            continue

        style_prefixes = renpy.sl2.slparser.STYLE_PREFIXES if style else [""]
        for i in style_prefixes:
            for j in v:
                rv.add(prefix + i + j)

    return sorted(rv)


def style_property_regex():
    style_properties = set(renpy.style.all_properties)
    return "(?:" + "|".join(sorted(style_properties)) + ")"


def atl_property_regex():
    return "(?:" + "|".join(sorted(renpy.atl.PROPERTIES)) + ")"


def write_keywords(srcdir="source", db_path=DB_PATH):
    outf = os.path.join(srcdir, "keywords.py")

    kwlist = set(keyword.kwlist)
    kwlist |= script_keywords()
    kwlist |= sl2_keywords()
    kwlist |= set(ATL_KEYWORDS.split())
    kwlist |= set(SCRIPT_KEYWORDS.split())
    kwlist |= set(SL2_KEYWORDS.split())
    kwlist |= set(LI_KEYWORDS.split())

    kwlist = sorted(kwlist)

    keyword_regex = [re.escape(i) for i in kwlist]
    properties = [i for i in expanded_sl2_properties() if i not in kwlist]

    content = (
        "keywords = %s\n" % pprint.pformat(kwlist)
        + "keyword_regex = %s\n" % pprint.pformat(keyword_regex)
        + "keyword_regex = '|'.join(keyword_regex)\n"
        + "properties = %s\n" % pprint.pformat(properties)
        + "property_regexes = %s\n" % pprint.pformat(sl2_regexps())
        + "style_property_regex = %s\n" % pprint.pformat(style_property_regex())
        + "atl_property_regex = %s\n" % pprint.pformat(atl_property_regex())
    )

    with open(outf, "w") as f:
        f.write(content)

    tutorial_dest = os.path.join(srcdir, "../../tutorial/game/keywords.py")
    shutil.copy(outf, tutorial_dest)

    db = DocHashDB(db_path)
    db.init_schema()
    try:
        digest = sha256_text(content)
        db.record(outf, "keywords", digest)
        db.record(tutorial_dest, "keywords_copy", digest)
    finally:
        db.close()


# Puffer und Deduplizierung (für IPython3-Wiederholungen per reset_state() leerbar).
line_buffer = collections.defaultdict(list)
documented = collections.defaultdict(list)
documented_list = []
name_kind = collections.defaultdict(str)


def reset_state():
    actions.clear()
    line_buffer.clear()
    documented.clear()
    documented_list.clear()
    name_kind.clear()


def getdoc(o):
    doc = getattr(o, "__doc__", None)
    if not doc:
        return None
    return inspect.cleandoc(doc)


objinidoc = getdoc(object.__init__)


def scan(name, o, prefix="", inclass=False):
    if inspect.isclass(o):
        if issubclass(o, renpy.store.Action):
            doc_type = "action"
        elif issubclass(o, (renpy.store.BarValue, renpy.store.InputValue)):
            doc_type = "function"
        else:
            doc_type = "class"
    elif inclass:
        doc_type = "method"
    else:
        doc_type = "function"

    section = None
    args = None

    doc = getdoc(o)
    if not doc:
        return

    if doc[0] == " ":
        print("Bad docstring for ", name, repr(doc))

    if re.match(r"[\w\.]+\(", doc):
        sig, _, doc = doc.partition("\n\n")
        doc = textwrap.dedent(doc)
        if "(" in sig:
            args = "(" + sig.partition("(")[2]

    lines = []
    for l in doc.split("\n"):
        m = re.match(r":doc: *(\w+) *(\w+)?", l)
        if m:
            section = m.group(1)
            if m.group(2):
                doc_type = m.group(2)
            continue

        m = re.match(r":args: *(.*)", l)
        if m:
            args = m.group(1)
            continue

        m = re.match(r":name: *(\S+)", l)
        if m:
            if name != m.group(1):
                return
            continue

        lines.append(l)

    if section is None:
        return

    if args is None:
        if inspect.isclass(o):
            init = getattr(o, "__init__", None)
            if not init:
                return

            init_doc = getdoc(init)
            if init_doc and re.match(r"[\w\.]+\(", init_doc):
                sig, _, init_doc = init_doc.partition("\n\n")
                init_doc = textwrap.dedent(init_doc)
                if "(" in sig:
                    args = "(" + sig.partition("(")[2]

            if init_doc and (init_doc != objinidoc):
                lines.append("")
                lines.extend(init_doc.split("\n"))

            if init != object.__init__:
                try:
                    args = inspect.signature(init)
                except Exception:
                    args = None
        elif inspect.isfunction(o) or inspect.ismethod(o):
            args = inspect.signature(o)
        else:
            print("Warning: %s has section but not args." % name)
            return

        if args is not None:
            if args.parameters and next(iter(args.parameters)) == "self":
                pars = iter(args.parameters.values())
                next(pars)
                args = args.replace(parameters=pars)
            args = str(args)
        else:
            args = "()"

    if doc_type == "action":
        actions.add(name)
        doc_type = "function"

    lb = line_buffer[section]
    lb.append(prefix + ".. %s:: %s%s" % (doc_type, name, args))
    for l in lines:
        lb.append(prefix + "    " + l)
    lb.append(prefix + "")

    if inspect.isclass(o):
        if name not in ["Matrix", "OffsetMatrix", "RotateMatrix", "ScaleMatrix"]:
            for i in dir(o):
                scan(i, getattr(o, i), prefix + "    ", inclass=True)

    if name == "identity":
        raise Exception("identity")

    documented_list.append(o)
    documented[id(o)].append(name)


def scan_section(name, o):
    for n in dir(o):
        scan(name + n, getattr(o, n))


def write_line_buffer(incdir="source/inc", db_path=DB_PATH):
    db = DocHashDB(db_path)
    db.init_schema()
    try:
        for k, v in line_buffer.items():
            f = io.StringIO()
            print(".. Automatically generated file - do not modify.", file=f)
            print("", file=f)
            for l in v:
                print(l, file=f)

            s = f.getvalue()
            digest = sha256_text(s)
            fname = os.path.join(incdir, k)

            if os.path.exists(fname):
                with open(fname) as existing:
                    if existing.read() == s:
                        print("Retaining", k)
                        db.record(fname, "inc", digest)
                        continue

            print("Generating", k)
            with open(fname, "w") as out:
                out.write(s)
            db.record(fname, "inc", digest)
    finally:
        db.close()


def scan_docs(srcdir="source", incdir="source/inc"):
    def scan_file(fn):
        with open(fn) as f:
            for l in f:
                m = re.search(r"\.\. (\w+):: ([.\w+]+)", l)
                if m:
                    name_kind[m.group(2)] = m.group(1)

    for i in os.listdir(srcdir):
        if i.endswith(".rst"):
            scan_file(os.path.join(srcdir, i))

    for i in os.listdir(incdir):
        scan_file(os.path.join(incdir, i))


def format_name(name):
    if name_kind[name] == "function":
        return ":func:`{}`".format(name)
    if name_kind[name] == "class":
        return ":class:`{}`".format(name)
    if name_kind[name] == "var":
        return ":var:`{}`".format(name)
    return name


def write_reserved(module, dest, ignore_builtins):
    with open(dest, "w") as f:
        for i in sorted(dir(module)):
            if i == "doc" or i.startswith("_"):
                continue
            if ignore_builtins and hasattr(builtins, i):
                continue
            f.write("* " + format_name(i) + "\n")


def write_pure_const(incdir="source/inc"):
    def write_set(f, s):
        for i in sorted(s):
            f.write("* " + format_name(i) + "\n")

    pure = renpy.pyanalysis.pure_functions  # @UndefinedVariable
    constants = renpy.pyanalysis.constants - pure  # @UndefinedVariable

    with open(os.path.join(incdir, "pure_vars"), "w") as f:
        write_set(f, pure)

    with open(os.path.join(incdir, "const_vars"), "w") as f:
        write_set(f, constants)


def write_easings(ns, incdir="source/inc"):
    with open(os.path.join(incdir, "easings"), "w") as f:
        f.write(".. csv-table::\n")
        f.write('    :header: "Ren\'Py Name", "easings.net Name"\n')
        f.write("\n")

        for name in sorted(dir(ns)):
            if not name.startswith("ease") or "_" not in name:
                continue
            stdname = name.replace("ease_", "easeInOut_").replace("easein_", "easeOut_").replace("easeout_", "easeIn_")
            f.write('    "{}", "{}"\n'.format(name, stdname))


def tq_script(name, srcdir="source"):
    with open(os.path.join(srcdir, "../../the_question/game", name), "r") as f:
        lines = [("    " + i).rstrip() for i in f.readlines()]
        return "\n".join(lines)


def write_tq(srcdir="source"):
    script = tq_script("script.rpy", srcdir=srcdir)
    options = tq_script("options.rpy", srcdir=srcdir)

    with open(os.path.join(srcdir, "thequestion.txt"), "r") as f:
        template = f.read()

    with open(os.path.join(srcdir, "thequestion.rst"), "w") as f:
        f.write(template.format(script=script, options=options))


def check_dups(raise_exit=True):
    duplicates = False
    for v in documented.values():
        if len(v) >= 2:
            duplicates = True
            print(" and ".join(v), "are duplicate.")

    if duplicates and raise_exit:
        raise SystemExit(1)
    return duplicates
