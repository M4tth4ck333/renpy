Interaktiver Regisseur (Interactive Director)
============================================

Der Interaktive Regisseur (Interactive Director) ist ein Werkzeug, mit
dem du das Skript deines Spiels direkt aus Ren'Py heraus bearbeiten
kannst – inklusive einer Live-Vorschau der Änderungen. Er ist kein
vollständiger Ersatz für einen Texteditor, der weiterhin zum Schreiben
von Dialogen, Auswahlen und der Spiellogik benötigt wird.

Stattdessen soll er dich bei der Regiearbeit unterstützen, indem er
folgende Anweisungen hinzufügt:

- Bild-Anweisungen (``say``, ``show`` und ``hide``)
- Übergangs-Anweisungen (``with``)
- Audio-Anweisungen (``play``, ``queue``, ``stop`` und ``voice``)


Den Director verwenden
----------------------

Nach dem Starten des Spiels erreichst du den Director durch Drücken
der Taste ``D`` (ohne ``Shift``). Startest du den Director zum ersten
Mal in einer Sitzung, lädt Ren'Py das Spiel neu, um die für die
Bearbeitung benötigten Daten bereitzustellen.

Der erste Director-Screen zeigt eine Liste der Zeilen, die vor der
aktuellen Zeile ausgeführt wurden. Klicke außerhalb des Zeilenfensters,
um im Skript vorzurücken, oder rolle außerhalb davon zurück. Klicke auf
das ``+`` zwischen zwei Zeilen, um eine Zeile hinzuzufügen, oder auf
das ``✎`` vor einer Zeile, um sie zu bearbeiten.

Beim Bearbeiten einer Zeile lässt sich der Anweisungstyp zusammen mit
den passenden Parametern auswählen. Wähle „Add“, um die neue Zeile
hinzuzufügen, „Change“, um eine bestehende Zeile zu ändern, „Cancel“,
um die Bearbeitung abzubrechen, und „Remove“, um eine bestehende Zeile
zu entfernen.

Klicke nach Abschluss der Bearbeitung auf „Done“.

Variablen
---------

Im Namensraum ``director`` sind mehrere Variablen definiert, die die
Funktionsweise des Interaktiven Regisseurs steuern. Sie lassen sich über
``define`` setzen oder mit Python ändern.


Scene, Show und Hide
^^^^^^^^^^^^^^^^^^^^

.. var:: director.tag_blacklist = { "black", "text", "vtext" }

    Eine Blacklist von Tags, die für die Anweisungen ``show``,
    ``scene`` oder ``hide`` nicht angezeigt werden.

.. var:: director.scene_tags = { "bg" }

    Die Menge an Tags, die für die ``scene``-Anweisung angeboten und
    bei der ``show``-Anweisung ausgeblendet werden.

.. var:: director.show_tags = set()

    Ist diese Menge nicht leer, werden für die ``show``-Anweisung nur
    die darin enthaltenen Tags angeboten.

.. var:: director.transforms = [ "left", "center", "right" ]

    Eine Liste von Transforms, die im Editor angeboten werden. Zusätzlich
    werden alle Transforms, die außerhalb von Ren'Py selbst über die
    ``transform``-Anweisung definiert wurden, an die Liste angehängt und
    anschließend sortiert.

With
^^^^

.. var:: director.transitions = [ "dissolve", "pixellate" ]

    Eine Liste von Übergängen, die für die ``with``-Anweisung zur
    Verfügung stehen. Da Übergänge nicht automatisch erkannt werden
    können, müssen sie manuell hinzugefügt werden.

Play, Queue, Stop und Voice
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. var:: director.audio_channels = [ "music", "sound", "audio" ]

    Die Namen der Audiokanäle, die mit den Anweisungen ``play``,
    ``show`` und ``stop`` verwendet werden können.

.. var:: director.voice_channel = "voice"

    Der Name des Audiokanals, der für Sprachausgabe (Voice) verwendet
    wird.

.. var:: director.audio_patterns = [ "*.opus", "*.ogg", "*.mp3" ]

    Die Standardliste von Audio-Mustern, mit der die verfügbaren Dateien
    in einem Audiokanal abgeglichen werden.

.. var:: director.audio_channel_patterns = { }

    Eine Zuordnung von einem Kanalnamen zur Liste der Audio-Muster, die
    in diesem Kanal verfügbar sind. Ist dies beispielsweise auf
    ``{ 'sound' : [ 'sound/*.opus' ], 'music' : [ 'music/*.opus' ] }``
    gesetzt, erhalten die Kanäle ``music`` und ``sound`` eigene
    Musterlisten.

Zugriff (Access)
^^^^^^^^^^^^^^^^

.. var:: director.button = True

    Bei ``True`` zeigt der Director einen Screen mit einer Schaltfläche
    zum Öffnen des Director-Fensters. Bei ``False`` kann das Spiel einen
    eigenen Zugang bereitstellen, indem es die Aktion
    ``director.Start`` anbietet.

Zeilenabstand (Line Spacing)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. var:: director.spacing = 1

    Der Abstand zwischen einer Director-Zeile (``scene``, ``show``,
    ``hide``, ``with``, ``play``, ``queue`` und ``voice``) und einer
    Nicht-Director-Zeile bzw. umgekehrt. Diese Abstände sollten ``0``
    oder ``1`` Zeile betragen; größere Werte funktionieren unter
    Umständen nicht.

.. var:: director.director_spacing = 0

    Der Abstand zwischen zwei aufeinanderfolgenden Director-Zeilen.

.. var:: director.other_spacing = 0

    Der Abstand zwischen zwei aufeinanderfolgenden Nicht-Director-Zeilen.

Viewport
^^^^^^^^

.. var:: director.viewport_height = 280

    Die maximale Höhe der scrollbaren Viewports, die der Director
    verwendet.

Audio-Dateinamen-Funktionen
---------------------------

Es gibt mehrere Audio-Dateinamen-Funktionen, mit denen sich Dateinamen
auf dem Datenträger in Dateinamen im Python-Quellcode umwandeln lassen.
So lässt sich das Verhalten von Ren'Py bei der Dateizuordnung
nachbilden. Hat man beispielsweise::

    define config.voice_filename_format = "v/{filename}.ogg"

lassen sich dazu passend folgende Funktionen definieren::

    init python in director:

        def audio_code_to_filename(channel, code):
            """
            Wandelt einen im Code verwendeten Audio-Dateinamen in den
            Dateinamen auf dem Datenträger um.
            """

            if channel == "voice":
                return "v/" + code + ".ogg"

            return code

        def audio_filename_to_code(channel, fn):
            """
            Wandelt den Namen einer Audiodatei auf dem Datenträger in den
            Namen um, wie er im Code erscheint.
            """

            if channel == "voice":
                return fn.replace("v/", "").replace(".ogg", "")

            return fn

        def audio_filename_to_display(channel, fn):
            """
            Wandelt den Namen einer Audiodatei auf dem Datenträger so um,
            dass er dem Entwickler angezeigt werden kann.
            """

            if channel == "voice":
                return fn.replace("v/", "").replace(".ogg", "")

            return fn
