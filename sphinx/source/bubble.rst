Sprechblasen (Speech Bubbles)
=============================

Ren'Py unterstützt Dialoge, die in Sprechblasen angezeigt und interaktiv
auf dem Bildschirm positioniert werden können. Das bietet eine Alternative
zu den Textboxen von ADV-Spielen und den Vollbild-Dialogen des NVL-Modus.

Um Sprechblasen in deinem Spiel zu nutzen, musst du ``Character``-Objekte
mit einem Image-Tag und dem ``kind`` ``bubble`` definieren. Zum Beispiel::

    define e = Character(None, image="eileen", kind=bubble) # Eileen
    define l = Character(None, image="lucy", kind=bubble)   # Lucy

Ein Name wird zwar unterstützt, in der Regel wird der sprechende Charakter
aber durch die Spitzen (Tails) der Blase angedeutet, sodass der Name
weggelassen werden kann.

Danach kannst du diese Charaktere ganz normal für Dialoge verwenden.

Um die Sprechblasen zu positionieren, drücke ``Shift+B``, um den
Sprechblasen-Editor anzuzeigen. Für jeden Charakter mit Sprechblase
enthält dieser zwei Schaltflächen.

Ein Klick auf die Area-Schaltfläche startet den Sprechblasen-Editor. In
diesem Editor kannst du per Drag-and-Drop auf einem Raster den Bereich
auswählen, in dem die Sprechblase platziert wird. Sobald du das Ziehen
beendest, wechselt die Sprechblase an diese Position.

Ein Klick auf die Properties-Schaltflächen wählt zwischen verschiedenen
Eigenschaftssätzen (Sets of Properties) aus, die zur Sprechblase gehören.
Bei der Standard-Sprechblase steuern diese Eigenschaften die Position der
Sprechblasen-Spitze.

Sobald du den Bereich oder die Eigenschaften für einen Charakter (oder eine
Gruppe von Charakteren mit denselben Image-Tags) geändert hast, bleiben
diese Werte gesetzt, bis sie erneut geändert werden oder bis zur nächsten
``scene``-Anweisung.

Wenn Bereich oder Eigenschaften für die aktuelle Dialogzeile gesetzt sind,
erscheint die entsprechende Zeile heller. Werden die Werte von einer
vorherigen Zeile oder vom Standard geerbt, ist die Schaltfläche abgeblendet.
Ein Rechtsklick auf eine Schaltfläche verhindert, dass die aktuelle Zeile
den Wert setzt.

.. _retained-bubbles:

Beibehaltene Blasen (Retained Bubbles)
--------------------------------------

Ren'Py unterstützt einen Modus, in dem Blasen zwischen Dialogzeilen
erhalten bleiben und nacheinander aufpoppen, bis die vorherigen Blasen
vom Bildschirm entfernt werden. Um diesen Modus zu aktivieren, setze die
Eigenschaft ``retain`` eines Bubble-Charakters auf ``True``::

    define e = Character(None, image="eileen", kind=bubble, retain=True)

Sobald das erledigt ist, poppen die Blasen immer weiter auf. Jede Blase
muss einzeln platziert werden, damit sie sich nicht überlappen. Im
Blasen-Editor entfernt ein Klick auf „(clear retained bubbles)“ alle
beibehaltenen Blasen vom Bildschirm – mit Ausnahme der neuesten.

Beim :ref:`Zurückspringen zu einer Zeile <warping_to_a_line>` rekonstruiert
der Blasen-Dialog beibehaltene Blasen und die Dialoghistorie entlang des
erneut abgespielten Pfads. Layout-Eigenschaften der Blasen und automatische
Löschregeln gelten weiterhin; nicht beibehaltene Blasen bleiben beim Replay
nicht auf dem Bildschirm.

Tipps
-----

Die Sprechblasen verwenden dieselben Identifikatoren wie das
Übersetzungssystem; siehe :ref:`Translation Tips <translation-tips>` für
mehr Informationen. Diese Identifikatoren können sich ändern, wenn:

