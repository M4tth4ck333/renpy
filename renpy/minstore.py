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

from typing import Callable, Any, Self, Literal, cast, overload, final, override


xrange = range

unicode = str

python_list = _list = list
python_dict = _dict = dict
python_object = _object = object  # type: ignore
python_set = _set = set

_type = type

from renpy.revertable import RevertableList as __renpy__list__

list = __renpy__list__

from renpy.revertable import RevertableDict as __renpy__dict__

dict = __renpy__dict__

from renpy.revertable import RevertableDefaultDict as __renpy_defaultdict__

defaultdict = __renpy_defaultdict__

from renpy.revertable import RevertableSet as __renpy__set__

set = __renpy__set__
Set = __renpy__set__

from renpy.revertable import RevertableObject as object

from renpy.revertable import revertable_range as range
from renpy.revertable import revertable_sorted as sorted

from renpy.revertable import MultiRevertable

import renpy.ui as ui

from renpy.python import store_eval as eval

from renpy.display.core import absolute
from renpy.atl import position

import renpy

globals()["renpy"] = _renpy_exports = renpy.exports


_print = print


def print(*args, **kwargs):
    """
    :undocumented:

    Variante von `print`, die am Beginn der nächsten Anweisung einen Checkpoint
    erzwingt, damit nicht über sie hinweg zurückgerollt (rollback) werden kann.
    """

    renpy.game.context().force_checkpoint = True  # type: ignore
    _print(*args, **kwargs)


def _(s):
    """
    :undocumented: Direkt in der .rst dokumentiert.

    Markiert eine Zeichenkette als übersetzbar und gibt sie sofort zurück.
    Die Übersetzung erfolgt beim Anzeigen über ein Text-Displayable.
    """

    return s


from renpy.translation import translate_string as __
from renpy.substitutions import ___


def _p(s):
    '''
    :doc: underscore_p
    :name: _p

    Formatiert eine Zeichenkette neu und markiert sie als übersetzbar. Die
    Übersetzung erfolgt beim Anzeigen über ein Text-Displayable. Gedacht für
    mehrzeilige Texte wie::

        define gui.about = _p("""
            Diese beiden Zeilen werden zu einer
            langen Zeile verbunden.

            Diese Zeile bleibt getrennt.
            """)

    Zeilen werden geteilt und am Anfang/Ende getrimmt; nachgestellte Leerzeilen
    entfallen. Leerzeilen im Text trennen Absätze. Der Tag `{p}` bricht die
    Zeile um, fügt aber keinen zusätzlichen Absatzabstand ein.

    In Übersetzungen nutzbar als::

        old "Diese beiden Zeilen werden zu einer langen Zeile verbunden.\\n\\nDiese Zeile bleibt getrennt."
        new _p("""
            Diese beiden Zeilen werden zu einer langen Zeile verbunden. Bork bork bork.

            Diese Zeile bleibt getrennt. Bork bork bork.
            """)
    '''

    import re

    lines = [i.strip() for i in s.split("\n")]

    if lines and not lines[0]:
        lines.pop(0)

    if lines and not lines[-1]:
        lines.pop()

    rv = ""
    para = []

    for l in lines:
        if not l:
            rv += " ".join(para) + "\n\n"
            para = []
        elif re.search(r"\{p[^}]*\}$", l):
            para.append(l)
            rv += " ".join(para)
            para = []
        else:
            para.append(l)

    rv += " ".join(para)
    return rv


def input(*args, **kwargs):
    """
    :undocumented:
    """

    raise Exception(
        "Die Python-Funktionen input und raw_input funktionieren in Ren'Py nicht. Bitte stattdessen renpy.input verwenden."
    )


raw_input = input


__all__ = [
    "PY2",
    "Set",
    "_",
    "__",
    "__renpy__dict__",
    "__renpy__list__",
    "__renpy__set__",
    "_dict",
    "_list",
    "_object",
    "_p",
    "_print",
    "_set",
    "_type",
    "absolute",
    "basestring",
    "bchr",
    "bord",
    "dict",
    "eval",
    "input",
    "list",
    "object",
    "open",
    "position",
    "print",
    "python_dict",
    "python_list",
    "python_object",
    "python_set",
    "range",
    "raw_input",
    "set",
    "sorted",
    "str",
    "tobytes",
    "ui",
    "unicode",
]
