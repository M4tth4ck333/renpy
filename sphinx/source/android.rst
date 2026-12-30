.. _android:

=======
Android
=======

Ren'Py unterstützt Geräte mit dem Betriebssystem Android, wie etwa
Smartphones und Tablets. Auch wenn diese Geräte nicht 100 % des
Funktionsumfangs von Ren'Py unterstützen, lassen sich Visual Novels mit
minimalen Anpassungen für diese Geräte paketieren und portieren.

RAPT – das Ren'Py Android Packaging Tool – ist ein Programm, das separat
von Ren'Py heruntergeladen wird und ein Android-Paket für Test- oder
Release-Zwecke erstellt.

Ren'Py läuft ab Android 5.0 auf Geräten, die OpenGL ES 3.0 unterstützen.
Auf Geräten, die nur OpenGL ES 2.0 unterstützen, startet es nicht. Älteren
Geräten fehlen unter Umständen auch die Ressourcen, um größere Spiele
ordnungsgemäß auszuführen.

Erforderlicher Text (Required Language)
=======================================

Einige der von RAPT verwendeten Bibliotheken stehen unter den Bedingungen
der GNU Lesser/Library General Public License. Du musst die Bedingungen
dieser Lizenz einhalten, um Ren'Py zu vertreiben. Wir gehen davon aus, dass
die Aufnahme des folgenden Textes in die Beschreibung deiner App ausreicht,
kläre das zur Sicherheit aber mit einem Anwalt ab.

    This program contains free software licensed under a number of licenses,
    including the GNU Lesser General Public License. A complete list of
    software is available at https://www.renpy.org/l/license/.


Benutzerhinweise
================

Wenn ein Ren'Py-Spiel unter Android gestartet wurde, funktionieren die
folgenden Tastenbelegungen:

`Home`
     Kehrt zum Android-Startbildschirm zurück und pausiert das
     Ren'Py-Spiel. Als Teil des Pausiervorgangs speichert Ren'Py das
     Spiel automatisch. Falls erforderlich, wird der Spielstand beim
     Zurückkehren automatisch geladen.

`Volume Up`, `Volume Down`
     Steuert die Medienlautstärke von Android.


.. _android-platform-differences:

Plattformunterschiede
=====================

Zwischen der touchbasierten Android-Plattform und den mausbasierten
Plattformen, die Ren'Py unterstützt, gibt es viele wichtige Unterschiede.
Änderungen aufgrund der Android-Software und -Hardware sind:

- Der Touchscreen wird wie eine Maus behandelt. Er erzeugt jedoch nur
  dann Maus-Events, wenn der Benutzer den Bildschirm aktiv berührt.

Zusätzlich können einige Anpassungen wegen menschlicher Faktoren
erforderlich sein:

- Da Android-Smartphones kleiner als ein Computermonitor sein können,
  kann es nötig sein, die Textgröße zu erhöhen.

- Da Touch-Eingaben ungenauer als Maus-Eingaben sind, müssen
  touchbasierte Schaltflächen größer sein als mausbasierte.

Damit du dich leichter an diese Unterschiede anpassen kannst, wählt
Ren'Py für Android automatisch Screen-Varianten anhand von
Bildschirmgröße und Fähigkeiten des Geräts aus. Weitere Informationen
findest du unter :ref:`screen-variants`.

Aufgrund der Sicherheitsrichtlinien mobiler Geräte ist die
MultiPersistent-Funktionalität auf dieses Spiel und dessen Updates
beschränkt, d. h. sie kann nicht mit einem anderen Spiel geteilt werden.


Testen und Emulation
====================

Zu Testzwecken unterstützt Ren'Py drei Android-Emulationsmodi. Diese sind
über den Android-Bildschirm des Launchers erreichbar.

Phone
    Dieser Modus emuliert ein Android-Smartphone. Die Touch-Emulation
    erfolgt über die Maus, aber nur bei gedrückter Maustaste. Escape ist
    auf die Menütaste gemappt und Bild auf (Page Up) auf die Zurück-Taste.

Tablet
    Dieser Modus emuliert ein Android-Tablet. Die Touch-Emulation
    erfolgt über die Maus, aber nur bei gedrückter Maustaste. Escape ist
    auf die Menütaste gemappt und Bild auf (Page Up) auf die Zurück-Taste.

