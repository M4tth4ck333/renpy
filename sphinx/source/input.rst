===========
Texteingabe
===========

Mit gewissen Einschränkungen kann Ren'Py den Nutzer auffordern, eine
kurze Textmenge einzugeben. Diese Abfrage erfolgt über die Funktion
:func:`renpy.input`, die den eingegebenen Text zurückgibt, sodass er
in einer Variable gespeichert oder anderweitig verarbeitet werden
kann.

Die Funktion ``renpy.input`` ist wie folgt definiert:

.. include:: inc/input

Spiele, die ``renpy.input`` nutzen, wollen das Ergebnis oft mit
Standardfunktionen zur String-Manipulation in Python weiterverarbeiten.
Das folgende Beispiel fragt den Spieler nach seinem Namen und entfernt
führende sowie nachfolgende Leerzeichen. Ist der Name leer, wird er
durch einen Standardnamen ersetzt und schließlich angezeigt::

    define pov = Character("[povname]")

    python:
        povname = renpy.input("What is your name?", length=32)
        povname = povname.strip()

        if not povname:
             povname = "Pat Smith"

    pov "My name is [povname]!"

Hier ist die Eingabelänge auf 32 Zeichen begrenzt. Es ist wichtig,
das Spiel mit langen Namen zu testen, um sicherzustellen, dass sie das
Textlayout nicht sprengen. Gleichzeitig können zu kurze Felder Nutzer
daran hindern, ihren gewünschten Namen einzugeben.

.. _input-methods:

Eingabemethoden (Input Methods)
===============================

Liefert ein Eingabemethoden-Editor (IME) Kompositionstext, zeichnet
Ren'Py ihn innerhalb des Input-Displayables. Auf Plattformen, auf
denen SDL Kandidaten-Events liefert, zeichnet Ren'Py außerdem die
Kandidatenliste selbst, statt sich auf das Kandidatenfenster des
Betriebssystems zu verlassen. Dadurch bleiben die Kandidaten auch im
Vollbildmodus sichtbar.

Kandidaten-Events werden unter Windows unterstützt. Die Linux-Backends
IBus und Fcitx von SDL liefern derzeit keine Kandidaten-Events und
unterdrücken das native Kandidatenfenster nicht, weshalb diese
Backends weiterhin die Systemoberfläche für Kandidaten nutzen. Das
Setzen von ``SDL_IME_IMPLEMENTED_UI`` aktiviert Kandidaten-Events auf
einem nicht unterstützten Backend nicht.

Werden Kandidaten-Events geliefert, zeigt Ren'Py die Liste über den
Screen ``_ime_candidates`` an und blendet ihn bei Bedarf ein und aus.
Der Screen wird neben dem gerade eingegebenen Text platziert. Jeder
Kandidat wird wie geliefert dargestellt – einschließlich der Nummer,
mit der er ausgewählt wird. Der Screen lässt sich durch Anpassen der
folgenden Styles gestalten:

``_ime_candidates_frame``
    Der Frame, der die Kandidatenliste enthält.

``_ime_candidates_box``
    Die Box, die die Kandidaten enthält.

``_ime_candidates_item_frame``, ``_ime_candidates_selected_item_frame``
    Die Frames um einen nicht ausgewählten bzw. den ausgewählten
    Kandidaten.

``_ime_candidates_text``, ``_ime_candidates_selected_text``
    Der Text eines nicht ausgewählten bzw. des ausgewählten
    Kandidaten.

Zum Beispiel::

    style _ime_candidates_frame:
        background "#202040e0"

    style _ime_candidates_selected_text:
        color "#ffff00"
