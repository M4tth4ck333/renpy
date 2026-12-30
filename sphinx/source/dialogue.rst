Dialog und Erzählung (Dialogue and Narration)
=============================================

Text ist für Visual Novels grundlegend und für storybasierte Spiele im
Allgemeinen sehr wichtig. Dieser Text kann aus Dialogen bestehen, die
mit dem sprechenden Charakter gekennzeichnet sind, sowie aus Erzählung
(Narration), die keinen Sprecher hat. (Der Einfachheit halber fassen
wir Dialog und Erzählung hier meist unter „Dialog“ zusammen, außer wenn
die Unterschiede wichtig sind.) Ebenso wichtig ist es, dass die
Darstellung des Dialogs an das Spiel angepasst werden kann.

In Ren'Py wird der meiste Dialog über ``say``-Anweisungen geschrieben.
Das Aussehen des Dialogs lässt sich pro Charakter über
``Character``-Objekte anpassen.

.. _say-statement:

Say-Anweisung
-------------

Die ``say``-Anweisung wird für Dialog und Erzählung verwendet. Da sie
in Ren'Py-Skripten fast immer die am häufigsten genutzte Anweisung ist,
besitzt sie eine Syntax, die den Schreibaufwand minimiert. Einige
Beispiele für ``say``-Anweisungen::

    ###
        "This is narration."

        "Eileen" "This is dialogue, with an explicit character name."

        e "This is dialogue, using a character object instead."

        "Bam!!" with vpunch

Die erste Form der ``say``-Anweisung besteht aus einem einzelnen String.
Sie wird für Erzählung verwendet; der Inhalt des Strings ist die
Erzählung.

Die zweite Form besteht aus zwei Strings. Der erste String ist der Name
des sprechenden Charakters, der zweite der gesprochene Dialog.

Die dritte Form besteht aus einem einfachen Ausdruck, gefolgt von einem
String. Der einfache Ausdruck sollte entweder zu einem String (als
Charaktername) oder zu einem ``Character``-Objekt ausgewertet werden.
Im letzteren Fall steuert das ``Character``-Objekt, wie der Dialog
angezeigt wird.

Die letzte Form besteht aus einem String und einer ``with``-Klausel mit
einem Übergang. In diesem Fall wird der String angezeigt und
gleichzeitig der Bildschirm geschüttelt.


Auch wenn die genauen Details des Verhaltens vom verwendeten
``Character``-Objekt gesteuert werden, besteht die übliche Wirkung einer
``say``-Anweisung darin, den Dialog auf dem Bildschirm anzuzeigen, bis
der Spieler ihn durch Klicken schließt, und ihn danach wieder zu
entfernen.

