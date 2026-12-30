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

# Diese Datei enthält Hilfsfunktionen zum Debuggen von Speicherlecks. Sie werden
# nicht standardmäßig aufgerufen, können aber bei Problemen genutzt werden.

from __future__ import division, absolute_import, with_statement, print_function, unicode_literals
from renpy.compat import PY2, basestring, bchr, bord, chr, open, pystr, range, round, str, tobytes, unicode  # *


import time
import weakref
import types
import sys
import collections
import gc
import inspect

import renpy

memory_log = renpy.log.open("memory")

# Namen, die als konstante Container gelten und beim Profiling übersprungen werden können.
constant_containers = {
    "renpy.game.script",
    "renpy.display.image.images",
    "renpy.display.image.image_attributes",
    "renpy.python.compile_cache",
    "renpy.python.store_dicts",
    "renpy.python.store_modules",
    "renpy.pyanalysis.ccache",
    "renpy.gl2.live2d.common_cache",
    "renpy.sl2.slast.scache",
    "renpy.sl2.slast.ccache",
    "renpy.sl2.slparser.all_statements",
    "renpy.screenlang.all_statements",
    "renpy.display.screen.screens_at_sort",
    "renpy.display.screen.screens",
    "renpy.display.screen.screens_by_name",
}


def print_garbage(gen):
    """
    Gibt die verbliebenen Objekte (Garbage) nach einer Garbage-Collection-Generation aus.
    """

    print()
    print("Garbage nach Sammlung von Generation {}:".format(gen))

    for i in gc.garbage:
        prefix = ""
        suffix = ""

        if hasattr(i, "cell_contents"):
            i = i.cell_contents
            prefix = "Zelle: "

        try:
            suffix = " (" + inspect.getfile(i) + ")"
        except Exception:
            pass

        print(" -", prefix + repr(i)[:160] + suffix)


def write(s):
    sys.stdout.write(s + "\n")
    memory_log.write("%s", s)


def cycle_finder(o, name):
    o_repr_cache = {}
    paths = {}

    edges = set()

    def visit(old_ido, o, path):
        ido = id(o)

        if old_ido is not None:
            edges.add((old_ido, ido, path))

        if ido in o_repr_cache:
            return

        paths[ido] = path

        if isinstance(o, (int, float, type(None), types.ModuleType, type)):
            o_repr = repr(o)

        elif isinstance(o, str):
            if len(o) <= 80:
                o_repr = repr(o)
            else:
                o_repr = repr(o[:40] + "..." + o[-40:])

        elif isinstance(o, bytes):
            if len(o) <= 80:
                o_repr = repr(o)
            else:
                o_repr = repr(o[:40] + b"..." + o[-40:])

        elif isinstance(o, (tuple, list)):
            o_repr = "<" + o.__class__.__name__ + ">"

        elif isinstance(o, dict):
            o_repr = "<" + o.__class__.__name__ + ">"

        elif isinstance(o, types.MethodType):
            o_repr = "<Methode {0}.{1}>".format(o.__self__.__class__.__name__, o.__name__)

        elif isinstance(o, object):
            o_repr = "<{0}>".format(type(o).__name__)

        else:
            o_repr = "UNGÜLTIGER TYP <{0}>".format(type(o).__name__)

        o_repr_cache[ido] = o_repr

        if isinstance(o, (tuple, list)):
            for i, oo in enumerate(o):
                visit(ido, oo, "{0}[{1!r}]".format(path, i))

        if isinstance(o, dict):
            for k, v in o.items():
                visit(ido, v, "{0}[{1!r}]".format(path, k))

        elif isinstance(o, types.MethodType):
            visit(ido, o.__self__, path + ".im_self")

        else:
            try:
                reduction = o.__reduce_ex__(2)  # type: ignore
            except Exception:
                reduction = []

            # Liefert ein Element aus der Reduktion oder den Fallback-Wert.
            def get(idx, default):
                if idx < len(reduction) and reduction[idx] is not None:
                    return reduction[idx]
                else:
                    return default

            state = get(2, {})
            if isinstance(state, dict):
                for k, v in state.items():
                    visit(ido, v, path + "." + k)
            else:
                visit(ido, state, path + ".__getstate__()")

            for i, oo in enumerate(get(3, [])):  # type: ignore
                visit(ido, oo, "{0}[{1}]".format(path, i))

            for i in get(4, []):  # type: ignore
                if len(i) != 2:
                    continue

                k, v = i

                visit(ido, v, "{0}[{1!r}]".format(path, k))

    visit(None, o, name)

    while True:
        left = set(i[0] for i in edges)
        right = set(i[1] for i in edges)

        leaves = right - left
        roots = left - right

        if (not leaves) and (not roots):
            break

        edges = set(i for i in edges if (i[1] not in leaves) if (i[0] not in roots))

    while edges:
        print()
        print("Zyklus:")

        edge = list(edges)[0]

        while edge in edges:
            edges.remove(edge)
            print("  ", edge)
            print(" -", edge[2], "=", o_repr_cache[edge[1]])

            relevant = [i for i in edges if i[0] == edge[1]]
            if not relevant:
                break

            edge = relevant[0]


