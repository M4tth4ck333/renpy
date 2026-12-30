======
pygame
======

Viele Internas von Ren'Py hängen von einer mitgelieferten Neuimplementierung
der pygame-API ab, die auf SDL aufbaut. Sie ist über das Paket
``renpy.pygame`` zugänglich::

    from renpy import pygame

Beim Start von Ren'Py wird dieses Paket außerdem unter den Namen ``pygame``
und ``pygame_sdl2`` registriert, sodass ``import pygame`` auch im
Spielcode funktioniert.

Kompatibilität (Compatibility)
------------------------------

Ren'Pys pygame versucht, mit der nicht veralteten öffentlichen API des
Projekts `pygame-ce <https://github.com/pygame-community/pygame-ce>`_
kompatibel zu sein. Falls etwas fehlt, kannst du einen Feature-Request
stellen, um es hinzufügen zu lassen.

Gleichzeitig ergänzt Ren'Pys pygame zusätzliche Funktionen über die
pygame-API hinaus – diese gelten jedoch als Implementierungsdetail. Falls du
Zugriff auf eine nicht standardisierte API benötigst, kannst du einen
Feature-Request stellen, um sie über den ``renpy``-Namensraum
bereitzustellen.

Untermodule (Submodules)
------------------------

Die folgenden Untermodule sind verfügbar. Beachte, dass die Klassen
``Surface`` und ``Rect`` auch direkt im Paket-Root verfügbar sind.

``color``
    Die Klasse ``Color`` sowie benannte Farben.

``constants``
    Event-Typen und weitere Konstanten. Dieselben Konstanten sind auch als
    ``locals`` sowie direkt im Namensraum ``renpy.pygame`` verfügbar.

``controller``
    Unterstützung für Game-Controller.

``display``
    Initialisierung und Verwaltung von Anzeige und Fenster.

``draw``
    Zeichnen von Formen – wie Rechtecken, Polygonen, Kreisen und Linien –
    auf Surfaces.

``event``
    Zugriff auf die Event-Queue. Die Events und ihre Attribute sind unter
    :doc:`pygame_events` aufgeführt.

``gfxdraw``
    Kantengeglättete (antialiased) Zeichen-Primitives.

``image``
    Laden und Speichern von Bildern. Beispielsweise kann ``pygame.image.save``
    eine Surface als PNG-Datei speichern.

``joystick``
    Joystick-Unterstützung.

``key``
    Tastaturzustand.

``mouse``
    Mauszustand.

``power``
    Informationen zum Energiezustand.

``rect``
    Die Klasse ``Rect``.

``scrap``
    Zugriff auf die Zwischenablage.

``surface``
    Die Klasse ``Surface``.

``time``
    Zeitbezogene Funktionen, einschließlich der Klasse ``Clock``.

``transform``
    Surface-Transformationen wie Skalieren, Drehen und Spiegeln.
