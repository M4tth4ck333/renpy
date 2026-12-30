Schnellstart (Quickstart)
=========================

Willkommen zum Ren'Py-Schnellstart-Handbuch. Ziel dieses Handbuchs ist es,
zu zeigen, wie du in wenigen einfachen Schritten ein Ren'Py-Spiel von Grund
auf erstellst. Dazu zeigen wir, wie ein einfaches Spiel – *The Question* –
entsteht.

Der Ren'Py-Launcher
-------------------


Bevor du mit der Entwicklung eines Spiels beginnst, solltest du dir etwas
Zeit nehmen, um die Funktionsweise des Ren'Py-Launchers kennenzulernen. Mit
dem Launcher kannst du Ren'Py-Projekte erstellen, verwalten, bearbeiten und
starten.

**Erste Schritte.** Zum Einstieg solltest du
`Ren'Py herunterladen <https://www.renpy.org/latest.html>`_.

Sobald du Ren'Py heruntergeladen hast, entpacke es und starte es.

- Unter Windows doppelklicke auf die heruntergeladene ausführbare Datei. Sie
  entpackt Ren'Py in einen Ordner namens :file:`renpy-{<version>}`. Wechsle
  in diesen Ordner und starte :file:`renpy.exe`. (Bei ausgeblendeten
  Dateiendungen wird sie möglicherweise als :file:`renpy` angezeigt.)

- Unter macOS doppelklicke auf das heruntergeladene Disk-Image, um es als
  Laufwerk einzubinden. Wenn sich das Laufwerk öffnet, kopiere den Ordner
  :file:`renpy-{<version>}` an eine andere Stelle. (Wohin ist egal, aber er
  muss aus dem schreibgeschützten Disk-Image herausbewegt werden. Verschiebe
  die ``renpy``-App nicht aus ihrem Ordner – dort funktioniert sie nicht.)
  Wechsle dann in den Ordner und starte die Anwendung :file:`renpy`.

- Unter Linux entpacke das Tarball-Archiv, wechsle in das Verzeichnis
  :file:`renpy-{<version>}` und starte dann :file:`renpy.sh`.

Danach sollte der Ren'Py-Launcher starten.

Der Ren'Py-Launcher wurde in mehrere Sprachen übersetzt. Um die Sprache zu
ändern, wähle unten rechts „preferences“ und anschließend die gewünschte
Sprache.

**Ein Projekt auswählen und starten.** Zunächst solltest du dir ansehen,
wie das fertige Spiel *The Question* aussieht. Starte dazu den
Ren'Py-Launcher und wähle auf dem ersten Bildschirm „The Question“. Wähle
„Launch Project“, um *The Question* zu starten.

Zurück zur Ren'Py-Demo gelangst du auf demselben Weg, indem du statt „The
Question“ „Tutorial“ wählst.

.. ifconfig:: renpy_figures


    .. figure:: quickstart/launcher.png
        :width: 100%

        Der Hauptbildschirm des Ren'Py-Launchers.

    .. figure:: quickstart/project_name.png
        :width: 100%

        Benennen eines neuen Projekts.

    .. figure:: quickstart/resolution.png
        :width: 100%

        Auswählen der Projektauflösung.

    .. figure:: quickstart/color.png
        :width: 100%

        Auswählen der Akzent- und Hintergrundfarben für das Standard-Theme.


**Ein neues Projekt erstellen.**
Erstelle ein neues Projekt, indem du im Launcher „Create New Project“
wählst.

Wenn du zum ersten Mal ein Projekt erstellst, bittet Ren'Py dich
möglicherweise, das Projektverzeichnis auszuwählen. Das ist ein Verzeichnis
(auch Ordner genannt), in dem neue Projekte angelegt werden und das nach
bestehenden Projekten durchsucht wird. Der Verzeichnisauswahldialog öffnet
sich unter Umständen hinter Ren'Py – schau also dort nach.

Der Launcher fragt dich anschließend nach einem Projektnamen. Da „The
Question“ bereits vergeben ist, gib etwas anderes ein, etwa „My Question“,
und drücke Eingabe.

Danach bittet der Launcher dich, die Projektauflösung zu wählen. ``1280x720``
ist ein guter Kompromiss zwischen Spielgröße und Bildqualität. Für dieses
Tutorial wählen wir ``1280x720``, passend zur Grafik von „The Question“,
und klicken auf „Continue“.

