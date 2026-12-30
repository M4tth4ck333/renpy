===================================
Kommandozeile (Command Line Interface)
===================================

Ren'Py verfügt über eine Kommandozeilenschnittstelle (CLI), mit der sich
bestimmte Entwicklungsaufgaben automatisieren lassen – etwa für Continuous
Integration und das Skripten von Releases. Für die meisten Zwecke ist das
nicht nötig, da all diese Aufgaben auch über den Ren'Py-Launcher erledigt
werden können.

Die Beispiele auf dieser Seite gehen davon aus, dass du die CLI aus dem
Ren'Py-SDK-Verzeichnis heraus ausführst (dem Verzeichnis mit ``renpy.py``,
``renpy.sh`` und ``renpy.exe``). Es werden Beispiele für Linux/macOS und
Windows angegeben.

Die CLI ist keine stabile Schnittstelle – sie kann sich zwischen
Ren'Py-Releases bei Bedarf ändern. Diese Seite entspricht dem Stand von
Ren'Py 8.5.3.


Schnelle Aufgaben (Quick Tasks)
===============================

Nutze diese schnellen Workflows als Copy-Paste-Startpunkte. Ersetze Pfade
und Sprachcodes nach Bedarf.

Projekt ausführen
-----------------

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            cd /path/to/renpy
            ./renpy.sh /path/to/project run

    .. tab:: Windows

        .. code-block:: bat

            cd C:\path\to\renpy
            .\lib\py3-windows-x86_64\python.exe renpy.py C:\path\to\project run


Distributionen erstellen
------------------------

Erstellt Desktop-Distributionen (Windows/macOS/Linux) über das
Launcher-Tool.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            cd /path/to/renpy
            ./renpy.sh launcher distribute /path/to/project --destination /path/to/output

    .. tab:: Windows

        .. code-block:: bat

            cd C:\path\to\renpy
            .\lib\py3-windows-x86_64\python.exe renpy.py launcher distribute C:\path\to\project --destination C:\path\to\output


Übersetzungen erstellen/aktualisieren
-------------------------------------

Erstellt oder aktualisiert Übersetzungsdateien und exportiert anschließend
Dialoge/Strings für Übersetzer.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            cd /path/to/renpy
            ./renpy.sh /path/to/project translate french
            ./renpy.sh /path/to/project dialogue french --strings

    .. tab:: Windows

        .. code-block:: bat

            cd C:\path\to\renpy
            .\lib\py3-windows-x86_64\python.exe renpy.py C:\path\to\project translate french
            .\lib\py3-windows-x86_64\python.exe renpy.py C:\path\to\project dialogue french --strings


Syntax
======

.. note::

    Auf dieser Seite verwendete Notation:

- ``<name>`` ist ein Wert, den du ersetzt, z. B. ein Projektpfad oder
  Sprachcode.
