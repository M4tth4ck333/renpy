Probleme beheben (Dealing with Problems)
======================================

.. include:: display_problems.rst


Windows-Kodierungsprobleme (Windows Encoding Problems)
-----------------------------------------------------

Ren'Py startet unter Windows nicht, wenn es in einem Verzeichnis liegt,
dessen vollständiger Pfad in der aktuellen Systemsprache nicht darstellbar
ist. Liegt Ren'Py beispielsweise im Verzeichnis::

  C:\ビジュアルノベル\renpy-6.16.0-sdk\

und das System ist auf Englisch eingestellt, kann Ren'Py nicht starten. Um
dieses Problem zu beheben, öffne die Systemsteuerung, wähle „Region und
Sprache“ (Region and Language Options) → „Erweitert“ (Advanced) und ändere
die Sprache für Nicht-Unicode-Programme.


64-Bit-Linux-Probleme (64-Bit Linux Problems)
---------------------------------------------

Ren'Py 6.14.x und 6.15.0–3 wurden fehlerhaft kompiliert und funktionieren
auf 64-Bit-Linux-Computern oft nicht. Die beste Umgehung besteht darin,
Ren'Py 6.15.4 oder neuer herunterzuladen und damit das Spiel zu starten::


  /path/to/renpy-6.15.4/renpy.sh /path/to/game-with-problems