Anschließend bittet der Launcher dich, ein Farbschema zu wählen – eine
Akzent- und eine Hintergrundfarbe für das neue GUI. Was du hier wählst, ist
zunächst egal; nimm einfach etwas, das dir gefällt, und klicke auf
„Continue“.

Ren'Py arbeitet nun kurz und erzeugt eine einfache Spielvorlage. Die Vorlage
verwendet Platzhalter-Grafiken und -Texte, ist aber lauffähig und
unterstützt erwartete Funktionen wie Rollback, Laden und Speichern. Wähle
„Launch Project“, um sie zu starten.


Ein einfaches Spiel
-------------------

::

    label start:

        "Sylvie" "Hi there! How was class?"

        "Me" "Good..."

        "I can't bring myself to admit that it all went in one ear and out the other."

        "Me" "Are you going home now? Wanna walk back with me?"

        "Sylvie" "Sure!"

Das ist ein sehr einfaches Ren'Py-Spiel. Es enthält weder Bilder noch Musik,
zeigt aber eine Unterhaltung zwischen zwei Charakteren und eine
Erzählzeile.

Um das auszuprobieren, wähle im oberen Bildschirm des Launchers das Projekt
„My Question“ und klicke unter „Edit File“ auf „script.rpy“. Falls es dein
erstes Mal ist, bittet Ren'Py dich, einen Editor auszuwählen. Für neue
Ersteller empfehlen wir Visual Studio Code – es ist nicht nur eine solide
Wahl, der Launcher kann es auch für dich herunterladen. Anschließend öffnet
sich die Skriptdatei im Editor.

Sobald sich der Editor öffnet, lösche alles in :file:`script.rpy`. Wir
fangen bei null an und brauchen den vorhandenen Inhalt nicht. Kopiere das
obige Beispiel in :file:`script.rpy` und speichere die Datei.

Jetzt kannst du das Beispiel ausführen. Kehre zum Launcher zurück und wähle
„Launch Project“. Ren'Py startet. Beachte, wie Ren'Py dir ohne Mehraufwand
Menüs bereitstellt, mit denen du das Spiel laden und speichern sowie
verschiedene Einstellungen ändern kannst. Wenn du bereit bist, klicke auf
„Launch Project“ und spiele das Beispielspiel durch.

Dieses Beispiel zeigt einige der häufig verwendeten Ren'Py-Anweisungen.

Die erste Zeile ist eine :ref:`label-Anweisung <label-statement>`. Mit ihr
wird einer Stelle im Programm ein Name gegeben. Hier legen wir ein Label
namens ``start`` an. Das ``start``-Label ist besonders, weil Ren'Py-Skripte
dort beginnen, wenn der Nutzer im Hauptmenü auf „Start Game“ klickt.

Die übrigen Zeilen sind :ref:`say-Anweisungen <say-statement>`. Es gibt zwei
Formen der ``say``-Anweisung. Die erste ist eine Zeichenkette (beginnend mit
einem doppelten Anführungszeichen, mit Zeichen dazwischen und endend mit
einem doppelten Anführungszeichen) in einer eigenen Zeile; sie dient für
Erzähltexte und die Gedanken der Hauptfigur. Die zweite Form besteht aus zwei
Zeichenketten und dient für Dialoge: Die erste ist der Name des Charakters,
die zweite das, was er sagt.

Beachte, dass alle ``say``-Anweisungen um vier Leerzeichen eingerückt sind.
Das liegt daran, dass sie einen Block unterhalb der ``label``-Anweisung
bilden. In Ren'Py müssen Blöcke relativ zur vorherigen Anweisung eingerückt
sein, und alle Anweisungen eines Blocks müssen gleich weit eingerückt sein.

Enthalten Zeichenketten doppelte Anführungszeichen, muss ihnen ein
Backslash vorangestellt werden. Zum Beispiel:

::

    ###
        "Sylvie" "Did you ever hear Lincoln's famous saying, \"The problem with Internet quotations is that many of them are not genuine.\""

Auch wenn dieses einfache Spiel optisch noch nicht viel hermacht, zeigt es,
wie leicht sich in Ren'Py etwas Lauffähiges aufbauen lässt. Bilder fügen
wir gleich hinzu – zuerst sehen wir uns an, wie Charaktere definiert werden.

