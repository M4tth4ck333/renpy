NVL-Modus-Tutorial (NVL-Mode Tutorial)
======================================

Es gibt zwei Hauptstile der Präsentation, die für Visual Novels verwendet
werden. Spiele im ADV-Stil stellen Dialoge und Erzähltexte Zeile für Zeile
dar – in der Regel in einem Fenster am unteren Bildschirmrand. Spiele im
NVL-Stil stellen mehrere Zeilen gleichzeitig auf dem Bildschirm dar, in
einem Fenster, das den gesamten Bildschirm einnimmt.

In diesem Tutorial erklären wir, wie man mit Ren'Py ein Spiel im
NVL-Modus erstellt. Dieses Tutorial setzt voraus, dass du bereits mit den
Grundlagen von Ren'Py vertraut bist, wie sie im
:doc:`Schnellstart-Handbuch (Quickstart manual) <quickstart>` beschrieben
sind.

Erste Schritte
--------------

Der NVL-Modus lässt sich in zwei Schritten zu einem Ren'Py-Skript
hinzufügen. Der erste Schritt besteht darin, die Charaktere so zu
deklarieren, dass sie den NVL-Modus verwenden; der zweite besteht darin,
am Ende jeder Seite ``nvl clear``-Anweisungen einzufügen.

Beim :ref:`Springen zu einer Zeile (Warping to a line) <warping_to_a_line>`
rekonstruieren NVL-Dialoge und ``nvl clear``-Anweisungen auf dem
wiedergegebenen Pfad die aktuelle Seite und den Dialogverlauf. Die Limits
für die NVL-Liste und die Verlaufslänge gelten weiterhin.

Charaktere lassen sich für den NVL-Modus deklarieren, indem jeder
``Character``-Deklaration der Parameter ``kind=nvl`` hinzugefügt wird.
Wenn wir beispielsweise die Charakter-Deklarationen aus dem
Schnellstart-Handbuch verwenden::

    define s = Character('Sylvie', color="#c8ffc8")
    define m = Character('Me', color="#c8c8ff")

Geändert auf den NVL-Modus werden diese Deklarationen zu::

    define s = Character('Sylvie', kind=nvl, color="#c8ffc8")
    define m = Character('Me', kind=nvl, color="#c8c8ff")

Ein Erzähler (Narrator) im NVL-Modus kann ebenfalls verwendet werden,
indem die folgende Definition aufgenommen wird::

    define narrator = nvl_narrator

Beachte, dass wir auch eine NVL-Modus-Deklaration für ``narrator``
hinzugefügt haben. Der ``narrator``-Charakter wird verwendet, um Zeilen
auszugeben, denen kein anderer Charaktername zugeordnet ist.

Würden wir das Spiel so starten, würden die ersten Zeilen normal
angezeigt, aber nach einer Weile würden Zeilen unterhalb des unteren
Bildschirmsrands erscheinen. Um das Skript in Seiten aufzuteilen, füge
nach jeder Seite eine ``nvl clear``-Anweisung ein.

Das folgende Beispielskript zeigt eine Seitenaufteilung::

    label start:
        "I'll ask her..."

        m "Um... will you..."
        m "Will you be my artist for a visual novel?"

        nvl clear

        "Silence."
        "She is shocked, and then..."

        s "Sure, but what is a \"visual novel?\""

        nvl clear

Auch wenn NVL-Modus-Spiele im Allgemeinen mehr Text pro Absatz haben,
demonstriert dieses Beispiel ein einfaches NVL-Modus-Skript. (Geeignet
für den Einsatz in einer Kinetic Novel ohne Übergänge.)

.. _nvl-monologue-mode:

Der :ref:`Monolog-Modus (Monologue mode) <monologue-mode>` funktioniert
ebenfalls mit dem NVL-Modus. Das Text-Tag ``{clear}`` in einer eigenen
Zeile entspricht einer ``nvl clear``-Anweisung, ohne den Monolog-Modus zu
verlassen. Zum Beispiel::

    label start:
        s """
        This is one block of text in monologue mode.

        This is a second block, on the same page as the first.

        {clear}

        The page just cleared!
        """

.. _nvl-mode-menu:

Menüs im NVL-Modus
------------------

Standardmäßig werden Menüs im ADV-Modus angezeigt und nehmen den gesamten
Bildschirm ein. Es gibt auch eine alternative Menüdarstellung für den
NVL-Modus, die die Menüs unmittelbar nach der aktuellen Seite mit
NVL-Modus-Text anzeigt.

Um auf diese alternative Menüdarstellung zuzugreifen, schreibe::

    define menu = nvl_menu

Das Menü verschwindet, nachdem die Wahl getroffen wurde; daher ist es
meist sinnvoll, auf Menüs ein ``nvl clear`` oder eine Art Hinweis auf die
getroffene Wahl folgen zu lassen.

:ref:`Menü-Argumente (Menu arguments) <menu-arguments>` können ebenfalls
verwendet werden, um ein Menü im NVL-Modus aufzurufen. Dazu wird ein
wahrheitsgemäßes ``nvl``-Argument übergeben, das auf ``True`` gesetzt
ist. Das ist nützlich, wenn NVL-Modus- und ADV-Modus-Menüs in einem
einzigen Spiel gemischt werden. ::

    menu (nvl=True):
        "I prefer NVL-mode.":
            pass

        "ADV-mode is more for me.":
            pass


Das NVL-Modus-Fenster ein- und ausblenden
-----------------------------------------

