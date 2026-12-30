Chrome OS/Chromebook
====================

Es gibt zwei Möglichkeiten, Ren'Py unter Chrome OS auszuführen.

Android unter Chrome OS
-----------------------

Der einfachste Weg, ein Spiel für Chrome OS bereitzustellen, ist die
Paketierung für Android, wie in der :doc:`Android-Dokumentation <android>`
beschrieben. Die Android-Unterstützung von Ren'Py wurde ebenfalls mit Blick
auf Chrome OS entwickelt.

Dieser Modus unterstützt nur das Spielen, nicht das Entwickeln neuer Spiele.

Linux unter Chrome OS
---------------------

Ren'Py-Spiele und das Ren'Py-SDK lassen sich auch auf einem Chromebook
installieren. Damit kannst du Ren'Py-Spiele auf deinem Chromebook
entwickeln.

So installierst du es:

1. Installiere Linux für Chromebook wie unter
   https://support.google.com/chromebook/answer/9145439?hl=de beschrieben.

2. Aktiviere die Einstellung für Crostini-GPU-Unterstützung, indem du
   ``chrome://flags/#crostini-gpu-support`` eingibst und „Enabled“
   wählst.

3. Starte dein Chromebook neu.

4. Aktualisiere Linux, indem du ein Terminal öffnest und Folgendes
   ausführst::

    sudo apt update
    sudo apt dist-upgrade

5. Installiere einige der erforderlichen Abhängigkeiten mit::

    sudo apt install libnss3 python3-tk

Um eine Version von Ren'Py zu installieren, öffne ein Terminal und führe
Folgendes aus (passe die Version bei Bedarf an):

.. parsed-literal::

    wget https://www.renpy.org/dl/|RELEASE_VERSION|/renpy-|RELEASE_VERSION|-sdkarm.tar.bz2
    tar xaf renpy-|RELEASE_VERSION|-sdkarm.tar.bz2

Um diese Version von Ren'Py zu starten, öffne ein Terminal und führe
Folgendes aus:

.. parsed-literal::

    cd ~/ab/renpy-|RELEASE_VERSION|-sdkarm
    ./renpy.sh

Hinweis: Das funktioniert auch mit anderen Ren'Py-Versionen, wenn du
``|RELEASE_VERSION|`` durch die gewünschte Version ersetzt.

Ein so installiertes SDK kann genutzt werden, um Spiele auf einem
ARM-Chromebook auszuführen, die ARM-Chromebooks nicht nativ unterstützen.
Entpacke das Spiel einfach in das Projektverzeichnis, klicke auf
„Refresh“ und starte es über den Ren'Py-Launcher. (Das Projektverzeichnis
lässt sich in den Einstellungen festlegen.)