Charaktere (Characters)
-----------------------

*Hauptartikel:* :ref:`defining-character-objects`

Ein Problem des ersten Beispiels ist, dass du bei jedem Sprechen wiederholt
den Namen des Charakters eintippen musst. In einem dialoglastigen Spiel kann
das viel Tipparbeit sein. Außerdem werden beide Charakternamen gleich
dargestellt, in der beim Start gewählten Akzentfarbe. Um das zu beheben,
lässt Ren'Py dich Charaktere vorab definieren. So kannst du einen kurzen
Namen mit einem Charakter verknüpfen und die Farbe des Charakternamens
ändern.

::

    define s = Character('Sylvie', color="#c8ffc8")
    define m = Character('Me', color="#c8c8ff")

    label start:

        s "Hi there! How was class?"

        m "Good..."

        "I can't bring myself to admit that it all went in one ear and out the other."

        s "Are you going home now? Wanna walk back with me?"

        m "Sure!"


Die erste und zweite Zeile definieren Charaktere. Die erste Zeile definiert
einen Charakter mit dem Kurznamen ``"s"``, dem langen Namen ``"Sylvie"``
und einem grünlichen Farbton für den Namen. (Die Farben sind
Rot-Grün-Blau-Hex-Tripel wie auf Webseiten.)

Die zweite Zeile erstellt einen Charakter mit dem Kurznamen ``"m"``, dem
langen Namen ``"Me"`` und einem bläulichen Namen. Weitere Charaktere lassen
sich definieren, indem eine der ``Character``-Zeilen kopiert und Kurzname,
langer Name sowie Farbe angepasst werden.

Außerdem haben wir die ``say``-Anweisungen so geändert, dass sie statt einer
Namenszeichenkette Charakter-Objekte verwenden. Damit weist du Ren'Py an,
die definierten Charaktere zu nutzen.

Bilder (Images)
---------------

*Hauptartikel:* :doc:`displaying_images`

Eine Visual Novel ist ohne Bilder nur halb so schön. Hier ist eine weitere
Szene aus „The Question“. Sie enthält auch Anweisungen, die dem Spieler
Bilder anzeigen. Du kannst den vorherigen Skriptabschnitt vollständig
dadurch ersetzen, wenn du es ausprobieren möchtest.

::

    define s = Character('Sylvie', color="#c8ffc8")
    define m = Character('Me', color="#c8c8ff")

    label start:

        scene bg meadow

        "After a short while, we reach the meadows just outside the neighborhood where we both live."

        "It's a scenic view I've grown used to. Autumn is especially beautiful here."

        "When we were children, we played in these meadows a lot, so they're full of memories."

        m "Hey... Umm..."

        show sylvie green smile

        "She turns to me and smiles. She looks so welcoming that I feel my nervousness melt away."

        "I'll ask her...!"

        m "Ummm... Will you..."

        m "Will you be my artist for a visual novel?"

        show sylvie green surprised

        "Silence."

Dieser Skriptabschnitt führt zwei neue Anweisungen ein. Die
``scene``-Anweisung in Zeile 6 löscht alle Bilder und zeigt ein
Hintergrundbild an. Die ``show``-Anweisungen in den Zeilen 16 und 26
zeigen ein Sprite über dem Hintergrund bzw. tauschen das angezeigte Sprite
aus.

In Ren'Py hat jedes Bild einen Namen. Der Name besteht aus einem Tag und
optional einem oder mehreren Attributen. Sowohl Tag als auch Attribute
sollten mit einem Buchstaben beginnen und nur Buchstaben, Ziffern und
Unterstriche enthalten. Zum Beispiel:

- In der ``scene``-Anweisung in Zeile 6 ist der Tag ``"bg"`` und das
  Attribut ``"meadow"``. Konventionsgemäß sollten Hintergrundbilder den Tag
  ``bg`` verwenden.

- In der ersten ``show``-Anweisung in Zeile 16 ist der Tag ``"sylvie"``
  und die Attribute sind ``"green"`` und ``"smile"``.

- In der zweiten ``show``-Anweisung in Zeile 26 ist der Tag ``"sylvie"``
  und die Attribute sind ``"green"`` und ``"surprised"``.

