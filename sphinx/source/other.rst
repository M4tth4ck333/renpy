=========================================
Weitere Funktionen und Variablen (Other Functions and Variables)
=========================================

Diese Seite listet und dokumentiert verschiedene sonstige Funktionen und
Variablen, die anderswo nicht besser untergebracht sind.


Ren'Py-Version (Ren'Py Version)
-------------------------------

.. include:: inc/renpy_version

.. var:: renpy.version_string

    Die Versionsnummer von Ren'Py als Zeichenkette der Form
    ``"Ren'Py 1.2.3.456"``.

.. var:: renpy.version_only

    Die Versionsnummer von Ren'Py ohne das Präfix ``Ren'Py``. Eine
    Zeichenkette der Form ``"1.2.3.456"``.

.. var:: renpy.version_tuple

    Die Versionsnummer von Ren'Py als Tupel der Form ``(1, 2, 3, 456)``.

    Dies ist ein Namedtuple mit vier Feldern: ``major``, ``minor``,
    ``patch`` und ``commit``.

.. var:: renpy.version_name

    Ein menschenlesbarer Versionsname, etwa ``"Example Version."``.

.. var:: renpy.license

    Eine Zeichenkette mit dem Lizenztext, der auf dem Info-Screen
    (About-Screen) eines Spiels enthalten sein sollte.

Plattform-Erkennung (Platform Detection)
----------------------------------------

Ren'Py enthält eine Reihe von Variablen, die je nach Plattform gesetzt
werden, auf der es läuft.

.. var:: renpy.windows

    Hat einen wahren Wert (true value), wenn es unter Windows läuft.

.. var:: renpy.macintosh

    Hat einen wahren Wert, wenn es unter macOS läuft.

.. var:: renpy.linux

    Hat einen wahren Wert, wenn es unter Linux oder anderen
    POSIX-ähnlichen Betriebssystemen läuft.

.. var:: renpy.android

    Hat einen wahren Wert, wenn es unter Android läuft.

.. var:: renpy.ios

    Hat einen wahren Wert, wenn es unter iOS läuft.

.. var:: renpy.emscripten

    Hat einen wahren Wert, wenn es im Browser läuft. Dieser Wert ist
    konkret das ``emscripten``-Modul, über das du mit dem Browser
    interagieren kannst; siehe :func:`renpy.emscripten.run_script` und
    ähnliche Funktionen.

.. var:: renpy.mobile

    Hat einen wahren Wert, wenn es unter Android, iOS oder im Browser
    läuft.

Diese Variablen werden nur gesetzt, wenn die Ausführung auf den echten
Geräten erfolgt – nicht beim Ausführen in Emulatoren. Sie sind eher für
plattformabhängigen Python-Code gedacht. Für das Anzeige-Layout verwende
stattdessen :ref:`Screen-Varianten <screen-variants>`.


Speicher-Profiling (Memory Profiling)
-------------------------------------

.. include:: inc/memory

renpy.random
------------

Dieses Objekt ist ein Zufallszahlengenerator, der
`die Python-Schnittstelle für Zufallszahlen <https://docs.python.org/library/random.html>`_
implementiert. Zufallswerte lassen sich durch Aufrufen der verschiedenen
Methoden dieses Objekts erzeugen. Die vollständige Liste findest du in der
Python-Dokumentation; am nützlichsten sind:

- ``renpy.random.random()``

Liefert die nächste zufällige Gleitkommazahl im Bereich ``(0.0, 1.0)``.

- ``renpy.random.randint(a, b)``

Liefert eine zufällige Ganzzahl, sodass ``a <= N <= b`` gilt.

- ``renpy.random.choice(seq)``

Liefert ein zufälliges Element aus der nicht leeren Sequenz `seq`.

- ``renpy.random.shuffle(seq)``

Mischt die Elemente der Sequenz `seq` an Ort und Stelle (in place). Gibt
keine Liste zurück, sondern verändert eine bestehende.

Im Gegensatz zum Standard-Zufallszahlengenerator von Python arbeitet dieses
Objekt mit Rollback zusammen und erzeugt dieselben Zahlen, unabhängig davon,
wie oft zurückgespult wird. Es sollte anstelle des Standardmoduls
``random`` von Python verwendet werden. ::

    # Gibt ein zufälliges Float zwischen 0 und 1 zurück
    $ randfloat = renpy.random.random()

    # Gibt ein zufälliges Integer zwischen 1 und 20 zurück
    $ d20roll = renpy.random.randint(1, 20)

    # Gibt ein zufälliges Element aus einer Liste zurück
    $ randfruit = renpy.random.choice(['apple', 'orange', 'plum'])

- ``renpy.random.Random(seed=None)``

Gibt ein neues Zufallszahlengenerator-Objekt unabhängig vom Hauptgenerator
zurück – optional mit dem angegebenen Seed initialisiert.

.. _SDL:

SDL
---

Die SDL3-DLL kann über :func:`renpy.get_sdl_dll` aufgerufen werden. Dies
ermöglicht die direkte Nutzung von SDL3-Funktionen. Häufig sind dafür
jedoch Kenntnisse des Python-Moduls ``ctypes`` erforderlich.

Es gibt keine Garantien bezüglich der in Ren'Py enthaltenen SDL3-Version –
einschließlich dessen, welche Funktionen eincompiliert sind oder nicht.
Diese Funktionen können auf Plattformen fehlschlagen, auf denen Ren'Py
ansonsten läuft. Es ist wichtig, vor dem Fortfahren auf ``None`` zu prüfen.

Im folgenden Beispiel wird die Position des Fensters aus SDL3 ausgelesen::

    init python:

        import ctypes

        def get_window_position():
            """Retrieves the position of the window from SDL3.

            Returns the (x, y) of the upper left corner of the window, or
            (0, 0) if it's not known.
            """

            sdl = renpy.get_sdl_dll(3)

            if sdl is None:
                return (0, 0)

            win = renpy.get_sdl_window_pointer()

            if win is None:
                return (0, 0)

            x = ctypes.c_int()
            y = ctypes.c_int()

            result = sdl.SDL_GetWindowPosition(win, ctypes.byref(x), ctypes.byref(y))

            if result != 0:
                raise RuntimeError("Failed to get window position from SDL3.")

            return (x.value, y.value)



.. include:: inc/sdl

Sonstiges (Miscellaneous)
-------------------------

.. include:: inc/other
