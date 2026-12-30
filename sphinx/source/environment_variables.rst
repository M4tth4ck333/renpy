=====================
Umgebungsvariablen
=====================

Ren'Py akzeptiert eine Reihe von Umgebungsvariablen, die sein Verhalten
beeinflussen. Diese Umgebungsvariablen können zwischen
Ren'Py-Versionen entfallen oder sich ändern.

Die folgenden Umgebungsvariablen steuern das Verhalten von Ren'Py:


.. envvar:: RENPY_DEBUG_SOUND

    Ist diese Variable gesetzt, erzeugt Ren'Py bei Audiofehlern
    Exceptions.

.. envvar:: RENPY_DISABLE_JOYSTICK

    Ist diese Variable gesetzt, wird die Joystick-Erkennung deaktiviert.
    Nützlich, wenn ein fehlerhafter Joystick ein ungewolltes
    Weiterblättern in Ren'Py verursacht.

.. envvar:: RENPY_DISABLE_FULLSCREEN

    Ist diese Variable gesetzt, verweigert Ren'Py den Wechsel in den
    Vollbildmodus.

.. envvar:: RENPY_DISABLE_SOUND

    Verhindert die Audiowiedergabe. Enthält diese Variable ``"pss"``,
    wird die Audiowiedergabe deaktiviert.

.. envvar:: RENPY_DRAWABLE_RESOLUTION_TEXT

    Bei ``0`` zeichnet Ren'Py Text nicht in der nativen Auflösung des
    Bildschirms.

.. envvar:: RENPY_EDIT_PY

    Pfad zu einer ``.edit.py``-Datei, die Ren'Py mitteilt, wie ein
    Texteditor aufgerufen wird. Siehe :doc:`editor` für weitere
    Informationen.

.. envvar:: RENPY_GLSL_VERSION

    Erzwingt den GLSL-Dialekt, in dem Ren'Py Shader ausgibt. ``300`` und
    ``330`` wählen den modernen Dialekt, ``100`` und ``120`` den
    älteren Dialekt (ausgegeben als Version, die die Plattform nutzt).
    Ist die Variable nicht gesetzt, wählt Ren'Py den Dialekt anhand der
    vom OpenGL-Kontext gemeldeten Unterstützung.

.. envvar:: RENPY_GL_ENVIRON

    Legt die OpenGL-Texturumgebung fest.

.. envvar:: RENPY_GL_RTT

    Legt das OpenGL-Render-to-Texture-Verfahren fest.

.. envvar:: RENPY_GL_VSYNC

    Steuert, ob Ren'Py mit der vertikalen Aktualisierung des Displays
    synchronisiert (verhindert Tearing, kann aber die Framerate
    senken). ``"0"`` deaktiviert die Synchronisation, ``"1"``
    synchronisiert mit jedem vertikalen Refresh.

.. envvar:: RENPY_LANGUAGE

    Falls gesetzt, legt dies die von Ren'Py verwendete
    Übersetzungssprache fest.

.. envvar:: RENPY_LESS_MEMORY

    Reduziert den Speicherverbrauch von Ren'Py auf Kosten der
    Geschwindigkeit.

.. envvar:: RENPY_LESS_MOUSE

    Deaktiviert die Maus dauerhaft.

.. envvar:: RENPY_LESS_PAUSES

    Deaktiviert die durch die Text-Tags ``{p}`` und ``{w}`` erzeugten
    Pausen.

.. envvar:: RENPY_LESS_UPDATES

    Verringert die Anzahl der Bildschirmaktualisierungen.

.. envvar:: RENPY_LOG_EVENTS

    Ist diese Variable gesetzt, protokolliert Ren'Py pygame-artige
    Events in der Datei ``log.txt``. Das beeinträchtigt die Leistung,
    kann aber beim Debuggen bestimmter Probleme hilfreich sein.

.. envvar:: RENPY_MULTIPERSISTENT

    Pfad zu einem Verzeichnis, in dem Ren'Py Multipersistent-Daten
    speichert.

.. envvar:: RENPY_NO_STEAM

    Ist diese Variable in der Umgebung vorhanden, initialisiert Ren'Py
    Steamworks nicht.

.. envvar:: RENPY_OPEN_FILE_ENCODING

    Legt die Standardkodierung für :func:`renpy.open_file` fest. Das
    hilft vor allem dabei, Python-2-Spiele unter Python-3-basierten
    Ren'Py-Versionen auszuführen – teste etwa ``"utf-8"`` und
    ``"latin-1"`` (und denke daran, dies für neuere Spiele wieder
    zurückzusetzen).

.. envvar:: RENPY_PATH_TO_SAVES

    Pfad zu einem Verzeichnis, in dem Ren'Py seine Spielstände
    speichert. Die eigentlichen Spielstände eines Spiels liegen in einem
    spielspezifischen Unterpfad dieses Verzeichnisses.