Es kann immer nur ein Bild mit einem bestimmten Tag gleichzeitig angezeigt
werden. Wird ein zweites Bild mit demselben Tag angezeigt, ersetzt es das
erste Bild – wie in Zeile 26.


Ren'Py sucht nach Bilddateien im ``images``-Verzeichnis, das du über
„images“ im Bereich „Open Directory“ des Launchers erreichst. Ren'Py
erwartet Charaktergrafiken als PNG-, WEBP- oder AVIF-Datei, während
Hintergrundgrafiken JPG-, JPEG-, PNG-, WEBP- oder AVIF-Dateien sein
sollten. SVG-Dateien werden ebenfalls unterstützt, aber meist zur
Anpassung der Oberfläche genutzt. Der Dateiname ist sehr wichtig: Die
Endung wird entfernt, der Name wird in Kleinbuchstaben umgewandelt, und das
ergibt den Bildnamen.

Befinden sich beispielsweise die folgenden Dateien im ``images``-Verzeichnis,
definieren sie die entsprechenden Bilder:

- ``"bg meadow.jpg"`` -> ``bg meadow``
- ``"sylvie green smile.png"`` -> ``sylvie green smile``
- ``"sylvie green surprised.png"`` -> ``sylvie green surprised``

Da Dateinamen in Kleinbuchstaben umgewandelt werden, gilt auch:

- ``"Sylvie Green Surprised.png"`` -> ``sylvie green surprised``

Bilder können in Unterverzeichnissen (Unterordnern) unterhalb von
``images`` liegen. Der Verzeichnisname wird ignoriert, und nur der
Dateiname bestimmt den Bildnamen.

**Hide-Anweisung.**
Ren'Py unterstützt außerdem die ``hide``-Anweisung, die das angegebene Bild
ausblendet.

::

    label leaving:

        s "I'll get right on it!"

        hide sylvie

        "..."

        m "That wasn't what I meant!"

In der Praxis brauchst du ``hide`` recht selten. ``show`` lässt sich nutzen,
wenn ein Charakter seine Emotion ändert, während ``scene`` verwendet wird,
wenn alle gehen. ``hide`` brauchst du nur, wenn ein Charakter geht und die
Szene gleich bleibt.

**Image-Anweisung.**
Manchmal möchte ein Ersteller Bilder nicht automatisch von Ren'Py
definieren lassen. Dafür gibt es die ``image``-Anweisung. Sie sollte auf
oberster Ebene der Datei stehen (nicht eingerückt und vor ``label start``)
und kann einen Bildnamen einer Bilddatei zuordnen. Zum Beispiel::

    image logo = "renpy logo.png"
    image eileen happy = "eileen_happy_blue_dress.png"

Die ``image``-Anweisung wird zur Init-Zeit ausgeführt – vor ``label start``
und dem restlichen Spielskript, das mit dem Spieler interagiert.

Die ``image``-Anweisung kann auch für komplexere Aufgaben verwendet werden;
das wird :doc:`an anderer Stelle <displaying_images>` behandelt.


Übergänge (Transitions)
-----------------------

*Hauptartikel:* :doc:`transitions`

Im obigen Skript ploppen Bilder augenblicklich ein und aus. Da der Wechsel
des Orts oder das Betreten bzw. Verlassen einer Szene wichtig ist,
unterstützt Ren'Py Übergänge (Transitions), mit denen sich Effekte auf
Änderungen der Anzeige anwenden lassen.

Übergänge verändern die Anzeige vom Zustand am Ende der letzten Interaktion
(Dialog, Menü oder Übergang – neben anderen Anweisungen) zu dem Zustand
nach Ausführung von ``scene``-, ``show``- und ``hide``-Anweisungen.

::

    label start:

        scene bg meadow
        with fade

        "After a short while, we reach the meadows just outside the neighborhood where we both live."

        "It's a scenic view I've grown used to. Autumn is especially beautiful here."

        "When we were children, we played in these meadows a lot, so they're full of memories."

        m "Hey... Umm..."

        show sylvie green smile
        with dissolve

        "She turns to me and smiles. She looks so welcoming that I feel my nervousness melt away."

        "I'll ask her...!"

        m "Ummm... Will you..."

        m "Will you be my artist for a visual novel?"

