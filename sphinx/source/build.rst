Distributionen erstellen (Building Distributions)
=============================================

Ren'Py unterstützt das Erstellen von Spiel-Distributionen. Bei Auswahl
von „Build Distributions“ im Launcher scannt Ren'Py sich selbst und das
Projekt, um die in die Distribution aufzunehmenden Dateien zu bestimmen,
erstellt alle erforderlichen Archive und erzeugt Paket- sowie
Update-Dateien.

Ohne zusätzliche Konfiguration kann Ren'Py die folgenden Paketarten
erstellen:

PC: Windows und Linux
    Eine ZIP-Datei für Windows x86_64 und Linux x86_64.

Linux
    Eine ``tar.bz2``-Datei für Linux x86_64. Sofern vorhanden, enthält
    diese auch die 32-Bit- und 64-Bit-ARM-Version von Ren'Py (diese sind
    im Ren'Py-Paket ``sdkarm`` enthalten).

Macintosh
    Eine ZIP-Datei mit einer Macintosh-Anwendung für macOS / OS X auf
    Intel- und Apple-Silicon-Prozessoren. Spieldaten sind in der
    Anwendung enthalten, die dem Benutzer als einzelne Datei erscheint.
    Der Updater funktioniert mit diesem Paket nicht.

Windows
    Eine ZIP-Datei für Windows x86_64.

Windows, Mac und Linux für Stores (Markets)
    Eine Distribution, die die erforderlichen Informationen für den
    Betrieb auf Plattformen wie itch.io und Steam enthält. Sie ist nicht
    dafür gedacht, direkt ausgeführt zu werden (und funktioniert
    vermutlich nicht auf dem Mac), sondern soll in den Upload-Prozess des
    App-Stores eingespeist werden.

.. warning::

    Die von Ren'Py erzeugten ZIP- und ``tar.bz2``-Dateien enthalten
    Berechtigungsinformationen, die vorhanden sein müssen, damit Ren'Py
    unter Linux und Macintosh läuft.

    Das Entpacken und erneute Verpacken einer ZIP-Datei unter Windows mit
    anschließender Ausführung unter Linux oder Macintosh wird nicht
    unterstützt.

Grundlegende Konfiguration
-------------------------

Der Build-Prozess lässt sich durch das Setzen von Variablen und das
Aufrufen von Funktionen im ``build``-Namensraum konfigurieren. Das muss
innerhalb eines ``init python``-Blocks geschehen. Die Standardwerte für
diese Konfigurationen stehen in :file:`options.rpy`.

Es gibt einige grundlegende Variablen und Funktionen, die viele Spiele
verwenden.

.. var:: build.name = "..."

    Dient zur automatischen Erzeugung von ``build.directory_name`` und
    ``build.executable_name``, falls keines von beiden gesetzt ist. Sollte
    keine Leerzeichen, Doppelpunkte oder Semikolons enthalten.

.. var:: build.directory_name = "..."

    Dient zur Benennung der Verzeichnisse in den Archivdateien. Ist dies
    beispielsweise auf ``"mygame-1.0"`` gesetzt, entpackt sich die
    Linux-Version des Projekts nach ``"mygame-1.0-linux"``.

    Legt außerdem den Namen des Verzeichnisses fest, in dem die
    Paketdateien abgelegt werden. Setzt du ``build.directory_name`` auf
    ``mygame-1.0``, landen die Archivdateien in ``mygame-1.0-dists`` im
    übergeordneten Verzeichnis des Basisverzeichnisses.

    Diese Variable sollte keine Sonderzeichen wie Leerzeichen,
    Doppelpunkte oder Semikolons enthalten. Falls nicht gesetzt, nutzt sie
    standardmäßig :var:`build.name`, einen Bindestrich und die Version.
    Die Version stammt aus :var:`build.version` (falls gesetzt) oder aus
    :var:`config.version`.