.. envvar:: RENPY_SCREENSHOT_CLIPBOARD

    Bei ``0`` werden Screenshots, die mit der Screenshot-Taste
    aufgenommen wurden, nicht in die Zwischenablage kopiert.

.. envvar:: RENPY_SCREENSHOT_PATTERN

    Muster zur Erzeugung von Screenshot-Dateinamen. Es muss eine
    einzelne ``%d``-Ersetzung enthalten. Beispielsweise sorgt
    ``"screenshot%04d.jpg"`` dafür, dass Ren'Py JPEG-Screenshots statt
    der üblichen PNGs schreibt.

    Standardmäßig relativ zum Basisverzeichnis des Spiels; ein absoluter
    Pfad legt Screenshots an einer anderen Stelle im Dateisystem ab.

.. envvar:: RENPY_SEARCHPATH

    Falls gesetzt, eine durch Doppel-Doppelpunkte (``::``) getrennte
    Liste zusätzlicher Pfade, die zu :var:`config.searchpath`
    hinzugefügt werden.

.. envvar:: RENPY_SIMPLE_EXCEPTIONS

    Ist diese Variable gesetzt, deaktiviert dies die grafische
    Ausnahmebehandlung von Ren'Py.

.. envvar:: RENPY_SKIP_MAIN_MENU

    Ist diese Variable gesetzt, wird das Hauptmenü übersprungen.

.. envvar:: RENPY_SKIP_SPLASHSCREEN

    Ist diese Variable gesetzt, wird der Splashscreen übersprungen.

.. envvar:: RENPY_SOUND_BUFSIZE

    Steuert die Größe des Sound-Puffers. Größere Werte können
    Aussetzer bei der Audiowiedergabe verhindern, erhöhen aber die
    Verzögerung zwischen Auslösen und Abspielen eines Sounds.

.. envvar:: RENPY_TEST_VC_REVISION

    Dient als Standardwert für :var:`_test.vc_revision`, einem Teil des
    Frameworks für automatisierte Tests.

.. envvar:: RENPY_TIMEWARP

    Kann gesetzt werden, um die Zeit schneller oder langsamer laufen zu
    lassen. Ein Timewarp von ``0.5`` lässt alles mit halber
    Geschwindigkeit ablaufen, ``2.0`` mit doppelter Geschwindigkeit.

.. envvar:: RENPY_USE_DRAWABLE_RESOLUTION

    Bei ``0`` führt Ren'Py bestimmte Operationen (darunter
    ``dissolve``-Transforms und Textrendering) in der virtuellen
    Auflösung des Spiels statt in der nativen Bildschirmauflösung aus.

.. envvar:: RENPY_VARIANT

    Sollte auf eine durch Leerzeichen getrennte Liste von
    Screen-Varianten gesetzt werden, die Ren'Py verwenden soll.

Da Ren'Py SDL nutzt, lässt sich sein Verhalten zusätzlich über die
SDL-Umgebungsvariablen steuern.

Auf Desktop-POSIX-Systemen – darunter Linux, macOS und BSD – stellt
Ren'Py sicher, dass das native Zeichen-Locale und die von externen
Programmen geerbte Umgebung UTF-8 verwenden. Dadurch können Werkzeuge
wie native Dateidialoge übersetzte Texte verarbeiten. Ein bereits
auf UTF-8 stehendes Zeichen-Locale bleibt unverändert. Andernfalls
probiert Ren'Py ``C.UTF-8``, ``C.utf8`` und das reine
Zeichenkategorie-Locale ``UTF-8`` und verwendet das erste verfügbare
Locale mit UTF-8-Kodierung.

Dies ändert ``LC_CTYPE``, nicht jedoch die über ``LANG`` oder
``LANGUAGE`` gewählte Sprache. Überschreibt ``LC_ALL`` das
Zeichen-Locale, entfernt Ren'Py es, nachdem seine wirksamen
Einstellungen in den übrigen Locale-Kategorien gesichert wurden.
Einstellungen für Zahlen, Währungen, Datum, Meldungen und Sortierung
bleiben erhalten. Ist das Locale der Umgebung ungültig oder kein
brauchbares UTF-8-Locale verfügbar, gibt Ren'Py eine Warnung aus und
behält das ursprüngliche Locale sowie die ursprüngliche Umgebung bei.
Diese Normalisierung gilt nicht für Windows-, Android-, iOS- oder
Web-Builds.

Beim Start sucht Ren'Py im Ren'Py-Verzeichnis (dem Verzeichnis mit
``renpy.exe`` oder ``renpy.py``) nach der Datei
:file:`environment.txt`. Existiert sie, wird sie als Python-Datei
ausgewertet und die darin definierten Werte dienen als Standardwerte
für Umgebungsvariablen. Die Normalisierung des Zeichen-Locales findet
nach dem Laden dieser Standardwerte statt.
