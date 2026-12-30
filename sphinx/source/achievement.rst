.. _achievement:

Errungenschaften (Achievements)
===============================

Das Achievement-Modul ermöglicht es Entwicklern, dem Spieler Errungenschaften
zu verleihen, Errungenschaften zurückzusetzen und zu überprüfen, ob eine
Errungenschaft bereits freigeschaltet wurde. Zudem erlaubt es das Erfassen
des Fortschritts in Richtung einer Errungenschaft.

Standardmäßig speichert das Modul diese Informationen in der persistenten
Datei (persistent file). Wenn die Steam-Unterstützung verfügbar und aktiviert
ist, werden die Errungenschaften automatisch mit Steam synchronisiert.

Die Steam-Unterstützung muss manuell zu Ren'Py hinzugefügt werden, um
sicherzustellen, dass sie nur von Entwicklern verbreitet wird, die in das
Steam-Partnerprogramm aufgenommen wurden. Zur Installation wähle
"preferences", "Install libraries", "Install Steam Support".


.. include:: inc/achievement


Variablen zur Steuerung von Errungenschaften sind:

.. var:: achievement.steam_position = None

    Wenn nicht None, legt dies die Position des Steam-Benachrichtigungs-Popups fest.
    Dies muss ein String sein, einer der Werte "top left", "top right", "bottom left"
    oder "bottom right".

.. var:: config.steam_appid = None

    Wenn nicht None, sollte dies die Steam-AppID sein. Ren'Py setzt diese
    AppID beim Start automatisch. Sie muss mithilfe der define-Anweisung
    festgelegt werden::

        define config.steam_appid = 12345

.. var:: config.automatic_steam_timeline = True

    Wenn True und das Spiel unter Steam läuft, aktualisiert Ren'Py automatisch
    die Steam Timeline.

    Dies besteht derzeit aus:

- Aktualisieren der Spielphase passend zu :var:`save_name`, falls diese Variable gesetzt ist.
- Aktualisieren des Spielmodus, um anzuzeigen, wenn sich der Spieler in einem Menü befindet.


Steamworks API
--------------

.. include:: third-party

Wenn Steam verfügbar ist, steht unter ``achievement.steamapi`` ein auf ctypes
basierendes Binding zur Steamworks-API zur Verfügung. Das Binding ist eine
Instanz des steamapi-Moduls, zu finden `hier <https://github.com/renpy/renpy-build/blob/master/steamapi/steamapi.py>`_,
und stellt eine maschinelle Übersetzung der C++-Steamworks-API nach Python dar.

Zusätzlich steht eine große Anzahl von Funktionen im Objekt achievement.steam
zur Verfügung – jedoch ausschließlich dann, wenn die Steamworks-API verfügbar ist.

.. var:: achievement.steam

    Wenn Steam erfolgreich initialisiert wurde, ist dies ein Namensraum mit
    High-Level-Steam-Methoden. Wenn Steam nicht initialisiert wurde, ist dieser
    Wert None. Prüfe immer, ob dieser Wert nicht None ist, bevor du eine Methode
    aufrufst.

Steam Apps
^^^^^^^^^^

.. include:: inc/steam_apps

Steam Overlay
^^^^^^^^^^^^^

.. include:: inc/steam_overlay

Steam Stats
^^^^^^^^^^^

.. include:: inc/steam_stats

Steam Timeline
^^^^^^^^^^^^^^

.. include:: inc/steam_timeline

Steam User
^^^^^^^^^^

.. include:: inc/steam_user

Steam Workshop
^^^^^^^^^^^^^^

.. include:: inc/steam_ugc