Die ``with``-Anweisung nimmt den Namen des zu verwendenden Übergangs
entgegen. Der häufigste ist ``dissolve``, der weich von einem Screen zum
nächsten überblendet. Ein weiterer nützlicher Übergang ist ``fade``, der den
Bildschirm schwarz ausblendet und den neuen Screen einblendet.

Steht ein Übergang nach mehreren ``scene``-, ``show``- oder
``hide``-Anweisungen, gilt er für alle gleichzeitig. Wenn du schreibst::

    ###
        scene bg meadow
        show sylvie green smile
        with dissolve

werden sowohl ``"bg meadow"`` als auch ``"sylvie green smile"``
gleichzeitig eingeblendet. Um sie nacheinander einzublenden, brauchst du
zwei ``with``-Anweisungen::

    ###
        scene bg meadow
        with dissolve
        show sylvie green smile
        with dissolve

Das blendet zuerst die Wiese ein und dann Sylvie. Möchtest du die Wiese
sofort anzeigen und Sylvie danach einblenden, kannst du schreiben::

    ###
        scene bg meadow
        with None
        show sylvie smile
        with dissolve

Hier bezeichnet ``None`` einen speziellen Übergang, der Ren'Pys Vorstellung
des vorherigen Screens aktualisiert, ohne dem Spieler etwas anzuzeigen.

Positionen (Positions)
----------------------

*Hauptartikel:* :doc:`transforms`

Standardmäßig werden Bilder horizontal zentriert angezeigt, wobei ihre
Unterkante den unteren Bildschirmrand berührt. Für Hintergründe und einzelne
Charaktere passt das meist; zeigt man jedoch mehrere Charaktere gleichzeitig,
ist eine andere Position sinnvoll. Auch aus erzählerischen Gründen kann es
passen, einen Charakter umzupositionieren.

::

   ###
        show sylvie green smile at right

Dazu fügst du der ``show``-Anweisung eine ``at``-Klausel hinzu. Sie nimmt
eine Position entgegen und zeigt das Bild an dieser Stelle. Ren'Py enthält
mehrere vordefinierte Positionen: ``left`` für die linke Bildschirmseite,
``right`` für die rechte Seite, ``center`` für horizontale Zentrierung (der
Standard) und ``truecenter`` für horizontale und vertikale Zentrierung.

Ersteller können eigene Positionen und sogar komplexe Bewegungen
definieren – das sprengt jedoch den Rahmen dieses Schnellstarts.

Musik und Sound
---------------

*Hauptartikel:* :doc:`audio`

Die meisten Ren'Py-Spiele spielen Musik im Hintergrund. Musik wird mit der
``play music``-Anweisung abgespielt. Sie nimmt einen Dateinamen entgegen,
der als Audiodatei interpretiert wird. Audiodateinamen beziehen sich auf
das ``game``-Verzeichnis. Audiodateien sollten im Format Opus, Ogg Vorbis
oder MP3 vorliegen.

Zum Beispiel::

    ###
        play music "audio/illurock.ogg"

Beim Wechseln der Musik lassen sich ``fadeout``- und ``fadein``-Klauseln
angeben, um die alte Musik aus- und die neue einzublenden. ::

    ###
        play music "audio/illurock.ogg" fadeout 1.0 fadein 1.0

Die ``queue music``-Anweisung spielt eine Audiodatei ab, sobald die aktuelle
Datei beendet ist. ::

    ###
        queue music "audio/next_track.opus"

Musik lässt sich mit ``stop music`` anhalten, was optional ebenfalls eine
``fadeout``-Klausel akzeptiert. ::

    ###
        stop music

Soundeffekte werden mit ``play sound`` abgespielt. Anders als Musik loopen
Soundeffekte nicht. ::

    ###
        play sound "audio/effect.ogg"


Liegt eine Datei im Verzeichnis :file:`game/audio` und lässt sich ihr Name
ohne Dateiendung als Python-Variable verwenden (beginnt also mit einem
Buchstaben und enthält nur Buchstaben, Ziffern und Unterstriche), kannst du
sie ohne Anführungszeichen abspielen.

Existiert beispielsweise :file:`game/audio/illurock.ogg`, kannst du
schreiben::

    ###
        play music illurock