Bestimmte Zeichen haben für Ren'Py eine Sonderbedeutung und können in
Dialog-Strings nicht direkt verwendet werden. Das Zeichen ``{`` beginnt
einen Text-Tag, und ``[`` beginnt eine Substitution. Um sie im Dialog
zu verwenden, verdopple sie. Gegebenenfalls muss ein Anführungszeichen
mit einem Backslash maskiert werden, damit es den String nicht vorzeitig
schließt. Zum Beispiel::

       "I walked past a sign saying, \"Let's give it 100%%!\""

Statt eines ``Character``-Objekts lässt sich auch eine Proxy-Funktion
verwenden. Mehr Details dazu findest du in :ref:`diesem Abschnitt <say-proxy>`.

.. _defining-character-objects:

Character-Objekte definieren
----------------------------

Durch das Erstellen eines ``Character``-Objekts und dessen Verwendung in
einer ``say``-Anweisung kannst du das Aussehen (und in gewissem Maße
das Verhalten) von Dialogen anpassen. Charaktere werden mit der
``define``-Anweisung erstellt, indem einer Variable ein ``Character``
zugewiesen wird. Zum Beispiel::

    define e = Character("Eileen", who_color="#c8ffc8")

Danach lässt sich der Charakter in einer ``say``-Anweisung nutzen::

        e "Hello, world."

``Character`` ist eine Python-Funktion, die eine große Zahl an
Schlüsselwortargumenten entgegennimmt. Diese steuern das Verhalten des
Charakters.

.. include:: inc/character

Say mit Bildattributen
----------------------

Ist ein Charakter mit einem zugehörigen Image-Tag definiert, kann eine
``say``-Anweisung mit diesem Charakter Bildattribute zwischen dem
Charakternamen und dem zweiten String enthalten.

In dieser Form setzt Ren'Py – falls ein Bild mit dem angegebenen Tag
gerade angezeigt wird – einen ``show``-Befehl mit dem Charakter-Tag und
den Attributen ab. Wird das Bild nicht angezeigt, speichert Ren'Py die
Attribute für Side-Images, zeigt aber kein Bild an.

Zum Beispiel::

    define e = Character("Eileen", image="eileen")

    label start:

        show eileen concerned
        e "I'm a little upset at you."

        e happy "But it's just a passing thing."

entspricht::

    define e = Character("Eileen", image="eileen")

    label start:

        show eileen concerned
        e "I'm a little upset at you."

        show eileen happy
        e "But it's just a passing thing."

Im obigen Beispiel ersetzen ``concerned`` und ``happy`` einander. Es ist
aber auch möglich, zu einer Eileen ohne ``happy`` zurückzukehren, ohne
das Attribut ``concerned`` anzugeben. Ein Attributname mit vorangestelltem
Minuszeichen (``-``) hat denselben Effekt wie bei der
:ref:`show-Anweisung <show-statement>`.

Zum Beispiel::

    define e = Character("Eileen")

    label start:

        show eileen
        e concerned "I'm a little upset at you."

        e happy "That's funny."

        e -happy "I'm not sure what to think now."

Steht ein ``@`` in der Attributliste, hat jedes Element danach nur eine
vorübergehende Wirkung und wird am Ende der Dialogzeile wieder
zurückgesetzt.

Der folgende Code entspricht zum Beispiel dem vorherigen::

    define e = Character("Eileen", image="eileen")

    label start:

        show eileen concerned
        e "I'm a little upset at you."

        e @ happy "That's funny."

        e "I'm not sure what to think now."

Eine einzelne Zeile kann dauerhafte Änderungen vor dem ``@`` und
vorübergehende Änderungen danach kombinieren::

    e happy @ vhappy "Really! That changes everything."

Das Minuszeichen lässt sich ebenfalls nach dem ``@`` verwenden::

    e @ right -concerned "My anger is temporarily suspended..."
    e "HOWEVER !"

Um bei solchen Bildänderungen automatisch einen Übergang auszulösen,
setze :var:`config.say_attribute_transition` auf einen Übergang. Für
mehr Kontrolle nutze :var:`config.say_attribute_transition_callback`.


Beispiel-Charaktere
-------------------

Hier sind einige Beispiel-Charaktere::

    # Ein Charakter, dessen Dialog in Klammern eingeschlossen wird.
    define e = Character("Eileen", what_prefix='(', what_suffix=')')

    # Ein Charakter, der seinen Namen aus einer Variable bezieht.
    define p = Character("player_name", dynamic=True)

Spezielle Charaktere
--------------------

Einige Charakternamen sind standardmäßig definiert und werden in
bestimmten Situationen automatisch verwendet. Das absichtliche
Neudefinieren dieser Charaktere kann das Verhalten von Ren'Py ändern;
eine versehentliche Verwendung kann jedoch Probleme verursachen.

``adv``
    Der Standardtyp für ``Character``. Richtet einen Charakter so ein,
    dass jeweils eine Dialogzeile gleichzeitig auf dem Bildschirm
    erscheint.

``nvl``
    Ein ``Character``-Typ, der Dialoge im :doc:`nvl_mode` mit mehreren
    Textzeilen gleichzeitig auf dem Bildschirm anzeigt.

``narrator``
    Der Charakter, der für Erzählungen durch ``say``-Anweisungen ohne
    Charakternamen verwendet wird.

``name_only``
    Ein Charakter für Dialoge, bei denen der Charakter als String
    angegeben wird. Dieser Charakter wird in einen neuen Charakter mit
    dem angegebenen Namen kopiert und zur Anzeige des Dialogs genutzt.

``centered``
    Ein Charakter, der seine Zeilen zentriert in der Mitte des
    Bildschirms – außerhalb eines Fensters – anzeigt.

``vcentered``
    Ein Charakter, der seine Zeilen zentriert in vertikal
    ausgerichtetem Text in der Mitte des Bildschirms – außerhalb eines
    Fensters – anzeigt.

.. _extend:

``extend``
     Ein Charakter, der den zuletzt sprechenden Charakter eine
     Dialogzeile aus der letzten gesprochenen Zeile, ``{fast}`` und dem
     an ``extend`` übergebenen Dialog sagen lässt. So kann sich der
     Bildschirm im Verlauf eines Dialogs ändern.

     ``extend`` kennt den NVL-Modus und behandelt ihn korrekt. Es
     funktioniert nicht richtig, wenn sich die Spracheinstellung zwischen
     dem ursprünglichen ``say`` und ``extend`` ändert.

Zum Beispiel::

    # Erste Dialogzeile anzeigen, auf Klick warten, Ausdruck ändern und den Rest
    # anzeigen.

    show eileen concerned
    e "Sometimes, I feel sad."
    show eileen happy
    extend " But I usually quickly get over it!"

    # Ähnlich, wechselt den Ausdruck aber automatisch, wenn die erste Zeile fertig
    # angezeigt wurde. Das ist nur sinnvoll, wenn die Textgeschwindigkeit nicht auf
    # Maximum steht.

    show eileen concerned
    e "Sometimes, I feel sad.{nw}"
    show eileen happy
    extend " But I usually quickly get over it!"

.. _dialogue-window-management:

Verwaltung des Dialogfensters
-----------------------------

Ren'Py enthält mehrere Anweisungen zur Verwaltung des Dialogfensters. Da
das Dialogfenster während des Dialogs ohnehin angezeigt wird, steuern
diese Anweisungen das Vorhandensein des Fensters bei Interaktionen
außerhalb von Dialogen.

``window show``
    Zeigt das Fenster an. Nimmt als Argument einen optionalen Übergang
    entgegen; fehlt er, wird :var:`config.window_show_transition`
    verwendet.

``window hide``
    Verbirgt das Fenster. Nimmt als Argument einen optionalen Übergang
    entgegen; fehlt er, wird :var:`config.window_hide_transition`
    verwendet.

``window auto True``
    Aktiviert die automatische Verwaltung des Fensters. Das Fenster wird
    vor den in :var:`config.window_auto_show` aufgeführten Anweisungen
    angezeigt (standardmäßig ``say``-Anweisungen) und vor den in
    :var:`config.window_auto_hide` aufgeführten Anweisungen verborgen
    (standardmäßig ``scene``, ``call screen`` sowie ``menu`` ohne
    Caption).

    Berücksichtigt werden nur Anweisungen, keine äquivalenten
    Python-Funktionen.

``window auto False``
    Deaktiviert die automatische Verwaltung des Fensters. Es wird nicht
    automatisch ein- oder ausgeblendet.

Die ``window auto``-Anweisung nutzt :var:`config.window_show_transition`
bzw. :var:`config.window_hide_transition` zum Ein- und Ausblenden.
``window auto`` wird durch ``window show`` und ``window hide``
aufgehoben.

Zum Beispiel::

    window show # shows the window with the default transition, if any.
    pause       # the window is shown during this pause.
    window hide # hides the window.
    pause       # the window is hidden during this pause.

    window show dissolve # shows the window with dissolve.
    pause                # the window is shown during this pause.
    window hide dissolve # hides the window with dissolve.
    pause                # the window is hidden during this pause.


    window auto True

    "The window is automatically shown before this line of dialogue."
    pause                # the window is shown during this pause.

    scene bg washington  # the window is hidden before the scene change.
    with dissolve

    window show     # Shows the window before it normally would be shown.

    show eileen
    with dissolve

    "Without window show, the window would have been shown here."

Die Verwaltung des Dialogfensters unterliegt der Einstellung
„show empty window“ (:func:`Preference`). Ist diese Option deaktiviert,
haben die obigen Anweisungen keine Wirkung.

.. _say-with-arguments:

Say mit Argumenten
------------------

Zusätzliche Argumente lassen sich einer ``say``-Anweisung in Klammern
dahinter übergeben. Zum Beispiel::

    e "Hello, world." (what_color="#8c8")

Argumente der ``say``-Anweisung werden zuerst von
:var:`config.say_arguments_callback` verarbeitet (falls nicht
``None``). Verbleibende Argumente werden dann an den Charakter
übergeben, der sie so behandelt, als wären sie bei der Definition des
Charakters angegeben worden. Im Beispiel oben wird der Dialog also in
Grün angezeigt. Das Schlüsselwort ``_with_none`` überschreibt das
Attribut ``with_none`` des Charakters.

Der Parameter ``interact`` ist ein Sonderfall: Wurde er bei der
Definition des ``Character`` auf ``False`` gesetzt, überschreibt
``interact=True`` dies nicht – es findet in diesem Fall also keine
Interaktion statt.

Beachte, dass :var:`config.say_arguments_callback` bei jeder Ausführung
einer ``say``-Anweisung aufgerufen wird, nicht nur bei übergebenen
Argumenten. Das ist nützlich für bedingte Überschreibungen von
Charakteranpassungen. Zum Beispiel::

    init python:
        def say_arguments_callback(char, *args, **kwargs):
            if colorblind_mode:
                kwargs["what_color"] = "#000"
            return args, kwargs

    define config.say_arguments_callback = say_arguments_callback

.. _monologue-mode:

Monolog-Modus (Monologue Mode)
------------------------------

Einige Visual Novels enthalten längere Erzählpassagen oder mehrere
Dialogblöcke desselben Charakters. In solchen Fällen ist es etwas
redundanter, Namen und Anführungszeichen mehrfach zu wiederholen.

Dafür unterstützt Ren'Py den Monolog-Modus. Steht Dialog in
dreifachen Anführungszeichen, teilt Ren'Py ihn an Leerzeilen in
Blöcke auf. Jeder Block erzeugt eine eigene ``say``-Anweisung. Hier ein
Beispiel mit drei Erzählblöcken und drei Dialogzeilen::

    """
    This is the first line of narration. It's longer than the other two
    lines, so it has to wrap.

    This is the second line of narration.

    This is the third line of narration.
    """

    e """
    This is the first line of dialogue. It's longer than the other two
    lines, so it has to wrap.

    This is the second line of dialogue.

    This is the third line of dialogue.
    """

Zusätzliche Klauseln wie Argumente oder Attribute sind zwar erlaubt,
werden aber an jede Zeile des Monologs übergeben, was oft weniger
nützlich ist.

Möchtest du die Abstände zwischen den Blöcken weglassen, schreibe
``rpy monologue single`` auf oberster Ebene der Datei, vor der ersten
Monologzeile.

Um dies stattdessen zu deaktivieren und den gesamten Text zwischen
dreifachen Anführungszeichen unter Beibehaltung der Zeilenumbrüche als
einzige Nachricht anzuzeigen, nutze ``rpy monologue none``.

Der Store ``character``
-----------------------

*Hauptartikel:* :ref:`named-stores`

Die ``say``-Anweisung durchsucht den benannten Store ``character`` vor
dem Standard-Store. Soll ein Charakter denselben Namen tragen wie eine
Variable im Standard-Store, lässt er sich so definieren::

    define character.e = Character("Eileen")

Dieser Charakter kann dann parallel zu einer Variable im Standard-Store
verwendet werden::

    default e = 0

    label start:

        # This is still a terrible variable name.
        $ e = 100

        e "Our current energy is [e] units."

Das ist besonders nützlich, um variable Informationen über einen
Charakter in einem eigenen Namensraum zu verwalten, ohne mit der
``say``-Anweisung in Konflikt zu geraten::

    define character.naomi = Character("Naomi Nagata", who_color="#8c8")
    default naomi = PersonClass(engineering=5, max_g_force=.7) # can be an object...
    define character.fred = Character("Fred Johnson", who_color="#72f")
    default fred.money = 1000 # ...or a dedicated named store
    default fred.rank = "Colonel"

    label traded:
        fred "Here you go."
        $ fred.money -= 50
        $ naomi.money += 50
        naomi "Thanks ! I knew you would value my class-[naomi.engineering] engineering skills."

Alternative Darstellungen
------------------------

:doc:`nvl_mode` : Ein Modus, der Dialoge über den gesamten Bildschirm
anzeigt.

:doc:`bubble` : Ein Modus, der Dialoge in interaktiv positionierbaren
Sprechblasen anzeigt.

Siehe auch
----------

:doc:`statement_equivalents` : Wie sich die meisten hier beschriebenen
Funktionen in einem Python-Kontext nutzen lassen – allerdings mit
einigen Nachteilen und Einschränkungen.

:func:`renpy.last_say` : Liefert Informationen über die letzte
``say``-Anweisung.