Das NVL-Modus-Fenster lässt sich mit den Standardanweisungen
``window show`` und ``window hide`` steuern. Um die Standardübergänge
festzulegen, die zum Ein- und Ausblenden des Fensters verwendet werden,
füge Folgendes zu deinem Spiel hinzu::

    init python:
        config.window_hide_transition = dissolve
        config.window_show_transition = dissolve

Das Standard- :var:`config.empty_window` sollte das passende Fenster
automatisch auswählen, aber das Setzen von :var:`config.empty_window` auf
``nvl_show_core`` erzwingt die Anzeige des NVL-Modus-Fensters während
eines Übergangs. ::

    init python:
        config.empty_window = nvl_show_core

Ein Beispiel für die Verwendung der Window-Befehle zum Ein- und Ausblenden
des Fensters::

    label meadow:

        nvl clear

        window hide
        scene bg meadow
        with fade
        window show

        "We reached the meadows just outside our hometown. Autumn was so
         beautiful here."
        "When we were children, we often played here."

        m "Hey... ummm..."

        window hide
        show sylvie smile
        with dissolve
        window show

        "She turned to me and smiled."
        "I'll ask her..."
        m "Ummm... will you..."
        m "Will you be my artist for a visual novel?"

Es gibt außerdem die expliziten Befehle ``nvl show`` und ``nvl hide``,
die das NVL-Modus-Fenster ein- bzw. ausblenden. Sie nehmen einen
optionalen Übergang entgegen und können in Spielen verwendet werden, die
NVL-Modus- und ADV-Modus-Fenster mischen.

Charaktere anpassen
-------------------

Charaktere im NVL-Modus lassen sich auf verschiedene Arten anpassen,
sodass du hoffentlich das Aussehen wählen kannst, das am besten zu deinem
Spiel passt.

1. Das Standard-Aussehen zeigt den Namen des Charakters links und den
   Dialog rechts davon eingerückt. Die Farbe des Namens wird über den
   Parameter ``color`` gesteuert. ::

    define s = Character('Sylvie', kind=nvl, color="#c8ffc8")

2. Ein zweites Aussehen bettet den Namen des Charakters in den Text ein.
   Der gesprochene Dialog wird in Anführungszeichen gesetzt. Beachte, dass
   der Name des Charakters hier zusammen mit dem öffnenden
   Anführungszeichen im Parameter ``what_prefix`` steht. (Das schließende
   Anführungszeichen steht im Parameter ``what_suffix``.) ::

    define s = Character(None, kind=nvl, what_prefix="Sylvie: \"",
                         what_suffix="\"")

3. Ein drittes Aussehen verzichtet vollständig auf den Charakternamen,
   setzt den Dialog aber in Anführungszeichen. ::

    define s = Character(None, kind=nvl, what_prefix="\"", what_suffix="\"")

4. Da es beim dritten Aussehen schwer sein kann zu erkennen, wer spricht,
   können wir den Dialog über den Parameter ``what_color`` einfärben. ::

    define s = Character(None, kind=nvl, what_prefix="\"", what_suffix="\"",
                         what_color="#c8ffc8")

5. Natürlich kann auch ein völlig unangepasster NVL-Modus-Charakter
   verwendet werden, wenn du die vollständige Kontrolle über die Anzeige
   übernehmen möchtest. (Das wird oft für den Erzähler genutzt.) ::

    define s = Character(None, kind=nvl)


Config-Variablen
----------------

Die folgenden Config-Variablen steuern NVL-bezogene Funktionen.

.. var:: config.nvl_layer = "screens"

    Die Ebene (Layer), auf der die NVL-Screens angezeigt werden.

.. var:: config.nvl_list_length = None

    Falls nicht ``None``, die maximale Länge der Liste von NVL-Dialogen.
    Dies kann gesetzt werden (oft in Verbindung damit, den Dialog auf eine
    feste Höhe zu zwingen), um ein endlos scrollendes NVL-Fenster zu
    emulieren.

.. var:: config.nvl_page_ctc = None

    Falls nicht ``None``, der Click-to-Continue-Indikator, der für
    NVL-Modus-Charaktere am Ende einer Seite verwendet wird (also direkt
    gefolgt von einer ``nvl clear``-Anweisung). Dies ersetzt den
    ``ctc``-Parameter von :func:`Character`.

.. var:: config.nvl_page_ctc_position = "nestled"

    Falls nicht ``None``, die Position des Click-to-Continue-Indikators,
    der für NVL-Modus-Charaktere am Ende einer Seite verwendet wird (also
    direkt gefolgt von einer ``nvl clear``-Anweisung). Dies ersetzt den
    ``ctc_position``-Parameter von :func:`Character`.

.. var:: config.nvl_paged_rollback = False

    Falls wahr, erfolgt das Zurückspulen (Rollback) im NVL-Modus jeweils
    um eine ganze Seite.

Python-Funktionen
-----------------

.. include:: inc/nvl


Seitenweises Zurückspulen (Paged Rollback)
------------------------------------------

Seitenweises Zurückspulen bewirkt, dass Ren'Py im NVL-Modus jeweils um
eine NVL-Seite statt um einen einzelnen Textblock zurückspult. Es lässt
sich aktivieren, indem man Folgendes in das Skript aufnimmt::

    init python:
        config.nvl_paged_rollback = True


Skript von „The Question“ (NVL-Modus-Ausgabe)
---------------------------------------------

Das vollständige Skript der NVL-Modus-Ausgabe von „The Question“ findest
du :doc:`hier <thequestion_nvl>`.