Weitere Details findest du im :ref:`Audio-Namensraum <audio-namespace>`.


.. _pause-statement:

Pause-Anweisung (Pause Statement)
---------------------------------

Die ``pause``-Anweisung lässt Ren'Py pausieren, bis ein Mausklick erfolgt. ::

    ###
        pause

Wird eine Zahl angegeben, endet die Pause nach Ablauf dieser Sekundenanzahl. ::

    ###
        pause 3.0


Das Spiel beenden
-----------------

Du kannst das Spiel beenden, indem du ``return`` ausführst, ohne zuvor
etwas aufgerufen zu haben. Davor sollte im Spiel ein Hinweis auf das Ende
erscheinen, vielleicht mit Endnummer oder -name. ::

    ###
        ".:. Good Ending."

        return

Mehr brauchst du nicht für eine Kinetic Novel – ein Spiel ohne
Auswahlmöglichkeiten. Als Nächstes sehen wir uns an, wie man ein Spiel mit
Menüs erstellt.

Menüs, Labels und Jumps
-----------------------

*Hauptartikel:* :doc:`menus` *und* :doc:`label`

Die ``menu``-Anweisung erlaubt es, dem Spieler eine Auswahl vorzulegen::

    ###
        s "Sure, but what's a \"visual novel?\""

    menu:

        "It's a videogame.":
            jump game

        "It's an interactive book.":
            jump book

    label game:

        m "It's a kind of videogame you can play on your computer or a console."

        jump marry

    label book:

        m "It's like an interactive book that you can read on a computer or a console."

        jump marry

    label marry:

        "And so, we become a visual novel creating duo."

Dieses Beispiel zeigt, wie ein Menü in Ren'Py eingesetzt wird. Die
``menu``-Anweisung leitet eine Auswahl im Spiel ein. Sie nimmt einen
eingerückten Block aus Zeilen entgegen, die jeweils aus einer Zeichenkette
gefolgt von einem Doppelpunkt bestehen. Das sind die Menüoptionen, die dem
Spieler angezeigt werden. Jede Menüoption besitzt ihren eigenen eingerückten
Block, der ausgeführt wird, wenn die Option gewählt wurde.

In diesem Beispiel führt jede der beiden Optionen eine einzelne
``jump``-Anweisung aus. ``jump`` übergibt die Steuerung an ein Label, das
mit ``label`` definiert wurde. Nach einem ``jump`` werden die
Skriptanweisungen nach dem Label ausgeführt.

Nachdem Sylvie im obigen Beispiel ihre Frage gestellt hat, erhält der
Spieler ein Menü mit zwei Optionen. Wählt er „It's a videogame.“, wird die
erste ``jump``-Anweisung ausgeführt und Ren'Py springt zum Label ``game``.
Dort sagt die Ich-Figur „It's a story with pictures and music.“, und
danach springt Ren'Py zum Label ``marry``.

Steht am Ende des Blocks zu einem Label kein ``jump``, macht Ren'Py mit der
nächsten Anweisung weiter. Die letzte ``jump``-Anweisung hier ist technisch
unnötig, macht den Spielablauf aber klarer.

Labels können in jeder ``.rpy``-Datei im ``game``-Verzeichnis definiert
werden. Der Dateiname ist für Ren'Py egal, nur die darin enthaltenen Labels
zählen. Du kannst dir alle ``.rpy``-Dateien wie eine einzige große
``.rpy``-Datei vorstellen, in der ``jump`` die Steuerung weitergibt. So
bleibst du flexibel beim Strukturieren größerer Skripte.

Flags mit Default-, Python- und If-Anweisungen unterstützen
------------------------------------------------------------

*Hauptartikel:* :doc:`python` *und* :doc:`conditional`

Während manche Spiele nur mit den oben genannten Anweisungen auskommen,
benötigen andere Daten, die gespeichert und später abgerufen werden können.
Zum Beispiel kann sich ein Spiel eine Entscheidung merken, zu einem
gemeinsamen Skriptteil zurückkehren und später darauf reagieren. Das ist
einer der Gründe für die eingebettete Python-Unterstützung in Ren'Py.

Hier zeigen wir, wie ein Flag mit Informationen über eine getroffene Wahl
gespeichert wird. Initialisiere das Flag mit ``default`` vor
``label start``. ::

    # True if the player has decided to compare a VN to a book.
    default book = False

    label start:

        s "Hi there! How was class?"

