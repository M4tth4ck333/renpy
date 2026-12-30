=================================================
Downloader für große Spiele auf Mobilgeräten
=================================================

Plattformen wie Android und iOS begrenzen die Größe von Apps, die über
ihre App-Stores heruntergeladen werden können. Um größere Spiele zu
unterstützen, bietet Ren'Py einen Downloader – ein kleines Spiel, das
das Hauptspiel herunterlädt.

Voraussetzungen
---------------

Damit das funktioniert, benötigst du einen einigermaßen
leistungsfähigen Webhosting-Dienst. Upload-Dienste wie Mega oder
Spieleplattformen wie itch.io funktionieren nicht. Der Downloader wurde
mit einem DigitalOcean-Droplet unter Nginx sowie mit Cloudflare R2
getestet (wo 10 GB kostenlos gehostet werden können).

Konkret muss der Webserver das Herunterladen von Dateien unterstützen
und arbeitet umso besser, je besser er viele gleichzeitige HTTP-Range-Anfragen
bedienen kann.

Funktionsweise
--------------

Für den Downloader musst du zwei Spiele bauen. Das erste ist das
Downloader-Spiel: Es enthält die Ren'Py-Engine sowie den Downloader und
wird an das Smartphone des Nutzers ausgeliefert.

Das zweite ist das Hauptspiel – die Visual Novel, die gespielt werden
soll. Es wird vom Downloader-Spiel heruntergeladen und, falls vorhanden,
auf dem Gerät installiert.

Beide müssen mit derselben Ren'Py-Version gebaut werden – bei einer
Abweichung aktualisiert der Downloader das Hauptspiel. Darüber hinaus
liegt es am Hauptspiel, sich selbst zu aktualisieren, was inzwischen
möglich ist, da der Ren'Py-Updater auf Mobilplattformen funktioniert.

Beim Start prüft das Downloader-Spiel, ob das Hauptspiel installiert
ist. Ist es vorhanden und stimmt die Version, startet das Hauptspiel.
Andernfalls läuft der Downloader und fordert den Spieler zum
Herunterladen des Hauptspiels auf.


Hauptspiel bauen und hochladen
------------------------------

Die wichtigste Änderung am Hauptspiel besteht darin, am Anfang der
Datei ``options.rpy`` die Zeile::

    define build.game_only_update = True

hinzuzufügen. Dadurch erscheint im Launcher unter „Build Distributions“
die neue Option „Game-Only Update for Mobile“.


Aktiviere in „Build Distributions“ die Option „Game-Only Update for
Mobile“ und deaktiviere alle anderen Pakete. Stelle unter „Options“
sicher, dass „Build Updates“ aktiviert ist; die übrigen Optionen können
nach Wunsch belassen werden (die Standardwerte passen).

Starte anschließend den Build-Vorgang.

Nach Abschluss des Builds hast du alles Nötige. Lade ``updates.json``,
``updates.ecdsa``, ``updates.mldsa`` sowie den gesamten Inhalt des
Verzeichnisses ``rpu`` auf deinen Webserver hoch. (Achte darauf, dass
das Verzeichnis ``rpu`` neben den drei Update-Dateien liegt und die
``.rpu``-Dateien im Verzeichnis ``rpu`` enthalten sind.)


Downloader-Spiel erstellen
--------------------------

Das Downloader-Spiel ist ein Ren'Py-Spiel, sollte aber deutlich unter
100 MB bleiben. Du kannst darin alles umsetzen, was in einem kleinen
Spiel möglich ist – etwa eine Eröffnungsszene, Musik usw. Du musst es
separat anlegen und mit den üblichen Verfahren für Android oder iOS
bauen.

Zugleich sollte es den Spieler fragen, ob er herunterladen möchte, auf
mögliche Kosten ohne WLAN hinweisen und das Spiel anschließend
herunterladen.

Für höchste Sicherheit sollten die beim Bauen des Hauptspiels erzeugten
Dateien ``public_key.pem`` und ``public_key_mldsa.pem`` in das
Basisverzeichnis des Downloader-Spiels kopiert werden. Diese öffentlichen
Schlüssel dienen zur Verifikation des Downloads. Ist
``public_key_mldsa.pem`` vorhanden, muss der Download eine gültige
``updates.mldsa``-Signatur aufweisen.

