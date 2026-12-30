.. _drag-and-drop:

Drag-and-Drop
=============

Ren'Py enthält Drag-and-Drop-Displayables, mit denen sich Elemente per
Maus auf dem Bildschirm verschieben lassen. Typische Einsatzfälle sind:

- Fenster durch den Nutzer neu positionieren lassen und die Positionen
  speichern.
- Kartenspiele, bei denen Karten über den Bildschirm gezogen werden
  müssen (z. B. Solitaire).
- Inventarsysteme.
- Systeme zum Neuordnen per Drag-and-Drop.

Die Drag-and-Drop-Displayables ermöglichen diese und weitere
Anwendungen. Beteiligt sind zwei Klassen: ``Drag`` steht für ein
Element, das sich verschieben lässt, auf das ein ziehbares Element
abgelegt werden kann oder beides. ``DragGroup`` steht für eine Gruppe
von ``Drag``-Objekten – damit ein Ablegen (Drop) stattfindet, müssen
beide ``Drag``-Objekte derselben Gruppe angehören.

Das Drag-and-Drop-System lässt sich über die :doc:`Screen-Sprache
<screens>` oder direkt als Displayables nutzen. Die Screen-Sprache ist
sinnvoll, wenn nach dem Erstellen nicht mehr direkt auf die ``Drag``-Objekte
verwiesen werden muss (etwa bei einem frei platzierbaren Fenster).
Müssen die Drags später gezielt referenziert werden, empfiehlt es sich
oft, sie direkt zu erzeugen und einer ``DragGroup`` hinzuzufügen.

Ablegen (Dropping)
------------------

Ren'Py kann einen Drop auf zwei Arten verarbeiten:

- Ist ``mouse_drop`` wahr, wird das Drag auf dem Droppable abgelegt,
  das direkt unter dem Mauszeiger liegt.
- Ist ``mouse_drop`` falsch (Standard), erfolgt der Drop auf dem
  Droppable, das sich am stärksten mit dem Drag überschneidet.

Anders als beim Starten eines Drags, wo ``focus_mask`` verwendet wird,
berücksichtigt das Ablegen die gesamten rechteckigen Flächen von Drag
und Droppable – einschließlich transparenter Pixel. Du solltest deine
Drag-and-Drop-Displayables daher entsprechend gestalten, dass sie im
Wesentlichen rechteckig sind.

Displayables
------------

.. include:: inc/drag_drop

Beispiele
---------

Ein Beispiel für einen ``say``-Screen, bei dem der Nutzer die Position
des Fensters durch Ziehen wählen kann::

    screen say(who, what):

        drag:
            drag_name "say"
            yalign 1.0
            drag_handle (0, 0, 1.0, 30)

            xalign 0.5

            window id "window":
                # Sicherstellen, dass das Fenster kleiner als der Bildschirm ist.
                xmaximum 600

                has vbox

                if who:
                    text who id "who"

                text what id "what"

Hier ist ein komplexeres Beispiel, das zeigt, wie Ziehen das Gameplay
beeinflussen kann – konkret das Versetzen eines Charakters an einen
Ort::

    init python:

        def detective_dragged(drags, drop):

            if not drop:
                return

            store.detective = drags[0].drag_name
            store.city = drop.drag_name

            return True

    screen send_detective_screen:

        # Eine Karte als Hintergrund.
        add "europe.jpg"

        # Eine Drag-Gruppe stellt sicher, dass Detektive und Städte
        # aufeinander gezogen werden können.
        draggroup:

            # Unsere Detektive.
            drag:
                drag_name "Ivy"
                droppable False
                dragged detective_dragged
                xpos 100 ypos 100

                add "ivy.png"
            drag:
                drag_name "Zack"
                droppable False
                dragged detective_dragged
                xpos 150 ypos 100

                add "zack.png"

            # Die Städte, in die sie reisen können.
            drag:
                drag_name "London"
                draggable False
                xpos 450 ypos 140

                add "london.png"

            drag:
                drag_name "Paris"
                draggable False
                xpos 500 ypos 280

                add "paris.png"

    label send_detective:
        "We need to investigate! Who should we send, and where should they go?"

        call screen send_detective_screen

        "Okay, we'll send [detective] to [city]."


Komplexere Systeme erfordern erhebliche Programmierkenntnisse, um
sauber zu funktionieren.

..
    The `Ren'Py cardgame framework <http://www.renpy.org/wiki/renpy/Frameworks#Cardgame>`_
    is both an example of how to use drag and drop in a complex
    system, and useful for making card games in its own right.

.. _as-example:

Mit der ``as``-Klausel lässt sich ein Drag an eine Variable binden,
über die anschließend Methoden auf dem Drag aufgerufen werden können::

    screen snap():

        drag:
            as carmen
            draggable True
            xpos 100 ypos 100
            frame:
                style "empty"
                background "carmen.png"
                xysize (100, 100)

                vbox:
                    textbutton "London" action Function(carmen.snap, 450, 140, 1.0)
                    textbutton "Paris" action Function(carmen.snap, 500, 280, 1.0)
