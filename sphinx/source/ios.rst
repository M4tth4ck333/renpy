===
iOS
===

Ren'Py unterstützt das Erstellen von iOS-Apps für iPhone- und
iPad-Geräte. Da dafür von Apple entwickelte Programme (wie die
Xcode-IDE) erforderlich sind, lassen sich iOS-Apps nur auf
Macintosh-Computern erstellen.

Erforderlicher Text (Required Language)
======================================

Einige der von Ren'Py unter iOS genutzten Bibliotheken stehen unter
den Bedingungen der GNU Lesser/Library General Public License. Für
den Vertrieb von Ren'Py musst du die Bedingungen dieser Lizenz
einhalten. Nach unserer Einschätzung reicht der folgende Hinweis in
der App-Beschreibung aus – im Zweifel solltest du das jedoch
rechtlich prüfen lassen:

    This program contains free software licensed under a number of licenses,
    including the GNU Lesser General Public License. A complete list of
    software is available at https://www.renpy.org/l/license/.

Laufende Entwicklung (Work in Progress)
=======================================

Die aktuelle iOS-Unterstützung von Ren'Py befindet sich noch in der
Entwicklung. Zwar wurden damit bereits Spiele im Apple App Store
veröffentlicht, doch die Standard-Oberfläche von Ren'Py entspricht
nicht den Richtlinien von Apple und muss angepasst werden.

Bitte teile uns mit, wie der App-Store-Prüfprozess für dein Spiel
verlaufen ist.


Plattformunterschiede
=====================

iOS ähnelt Android, unterscheidet sich aber von den von Ren'Py
unterstützten mausbasierten Plattformen. Alle
:ref:`Plattformunterschiede von Android <android-platform-differences>`
gelten auch für iOS.

Eine Liste der von iOS unterstützten Videoformate findest du
`hier <https://developer.apple.com/library/ios/documentation/Miscellaneous/Conceptual/iPhoneOSTechOverview/MediaLayer/MediaLayer.html#//apple_ref/doc/uid/TP40007898-CH9-SW6>`_.


Testen und Emulation
====================

Zu Testzwecken unterstützt Ren'Py zwei iOS-Emulationsmodi, die über
den iOS-Bereich des Launchers aufgerufen werden. Beide Modi
simulieren die Nutzung auf einem Touchscreen, sodass Events das Spiel
nur bei gedrückter Maustaste erreichen.

iPhone
    Emuliert ein iPhone.

Tablet
    Emuliert ein iPad.

Diese Emulatoren eignen sich für schnelle Tests, ersetzen aber nicht
das Testen auf echter Hardware – unter anderem, weil sie
Ergonomie-Faktoren wie die Größe der Finger nicht abbilden.


Paketierung (Packaging)
=======================

Das Paketieren eines Ren'Py-Spiels für iOS ist derzeit im Vergleich
zu den anderen von Ren'Py unterstützten Plattformen aufwendig. Wir
setzen voraus, dass du bereits etwas Erfahrung mit der Erstellung
von iOS-Apps hast oder den Anleitungen von Apple folgen kannst.

Erste Schritte
--------------

Bevor du ein Ren'Py-Spiel paketieren kannst, musst du deinen Mac für
die iOS-Entwicklung einrichten: Xcode installieren, dich im iOS
Developer Program anmelden und ein Provisioning-Profil erstellen, mit
dem deine Apps auf dem iOS-Gerät laufen dürfen.

Der Leitfaden `App Distribution Quick Start <https://developer.apple.com/library/ios/documentation/IDEs/Conceptual/AppStoreDistributionTutorial/Introduction/Introduction.html>`_
von Apple erklärt all diese Schritte. Wir empfehlen, ihn
durchzuarbeiten und testweise eine der Vorlagen-Apps zu paketieren,
bevor du mit Ren'Py-Spielen startest.

Xcode-Projekt erstellen
----------------------

Der erste Schritt beim Erstellen der iOS-App ist das Anlegen des
Xcode-Projekts. Dazu wählst du im iOS-Menü des Ren'Py-Launchers
„Create Xcode Project“.

Der Name des Xcode-Projekts wird automatisch aus dem Namen
übernommen, der im Launcher erscheint. Das Projekt wird anhand
dieses Namens angepasst; diese Anpassungen lassen sich in Xcode
nachträglich bearbeiten.

So erzeugte Xcode-Projekte sind an eine bestimmte Ren'Py-Version
gebunden. Nach einem Update von Ren'Py musst du ein neues
Xcode-Projekt für dein Spiel anlegen und die Projektanpassungen
wiederholen.

Projekt bauen
-------------

Nachdem das Projekt in Ren'Py erstellt wurde, lässt es sich über
„Launch Xcode“ im Launcher in Xcode öffnen. Dort kann es gebaut und
auf dem iOS-Gerät installiert werden.

Projekt aktualisieren
---------------------

„Update Xcode Project“ kopiert die aktuelle Version deines
Ren'Py-Projekts in das Xcode-Projekt. Das eignet sich, wenn sich
Projektdateien geändert haben, nicht aber nach einem Update von
Ren'Py selbst.


Anpassung
=========

Die meisten Anpassungen erfolgen im Xcode-Projekt – etwa Icon,
Startbilder und Ausrichtungen.

.. _ios-storyboard:

Launch Storyboard
-----------------

Beim Starten der App wird das Launch Storyboard (außerhalb von Ren'Py
im Xcode-Projekt konfiguriert) angezeigt, bis Ren'Py bereit ist, die
Benutzeroberfläche des Spiels darzustellen.

Nach Abschluss der Initialisierung setzt Ren'Py entweder das laufende
Spiel fort oder führt Splashscreen und Hauptmenü aus.

Generierung
-----------

Um die Entwicklung zu erleichtern, kann Ren'Py die iOS-Icon-Bilder
aus Dateien generieren.

``ios-icon.png``
    Falls vorhanden, wird diese Datei auf die verschiedenen PNG-Größen
    skaliert, die für ein iOS-Icon benötigt werden.

.. _pyobjus:

Pyobjus
=======

Unter iOS und macOS steht eine Version von `Pyobjus <https://pyobjus.readthedocs.io/en/latest/>`__
zur Verfügung, über die fortgeschrittene Entwickler Systembibliotheken
aufrufen können.
