========
Launcher
========

Der Ren'Py-Launcher wird größtenteils in anderen Teilen des Handbuchs
dokumentiert. Diese Seite enthält Informationen zum Launcher, die
sonst nirgendwo recht passen.


Projektordner (Project Folders)
-------------------------------

Der Launcher unterstützt Ordner. Du kannst einen Ordner anlegen,
indem du unterhalb des Projektverzeichnisses ein Verzeichnis
erstellst, das Projekt hineinschiebst und auf „Refresh“ klickst. Es
wird nur eine Ordnerebene unterstützt; Ordner innerhalb von Ordnern
sind also nicht möglich.

Ordner lassen sich durch Klicken auf den Namen im Launcher
auf- und zuklappen.

.. warning::

    Derzeit unterstützt der Ren'Py-Launcher nur ein Projekt mit einem
    bestimmten Namen. Derselbe Projektname kann also nicht in
    verschiedenen Ordnern vorkommen.

Projects.txt
------------

Existiert im Projektverzeichnis eine Datei namens ``projects.txt``,
wird dort eine Liste vollständiger Pfade erwartet – einer pro Zeile.
Diese Pfade werden so behandelt, als lägen sie im
Projektverzeichnis, und die darin enthaltenen Projekte erscheinen im
Launcher.


Keine Launcher-Links (No Launcher Links)
--------------------------------------

Existiert im Ren'Py-Basisverzeichnis (dem Verzeichnis mit
``renpy.exe``, ``renpy.sh`` und ``renpy.app``) eine Datei namens
``no_launcher_links.txt``, deaktiviert der Launcher Links zu
``renpy.org``. Auch wenn dies keine Garantie darstellt, ist es für
Bildungs- und Homeschooling-Umgebungen gedacht, um zu verhindern,
dass junge Ren'Py-Nutzer Sponsoren für Erwachsene sehen.
