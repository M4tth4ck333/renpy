Benutzerdefinierte Mauszeiger (Custom Mouse Cursors)
===================================================

Ren'Py bietet zwei Systeme zur Erstellung benutzerdefinierter Mauszeiger.
Das erste nutzt den Hardware-Mauszeiger, während das zweite Ren'Py ein
Displayable als Mauszeiger zeichnen lässt.

Der Hardware-Mauszeiger hat folgende Vorteile:

- Er ist sehr schnell.
- Er verursacht nur einen sehr geringen Overhead, sodass Ren'Py Zeit für
  andere Aufgaben bleibt.

Und folgende Einschränkungen:

- Zeiger sind auf kleine Größen beschränkt. ``32×32`` ist garantiert,
  während ``64×64`` verbreitet zu funktionieren scheint.
- Zeiger sind auf Sequenzen von Bilddateien beschränkt.

Ein Displayable durch Ren'Py als Zeiger zeichnen zu lassen, kehrt diese
Einschränkungen um. Während die Zeiger alles sein können, was Ren'Py
zeichnen kann, muss Ren'Py das Zeichnen übernehmen. Wenn auf einem Computer
Triple Buffering aktiviert ist, kann eine Verzögerung (Lag) auftreten, die
beim Hardware-Zeiger nicht vorhanden ist.


Hardware-Mauszeiger (Hardware Mouse Cursor)
-------------------------------------------

Der Hardware-Zeiger wird über die Variable :var:`config.mouse` gesteuert.
Diese Variable besteht aus einem Dictionary, das Mausnamen einer Liste von
Frames zuordnet. Jeder Frame ist ein 3-Tupel aus einer Bilddatei sowie den
X- und Y-Offsets innerhalb dieses Bildes.

Zum Beispiel::

    define config.mouse = { }
    define config.mouse['default'] = [ ( "gui/arrow.png", 0, 0) ]
    define config.mouse['spin' ] = [
        ( "gui/spin0.png", 7, 7 ),
        ( "gui/spin1.png", 7, 7 ),
        ( "gui/spin2.png", 7, 7 ),
        ( "gui/spin3.png", 7, 7 ),
        ( "gui/spin4.png", 7, 7 ),
        ( "gui/spin5.png", 7, 7 ),
        ( "gui/spin6.png", 7, 7 ),
        ( "gui/spin7.png", 7, 7 ),
    ]

Besteht eine Animation aus mehreren Frames, werden die Frames mit 20 fps
abgespielt. Ren'Py wechselt den Zeiger nur dann, wenn sich das Bild oder die
Offsets ändern.

Die folgende Tabelle listet die verschiedenen Zustände auf, in denen sich
der Zeiger befinden kann, sowie deren jeweilige Verwendung:

.. list-table::
 :header-rows: 1

- - Zustand (State)
  - Verwendung (Usage)

- - ``default``
  - Wird jederzeit verwendet, sofern kein anderer Zustand angegeben ist.
    Sollte immer vorhanden sein, da er genutzt wird, wenn ein spezifischerer
    Schlüssel fehlt.

- - ``say``
  - Wird verwendet, wenn sich der Spieler auf dem „Say“-Screen befindet.

- - ``with``
  - Wird während Übergängen (Transitions) verwendet.

- - ``menu``
  - Wird verwendet, wenn sich der Spieler in einem Menü befindet (zum
    Beispiel bei einer Auswahl).

- - ``prompt``
  - Wird verwendet, wenn der Spieler zur Eingabe aufgefordert wird.

- - ``imagemap``
  - Wird auf einer Imagemap verwendet.

- - ``button``
  - Wird verwendet, wenn der Spieler über einem Button oder Imagebutton
    schwebt.

- - ``pause``
  - Wird während einer Pause verwendet, ``renpy.pause()``.

- - ``mainmenu``
  - Wird im Hauptmenü verwendet.

- - ``gamemenu``
  - Wird im Spielmenü verwendet.

Jeder Schlüssel kann ein optionales Präfix ``pressed_`` tragen, das den
Zeiger angibt, der bei gedrückter Maustaste verwendet wird. Beispielsweise
wird ``pressed_button`` verwendet, wenn der Nutzer auf eine Schaltfläche
klickt. Um einen Standard-Zeigerstil für den gedrückten Zustand zu
definieren, nutze den Schlüssel ``pressed_default``. Er wird verwendet, wenn
kein anderer gedrückter Zeiger definiert ist.

Zum Beispiel::

    define config.mouse = { }
    define config.mouse['default'] = [ ( "gui/arrow.png", 0, 0) ]
    define config.mouse['pressed_default'] = [ ( "gui/arrow_pressed.png", 0, 0) ]
    define config.mouse['button'] = [ ( "gui/arrow_button.png", 0, 0) ]
    define config.mouse['pressed_button'] = [ ( "gui/arrow_button_pressed.png", 0, 0) ]
    define config.mouse['menu'] = [ ( "gui/arrow_menu.png", 0, 0) ] # Dieser Zeiger wird verwendet, wenn sich der Spieler in einem Menü befindet
    # Da kein „pressed_menu“-Zeiger existiert, wird stattdessen „pressed_default“ verwendet


Displayable-Mauszeiger (Displayable Mouse Cursor)
-------------------------------------------------

Ein Displayable-Zeiger nutzt die Variable :var:`config.mouse_displayable`
und das Displayable ``MouseDisplayable``. Als Beispiel::


    image mouse spin:
        "gui/spin0.png"
        rotate 0.0
        linear 1.0 rotate 360.0

        # Pause, damit Image Prediction stattfinden kann.
        pause 1.0

        repeat

    define config.mouse_displayable = MouseDisplayable(
        "gui/arrow.png", 0, 0).add("spin", "mouse spin", 9.9, 9.9)

.. include:: inc/mouse_displayable


Mauszeiger verwenden
--------------------

Die übliche Art, einen Mauszeiger zu verwenden, besteht darin, die
Eigenschaft ``mouse`` mit dem Namen des Zeigers einem Element in einem
Screen zu geben, das fokussiert werden kann (etwa einem Button oder einer
Bar). Zum Beispiel::

    screen test():
        textbutton "Mouse Test" action NullAction() mouse "spin"

Es ist außerdem möglich, :var:`default_mouse` zu verwenden, um den
Mauszeiger global festzulegen::

    $ default_mouse = "spin"
