======================================
Lebenszyklus eines laufenden Ren'Py-Spiels
======================================

Beim Starten eines Ren'Py-Spiels – ob über die ausführbare Datei oder den
Launcher – durchläuft es eine Reihe von Schritten bis zum Beenden. Diese
Seite legt die verschiedenen Phasen dieses Lebenszyklus sowie zugehörige
Anweisungen offen.

Startzeit (Boot Time)
=====================

Bevor das Spielfenster erscheint, passieren bereits viele Dinge. Das ist die
Startzeit. Das Einzige, was zu diesem Zeitpunkt möglicherweise sichtbar ist,
ist der :ref:`Presplash <presplash>`.

.. _early-phase:

Skript-Parsing-Phase (Script Parsing Phase)
--------------------------------------------

Um den Code des Spiels zu lesen, liest Ren'Py jede ``.rpy``- (und
``_ren.py``-)Datei des Spiels nacheinander ein. Das ist die „Parsing“-Phase
bzw. „Early“-Phase. Die Reihenfolge, in der Dateien gelesen werden, ist:

1. Dateien in :file:`renpy/common` werden mit ihrem vollständigen Pfad in
   Unicode-Reihenfolge geladen. Dies ist nur für die Verwendung durch Ren'Py
   vorgesehen.

2. Nur falls :file:`game/libs/libs.txt` existiert, wird bei Dateien in
   :file:`game/libs` ggf. das erste Verzeichnis entfernt und sie werden
   anschließend in Unicode-Reihenfolge geladen. In dieser Reihenfolge wird
   :file:`game/libs/plants/aloe.rpy` vor
   :file:`game/libs/animals/zebra.rpy` geladen.

5. Dateien in :file:`game` werden mit ihrem vollständigen Pfad in
   Unicode-Reihenfolge geladen. (In dieser Reihenfolge wird
   :file:`game/animals/zebra.rpy` vor :file:`game/plants/aloe.rpy`
   geladen.)

6. Nur falls :file:`game/mods/mods.txt` existiert, wird bei Dateien in
   :file:`game/mods` ggf. das erste Verzeichnis entfernt und sie werden
   anschließend in Unicode-Reihenfolge geladen. In dieser Reihenfolge wird
   :file:`game/mods/plants/aloe.rpy` vor
   :file:`game/mods/animals/zebra.rpy` geladen.

Der erste von Erstellern geschriebene Code, der ausgeführt wird, steht in
``python early``-Blöcken. Diese werden ausgeführt, nachdem die Datei, in der
sie stehen, gelesen und geparst wurde, aber bevor die nächste Datei gelesen
wird. Deshalb müssen Anweisungen, die das Parsing verändern – wie
:doc:`cds`, :ref:`creator-defined-sl` oder neue benutzerdefinierte
:ref:`Warpers` –, in ``python early``-Blöcken stehen.

Die Syntax ``init python early`` begegnet einem gelegentlich, ist aber
redundant und ändert nichts an der Ausführungsweise im Vergleich zu
``python early``.

.. _init-phase:

Init-Phase (Init Phase)
-----------------------

Nach der Parsing-/Early-Phase beginnt die „Init“-Phase. Zu diesem Zeitpunkt
werden mehrere Anweisungen ausgeführt, darunter
:ref:`init-python-statement`, :ref:`define-statement`,
:ref:`transform-statement`, :ref:`image-statement`,
:ref:`screen-statement` und die :doc:`style <style>`-Anweisung.

Die Init-Phase ist in aufeinanderfolgende Epochen bzw. Init-Prioritäten
unterteilt. Entgegen dem, was der Begriff nahelegen könnte, werden Epochen
niedrigerer Priorität vor Epochen höherer Priorität ausgeführt. Es wird
empfohlen, für Spiele Init-Prioritäten von -99 bis 99 zu verwenden.
Bibliotheken und Mods können -999 bis -100 sowie 100 bis 999 nutzen.
Init-Prioritäten außerhalb des Bereichs -999 bis 999 sind für die interne
Verwendung durch Ren'Py reserviert.

.. image define default transform (init) screen (testcase) (translation) style

Standardmäßig werden diese Anweisungen mit dem Init-Offset 0 ausgeführt. Sie
können jedoch über die :ref:`init-offset-statement`-Anweisung oder auf
andere Weise versetzt werden. Die :ref:`image-statement`-Anweisung bildet in
beiden Punkten eine Ausnahme: Sie wird standardmäßig mit der Init-Priorität
500 ausgeführt, und die Init-Offset-Anweisung addiert zu diesen 500 oder
subtrahiert davon, anstatt sie zu ersetzen.

Die automatische Bilddefinition aus dem :ref:`image-directory` erfolgt bei
Init-Priorität 0.

`Define-Anweisungen <define-statement>` werden zur Init-Zeit ausgeführt,
und Variablen, die in Define-Anweisungen gesetzt werden, sollten nicht
verändert werden, da Ren'Py sie zur Leistungsoptimierung als Konstanten
betrachtet.