- sich der Text einer Zeile ändert,
- eine weitere Zeile mit demselben Text innerhalb desselben Labels
  hinzugefügt oder entfernt wird,
- ein Label vor der Zeile hinzugefügt oder entfernt wird (das Hinzufügen
  oder Entfernen eines Labels mit der ``hide``-Klausel ändert den
  Übersetzungs-Identifikator jedoch nicht).

Wenn du eine Szene bearbeitest, empfiehlt es sich, sie erneut
durchzuspielen, um sicherzustellen, dass die Änderungen die Platzierung der
Sprechblasen nicht beeinträchtigt haben.

Durch Bearbeiten des :ref:`bubble-screen` lassen sich Transforms auf die
Sprechblase anwenden.

.. _bubble-ctc:

Falls ein CTC-Indikator (Click-to-Continue) Teil des Bubble-Screens sein
soll, gib dem Argument ``ctc_position`` von ``Character`` den Wert
``"screen-variable"``. Außerdem musst du gegebenenfalls am Ende des
Bubble-Screens Folgendes ergänzen, falls es noch nicht vorhanden ist::

    showif ctc:
        add ctc

Den Charakter würdest du dann so definieren::

    define e = Character(
        None,
        image="eileen",
        kind=bubble,
        ctc_position="screen-variable",
        ctc=Transform("ctc_image.png", align=(0.5, 1.0))


Konfigurationsvariablen
-----------------------

Das Sprechblasensystem wird über Variablen im Namensraum ``bubble`` sowie
über den Screen ``bubble`` und die zugehörigen Styles gesteuert.

Der Namensraum ``bubble`` enthält die folgenden Variablen:

.. var:: bubble.area_property = "window_area"

    Der Name der Eigenschaft, die den Bereich der Sprechblase enthält.
    Er wird so angegeben, als wäre er an :func:`Character` übergeben
    worden, inklusive desselben Präfix-Systems. Standardmäßig ist dies
    ``"window_area"``, was bedeutet, dass der Bereich als Eigenschaft an
    das ``window``-Displayable übergeben wird. Eine weitere sinnvolle Wahl
    ist ``"show_area"``, wodurch der Bereich als Argument ``area`` an den
    Bubble-Screen übergeben wird.

.. var:: bubble.clear_retain_statements = [ "call screen", "menu",  "say", "say-centered", "say-nvl", "scene", ]

    Eine Liste von Anweisungen, die automatisch das Löschen
    beibehaltener Blasen auslösen.

.. var:: bubble.cols = 24

    Die Rasterfeinheit in horizontaler Richtung, die zum Positionieren und
    Größenanpassen von Sprechblasen verwendet wird.

.. var:: bubble.db_filename = "bubble.json"

    Die Datenbankdatei im ``game``-Verzeichnis, die die Informationen zu
    den Sprechblasen enthält.

.. var:: bubble.default_area = (15, 1, 8, 5)

    Der Standardbereich, in dem Sprechblasen platziert werden, sofern kein
    anderer Bereich angegeben ist. Ein Tupel der Form ``(x, y, w, h)``,
    wobei jeder Wert eine Anzahl an Rasterzellen angibt.

.. var:: bubble.expand_area = { ... }

    Eine Zuordnung vom Namen eines Eigenschaftssatzes zu einem Tupel
    ``(left, top, right, bottom)``. Ist der Name in diesem Set enthalten,
    wird der Bereich der Sprechblase um die angegebene Anzahl an Pixeln
    erweitert.

    Dadurch wird die Sprechblase größer als der Bereich, den der Ersteller
    aufgezogen hat. Ziel ist es, den Körper der Blase ohne Rücksicht auf
    die Spitze aufziehen zu können – und dafür zu sorgen, dass der Text an
    seiner Position bleibt, wenn der Eigenschaftssatz gewechselt wird und
    sich die Spitze verschiebt.

    Standardmäßig ist dies::

        define bubble.expand_area = {
            "bottom_left" : (0, 0, 0, 22),
            "bottom_right" : (0, 0, 0, 22),
            "top_left" : (0, 22, 0, 0),
            "top_right" : (0, 22, 0, 0),
        }

.. var:: bubble.layer = "screens"

    Die Ebene (Layer), auf der nicht beibehaltene Blasen platziert werden.

.. var:: bubble.properties = { ... }

    Eigenschaften abseits des Bereichs, mit denen sich die Sprechblase
    anpassen lässt. Eine Zuordnung vom Namen eines Eigenschaftssatzes zu
    einem Dictionary aus Eigenschaften und Werten. Diese Eigenschaften
    überschreiben die dem Charakter übergebenen Werte und werden dann an
    den Screen ``bubble`` übergeben.

    Dies nutzt dasselbe Präfix-System wie :func:`Character`. Eigenschaften
    mit ``window_`` verlieren das Präfix und werden an das Displayable mit
    der ID ``"window"`` im Bubble-Screen übergeben (die Blase selbst).
    Eigenschaften mit ``what_`` verlieren das Präfix und werden an das
    Displayable mit der ID ``"what"`` übergeben (der Text der Blase).
    Eigenschaften mit ``who_`` werden analog behandelt und an den Namen des
    Charakters übergeben. Eigenschaften mit ``show_`` werden als Argumente
    an den Bubble-Screen selbst übergeben.

    In einem neuen Spiel enthält ``screens.rpy``::

        define bubble.frame = Frame("gui/bubble.png", 55, 55, 55, 95)

        define bubble.properties = {
            "bottom_left" : {
                "window_background" : Transform(bubble.frame, xzoom=1, yzoom=1),
                "window_bottom_padding" : 27,
            },

            "bottom_right" : {
                "window_background" : Transform(bubble.frame, xzoom=-1, yzoom=1),
                "window_bottom_padding" : 27,
            },

            "top_left" : {
                "window_background" : Transform(bubble.frame, xzoom=1, yzoom=-1),
                "window_top_padding" : 27,
            },

            "top_right" : {
                "window_background" : Transform(bubble.frame, xzoom=-1, yzoom=-1),
                "window_top_padding" : 27,
            },
        }

    Die Variable ``bubble.frame`` dient nur dazu, die Definition von
    ``bubble.properties`` zu vereinfachen. Für jeden der vier Blasenstile
    wird die Blase so gespiegelt, dass die Spitze an der richtigen Stelle
    sitzt, und das Padding wird angepasst, um Platz für die Spitze zu
    lassen.

.. var:: bubble.properties_order = [ ]

    Eine Liste mit den Namen der Eigenschaftssätze in der Reihenfolge, in
    der im Sprechblasen-Editor durch sie gewechselt werden soll. Sind keine
    Namen angegeben, wird alphabetisch gewechselt.

.. var:: bubble.properties_callback = None

    Falls nicht ``None``, sollte dies eine Funktion sein, die einen
    Image-Tag entgegennimmt und eine Liste oder ein Tupel von
    Eigenschaftsnamen zurückgibt, die für diesen Image-Tag in der
    entsprechenden Reihenfolge durchlaufen werden sollen. Das hat Vorrang
    vor ``bubble.properties_order`` und erlaubt es, die Liste der
    Blaseneigenschaften pro Charakter anzupassen.

.. var:: bubble.retain_layer = "screens"

    Die Ebene (Layer), auf der beibehaltene Blasen platziert werden.

.. var:: bubble.rows = 24

    Die Rasterfeinheit in vertikaler Richtung, die zum Positionieren und
    Größenanpassen von Sprechblasen verwendet wird.


.. _bubble-screen:

Bubble-Screen
-------------

Der Standard-Screen ``bubble`` befindet sich in ``screens.rpy`` und ähnelt
dem Standard-Screen ``say``::

    screen bubble(who, what):
        style_prefix "bubble"

        window:
            id "window"

            if who is not None:

                window:
                    id "namebox"
                    style "bubble_namebox"

                    text who:
                        id "who"

            text what:
                id "what"

Er ist vom ``say``-Screen getrennt, da er eigene Styles verwendet –
darunter ``bubble_window``, ``bubble_what``, ``bubble_namebox`` und
``bubble_who``. Diese Styles lassen sich direkt anpassen, um nicht jede
Eigenschaft in allen Sets von :var:`bubble.properties` pflegen zu müssen.

Wenn du Effekte auf die Sprechblase anwenden möchtest, kannst du dem
Bubble-Screen einen Transform hinzufügen, der die Transform-Events
``show`` und ``hide`` verarbeitet, etwa so::

    screen bubble(who, what):
        style_prefix "bubble"

        window:
            id "window"

            at transform:
                on show:
                    alpha 0.0
                    linear .5 alpha 1.0

                on hide:
                    linear .5 alpha 0.0

            if who is not None:

                window:
                    id "namebox"
                    style "bubble_namebox"

                    text who:
                        id "who"

            text what:
                id "what"


Blasen-Unterstützung zu einem Spiel hinzufügen
----------------------------------------------

Spiele, die vor der Veröffentlichung von Ren'Py 8.1 erstellt wurden,
enthalten die erforderlichen Standard-Screens und -Einstellungen für das
Sprechblasensystem noch nicht. Du musst zwei Dinge erledigen, um das zu
beheben. Lade zuerst herunter:

- https://raw.githubusercontent.com/renpy/renpy/master/gui/game/gui/bubble.png
- https://raw.githubusercontent.com/renpy/renpy/master/gui/game/gui/thoughtbubble.png

Lege die Dateien im Verzeichnis ``game/gui`` deines Spiels ab. Füge
anschließend Folgendes am Ende von ``screens.rpy`` ein::

    ## Bubble screen ###############################################################
    ##
    ## The bubble screen is used to display dialogue to the player when using
    ## speech bubbles. The bubble screen takes the same parameters as the say
    ## screen, must create a displayable with the id of "what", and can create
    ## displayables with the "namebox", "who", and "window" ids.
    ##
    ## https://www.renpy.org/doc/html/bubble.html#bubble-screen

    screen bubble(who, what):
        style_prefix "bubble"

        window:
            id "window"

            if who is not None:

                window:
                    id "namebox"
                    style "bubble_namebox"

                    text who:
                        id "who"

            text what:
                id "what"

    style bubble_window is empty
    style bubble_namebox is empty
    style bubble_who is default
    style bubble_what is default

    style bubble_window:
        xpadding 30
        top_padding 5
        bottom_padding 5

    style bubble_namebox:
        xalign 0.5

    style bubble_who:
        xalign 0.5
        textalign 0.5
        color "#000"

    style bubble_what:
        align (0.5, 0.5)
        text_align 0.5
        layout "subtitle"
        color "#000"

    define bubble.frame = Frame("gui/bubble.png", 55, 55, 55, 95)
    define bubble.thoughtframe = Frame("gui/thoughtbubble.png", 55, 55, 55, 55)

    define bubble.properties = {
        "bottom_left" : {
            "window_background" : Transform(bubble.frame, xzoom=1, yzoom=1),
            "window_bottom_padding" : 27,
        },

        "bottom_right" : {
            "window_background" : Transform(bubble.frame, xzoom=-1, yzoom=1),
            "window_bottom_padding" : 27,
        },

        "top_left" : {
            "window_background" : Transform(bubble.frame, xzoom=1, yzoom=-1),
            "window_top_padding" : 27,
        },

        "top_right" : {
            "window_background" : Transform(bubble.frame, xzoom=-1, yzoom=-1),
            "window_top_padding" : 27,
        },

        "thought" : {
            "window_background" : bubble.thoughtframe,
        }
    }

    define bubble.expand_area = {
        "bottom_left" : (0, 0, 0, 22),
        "bottom_right" : (0, 0, 0, 22),
        "top_left" : (0, 22, 0, 0),
        "top_right" : (0, 22, 0, 0),
        "thought" : (0, 0, 0, 0),
    }