def walk_memory(roots, seen=None):
    """
    Durchläuft den Speicher per Breitensuche und ordnet erreichbare Objekte
    möglichst genau den Einträgen in `roots` zu.

    `roots`
        Liste von `(Name, Objekt)`-Tupeln.

    Gibt ein Dict `(Name -> Bytes)` sowie ein Dict `(id(obj) -> Name)` zurück.
    """

    if seen is None:
        seen = {}

    worklist = collections.deque()
    size = collections.defaultdict(int)

    for name, o in roots:
        id_o = id(o)

        if id_o in seen:
            continue

        seen[id_o] = name
        worklist.append((name, o))

    getsizeof = sys.getsizeof
    get_referents = gc.get_referents
    worklist_append = worklist.append

    ignore_types = (types.ModuleType, type, types.FunctionType)

    while worklist:
        name, o = worklist.popleft()

        if isinstance(o, ignore_types):
            continue

        size[name] += getsizeof(o)

        for v in get_referents(o):
            id_v = id(v)

            if id_v in seen:
                continue

            seen[id_v] = name
            worklist_append((name, v))

    return size, seen


def profile_memory_common(packages=["renpy", "store"], skip_constants=False):
    """
    Profiliert Objekt-, Surface- und Texturspeicher in den Paketen `renpy`
    und `store`.

    Gibt `(Größen-Dict, Seen-Dict)` zurück.
    """

    roots = []

    for mod_name, mod in sorted(sys.modules.items()):
        if mod is None:
            continue

        for p in packages:
            if mod_name.startswith(p):
                break
        else:
            continue

        if not (mod_name.startswith("renpy") or mod_name.startswith("store")):
            continue

        if mod_name.startswith("renpy.store"):
            continue

        for name, o in mod.__dict__.items():
            name = mod_name + "." + name

            if skip_constants and name in constant_containers:
                continue

            roots.append((name, o))

    return walk_memory(roots)


def profile_memory(fraction=1.0, minimum=0, skip_constants=False):
    """
    :doc: memory

    Profiliert den Speicherverbrauch von Ren'Py und dem Spiel (Objekte,
    Surfaces, Texturen) und schreibt die Auswertung nach `memory.txt` sowie
    auf stdout.

    Die Zuordnung erfolgt über Namen im Store und in der Ren'Py-Implementierung.

    `fraction`
        Anteil des Gesamtspeicherverbrauchs, der angezeigt wird (1.0 = alles,
        0.9 = obere 90 %).

    `minimum`
        Mindestgröße in Bytes, ab der ein Eintrag ausgegeben wird.

    `skip_constants`
        Wenn True, werden große, nach dem Start als konstant gedachte
        Container übersprungen.

    Da der gesamte Speicher gescannt wird, kann der Aufruf lange dauern.
    """

    write("=" * 78)
    write("")
    write("Speicherprofil am " + time.ctime() + ":")
    write("")

    usage = [(v, k) for (k, v) in profile_memory_common(skip_constants=skip_constants)[0].items()]
    usage.sort()

    total = sum(i[0] for i in usage)
    remaining = total

    for size, name in usage:
        if (remaining - size) < total * fraction:
            if size > minimum:
                write("{:13,d} {}".format(size, name))

        remaining -= size

    write("-" * 13)
    write("{:13,d} Gesamtspeicherverbrauch für Objekte, Surfaces und Texturen (in Bytes).".format(total))
    write("")


old_usage = {}
old_total = 0