.. var:: build.executable_name = "..."

    Steuert den Namen der ausführbaren Dateien, auf die der Benutzer
    klickt, um das Spiel zu starten.

    Diese Variable sollte keine Sonderzeichen wie Leerzeichen,
    Doppelpunkte oder Semikolons enthalten. Falls nicht gesetzt, ist der
    Standardwert :var:`build.name`.

    Ist dies beispielsweise auf ``"mygame"`` gesetzt, kann der Benutzer
    unter Windows ``mygame.exe``, unter Macintosh ``mygame.app`` und unter
    Linux ``mygame.sh`` starten.

.. _special-files:

Spezielle Dateien
-----------------

Es gibt zwei Dateien, die im Basisverzeichnis deines Spiels abgelegt
werden können, um den Build anzupassen.

:file:`icon.ico`
    Das Icon, das unter Windows verwendet wird.

:file:`icon.icns`
    Das Icon, das unter Macintosh verwendet wird.

Diese Icon-Dateien müssen in bestimmten Formaten vorliegen. Du musst ein
Programm oder einen Webdienst (wie
https://anyconv.com/png-to-ico-converter/ und
https://anyconv.com/png-to-icns-converter/) verwenden, um sie zu
konvertieren.

Klassifizieren und Ignorieren von Dateien
-----------------------------------------

Der Build-Prozess klassifiziert zunächst Dateien aus der
Ren'Py-Distribution und deinem Spiel in Dateilisten. Diese Dateilisten
werden anschließend zu Paketdateien hinzugefügt.

Die Klassifizierung erfolgt über die Funktion ``build.classify``. Sie
nimmt Muster (Patterns) und eine durch Leerzeichen getrennte Liste von
Dateinamen entgegen. Muster werden von vorn nach hinten abgeglichen,
wobei der erste Treffer Vorrang hat (selbst wenn ein spezifischeres
Muster folgt). Muster werden mit und ohne führenden ``/`` abgeglichen.
Muster können die folgenden Sonderzeichen enthalten:

/
   Das Verzeichnistrennzeichen.
\*
   Passt auf alle Zeichen außer dem Verzeichnistrennzeichen.
\*\*
   Passt auf alle Zeichen.

Zum Beispiel:

\*\*.txt
    Passt auf alle ``txt``-Dateien.
game/\*.txt
    Passt auf ``txt``-Dateien im ``game``-Verzeichnis.

Standardmäßig gibt es sieben Dateilisten, in die Dateien klassifiziert
werden können. (Ren'Py legt seine eigenen Dateien in die ersten sechs
davon.)

all
    Diese Dateien werden in alle Pakete sowie in Android-Builds
    aufgenommen.
linux
    Diese Dateien werden in Pakete für Linux aufgenommen.
mac
    Diese Dateien werden in Pakete für Macintosh aufgenommen.
windows
    Diese Dateien werden in Pakete für Windows aufgenommen.
renpy
    Diese Dateien werden in Pakete aufgenommen, die die
    Ren'Py-Engine-Dateien benötigen (Linux, Macintosh und Windows).
android
    Diese Dateien werden in Android-Builds aufgenommen.

Diese Menge gültiger Dateilisten lässt sich erweitern, indem man
:func:`build.classify` neue Namen als Argument ``file_list`` übergibt.

Dateien können auch in Archiven klassifiziert werden. Standardmäßig ist
das Archiv ``"archive"`` deklariert:

archive
    Diese Dateien werden in das Archiv ``archive.rpa`` aufgenommen.

Die Menge der Archive lässt sich ebenfalls über die Funktion
:func:`build.archive` erweitern.

Dateien, die anderweitig nicht klassifiziert werden, landen in der
Dateiliste ``"all"``.

Um Dateien von der Distribution auszuschließen, klassifiziere sie als
``None`` oder als leeren String. In diesem Fall müssen ``*`` und ``**``
am Ende des Musters mindestens einem Zeichen entsprechen.

Zum Beispiel::

    # README.txt einbeziehen
    build.classify("README.txt", "all")

    # Alle anderen txt-Dateien jedoch ausschließen.
    build.classify("**.txt", None)

    # png- und jpg-Dateien im game-Verzeichnis in ein Archiv aufnehmen.
    build.classify("game/**.png", "archive")
    build.classify("game/**.jpg", "archive")

Dokumentation
-------------

Der Aufruf der Funktion ``build.documentation`` mit Mustern markiert
passende Dateien als Dokumentation. Dokumentationsdateien werden in einer
Macintosh-Anwendung doppelt aufgenommen – sowohl innerhalb als auch
außerhalb der Anwendung selbst.

Um beispielsweise alle ``txt``- und ``html``-Dateien im Basisverzeichnis
als Dokumentation zu markieren, rufe auf::

    build.documentation("*.txt")
    build.documentation("*.html")

.. _packages:

Pakete (Packages)
-----------------

Es ist außerdem möglich, dem Ren'Py-Build-Prozess neue Pakettypen
hinzuzufügen. Dazu ruft man die Funktion ``build.package`` mit einem
Paketnamen, einem Typ und einem String auf, der die einzuschließenden
Dateilisten enthält.

Angenommen, wir möchten eine normale Version unseres Spiels und eine mit
Bonusmaterial erstellen. Wir könnten die Bonusdateien in eine Dateiliste
``"bonus"`` klassifizieren und dann ein All-Premium-Paket deklarieren::

    # Ein neues Archiv deklarieren, das zu einer neuen Dateiliste "bonus" gehört.
    build.archive("bonus_archive", "bonus")

    # Die Bonusdateien in das neue Archiv legen.
    build.classify("game/bonus/**", "bonus_archive")

    # Das Paket deklarieren.
    build.package("all-premium", "zip", "windows mac linux renpy all bonus")

Unterstützte Pakettypen sind ``"zip"`` und ``"tar.bz2"`` zur Erzeugung
von Dateien in diesen Formaten sowie ``"directory"``, um ein Verzeichnis
mit Dateien anzulegen.


.. _archives:

Archive (Archives)
------------------

Ren'Py unterstützt das Zusammenfassen von Dateien in einem einfachen
Archivformat. Das ist zwar nicht sehr sicher, schützt Dateien aber vor
gelegentlichem Kopieren.

Standardmäßig werden alle Dateien, die in die Dateiliste ``"archive"``
klassifiziert sind, in ein Archiv ``archive.rpa`` gelegt, das in der
Dateiliste ``all`` enthalten ist.

Mit ``build.archive`` lassen sich neue Archive und die Dateilisten
deklarieren, in denen sie enthalten sein sollen (in der Regel wird jedoch
nur die ``all``-Dateiliste verwendet). Um ein Archiv zu nutzen,
klassifiziere Dateien in eine Liste mit dessen Namen.

Das folgende Beispiel archiviert Bilder in :file:`images.rpa` und
Spielskripte in :file:`scripts.rpa`::

    # Zwei Archive deklarieren.
    build.archive("scripts", "all")
    build.archive("images", "all")

    # Skriptdateien in das scripts-Archiv legen.
    build.classify("game/**.rpy", "scripts")
    build.classify("game/**.rpyc", "scripts")

    # Bilder in das images-Archiv legen.
    build.classify("game/**.jpg", "images")
    build.classify("game/**.png", "images")

Ist eine Archivdatei leer, wird sie nicht erstellt.

Überlege dir gut, ob du dein Spiel archivierst. Offene Dateien helfen
anderen dabei, dein Spiel auf zukünftigen Plattformen auszuführen –
Plattformen, die vielleicht erst existieren, wenn du nicht mehr da bist.

.. _old-game:

Das Verzeichnis „old-game“
--------------------------

Ren'Py verwendet kompilierte Skriptdateien (sogenannte ``.rpyc``-Dateien),
um dein Spiel schnell auszuführen. Diese Dateien speichern außerdem
wichtige Details wie eindeutige IDs für jede Dialogzeile oder Szene, auf
die sich Spielstände verlassen. Wenn ein Spiel aktualisiert wird und sich
``.rpy``-Skripte ändern, aktualisiert oder erstellt Ren'Py beim Starten
des Spiels die zugehörigen ``.rpyc``-Dateien.

Diese Aktualisierungslogik von ``.rpyc``-Dateien kann für Entwickler, die
mehrere Releases veröffentlichen – etwa über Early Access oder Plattformen
wie Patreon –, oder für große Teams mit mehreren Entwicklern eine
Herausforderung sein. Während der Entwicklung lassen sich leicht
Änderungen an einer ``.rpy``-Datei vornehmen, wodurch die resultierende
``.rpyc``-Datei andere IDs erhält als die des aktuellen stabilen
Releases. Für Teams ist das noch schwieriger, weil mehrere Entwickler
dieselbe ``.rpy`` bearbeiten können. Ohne eine einzelne ``.rpyc``-Datei
als eindeutige Quelle: Wie kann Ren'Py ihre IDs bewahren?

Damit solche Änderungen nicht die Kompatibilität von Spielständen
zerstören, können Entwickler das Verzeichnis ``old-game`` nutzen. Dieser
Sonderordner liegt im Projektverzeichnis neben dem ``game``-Verzeichnis
und erlaubt es, eine Kopie der ``.rpyc``-Dateien des vorherigen Releases
aufzubewahren. Seine Struktur sollte der des ``game``-Verzeichnisses
entsprechen. Verschiebe beispielsweise ``game/scripts/day1.rpyc`` nach
``old-game/scripts/day1.rpyc``. Dateien in ``old-game``, die keine
``.rpyc``-Dateien sind, werden ignoriert.

Wenn du ein ``old-game``-Verzeichnis mit ``.rpyc``-Dateien deines
letzten Releases hast, nutzt Ren'Py sie beim Erstellen neuer
``.rpyc``-Dateien für geänderte ``.rpy``-Skripte. Für unveränderte
Teile des Skripts bleiben die IDs erhalten, sodass ältere Spielstände
weiterhin korrekt geladen werden können.

**So holst du das Beste aus dem ``old-game``-Verzeichnis heraus:**

- Beim Starten des Spiels nutzt Ren'Py – falls eine ``.rpy``-Datei
  geändert wurde und eine passende ``.rpyc``-Datei in ``old-game`` liegt –
  diese Datei, um die in ``game`` zu aktualisieren. So bleiben die IDs
  für maximale Spielstand-Kompatibilität konsistent mit deinem letzten
  Release.
- Aktiviere vor dem Erstellen eines neuen Releases auf der Build-Seite des
  Ren'Py-SDK „Force Recompile“ und klicke auf „Update old-game“, bevor du
  „Build“ drückst. Das kompiliert alle ``.rpyc``-Dateien auf Basis von
  ``old-game`` neu und aktualisiert ``old-game`` anschließend mit diesen
  neuen, stabilen ``.rpyc``-Dateien für dein nächstes Release.
- Falls du dein Spiel bereits veröffentlicht hast, kannst du trotzdem von
  ``old-game`` profitieren, indem du die ``.rpyc``-Dateien aus dem
  ``game``-Verzeichnis deines letzten Releases unter Beibehaltung der
  Ordnerstruktur in das ``old-game``-Verzeichnis deines Projekts
  kopierst.

Weitere Informationen dazu, wie ``.rpyc``-Dateien beim Laden von
Spielständen in geänderten Spielen helfen, findest du hier:

- `Under the hood: .rpyc files <https://www.patreon.com/posts/under-hood-rpyc-23035810>`_
- `Ren'Py developer update: February 2021 <https://www.patreon.com/posts/renpy-developer-48146908>`_


Systemanforderungen
-------------------

Einige Stores fragen Systemanforderungen für den Betrieb von
Ren'Py-Anwendungen ab. Auch wenn dies von Spiel zu Spiel variiert, folgt
hier eine Mindestanforderung für eine typische Visual Novel.

**Windows**

- Version: Windows 10 oder höher
- CPU: 2,0 GHz 64-Bit Intel-kompatibel
- RAM: 2,0 GB
- Grafik: OpenGL 3.0 oder DirectX 11

**macOS**

- Version: 10.10+
- CPU: 2,0 GHz 64-Bit Intel-kompatibel oder M1+
- RAM: 2,0 GB
- Grafik: OpenGL 3.0

**Linux**

- Version: Ubuntu 20.04+
- CPU: 2,0 GHz 64-Bit Intel-kompatibel
- RAM: 2,0 GB
- Grafik: OpenGL 3.0

Der benötigte Speicherplatz hängt vollständig von den Assets deines
Spiels ab, und auch der Bedarf an CPU und RAM kann variieren. Ren'Py läuft
bei Vorhandensein bestimmter Erweiterungen auch unter OpenGL 2.


Build-Funktionen
----------------

.. include:: inc/build

Build-Info
----------

Es gibt zwei Variablen, mit denen sich Informationen über den Build
bereitstellen lassen. Daraus wird die Datei ``game/cache/build_info.json``
erzeugt, die beim Starten von Ren'Py geladen wird.

.. var:: build.time = None

    Diese Variable ist standardmäßig ``None``. Wurde dein Spiel erstellt,
    wird sie auf den Build-Zeitpunkt in Sekunden seit dem 1. Januar 1970
    gesetzt.

.. var:: build.info = { }

    In dieser Variable kannst du Informationen speichern, die in die Datei
    ``game/cache/build_info.json`` des erstellten Spiels geschrieben
    werden. Beim Starten des erstellten Spiels wird
    ``game/cache/build_info.json`` geladen und der Inhalt in diese
    Variable übertragen.

    In der Regel möchtest du prüfen, ob ein Feld noch nicht existiert, und
    es mit ``setdefault`` setzen.

    Zum Beispiel speichert dies den Namen des Rechners, der das Spiel
    gebaut hat, in der Datei ``build_info.json``::

        python hide:
            import socket
            build.info.setdefault("build_host", socket.gethostname())

    Die Informationen in dieser Variable müssen Typen sein, die sich in
    JSON-Dateien ablegen lassen (also ``None``, Booleans, Strings, Zahlen,
    Listen und Dictionaries).


Erweiterte Konfiguration
------------------------

Die folgenden Variablen bieten eine feinere Steuerung des
Build-Prozesses:

.. var:: build.allow_integrated_gpu = True

    Erlaubt Ren'Py die Ausführung auf der integrierten GPU auf Plattformen,
    die sowohl über eine integrierte als auch über eine dedizierte GPU
    verfügen. Derzeit wird dies nur unter Mac OS X unterstützt.

.. var:: build.destination = "{directory_name}-dists"

    Gibt den Pfad zum Verzeichnis an, in dem die Archivdateien abgelegt
    werden. Dies kann ein absoluter oder ein relativer Pfad sein. Ein
    relativer Pfad bezieht sich auf das Projektverzeichnis.

    Die folgenden Werte werden über Python's ``str.format`` eingesetzt:

    ``{directory_name}``
        Der Wert von ``build.directory_name``.

    ``{executable_name}``
        Der Wert von ``build.executable_name``.

    ``{version}``
        Der Wert von ``build.version``.

.. var:: build.change_icon_i686 = True

    Ist dies ``True`` und existiert ``icon.ico``, wird das Icon der
    32-Bit-Windows-Executable geändert. Bei ``False`` bleibt es
    unverändert. ``False`` kann verhindern, dass manche Antivirenprogramme
    Fehlalarme (False Positives) für dein Spiel melden.

.. var:: build.exclude_empty_directories = True

    Ist dies ``True``, werden leere Verzeichnisse (einschließlich solcher,
    die durch Archivierung leer geworden sind) aus den erzeugten Paketen
    entfernt. Bei ``False`` bleiben leere Verzeichnisse erhalten.


.. var:: build.game_only_update = False

    Ist dies ``True``, wird :var:`build.include_update` aktiviert, und das
    Paket „Game-Only Update for Mobile“ steht zur Verfügung.


.. var:: build.include_i686 = True

    Ist dies ``True``, werden Dateien für die Ausführung auf
    32-Bit-x86-Prozessoren in Linux- und Mac-Builds aufgenommen. Bei
    ``False`` entfallen diese Dateien.

.. var:: build.include_old_themes = True

    Ist dies ``True``, werden Dateien zur Unterstützung von Themes vor
    Ren'Py 6.99.9 in den Build aufgenommen. Bei ``False`` werden sie
    ausgeschlossen.

    Wird beim Aufruf von :func:`gui.init` auf ``False`` gesetzt.

.. var:: build.include_update = False

    Ist dies ``True``, erzeugt Ren'Py die Dateien, die für den
    :doc:`Updater <updater>` erforderlich sind.

.. var:: build.itch_project = None

    Das Setzen dieser Variable erlaubt es dem Ren'Py-Launcher, dein
    Projekt auf itch.io hochzuladen. Sie sollte auf den Namen eines bei
    itch registrierten Projekts gesetzt werden (z. B.
    ``"renpytom/the-question"``).

    Sobald dies gesetzt ist, kannst du nach dem Erstellen der
    Distributionen auf „Build distributions“ und „Upload to itch.io“
    klicken, um den Upload auszulösen.

.. var:: build.wavedash_id = None

    Ist dies auf einen nicht-leeren String gesetzt, schreibt der
    Ren'Py-Launcher beim Erstellen einer Web-Distribution eine Datei
    :file:`wavedash.toml`. Diese Datei konfiguriert die Distribution für
    den Upload zu `Wavedash <https://docs.wavedash.com/engines/renpy>`_.

    Der Wert wird als Wavedash-Spiel-ID verwendet. Die erzeugte Datei gibt
    die laufende Major-, Minor- und Patch-Version von Ren'Py an, nutzt
    :file:`game.zip` als Executable und setzt das Upload-Verzeichnis auf
    das Web-Distributionsverzeichnis.

    Zum Beispiel::

        define build.wavedash_id = "YOUR_GAME_ID_HERE"

    Sobald dies gesetzt ist, klicke auf „Web“ und „Upload to
    wavedash.com“, um den Web-Build hochzuladen. Wurde noch keine
    Web-Distribution erstellt oder hat sich die Spiel-ID seit dem letzten
    Build geändert, bietet der Launcher an, sie vor dem Upload zu erstellen
    oder neu zu erstellen. Der Launcher lädt und aktualisiert die
    Wavedash-CLI automatisch. Falls du nicht angemeldet bist, öffnet er
    vor dem Upload den Browser-Login.

.. var:: build.itch_channels = { ... }

    Ordnet ein Dateinamensmuster (wie ``"*-win.zip"``) einem String zu,
    der den itch-Kanal angibt, in den die Datei hochgeladen werden soll.
    Standardwert::

        {
            "*-all.zip" : "win-osx-linux",
            "*-market.zip" : "win-osx-linux",
            "*-pc.zip" : "win-linux",
            "*-win.zip" : "win",
            "*-mac.zip" : "osx",
            "*-linux.tar.bz2" : "linux",
            "*-release.apk" : "android",
        }

.. var:: build.mac_info_plist = { }

    Ein Dictionary, das Strings auf Strings abbildet und genutzt werden
    kann, um Schlüssel in der ``Info.plist``-Datei des Macs hinzuzufügen
    oder zu überschreiben.

.. var:: build.update_formats = [ "rpu" ]

    Eine Liste von Formaten, die der Updater erstellt. Der Standardwert
    ``"rpu"`` wird ab Ren'Py 7.7 und 8.2 unterstützt. Falls du Updates
    über das ältere ``zsync``-Verfahren unterstützen musst, füge
    ``"zsync"`` zur Liste hinzu.

.. var:: build.version = None

    Gibt eine Version des Builds an, die vom Build-Prozess verwendet wird.
    Ist sie ``None``, greift der Standardwert ``config.version``. Der
    Hauptzweck besteht darin, dass ``config.version`` Zeichen enthalten
    kann, die in Datei- oder Verzeichnisnamen nicht zulässig sind.