- ``[item]`` ist optional und muss nicht angegeben werden.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh [global options...] [<basedir>] [<command>] [command options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py [global options...] [<basedir>] [command] [command options...]

.. describe:: <basedir>

    :default: Das Verzeichnis, das die ausführbare Ren'Py-Datei enthält
        (den Launcher)

    In der Beschreibung der folgenden Befehle ist ``<basedir>`` der Pfad
    zum Basisverzeichnis des Projekts.

.. describe:: <command>

    :default: ``run``

    Gibt den auszuführenden Befehl an.

Globale Optionen
----------------

Die folgenden Flags können mit jedem Befehl verwendet werden:

.. option:: --savedir <directory>

    Gibt das Verzeichnis an, in dem Spielstände und persistente Daten
    gespeichert werden.

.. option:: --trace <level>

    Gibt den Detailgrad des Trace an, den Ren'Py in ``trace.txt``
    protokolliert (1=pro Aufruf, 2=pro Zeile).

.. option:: --version

    Zeigt die verwendete Ren'Py-Version an.

.. option:: --compile

    Erzwingt die Neukompilierung aller ``.rpy``-Skripte, bevor fortgefahren
    wird.

.. option:: --compile-python

    Erzwingt die Neukompilierung aller Python-Dateien, statt sie aus
    :file:`game/cache/bytecode-*.rpyb` zu lesen.

.. option:: --keep-orphan-rpyc

    Verhindert beim Kompilieren, dass Ren'Py :file:`.rpyc`-Dateien löscht,
    die keiner gleichnamigen :file:`.rpy`- oder :file:`_ren.py`-Datei
    zugeordnet sind.

.. option:: --errors-in-editor

    Bewirkt, dass Fehler in einem Texteditor geöffnet werden.

.. option:: --safe-mode

    Erzwingt den Start von Ren'Py im abgesicherten Modus, in dem der
    Spieler die Grafikeinstellungen anpassen kann.

.. option:: --help, -h

    Zeigt eine Hilfemeldung mit Befehlen und Syntax an und beendet das
    Programm. Dies liefert die aktuellsten Befehlsinformationen.

Ren'Py kann Informationen über das Spiel in eine JSON-Datei ausgeben
(Dump). Diese Optionen legen die Datei und den Inhalt des Dumps fest.

.. option:: --json-dump <file>

    Gibt den Namen der JSON-Datei an.

.. option:: --json-dump-private

    Schließt private Namen in den Dump ein (Namen, die mit einem
    Unterstrich ``_`` beginnen).

.. option:: --json-dump-common

    Schließt Namen aus dem ``common``-Verzeichnis in den Dump ein.

.. note::

    Die CLI kann sich zwischen verschiedenen Releases ändern. Um die
    aktuellsten Befehle und Flags anzuzeigen, führe aus:

    .. tabs::

        .. tab:: Linux / macOS

            .. code-block:: bash

                ./renpy.sh --help

        .. tab:: Windows

            .. code-block:: bash

                .\lib\py3-windows-x86_64\python.exe renpy.py --help

    Um die aktuellsten Optionen für einen bestimmten Befehl anzuzeigen,
    führe aus:

    .. tabs::

        .. tab:: Linux / macOS

            .. code-block:: bash

                ./renpy.sh <basedir> <command> --help

        .. tab:: Windows

            .. code-block:: bash

                .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> <command> --help


Zentrale Workflow-Befehle
=========================

.. _cli-run:

Projekt ausführen (Run Project)
-------------------------------

Führt das aktuelle Projekt normal aus. Dies ist der Standardbefehl, wenn
kein Befehl angegeben wird.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> run [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> run [options...]

.. option:: --profile-display

    Meldet die Zeit, die zum Zeichnen des Bildschirms benötigt wird.

    Entspricht dem Setzen von :var:`config.profile` auf ``True``.

.. option:: --debug-image-cache

    Schreibt Informationen über den :ref:`Bild-Cache <images>` in
    ``image_cache.txt``.

    Entspricht dem Setzen von :var:`config.debug_image_cache` auf ``True``.

.. option:: --warp <filename:linenumber>

    Versucht, kurz vor die angegebene Zeile zu springen (Warp). Erwartet
    ein ``filename:linenumber``-Paar als Argument.

    Das :ref:`Warp-Feature <warping_to_a_line>` setzt voraus, dass
    :var:`config.developer` auf ``True`` steht.


.. _cli-quit:

Beenden (Quit)
--------------

Beendet das Spiel sofort.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> quit

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> quit


.. _cli-compile:

Kompilieren (Compile)
---------------------

Kompiliert das Spiel und erzeugt ``.rpyc``-Dateien aus ``.rpy``-Dateien.
Entspricht der Schaltfläche „Force Recompile“ im Ren'Py-Launcher.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> compile [--keep-orphan-rpyc]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> compile [--keep-orphan-rpyc]

.. option:: --keep-orphan-rpyc

    Verhindert, dass Ren'Py :file:`.rpyc`-Dateien löscht, die keiner
    gleichnamigen :file:`.rpy`- oder :file:`_ren.py`-Datei zugeordnet
    sind.


.. _cli-director:

Interactive Director
--------------------

Startet den :doc:`director` und führt das Spiel anschließend aus.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> director

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> director


.. _cli-rmpersistent:

Persistente Daten entfernen (Remove Persistent Data)
----------------------------------------------------

Löscht :doc:`persistente <persistent>` Daten. Das ist praktisch, da
persistente Daten an mehreren Orten liegen können:

- im Spielstand-Ordner des Spiels
- an dem durch :var:`config.save_directory` festgelegten Ort

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> rmpersistent

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> rmpersistent

.. warning::

    Dies setzt den gesamten Spielfortschritt zurück – einschließlich
    Freischaltungen, gelesener Nachrichten und Einstellungen.


.. _cli-update:

Projekt aktualisieren (Update Project)
--------------------------------------

Lädt Updates für ein Ren'Py-Spiel von einem Webhost herunter und
installiert sie. Weitere Informationen findest du unter :doc:`updater`.

Die Parameter sind identisch mit denen von :meth:`updater.update`.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> update <url> [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> update <url> [options...]

.. option:: <url>

    Gibt die URL zur Datei ``updates.json`` an.

.. option:: --base <directory>

    Gibt das Basisverzeichnis des zu aktualisierenden Spiels an. Standard
    ist das aktuelle Spiel.

.. option:: --force

    Erzwingt die Ausführung des Updates, auch wenn die Versionsnummern
    identisch sind.

.. option:: --key <key>

    Eine Datei mit dem öffentlichen Schlüssel für das Update.

.. option:: --simulate <option>

    Ein Simulationsmodus zum Testen von Update-GUIs ohne tatsächliches
    Update. Einer der Werte ``available``, ``not_available`` oder
    ``error``.

.. warning::

    Dies verändert die Dateien deines Spiels. Mit Vorsicht verwenden.


Validierung und Tests
=====================

.. _cli-lint:

Skript prüfen (Lint)
--------------------

Führt einen :ref:`lint`-Bericht für das Spiel aus. Prüft das Skript auf
Fehler und gibt Skriptstatistiken aus. Entspricht der Schaltfläche
„Check Script (Lint)“ im Launcher.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> lint [<filename>] [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> lint [<filename>] [options...]

.. option:: <filename>

    Falls angegeben, wird der Lint-Bericht in diese Datei geschrieben,
    statt auf der Standardausgabe ausgegeben zu werden.

.. option:: --error-code

    Beendet das Programm mit Fehlercode 1, wenn ein Lint-Fehler auftritt.
    Nützlich für CI-Systeme, um fehlgeschlagene Lint-Läufe zu erkennen.

.. option:: --no-orphan-tl

    Meldet keine verwaisten Übersetzungen (orphan translations). Verwaiste
    Übersetzungen sind :ref:`Translation Statements <translation_statement>`,
    die keinen String in der Primärsprache referenzieren.

.. option:: --reserved-parameters

    Meldet von Ren'Py oder Python reservierte Namen in
    Ren'Py-Anweisungsparametern.

    Prüft insbesondere :doc:`label <label>`-, :doc:`screen <screens>`- und
    :ref:`ATL <atl>`-Anweisungen.

.. option:: --by-character

    Gibt die Anzahl an Blöcken, Wörtern und Zeichen pro Charakter aus.

.. option:: --check-unclosed-tags

    Meldet nicht geschlossene Text-Tags.

.. option:: --all-problems

    Meldet alle Probleme einer Art, nicht nur die ersten zehn.


.. _cli-test:

Testfälle ausführen (Run Testcases)
-----------------------------------

Führt :doc:`automatisierte Tests <testcases>` für das Spiel aus.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> test [<filters>] [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> test [<filters>] [options...]

Siehe :ref:`Automated Testing <test-command-line>` für weitere
Informationen.

Build und Distribution
======================

.. note::

    Im Rahmen des Build-Prozesses erstellt Ren'Py ``.rpyc``-Dateien, die
    Informationen zum Laden des Spiels enthalten. Ein
    Continuous-Integration-System sollte diese ``.rpyc``-Dateien nach
    einem Build aufbewahren und dem nächsten Build wieder bereitstellen –
    entweder direkt oder im Verzeichnis ``old-game``. Andernfalls kann es
    passieren, dass Spielstände nicht mehr geladen werden können.


.. _cli-add-from:

„from“ zu Calls hinzufügen (Add From To Calls)
----------------------------------------------

Fügt jeder :ref:`call-Anweisung <call-statement>` ohne ``from``-Klausel
eine solche hinzu. Dies sollte generell vor einem Release geschehen, um
Ren'Py das Finden des Rücksprungpunkts in einem geänderten Spiel zu
erleichtern.

Impliziert :option:`--compile`.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> add_from

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> add_from

.. warning::

    Dies verändert die Skriptdateien deines Spiels.


.. _cli-distribute:

Distribute
----------

:doc:`Erstellt Distributionen <build>` des Spiels für Windows, macOS und
Linux.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh launcher distribute <basedir> [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py launcher distribute <basedir> [options...]

.. option:: --destination <directory>

    Gibt das Verzeichnis an, in dem die Distributionen abgelegt werden.
    Standard ist ein Verzeichnis namens ``<name>-<version>-dists`` im
    aktuellen Verzeichnis, basierend auf :var:`build.name` und
    :var:`build.version`.

.. option:: --format <format>

    Erzwingt dieses Distributionsformat.

.. option:: --macapp <app>

    Gibt den Pfad zu einer ``macapp`` an, die zum Signieren von
    Mac-Paketen anstelle der mit Ren'Py gelieferten ``macapp`` verwendet
    wird.

.. option:: --no-archive

    Fügt keine Dateien zu :ref:`Archiven <archives>` hinzu.

.. option:: --no-update

    Erstellt keine Update-Dateien für den :doc:`updater`.

.. option:: --package <package>

    Gibt den Namen des zu erstellenden Pakets an (z. B. ``"pc"``,
    ``"mac"`` oder ``"markets"``). Diese Option kann mehrfach angegeben
    werden, um mehrere Pakete zu bauen. Standardmäßig werden alle Pakete
    erstellt.

.. option:: --packagedest <package>

    Gibt den Ausgabenamen für ein Paket (ohne Dateiendungen) an. Setzt
    voraus, dass genau einmal :option:`--package` angegeben wurde.


.. _cli-android-build:

Android Build
-------------

Erstellt ein Release des Spiels für :doc:`android`. Es wird vorausgesetzt,
dass der Launcher verwendet wurde, um das Android SDK zu installieren,
Schlüssel zu generieren und das Projekt zu konfigurieren.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh launcher android_build <basedir> [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py launcher android_build <basedir> [options...]

.. option:: --destination <directory>

    Gibt das Ausgabeverzeichnis an. Standard ist ein Verzeichnis namens
    ``<name>-<version>-dists`` im aktuellen Verzeichnis, basierend auf
    :var:`build.name` und :var:`build.version`.

.. option:: --bundle

    Erzeugt bei Angabe ein :file:`.aab`-Bundle. Ohne diese Option erzeugt
    Ren'Py eine :file:`.apk`-Datei.

.. option:: --install

    Installiert die :file:`.apk`- oder :file:`.aab`-Datei auf einem
    verbundenen Gerät.

.. option:: --launch

    Startet das Spiel auf einem verbundenen Gerät. Impliziert
    :option:`--install`.

.. option:: --package <package>

    Gibt das zu erstellende Paket an. Standard ist das Paket
    ``'android'``.


.. _cli-ios-create:

iOS Create
----------

Erstellt ein Xcode-Projekt, mit dem eine :doc:`ios`-Version des Spiels
gebaut werden kann. Es wird vorausgesetzt, dass die iOS-Unterstützung
einmalig über den Launcher installiert wurde.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh launcher ios_create <basedir> <destination>

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py launcher ios_create <basedir> <destination>

.. describe:: <basedir>

    Gibt den Pfad zum Ren'Py-Projekt an.

.. describe:: <destination>

    Gibt den Pfad zum zu erstellenden iOS-Projekt an.


.. _cli-ios-populate:

iOS Populate
------------

Kopiert das Spiel in ein mit :ref:`ios_create <cli-ios-create>`
erstelltes Xcode-Projekt. Dient zum Aktualisieren eines Projekts, das mit
derselben Ren'Py-Version erstellt wurde.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh launcher ios_populate <basedir> <destination>

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py launcher ios_populate <basedir> <destination>

.. describe:: <basedir>

    Gibt den Pfad zum Ren'Py-Projekt an.

.. describe:: <destination>

    Gibt den Pfad zum zu aktualisierenden iOS-Projekt an.


.. _cli-web-build:

Web Build
---------

Erstellt ein Release des Spiels für das Web. Es wird vorausgesetzt, dass
die Web-Unterstützung über den Launcher installiert wurde und alle
Konfigurationsdateien (wie :file:`progressive_download.txt`) vorhanden
sind.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh launcher web_build <basedir> [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py launcher web_build <basedir> [options...]



.. option:: --destination <directory>

    Gibt das Verzeichnis an, in dem die paketierten Dateien abgelegt werden
    sollen.

.. option:: --launch

    Startet nach dem Build einen Webserver und öffnet das Spiel.


Übersetzung und Lokalisierung
=============================

.. seealso::

- :doc:`translation`


.. _cli-translate:

Translate
---------

Erstellt oder aktualisiert Übersetzungsdateien in ``tl/<language>`` für
das Projekt. Schreibt fehlende Dialog- und String-Einträge und lässt
bereits übersetzte Einträge unverändert. Mit :option:`--count` lässt sich
die Anzahl fehlender Übersetzungen melden, ohne Dateien zu schreiben.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> translate <language> [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> translate <language> [options...]

.. option:: <language>

    Gibt die Sprache an, für die Übersetzungen generiert werden sollen.

.. option:: --count

    Gibt die Anzahl fehlender Übersetzungen aus, ohne Dateien zu erzeugen.

.. option:: --rot13

    Wendet beim Generieren der Übersetzungen ROT13 an.

.. option:: --piglatin

    Wendet beim Generieren der Übersetzungen Pig Latin an. Wird durch
    :option:`--rot13` überschrieben.

.. option:: --empty

    Erzeugt leere Strings beim Generieren der Übersetzungen. Wird durch
    :option:`--rot13` und :option:`--piglatin` überschrieben.

.. option:: --min-priority <int>

    Übersetzt Strings mit einer Priorität größer als dieser Wert.

.. option:: --max-priority <int>

    :default: 499, falls :var:`config.translate_launcher` ``True`` ist,
        sonst 299.

    Übersetzt Strings mit einer Priorität kleiner als dieser Wert.

.. option:: --strings-only

    Übersetzt nur Strings (keine Dialoge).

.. option:: --common-only

    Übersetzt nur Strings aus dem Common-Code.

.. option:: --no-todo

    Fügt oben in den generierten Übersetzungsdateien kein TODO-Flag hinzu.

.. option:: --string <string>

    Übersetzt einen bestimmten String. Diese Option kann mehrfach angegeben
    werden, um mehrere Strings zu übersetzen.


.. _cli-dialogue:

Dialogue
--------

Exportiert Dialoge (und optional übersetzbare Strings) standardmäßig in
:file:`dialogue.tab` bzw. bei Verwendung von :option:`--text` in
:file:`dialogue.txt`.

Wird eine Sprache angegeben, wird – sofern verfügbar – übersetzter Text
ausgegeben, andernfalls der Quelltext.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> dialogue <language> [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> dialogue <language> [options...]

.. note::

    Dies ist ein Export-/Berichtsbefehl. Er erstellt keine
    Übersetzungs-Skriptdateien in :file:`tl/<language>`.

.. describe:: <language>

    Gibt die Sprache an, für die Dialoge extrahiert werden sollen.

.. option:: --text

    Gibt die Dialoge als reinen Text aus. Ohne diese Option wird eine
    tabulatorgetrennte Datei ausgegeben.

.. option:: --strings

    Gibt alle übersetzbaren Strings aus, nicht nur Dialoge.

    Die meisten davon werden mit den Funktionen :func:`_` und :func:`__`
    sowie in :doc:`Menüauswahlen <menus>` definiert.

.. option:: --notags

    Entfernt Text-Tags aus dem Dialog.

.. option:: --escape

    Maskiert Anführungszeichen und andere Sonderzeichen.


.. _cli-extract-strings:

Extract Strings
---------------

Exportiert vorhandene Übersetzungen aus dem Spiel in eine JSON-Datei.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> extract_strings <language> <destination> [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> extract_strings <language> <destination> [options...]

.. option:: <language>

    Gibt die Sprache an, aus der übersetzte Strings extrahiert werden
    sollen.

.. option:: <destination>

    Gibt die JSON-Datei an, in der die übersetzten Strings gespeichert
    werden.

.. option:: --merge

    Führt den aktuellen Dateiinhalt mit neuen Inhalten zusammen und behält
    vorhandene Übersetzungen bei.

.. option:: --force

    Wirft keine Exceptions, wenn die Sprache nicht existiert.


.. _cli-merge-strings:

Merge Strings
-------------

Importiert Übersetzungen aus einer JSON-Datei zurück in das Spiel.

Impliziert :option:`--compile`.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh <basedir> merge_strings <language> <source> [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py <basedir> merge_strings <language> <source> [options...]

.. option:: <language>

    Gibt die Sprache an, in die übersetzte Strings zusammengeführt werden
    sollen.

.. option:: <source>

    Gibt die JSON-Datei an, aus der die übersetzten Strings übernommen
    werden.

.. option:: --reverse

    Vertauscht die Sprachen in der JSON-Datei.

.. option:: --replace

    Ersetzt nicht-triviale Übersetzungen. Eine triviale Übersetzung ist
    eine nicht vorhandene oder eine mit der Primärsprache identische
    Übersetzung.


Launcher-Befehle
================

Diese Befehle dienen dazu, den Ren'Py-Launcher von der Kommandozeile aus
zu steuern.


.. _cli-generate-gui:

Generate GUI
------------

Erzeugt eine GUI für ein bestehendes Ren'Py-Spiel.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh launcher generate_gui <basedir> [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py launcher generate_gui <basedir> [options...]

.. option:: --width <width>

    :default: 1280

    Gibt die Breite der erzeugten GUI an.

.. option:: --height <height>

    :default: 720

    Gibt die Höhe der erzeugten GUI an.

.. option:: --accent <color>

    :default: #00B8C3

    Gibt die Akzentfarbe an, die in der gesamten GUI verwendet wird.

.. option:: --boring <color>

    :default: #000000

    Gibt die neutrale Farbe (boring color) für den GUI-Hintergrund an.

.. option:: --light

    Behandelt dies als helles Theme.

.. option:: --template <directory>

    :default: "gui"

    Gibt das Template-Verzeichnis mit dem Quellcode an.

.. option:: --language <language>

    :default: None

    Gibt die Sprache an, in die Strings und Kommentare übersetzt werden
    sollen.

.. option:: --start

    Startet ein neues Projekt und ersetzt Bilder und Code.

.. option:: --replace-images

    Überschreibt vorhandene Bilder.

.. option:: --replace-code

    Überschreibt die vorhandene Datei ``gui.rpy``.

.. option:: --update-code

    Aktualisiert die vorhandene Datei ``gui.rpy``.

.. option:: --minimal

    Aktualisiert nur ``options.rpy`` und Übersetzungen.


.. _cli-gui-images:

GUI Images
----------

Erzeugt Bilder (z. B. für Buttons, Bars, Radio-Buttons usw.) basierend
auf :doc:`GUI-Variablen <gui>`.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh launcher gui_images <basedir> [options...]

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py launcher gui_images <basedir> [options...]

.. _cli-get-projects-directory:

Get Projects Directory
----------------------

Gibt das Verzeichnis aus, das der Ren'Py-Launcher zum Speichern von
Projekten verwendet.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh launcher get_projects_directory

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py launcher get_projects_directory


.. _cli-set-projects-directory:

Set Projects Directory
----------------------

Legt das Verzeichnis fest, das der Ren'Py-Launcher zum Speichern von
Projekten verwendet. Gedacht für Minimalsysteme, auf denen keine der
üblichen Optionen zur Auswahl eines Projektverzeichnisses verfügbar ist.

Dies ist nur möglich, wenn der Launcher nicht läuft.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh launcher set_projects_directory <projects>

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py launcher set_projects_directory <projects>

.. describe:: <projects>

    Gibt den Pfad zum Projektverzeichnis an.


.. _cli-set-project:

Set Project
-----------

Setzt das aktuelle Projekt auf das angegebene Projekt. Ändert dazu das
Projektverzeichnis und das derzeit im Launcher ausgewählte Projekt.

Dies ist nur möglich, wenn der Launcher nicht läuft.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh launcher set_project <project>

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py launcher set_project <project>

.. describe:: <project>

    Gibt den vollständigen Pfad zum auszuwählenden Projekt an.


.. _cli-update-old-game:

Update Old Game
---------------

Kopiert ``.rpyc``-Dateien von :file:`<basedir>/game` nach
:file:`<basedir>/old-game`.

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            ./renpy.sh launcher update_old_game <basedir>

    .. tab:: Windows

        .. code-block:: bat

            .\lib\py3-windows-x86_64\python.exe renpy.py launcher update_old_game <basedir>

.. seealso::

- :ref:`old-game`


Eigene Befehle (Custom Commands)
================================

Zusätzlich zu den oben definierten Befehlen lassen sich für ein einzelnes
Projekt eigene Befehle mithilfe von :func:`renpy.arguments.register_command`
erstellen.

Beim Ausführen eines Befehls wird das Spiel zuerst
:doc:`initialisiert <lifecycle>` und anschließend der Befehl ausgeführt.

.. function:: renpy.arguments.register_command(name, function, uses_display=False)

    Registriert einen Befehl, der beim Start von Ren'Py über die
    Kommandozeile aufgerufen werden kann. Beim Ausführen wird ``function``
    ohne Argumente aufgerufen.

    .. describe:: name

        :type: str

        Gibt den Namen des Befehls in der Schnittstelle an.

    .. describe:: function

        :type: function

        Gibt die Funktion an, die beim Ausführen des Befehls aufgerufen
        wird. ``function`` wird ohne Argumente aufgerufen.

        Wenn ``function`` zusätzliche Kommandozeilenargumente annehmen
        soll, sollte sie eine Instanz von
        :class:`renpy.arguments.ArgumentParser` erzeugen und darauf
        :func:`parse_args` aufrufen. Andernfalls sollte sie
        :func:`renpy.arguments.takes_no_arguments` aufrufen.

        Gibt ``function`` ``True`` zurück, läuft der Ren'Py-Start normal
        weiter. Andernfalls beendet sich Ren'Py, sobald ``function()``
        zurückkehrt.

        .. seealso::

            Weitere Informationen zum Parsen von Kommandozeilenargumenten
            findest du in der
            `ArgumentParser-Dokumentation <https://docs.python.org/3/library/argparse.html>`_.

    .. describe:: uses_display

        :type: bool

        Bei ``True`` initialisiert Ren'Py das Display. Bei ``False``
        verwendet Ren'Py Dummy-Video- und Audiotreiber.


Beispiel
--------

.. code-block:: renpy

    init python:

        def compute_area_command():
            ap = renpy.arguments.ArgumentParser(description='Compute the area of various shapes.')
            ap.add_argument("dimensions", nargs="*", type=float, help="The dimension of the shape.")
            ap.add_argument("--square", action="store_true", help="If given, compute the area as a square.")
            ap.add_argument("--rectangle", action="store_true", help="If given, compute the area as a rectangle.")
            ap.add_argument("--circle", action="store_true", help="If given, compute the area as a circle.")

            args = ap.parse_args()

            if args.square:
                print(f"Square: {args.dimensions[0] ** 2}")

            elif args.rectangle:
                print(f"Rectangle: {args.dimensions[0] * args.dimensions[1]}")

            elif args.circle:
                print(f"Circle: {3.14 * args.dimensions[0] ** 2}")

            # Beenden und Ren'Py nicht normal starten
            return False

        renpy.arguments.register_command("compute_area", compute_area_command)

Der Befehl kann anschließend wie folgt aufgerufen werden:

.. tabs::

    .. tab:: Linux / macOS

        .. code-block:: bash

            > ./renpy.sh <basedir> compute_area 3 --square

            Square: 9.0

            > ./renpy.sh <basedir> compute_area 3 2 --rectangle

            Rectangle: 6.0

            > ./renpy.sh <basedir> compute_area 1 --circle

            Circle: 3.14

            > ./renpy.sh <basedir> compute_area --help

    .. tab:: Windows

        .. code-block:: bat

            > .\lib\py3-windows-x86_64\python.exe renpy.py basedir compute_area 3 --square

            Square: 9.0

            > .\lib\py3-windows-x86_64\python.exe renpy.py basedir compute_area 3 2 --rectangle

            Rectangle: 6.0

            > .\lib\py3-windows-x86_64\python.exe renpy.py basedir compute_area 1 --circle

            Circle: 3.14

            > .\lib\py3-windows-x86_64\python.exe renpy.py basedir compute_area --help
