/*
 * Copyright 2004-2026 Tom Rothamel <pytom@bishoujo.us>
 *
 * Genehmigung wird hiermit kostenlos jeder Person erteilt, die eine Kopie
 * dieser Software und der zugehörigen Dokumentationsdateien (die „Software“)
 * erhält, um ohne Einschränkung mit der Software zu handeln, einschließlich
 * der Rechte zur Nutzung, zum Kopieren, Ändern, Zusammenführen, Veröffentlichen,
 * Verteilen, Unterlizenzieren und/oder Verkaufen von Kopien der Software,
 * vorbehaltlich der folgenden Bedingungen:
 *
 * Der obige Urheberrechtsvermerk und dieser Genehmigungsvermerk müssen in
 * allen Kopien oder wesentlichen Teilen der Software enthalten sein.
 *
 * DIE SOFTWARE WIRD „WIE BESEHEN“ BEREITGESTELLT, OHNE JEGLICHE AUSDRÜCKLICHE
 * ODER STILLSCHWEIGENDE GEWÄHRLEISTUNG, EINSCHLIESSLICH ABER NICHT BESCHRÄNKT
 * AUF DIE GEWÄHRLEISTUNG DER MARKTGÄNGIGKEIT, DER EIGNUNG FÜR EINEN
 * BESTIMMTEN ZWECK UND DER NICHTVERLETZUNG VON RECHTEN DRITTER. IN KEINEM
 * FALL HAFTEN DIE AUTOREN ODER URHEBERRECHTSINHABER FÜR ANSPRÜCHE, SCHÄDEN
 * ODER SONSTIGE HAFTUNG.
 */

from __future__ import division, absolute_import, with_statement, print_function, unicode_literals
from renpy.compat import PY2, basestring, bchr, bord, chr, open, pystr, range, round, str, tobytes, unicode  # *


import collections
import renpy
import os

# Zuordnung von Dateinamen auf Liste aus (Position, Ziel-Label)-Paaren.
missing = collections.defaultdict(list)


def report_missing(target, filename, loc):
    """
    Meldet, dass dem call-Statement ab `loc` in `filename` eine
    `from`-Klausel fehlt.
    """

    loc = (filename, loc[1])
    missing[filename].append((loc, target))


# Labels, die während eines add_from-Laufs neu erzeugt wurden.
new_labels = set()


def generate_label(target):
    """
    Erzeugt ein sinnvolles, eindeutiges Label für einen Aufruf von `target`.
    """

    target = target.replace(".", "_")

    n = 0

    while True:
        if n:
            label = "_call_{}_{}".format(target, n)
        else:
            label = "_call_{}".format(target)

        if not renpy.exports.has_label(label) and not (label in new_labels):
            break

        n += 1

    new_labels.add(label)
    return label


def process_file(fn):
    """
    Ergänzt fehlende `from`-Klauseln in `fn`.
    """

    if not os.path.exists(fn):
        return

    renpy.scriptedit.ensure_loaded(fn)

    edits = missing[fn]
    edits.sort()

    with open(fn, "r", encoding="utf-8") as f:
        data = f.read()

    # Bereits verarbeiteter Teil der Eingabedatei.
    consumed = 0

    # Ausgabepuffer.
    output = ""

    for loc, target in edits:
        if loc not in renpy.scriptedit.lines:
            continue

        end = renpy.scriptedit.lines[loc].end

        output += data[consumed:end]
        consumed = end

        output += " from {}".format(generate_label(target))

    output += data[consumed:]

    with open(fn + ".new", "w", encoding="utf-8") as f:
        f.write(output)

    try:
        os.unlink(fn + ".bak")
    except Exception:
        pass

    os.rename(fn, fn + ".bak")
    os.rename(fn + ".new", fn)


def clear():
    """
    Leert die Liste fehlender `from`-Klauseln.
    """

    missing.clear()


def add_from():
    renpy.arguments.takes_no_arguments("Adds from clauses to call statements that are missing them.")

    for fn in missing:
        if fn.startswith(renpy.config.gamedir):
            process_file(fn)

    return False


renpy.arguments.register_command("add_from", add_from)