Television
    Dieser Modus emuliert eine fernsehbasierte Android-Gerätekonsole.
    Die Tastatur ist auf Fernbedienungs- oder Controller-Eingaben
    gemappt, wobei die Pfeiltasten zur Navigation dienen. Auswählen ist
    Eingabe (Enter), Escape ist Menü und Bild auf (Page Up) ist Zurück.

    Dieser Modus blendet außerdem ein Overlay ein, das den
    fernsehunsicheren Bereich (Television-unsafe area) zeigt. Inhalte in
    diesem Bereich werden möglicherweise nicht auf allen Fernsehern
    angezeigt.

Auch wenn diese Emulatoren für schnelle Tests deines Projekts genutzt
werden können, solltest du zusätzlich auf echter Hardware testen. Die
Emulatoren bilden manche menschlichen Faktoren – wie die Größe der
Finger eines Benutzers – nicht ab.


.. highlight:: none

.. _android-building:

Android-Anwendungen erstellen
==============================


Ren'Py enthält Werkzeuge, die dir einen paketzentrierten Ansatz für die
Entwicklung von Android-Spielen ermöglichen. Dabei nutzt du einen PC, um
ein Android-Paket zu erstellen und auf dein Gerät hochzuladen. Danach
kannst du das Spiel wie jede andere Android-Anwendung ausführen. Wenn es
korrekt funktioniert, kannst du das erzeugte Paket bei Google Play und
anderen App-Stores hochladen.

Das Erstellen einer Android-Anwendung besteht aus vier Schritten [Hinweis:
im Text folgen unten fünf nummerierte Punkte]:

1. Java Development Kit und Android USB-Treiber herunterladen und
   installieren (Links weiter unten).

2. Den Launcher verwenden, um das Android SDK zu installieren.

3. Den Launcher verwenden, um Schlüssel (Keys) zu generieren.

4. Den Launcher verwenden, um den Android-Build zu konfigurieren.

5. Den Launcher verwenden, um die Android-Anwendung zu erstellen.

Sobald du diese Schritte abgeschlossen hast, besitzt du ein lauffähiges
Android-Paket. Schritt 3 musst du nur ausführen, wenn du Änderungen an
der Konfiguration deines Spiels vornimmst oder ein komplett neues Spiel
konfigurierst; Schritt 4 führst du am häufigsten aus, immer wenn du einen
neuen Build deines Spiels erstellen musst.


Schritt 1: Abhängigkeiten installieren
-------------------------------------

Es gibt drei Dinge, die du vor dem Erstellen von Paketen unter Umständen
manuell herunterladen und installieren musst:

**Java Development Kit.**
Das Java Development Kit (JDK) enthält mehrere Werkzeuge, die von RAPT
verwendet werden – darunter Tools zum Generieren von Schlüsseln und zum
Signieren von Paketen. Es kann heruntergeladen werden unter:

    https://adoptopenjdk.net/releases.html
    https://adoptium.net/temurin/releases/?version=21

Du benötigst Version 21 des JDK.

Bitte beachte, dass sich das auf Entwickler ausgerichtete JDK von der auf
Nutzer ausgerichteten JRE unterscheidet; zum Erstellen von Android-Paketen
benötigst du das JDK.


**Android-Gerät.**
Du solltest dein Gerät außerdem für die Entwicklung einrichten. Dazu musst
du den Entwicklermodus auf dem Gerät aktivieren und deinen Computer für
die Android-Entwicklung vorbereiten. Eine Anleitung zur Einrichtung des
Computers findest du unter:

    https://developer.android.com/studio/run/device

Du kannst deine App auch in einem x86_64-Image im Android-Emulator
ausführen (beachte, dass x86 nicht unterstützt wird). Die Einrichtung des
Emulators geht über den Rahmen dieses Dokuments hinaus.


Schritt 2: Android SDK und Entwicklungsumgebung einrichten
----------------------------------------------------------

Der nächste Schritt besteht darin, das Android SDK und den Rest deiner
Entwicklungsumgebung einzurichten. Dieser Schritt erledigt Folgendes:

- Prüft, ob das JDK korrekt installiert ist.
- Installiert das Android SDK.
- Nutzt das Android SDK, um die passenden Entwicklungspakete zu
  installieren.

Dieser Schritt erfordert Internetzugang.

Um diesen Schritt auszuführen, wähle „Install SDK“ auf dem
Android-Bildschirm im Ren'Py-Launcher. RAPT berichtet über den aktuellen
Fortschritt und fordert dich außerdem auf, die Lizenzen zu akzeptieren.

Wenn du das SDK nicht jedes Mal herunterladen möchtest, kannst du eine
Datei namens ``sdk.txt`` anlegen, die in einer einzigen Zeile den Pfad zu
dem bereits installierten SDK enthält.

Schritt 3: Schlüssel generieren
-------------------------------

Wähle danach „Generate Keys“, um Android- und Bundle-Schlüssel für dein
Paket zu generieren.

.. warning::

    Die von RAPT generierten Schlüssel werden mit einer Standard-Passphrase
    erstellt. Du musst sicherstellen, dass du den Zugriff auf diese
    Dateien nicht verlierst.

    Du solltest die Dateien ``android.keystore`` und ``bundle.keystore``
    an einem sicheren Ort aufbewahren. Erstelle außerdem ein Backup, denn
    ohne den Schlüssel kannst du die erzeugten Anwendungen nicht
    hochladen.

    Stelle sicher, dass diese Dateien niemals öffentlich gemacht werden,
    insbesondere wenn eine Versionskontrolle verwendet wird.

Beim Erstellen der Android-Schlüssel sichert Ren'Py sie an demselben Ort,
an dem auch Skriptdateien gesichert werden. Das ersetzt keine eigenen
Backups.

Schritt 4: Spiel konfigurieren
------------------------------

Bevor du ein Paket erstellst, musst du Ren'Py einige Informationen über
den Android-Build deines Spiels mitteilen. Wähle dazu „Configure“ auf dem
Android-Bildschirm des Ren'Py-Launchers.

Wenn du Angaben ändern musst, kannst du den Configure-Befehl erneut
ausführen. Deine bisherigen Auswahlen bleiben erhalten.

Schritt 5: Paket erstellen und installieren
-------------------------------------------

Abschließend kannst du das Paket erstellen und installieren. Zuerst
solltest du dich für einen der beiden Release-Modi entscheiden:

Play Bundle
    Play-Bundle-Releases liegen im Android-App-Bundle-Format (AAB) vor
    und eignen sich nur für den Upload in den Google Play Store, auch wenn
    solche Releases auf Geräten mit Play-Unterstützung installiert werden
    können.

    Play Bundles dürfen bis zu 2 GB groß sein, sind aber auf 4
    Fast-Follow-Pack-Dateien zu je 500 MB aufgeteilt, wobei jede Datei
    deines Spiels einem der vier Bundles zugewiesen wird. Bei vier
    Dateien kann das ein Problem sein – ein Spiel mit 5 Dateien zu je
    300 MB passt nicht hinein, da in jedem der vier Pack-Files nur Platz
    für eine Datei ist.

Universal APK
    Universal-APK-Releases eignen sich für die direkte Installation auf
    Android-Geräten – über Ren'Py, ADB, App-Stores außerhalb von Play oder
    Sideloading über das Web.

    Universal APKs können bis zu 2 GB groß sein, ohne Einschränkungen
    hinsichtlich des Inhalts.

Es gibt drei Befehle, mit denen du verschiedene Kombinationen aus
Paket-Build, Installation auf dem Gerät und Starten der Anwendung zum
Testen ausführen kannst.

Beim Wechseln zwischen den Release-Modi musst du die App unter Umständen
deinstallieren.


Sehr große Spiele
================

Es ist möglich, Spiele zu erstellen, die größer als 2 GB sind. Das
geschieht mithilfe von :doc:`downloader`, wobei ein kleines Spiel im
Play Bundle oder in der Universal APK enthalten ist und der Rest des
Spiels von einem geeigneten Webserver heruntergeladen wird.


Icon- und Presplash-Bilder
==========================

Icon
----

Ren'Py erstellt aus zwei Dateien im Basisverzeichnis des Spiels ein Icon
für deine App:

android-icon_foreground.png
    Die Vordergrundebene des Icons. Diese sollte 432x432 Pixel groß und
    transparent sein.


android-icon_background.png
    Die Hintergrundebene des Icons. Diese sollte 432x432 Pixel groß und
    deckend (opaque) sein.

Adaptive Android-Icons maskieren die beiden Ebenen des Icons auf einen
Bereich, der in der Mitte mindestens 132x132 Pixel groß ist. Der Bereich
außerhalb dieser Sicherheitszone wird unter Umständen angezeigt, kann aber
auch ausmaskiert werden. Ein Hinausragen über die Sicherheitszone hinaus
(Bleeding) ist erwünscht. Beim Verschieben des Icons können sich die
beiden Ebenen leicht gegeneinander bewegen.

Weitere Informationen zu adaptiven Icons findest du unter:

    https://medium.com/google-design/designing-adaptive-icons-515af294c783

Beachte, dass 1dp 4 realen Pixeln entspricht.

Beim Generieren der Anwendung wandelt Ren'Py diese Dateien für jedes
Gerät in eine passende Größe um und erzeugt statische Icons für Geräte,
die keine adaptiven Icons unterstützen.

.. _android-presplash:

Presplash
---------

Der Presplash wird angezeigt, bevor Ren'Py vollständig geladen ist und
bevor der eigentliche Splashscreen startet. Das ist auf Android besonders
wichtig, da Ren'Py beim ersten Start Hilfsdateien entpackt, was einige
Zeit dauern kann.

android-presplash.jpg
    Das Bild, das beim Laden der App verwendet wird. Es sollte von einem
    1px breiten, einfarbigen Rand umgeben sein. Bei der Anzeige wird das
    Bild unter Beibehaltung des Seitenverhältnisses skaliert, um den
    verfügbaren Platz auszufüllen; der restliche Bildschirm wird mit der
    Randfarbe gefüllt.

android-downloading.jpg
    Das Bild, das verwendet wird, wenn die App Assets über Google Play
    Asset Delivery herunterlädt. Es sollte von einem 1px breiten,
    einfarbigen Rand umgeben sein. Bei der Anzeige wird das Bild unter
    Beibehaltung des Seitenverhältnisses skaliert, um den verfügbaren
    Platz auszufüllen; der restliche Bildschirm wird mit der Randfarbe
    gefüllt.

    20px vom unteren, linken und rechten Bildschirmrand entfernt wird ein
    20px hoher Fortschrittsbalken angezeigt, der den Download-Fortschritt
    zeigt.

.. _pyjnius:

Pyjnius
=======

Bei der Ausführung unter Android steht eine Version der Bibliothek
`Pyjnius <https://pyjnius.readthedocs.io/en/latest/>`__ zur Verfügung.
Damit können fortgeschrittene Entwickler Android-Bibliotheken aufrufen.

Unter Umständen muss die Haupt-Activity abgerufen werden. Sie befindet
sich im Feld ``mActivity`` der Klasse
``org.renpy.android.PythonSDLActivity``. Zum Beispiel::

    init python:
        if renpy.android:
            import jnius
            mActivity = jnius.autoclass("org.renpy.android.PythonSDLActivity").mActivity
        else:
            mActivity = None


.. _android-permissions:

Berechtigungen (Permissions)
============================

Auch wenn Ren'Py für die Ausführung keine zusätzlichen Berechtigungen
benötigt, kann es notwendig sein, Berechtigungen anzufordern, falls dein
Spiel Pyjnius nutzt, um Android-Funktionen aufzurufen. Ren'Py stellt eine
Variable und zwei Funktionen für die Interaktion mit dem
Android-Berechtigungssystem bereit.

.. var:: build.android_permissions = [ ]

    Dies ist eine Liste von Strings, wobei jeder String den vollständigen
    Namen einer Android-Berechtigung angibt – zum Beispiel
    ``"android.permission.WRITE_EXTERNAL_STORAGE"``. Dies deklariert
    lediglich, dass die Anwendung diese Berechtigungen anfordern könnte;
    zum eigentlichen Anfordern musst du bei Bedarf
    ``renpy.check_permission`` und ``renpy.request_permission``
    verwenden.

.. include:: inc/android_permission