def diff_memory(update=True, skip_constants=False):
    """
    :doc: memory

    Vergleicht den Speicherverbrauch (Objekte, Surfaces, Texturen) mit dem
    letzten Aufruf (sofern `update=True` war) und schreibt die Differenz nach
    `memory.txt` sowie auf stdout.

    `skip_constants`
        Wenn True, werden große, nach dem Start als konstant gedachte
        Container übersprungen.

    Da der gesamte Speicher gescannt wird, kann der Aufruf lange dauern.
    """

    global old_usage
    global old_total

    write("=" * 78)
    write("")
    write("Speicherdifferenz am " + time.ctime() + ":")
    write("")

    usage = profile_memory_common(skip_constants=skip_constants)[0]
    total = sum(usage.values())

    diff = []

    for k, v in usage.items():
        diff.append((v - old_usage.get(k, 0), k))

    diff.sort()

    for change, name in diff:
        if name == "renpy.memory.old_usage":
            continue

        if change:
            write("{:+14,d} {:13,d} {}".format(change, usage[name], name))

    write("-" * 14 + " " + "-" * 13)
    write("{:+14,d} {:13,d} {}".format(total - old_total, total, "Gesamtspeicherverbrauch (in Bytes)."))
    write("")

    if update:
        old_usage = usage
        old_total = total


def profile_rollback():
    """
    :doc: memory

    Profiliert den Speicherverbrauch des Rollback-Systems (Store-Variablen
    sowie interne Rollback-Strukturen) und schreibt das Ergebnis nach
    `memory.txt` und stdout.
    """

    write("=" * 78)
    write("")
    write("Rollback-Profil am " + time.ctime() + ":")
    write("")

    seen = profile_memory_common(["store", "renpy.display"])[1]
    new_seen = {}

    log = list(renpy.game.log.log)
    log.reverse()

    roots = []

    for rb in log:
        for store_name, store in rb.stores.items():
            for var_name, o in store.items():
                name = store_name + "." + var_name
                id_o = id(o)

                if (id_o not in seen) and (id_o not in new_seen):
                    new_seen[id_o] = name

                roots.append((name, o))

        for o, roll in rb.objects:
            id_o = id(o)

            name = "<unbekannt>"
            name = new_seen.get(id_o, name)
            name = seen.get(id_o, name)

            roots.append((name, roll))

        roots.append(("<Szenenlisten>", rb.context.scene_lists))
        roots.append(("<Kontext>", rb.context))

    sizes = walk_memory(roots, seen)[0]

    usage = [(v, k) for (k, v) in sizes.items()]
    usage.sort()

    write("Bytes gesamt".rjust(13) + " " + "Je Rollback".rjust(13))
    write("-" * 13 + " " + "-" * 13 + " " + "-" * 50)

    for size, name in usage:
        if name.startswith("renpy"):
            continue

        if size:
            write("{:13,d} {:13,d} {}".format(size, size // len(log), name))

    write("")
    write("{} Rollback-Objekte vorhanden.".format(len(log)))
    write("")


def find_parents(cls):
    """
    Sucht die Eltern-/Referenzketten aller Objekte des Typs `cls`.
    """

    if gc.garbage:
        del gc.garbage[:]

    objs = gc.get_objects()

    def print_path(o, objs):
        prefix = ""

        seen = set()
        queue = []
        objects = []

        last = None

        for _i in range(30):
            objects.append(o)
            last = o

            print(prefix + "%x" % id(o), "(%d Referenzen)" % len(gc.get_referrers(o)), type(o), end=" ")

            try:
                if isinstance(o, dict) and "__name__" in o:
                    print("mit Namen", o["__name__"])
                else:
                    print(repr(o))
            except Exception:
                print("Ungültiges repr.")

            found = False

            if isinstance(o, types.ModuleType):
                if not queue:
                    break

                o, prefix = queue.pop()
                continue

            if isinstance(o, weakref.WeakKeyDictionary):
                for k, v in o.items():
                    if v is objects[-4]:
                        k = k()
                        seen.add(id(k))
                        queue.append((k, prefix + " (Schlüssel) "))

            for i in gc.get_referrers(o):
                if i is objs or i is objects:
                    continue

                if id(i) in seen:
                    continue

                if isinstance(i, types.FrameType):
                    continue

                seen.add(id(i))
                queue.append((i, prefix + "  "))
                found = True
                break

            if not queue:
                break

            if not found:
                print("<kein Elternobjekt, entferne aus Stack>")

            o, prefix = queue.pop()

        for i in gc.get_referrers(last):
            print(prefix + "<- %x" % id(i), type(i))

        del objects[:]

    for o in objs:
        if isinstance(o, cls):
            print()
            print("===================================================")
            print()

            print_path(o, objs)

    del objs[:]