Hier ist ein Beispielskript für ein Downloader-Spiel mit Assets aus dem
Tutorial-Spiel::

    # Die URL zu updates.json auf deinem Webserver.
    define URL = "https://www.domain.com/game-updates/updates.json"

    # Speichern im Downloader-Spiel deaktivieren.
    define config.save = False

    define e = Character("Eileen", image="eileen")

    label splashscreen:

        scene bg washington
        show eileen happy at left

        $ downloader = updater.start_game_download(URL)

        e "Welcome to the downloader game."

        e "This will download the main game onto your phone, so you can play it."

        if downloader.download_total:
            $ download_mb = int(round(downloader.download_total / 1024 / 1024, 0))

            e "To play this game, you'll need to download [download_mb] megabytes of data. If you're not on WiFi, you could be charged for it. Tap the screen to proceed."

        else:

            e "To play this game, you'll need to download some data. If you're not on WiFi, you could be charged for it. Tap the screen to proceed."

        $ updater.continue_game_download()

Das ist recht einfach, doch ein paar Details sind wichtig. Zunächst wird
:var:`config.save` auf ``False`` gesetzt. Das deaktiviert Speichern und
Laden (einschließlich der Einstellungen), damit Spielstände des
Downloaders das Hauptspiel nicht beeinflussen.

Außerdem läuft alles im ``splashscreen``, um sofort zu starten und das
Öffnen des Spielmenüs zu verhindern.

Früh im Ablauf ruft das Spiel :func:`updater.start_game_download` auf,
um Informationen über den Download zu sammeln. Danach überbrückt es Zeit,
indem Eileen etwas sagt, während im Hintergrund die Downloadgröße
ermittelt wird.

Nach mehreren Klicks des Spielers ist die Größe unter Umständen
bekannt oder auch nicht – daher prüft eine Bedingung den Wert. Liegt
die echte Zahl vor, wird sie in Megabyte umgerechnet und angezeigt;
sonst erscheint ein allgemeinerer Text. (Man könnte auch eine
Schätzung fest im Spiel hinterlegen.)

Schließlich startet :func:`updater.continue_game_download` den
eigentlichen Download. Es erscheint ein Screen mit eingeschränkter
Interaktion – Musik spielt jedoch weiter und ATL läuft ebenfalls.

Nach Abschluss des Downloads startet das Hauptspiel automatisch. Schlägt
er fehl, startet der Downloader neu und der Spieler kann es erneut
versuchen.

Downloader-Screen
-----------------

Der Downloader zeigt den Fortschritt des Downloads über einen Screen an.
Ein Standard-Screen liegt in :file:`renpy/common/00updater.rpy` und
lässt sich anpassen, indem du eine Kopie in deinem Spielverzeichnis
anlegst.

Hier ist die Standardfassung::

    screen downloader(u):

        style_prefix "downloader"

        frame:

            has vbox

            if u.state == u.CHECKING or u.state == u.PREPARING:
                text _("Preparing to download the game data.")
            elif u.state == u.DOWNLOADING or u.state == u.UNPACKING:
                text _("Downloading the game data.")
            elif u.state == u.FINISHING or u.state == u.DONE:
                text _("The game data has been downloaded.")
            else: # Ein Fehler oder unbekannter Zustand.
                text _("An error occurred when trying to download game data:")

                if u.message is not None:
                    text "[u.message!q]"

                text _("This game cannot be run until the game data has been downloaded.")

            if u.progress is not None:
                null height gui._scale(10)
                bar value (u.progress or 0.0) range 1.0

            if u.can_proceed:
                textbutton _("Retry") action u.proceed

    style downloader_frame:
        xalign 0.5
        xsize 0.5
        xpadding gui._scale(20)

        ypos .25
        ypadding gui._scale(20)

    style downloader_vbox:
        xfill True
        spacing gui._scale(10)

    style downloader_text:
        xalign 0.5
        text_align 0.5
        layout "subtitle"

    style downloader_label:
        xalign 0.5

    style downloader_button:
        xalign 0.5


Downloader-Funktionen
---------------------

.. include:: inc/downloader
