.. _gui-advanced:

======================
Erweiterte GUI (GUI)
======================

Dieser Abschnitt enthält einige Details und Besonderheiten zur
erweiterten Nutzung der GUI.


Python-Funktionen
=================

Es gibt einige Python-Funktionen, die die GUI unterstützen.

.. include:: inc/gui

.. function:: gui.button_text_properties(kind=None, accent=False):

    Veralteter Alias für :func:`gui.text_properties`.

Mehr zu gui.rebuild
-------------------

Die Funktion ``gui.rebuild`` ist recht langsam und aktualisiert die
GUI so, dass sie den aktuellen Zustand von Ren'Py widerspiegelt. Dabei
geschieht Folgendes:

- Alle ``define``-Anweisungen, die Variablen im ``gui``-Namensraum
  definieren, werden erneut ausgeführt.
- Alle ``translate python``-Blöcke für die aktuelle Sprache werden
  erneut ausgeführt.
- Alle ``style``-Anweisungen werden erneut ausgeführt.
- Alle Styles im System werden neu aufgebaut.

Beachte, dass ``init python``-Blöcke bei ``gui.rebuild`` nicht erneut
ausgeführt werden. Insofern unterscheiden sich::

    define gui.text_size = persistent.text_size

und::

    init python:
        gui.text_size = persistent.text_size


.. _gui-default:

Die default-Anweisung, der gui-Namensraum und gui.rebuild
---------------------------------------------------------

Die ``default``-Anweisung hat eine veränderte Semantik, wenn sie auf
den ``gui``-Namensraum angewendet wird. Bei einer Variable im
``gui``-Namensraum läuft ``default`` verschränkt mit ``define``, und
``default``-Anweisungen werden beim Aufruf von :func:`gui.rebuild`
nicht erneut ausgeführt.

Das bedeutet bei folgendem Code::

    default gui.accent_color = "#c04040"
    define gui.hover_color = gui.accent_color

Beim ersten Start des Spiels wird die Akzentfarbe gesetzt und
anschließend die Hover-Farbe auf die Akzentfarbe (beide dienen dann
zum Setzen verschiedener Style-Farben).

Steht im Spielskript jedoch::

    $ gui.accent_color = "#4040c0"
    $ gui.rebuild()

führt Ren'Py nur das ``define`` erneut aus, setzt die Hover-Farbe also
auf die neue Akzentfarbe und aktualisiert die Styles. So lassen sich
Teile der GUI im Spielverlauf verändern.

Werden ``gui``-Variablen zur Laufzeit gesetzt, kann es nötig sein,
``gui.rebuild`` im Label ``after_load`` aufzurufen::

    label after_load:
        $ gui.rebuild()
        return

Das gilt nur für Variablen, die mit ``default`` gesetzt wurden. Alle
Variablen im ``gui``-Namensraum sollten mit ``default`` oder
``define`` gesetzt werden.


.. _gui-preferences:

GUI-Einstellungen (GUI Preferences)
===================================

Ren'Py unterstützt außerdem ein System für GUI-Einstellungen, bestehend
aus einer Funktion und zwei Aktionen.

.. include:: inc/gui_preference

Beispiel
--------

Das System für GUI-Einstellungen wird genutzt, indem beim Definieren
von Variablen :func:`gui.preference` mit dem Namen der Einstellung
und dem Standardwert aufgerufen wird. So lassen sich etwa Schriftart
und Schriftgröße festlegen::

    define gui.text_font = gui.preference("font", "DejaVuSans.ttf")
    define gui.text_size = gui.preference("size", 22)

Anschließend lassen sich die Aktionen :class:`gui.SetPreference` und
:class:`gui.TogglePreference` verwenden, um die Werte der
Einstellungen zu ändern. Hier sind einige Beispiele für den
Einstellungs-Screen::

    vbox:
        style_prefix "check"
        label _("Options")
        textbutton _("OpenDyslexic") action gui.TogglePreference("font", "OpenDyslexic-Regular.otf", "DejaVuSans.ttf")

    vbox:
        style_prefix "radio"
        label _("Text Size")
        textbutton _("Small") action gui.SetPreference("size", 20)
        textbutton _("Medium") action gui.SetPreference("size", 22)
        textbutton _("Big") action gui.SetPreference("size", 24)