Beachte, dass :ref:`default-Anweisungen <default-statement>` zwar nicht zur
Init-Zeit ausgeführt werden, die Priorität der Anweisungen aber die
Reihenfolge beeinflusst, in der sie relativ zueinander ausgeführt werden.

.. _init-offset-statement:

Init-Offset-Anweisung (Init Offset Statement)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Die ``init offset``-Anweisung legt einen Prioritäts-Offset für alle
Anweisungen fest, die zur Init-Zeit laufen. Sie sollte oben in der Datei
stehen und gilt für alle folgenden Anweisungen im aktuellen Block und in
untergeordneten Blöcken bis zur nächsten Init-Prioritäts-Anweisung. Die
Anweisung::

    init offset = 42

setzt den Prioritäts-Offset auf 42. In::

    init offset = 2
    define foo = 2

    init offset = 1
    define foo = 1

    init offset = 0

wird die erste Define-Anweisung mit Priorität 2 ausgeführt – also nach der
zweiten Define-Anweisung –, sodass ``foo`` am Ende den Wert 2 hat.


Skriptausführung (Script Execution)
===================================

Hier werden normale Ren'Py-Anweisungen ausgeführt, und es gelten die in
:doc:`label` beschriebenen Regeln.

Variablen, die in dieser Phase geändert werden, werden beim Speichern des
Spiels gesichert und beim Laden wiederhergestellt. Das Spielfenster wird
während der ersten Interaktion angezeigt, die in dieser Phase stattfindet.

Config-Variablen sollten nicht mehr geändert werden, sobald die
Skriptausführung begonnen hat, da Ren'Py ihre Werte cachen kann.

Vor dem Splashscreen (Before Splashscreen)
------------------------------------------

Die Punkte in diesem Abschnitt laufen beim Start von Ren'Py oder nach einer
Rückkehr ins Hauptmenü. Bemerkenswerterweise laufen sie auch dann, wenn der
Splashscreen übersprungen wird.

Vor dem Anzeigen des Splashscreens werden
:ref:`default-Anweisungen <default-statement>` ausgeführt. Danach werden
:var:`config.start_callbacks` aufgerufen.

Splashscreen
------------

Falls vorhanden, wird das Label :ref:`splashscreen <adding-a-splashscreen>`
ausgeführt, bis es zurückkehrt.

Ein Splashscreen wird pro Start von Ren'Py nur einmal angezeigt und bei
einem Neustart der Skriptausführung übersprungen.

Am Ende des Splashscreens – selbst wenn er übersprungen wird – führt Ren'Py
``scene black`` aus, um den Splashscreen zu entfernen und einen
standardmäßigen schwarzen Hintergrund bereitzustellen.

Hauptmenü (Main Menu)
---------------------

Falls vorhanden, wird das Label ``before_main_menu`` ausgeführt. Nach dessen
Rückkehr wird der Screen :ref:`main_menu <main-menu-screen>` angezeigt,
sofern kein ``main_menu``-Label existiert; in diesem Fall wird stattdessen
dieses ausgeführt. Siehe :ref:`special-labels` für weitere Informationen.

Das Hauptmenü selbst läuft in seinem eigenen :ref:`Kontext <context>`.
Ren'Py kann diesen Kontext verlassen, indem die Aktion :class:`Start`
aufgerufen wird, die ebenfalls zu einem Label springt oder zum Label
``start``, falls keines angegeben ist. Die Rückkehr aus dem
``main_menu``-Label führt ebenfalls in die In-Game-Phase am Label
``start``, während das Laden eines Spielstands an der Stelle einsteigt, an
der gespeichert wurde.

In-Game-Phase
-------------

In dieser Phase findet der eigentliche Spieldurchlauf statt, und in diesem
Modus verbringen Spieler in der Regel die meiste Zeit. Diese Phase dauert
an, bis das Spiel beendet wird oder neu startet und der Spieler ins
Hauptmenü zurückkehrt.

Während der In-Game-Phase kann die Aktion :class:`ShowMenu` verwendet
werden, um einen Screen in einem neuen Kontext anzuzeigen.

Die In-Game-Phase dauert an, bis der Spieler das Spiel entweder beendet oder
neu startet, um ins Hauptmenü zurückzukehren. Ein Neustart kann durch ein
``return`` erfolgen, wenn kein Aufruf mehr auf dem Stack liegt (wie in
:doc:`label` erklärt). Er kann auch durch die Aktion :class:`MainMenu` oder
die Funktion :func:`renpy.full_restart` ausgelöst werden.

Beim Neustart des Spiels werden alle nicht-persistenten Daten auf den Stand
zurückgesetzt, den sie am Ende der Skript-Init-Phase hatten, und danach
beginnt die Skriptausführung erneut – unter Überspringen des
Splashscreens.