Das Flag ``book`` startet initialisiert mit dem speziellen Wert ``False``
(wie im Rest von Ren'Py ist die Groß-/Kleinschreibung wichtig), was
bedeutet, dass es nicht gesetzt ist. Wird der Buch-Pfad gewählt, können wir
es über eine Python-Zuweisung auf ``True`` setzen. ::


    label book:

        $ book = True

        m "It's like an interactive book that you can read on a computer or a console."

        jump marry

Zeilen, die mit einem Dollarzeichen beginnen, werden als Python-Anweisungen
interpretiert. Die Zuweisung weist einer Variable einen Wert zu. Ren'Py
unterstützt noch weitere Arten, Python einzubinden – etwa mehrzeilige
Python-Blöcke –, die in anderen Kapiteln dieses Handbuchs behandelt
werden.

Um das Flag zu prüfen, verwende die ``if``-Anweisung::

        if book:

            "Our first game is based on one of Sylvie's ideas, but afterwards I get to come up with stories of my own, too."

Ist die Bedingung wahr, wird der Skriptblock ausgeführt; sonst wird er
übersprungen. Die ``if``-Anweisung kann auch eine ``else``-Klausel
enthalten, die einen Block für den Fall einleitet, dass die Bedingung
falsch ist. ::

        if book:

            "Our first game is based on one of Sylvie's ideas, but afterwards I get to come up with stories of my own, too."

        else:

            "Sylvie helped with the script on our first video game."

Python-Variablen müssen keine einfachen ``True``/``False``-Werte sein. Sie
können den Spielernamen, einen Punktestand oder beliebige andere Werte
speichern. Da Ren'Py die vollständige Programmiersprache Python einbindet,
ist vieles möglich.

Dateien in der Vorlage (Files In Template)
-----------------------------------------

Der ``game``-Ordner im erstellten Projekt enthält die folgenden Ordner und
Dateien.

**audio/**
    Dieser Ordner ist für Audiodateien vorgesehen. Weitere Details siehe
    :doc:`audio`.

**cache/**
    Dieser Ordner enthält Cache-Dateien. Du musst diese Dateien nicht
    bearbeiten.

**gui/**
    Dieser Ordner enthält Bilder, die vom GUI verwendet werden. Weitere
    Details siehe :ref:`GUI-Anpassungsleitfaden <gui>`.

**images/**
    Dieser Ordner ist für Bilddateien vorgesehen. Weitere Details siehe
    :doc:`displaying_images`.

**tl/**
    Dieser Ordner enthält Übersetzungsdateien. Weitere Details siehe
    :doc:`translation`.

**gui.rpy**
    In dieser Datei sind die GUI-Variablen definiert. Weitere Details siehe
    :ref:`GUI-Anpassungsleitfaden <gui>`.

**options.rpy**
     In dieser Datei sind Config- und Build-Variablen sowie ein Teil der
     Preferences- und GUI-Variablen definiert. Weitere Details siehe
     :doc:`config`, :doc:`preferences`, :doc:`build` und den
     :ref:`GUI-Anpassungsleitfaden <gui>`.

**screens.rpy**
     In dieser Datei sind Screens definiert. Du solltest sie für
     :ref:`fortgeschrittenere GUI-Anpassungen <more_advanced_gui>`
     bearbeiten. Siehe außerdem :doc:`style`, :doc:`style_properties`,
     :doc:`screens`, :doc:`screen_actions`, :doc:`screen_special` und
     :doc:`screen_optimization`.

**script.rpy**
    Diese Datei ist gedacht, um weitere Skripte mit einem Szenario
    einzubinden. Du kannst außerdem beliebige ``.rpy``-Dateien hinzufügen
    oder löschen. Weitere Details siehe :doc:`language_basics`.

**\*.rpyc**
    Diese Dateien entstehen beim Kompilieren der jeweiligen ``.rpy``-Dateien,
    um die Ladezeit zu verkürzen. Du musst sie nicht bearbeiten, ohne die
    zugehörige ``.rpy``-Datei zu löschen. Weitere Details siehe
    :doc:`language_basics`.

Dein Spiel veröffentlichen (Releasing Your Game)
------------------------------------------------

Sobald du ein Spiel erstellt hast, gibt es vor der Veröffentlichung einige
Dinge zu erledigen:

**Auf eine neue Ren'Py-Version prüfen.**
    Neue Versionen von Ren'Py erscheinen regelmäßig, um Fehler zu beheben
    und neue Funktionen hinzuzufügen. Vor der Veröffentlichung solltest du
    im Launcher auf „update“ klicken, um Ren'Py auf den neuesten Stand zu
    bringen. Du kannst neue Versionen auch herunterladen und eine
    Änderungsliste unter
    `https://www.renpy.org/latest.html <https://www.renpy.org/latest.html>`_
    einsehen.

    In seltenen Fällen erfordern Änderungen an Ren'Py eine Anpassung deines
    Spielskripts. :doc:`incompatible` enthält eine Liste dieser Änderungen.

**Das Skript prüfen.**
    Wähle auf der Startseite des Launchers „Check Script (Lint)“. Das prüft
    dein Spiel auf potenzielle Fehler. Da einige dieser Fehler nur Nutzer auf
    anderen Plattformen betreffen, ist es wichtig, alle Fehler zu verstehen
    und in der Regel zu beheben – selbst wenn du das Problem auf deinem
    eigenen Computer nicht siehst.

**Distributionen erstellen.**
    Wähle auf der Startseite des Launchers „Build Distributions“. Auf Basis
    der Informationen in ``options.rpy`` erstellt der Launcher ein oder
    mehrere Archivdateien mit deinem Spiel.

**Testen.**
    Lint ersetzt keine gründlichen Tests. Es liegt in deiner Verantwortung,
    dein Spiel vor der Veröffentlichung zu prüfen. Bitte Freunde um
    Beta-Tests – Tester finden oft Probleme, die du selbst übersiehst.

**Veröffentlichen.**
    Sobald das Spiel fertig und getestet ist, solltest du die erzeugten
    Archive im Web veröffentlichen, wo andere sie sehen können. (Wenn du
    keine eigene Website hast, hostet
    `https://itch.io <https://itch.io>`_ viele Visual Novels.) Herzlichen
    Glückwunsch – du hast deine erste Visual Novel veröffentlicht!

    Es gibt einige Orte, an denen ein Spiel angekündigt werden kann:

- Die `Ren'Py Games List <https://games.renpy.org>`_ hilft uns dabei, den
  Überblick über entstehende Ren'Py-Spiele zu behalten.

- Der Bereich „Completed Games“ im
  `Lemma Soft Forums <https://lemmasoft.renai.us/forums/viewforum.php?f=11>`_
  ist ein guter Ort, um anderen Entwicklern von deinem Spiel zu berichten.

Fortgeschrittenere Möglichkeiten zur Anpassung des Distribution-Builds
findest du im Abschnitt :doc:`build`.

Skript von „The Question“
-------------------------

Das vollständige Skript von *The Question* findest du
:ref:`hier <thequestion>`.

Wie geht es weiter?
-------------------

Dieser Schnellstart kratzt kaum an der Oberfläche dessen, was Ren'Py
kann. Der Kürze halber haben wir viele Funktionen ausgelassen und andere
vereinfacht – mit Fokus auf dem Minimum, das für eine Visual Novel nötig
ist.

Um ein Gefühl dafür zu bekommen, was in Ren'Py möglich ist, spiele bitte das
Tutorial durch und vielleicht einige der Spiele auf der
`Ren'Py-Website <https://www.renpy.org>`_. Vielleicht möchtest du auch den
Rest dieses Handbuchs lesen, beginnend mit dem
:ref:`GUI-Anpassungsleitfaden <gui>`.

Darüber hinaus empfehlen wir den Ren'Py-Bereich der
`Lemma Soft Forums <https://lemmasoft.renai.us/forums>`_, der einen Bereich
für Fragen sowie ein Kochbuch mit Bibliotheken und Beispielen zur
Wiederverwendung bietet. Die Lemma Soft Forums sind das zentrale Drehkreuz
der Ren'Py-Community, in dem neue Entwickler und ihre Fragen willkommen
sind.

Vielen Dank, dass du dich für die Visual-Novel-Engine Ren'Py entschieden
hast. Wir freuen uns darauf zu sehen, was du damit erschaffst!
