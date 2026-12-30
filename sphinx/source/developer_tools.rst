Entwicklerwerkzeuge (Developer Tools)
====================================

Ren'Py enthält eine Reihe von Funktionen, die den Entwickleralltag
erleichtern. Viele davon setzen voraus, dass die Variable
:var:`config.developer` auf ``True`` steht.

.. _lint:

Lint
----

Das Lint-Tool (im Launcher verfügbar) prüft das Spiel auf potenzielle
Fehler oder ungünstige Optimierungen und gibt dem Entwicklerteam
Hinweise zur Verbesserung. Da einige dieser Fehler nur Nutzer auf anderen
Plattformen betreffen, empfiehlt es sich, alle Fehler zu verstehen und zu
beheben – selbst wenn das Problem lokal nicht ausgelöst werden kann.

Lint liefert außerdem nützliche Informationen und Statistiken über das
Spiel.

Beachte, dass Lint keinen Ersatz für gründliches Testen darstellt.

.. _console:

Shift+O-Konsole
---------------

Die Debug-Konsole ermöglicht es, Ren'Py-Skript- und Python-Anweisungen
interaktiv auszuführen und die Ergebnisse sofort zu sehen. Sie steht im
Entwicklermodus oder bei ``config.console = True`` zur Verfügung und wird
über ``Shift+O`` geöffnet.

Mit der Konsole kannst du:

- zu einem Label springen,
- Ren'Py-Skriptanweisungen interaktiv ausprobieren,
- einen Python-Ausdruck oder eine Anweisung auswerten, um das Ergebnis
  zu sehen,
- Python-Ausdrücke während des Spielfortschritts verfolgen.

.. include:: inc/console_commands

Shift+E-Editor-Unterstützung
----------------------------

``Shift+E`` öffnet den im Launcher festgelegten Standard-Texteditor
(anpassbar über :doc:`editor`) mit der Skriptdatei und Zeilennummer, in
der die aktuelle Anweisung steht.

Shift+D-Entwicklermenü
----------------------

Ist :var:`config.developer` wahr, öffnet ``Shift+D`` ein
Entwicklermenü mit schnellem Zugriff auf einige der unten genannten
Funktionen.

Shift+R-Neuladen
----------------

Ist :var:`config.developer` ``True``, speichert ``Shift+R`` den
aktuellen Spielstand, lädt das Spielskript neu und lädt das Spiel neu.
Das platziert dich oft an der letzten unveränderten Anweisung vor dem
Drücken von ``Shift+R``.

Nach dem ersten Neuladen befindet sich das Spiel im
Autoreload-Modus; jede Änderung an seit dem letzten Neuladen
verwendeten Dateien löst ein erneutes Neuladen aus.

So kann der Entwickler Skriptänderungen in einem externen Editor
vornehmen, ohne Ren'Py beenden und neu starten zu müssen, um die Wirkung
zu sehen.

Beachte, dass der Spielzustand – einschließlich Variablenwerten und
Szenenlisten – beim Neuladen erhalten bleibt. Wurde eine solche
Anweisung geändert, musst du zurückrollen (Rollback) und die Anweisung
erneut ausführen, um den neuen Effekt zu sehen.

Das Neuladen per ``Shift+R`` funktioniert nicht während eines Replays.

Die folgenden Funktionen implementieren dasselbe Verhalten in reinem
Python. Sie sind ausschließlich für den Entwicklermodus gedacht.

.. include:: inc/reload

.. _style-inspector:

Shift+I-Style-Inspektor
-----------------------

Ist :var:`config.developer` wahr, startet ``Shift+I`` die
Style-Inspektion. Dabei wird eine Liste der Displayables unter dem
Mauszeiger in der Reihenfolge angezeigt, in der sie auf den Bildschirm
gezeichnet werden (das letzte Displayable liegt also über den anderen).
Für jedes Displayable werden Typ, verwendeter Style und Render-Größe
angezeigt.

Ein Klick auf den Style-Namen zeigt die Styles an, von denen das
Displayable erbt, sowie die Eigenschaften, die jeder Style zum finalen
Displayable beiträgt.

Fast Skipping
-------------

Ist :var:`config.developer` oder :var:`config.fast_skipping` ``True``,
springt ein Druck auf die Taste ``fast_skip`` (standardmäßig ``">"``)
sofort zur nächsten wichtigen Interaktion. Als wichtige Interaktion gilt
dabei jede Interaktion, die nicht durch eine ``say``-Anweisung, einen
Übergang oder einen ``pause``-Befehl ausgelöst wird. Üblicherweise ist
das das nächste Menü, aber es wird auch bei benutzerdefinierten
Interaktionsformen gestoppt.

.. _warping_to_a_line:

Zu einer Zeile springen (Warping to a Line)
-------------------------------------------

Ren'Py unterstützt das direkte Anspringen (Warping) einer Zeile im
Skript, ohne dass der Entwickler dafür das gesamte Spiel durchspielen
muss. Auch wenn diese Technik mit einigen Warnungen verbunden ist, kann
sie für eine Live-Vorschau hilfreich sein.

Um Warping aufzurufen, starte Ren'Py mit dem Kommandozeilenargument
``--warp`` gefolgt von einer ``dateiname:zeile``-Kombination, um das
Ziel festzulegen. Zum Beispiel::

    renpy.exe my_project --warp script.rpy:458

(Dabei ist ``my_project`` der vollständige Pfad zum Basisverzeichnis
deines Projekts.)

Beim Aufruf wählt Ren'Py die Anweisung, die am nächsten an der
angegebenen Zeile liegt (aber vor oder auf ihr), und arbeitet sich
rückwärts vor, um einen Pfad dorthin zu erschließen. Dabei werden bis zu
``config.warp_limit`` Anweisungen ab dem Ende dieses Pfads betrachtet.
Ren'Py führt warp-kompatible Anweisungen wie ``scene``, ``show`` und
``hide`` entlang des Pfads aus und übergibt schließlich die Steuerung an
die Zielanweisung.

Dialoge von ADV-, NVL- und Bubble-Charakteren werden ebenfalls erneut
abgespielt (Replay), um den Zustand ohne Warten auf Eingaben zu
rekonstruieren:

- ADV-Dialoge fügen abgeschlossene Zeilen zur Historie hinzu.
- NVL-Dialoge fügen abgeschlossene Zeilen zur Historie und zur
  NVL-Liste hinzu. ``nvl clear`` und ``clear=True`` an einem Charakter
  leeren die NVL-Liste, ohne die Historie zu löschen.
- Bubble-Dialoge fügen abgeschlossene Zeilen zur Historie hinzu,
  rekonstruieren beibehaltene Blasen und aktualisieren Layout-Eigenschaften
  der Blasen. Blasen werden gemäß der Bubble-Datenbank und
  :var:`bubble.clear_retain_statements` gelöscht – auch an
  übersprungenen Menüs und ``call screen``-Anweisungen. Diese
  Anweisungen werden ansonsten nicht ausgeführt.

Längenbegrenzungen für Historie und NVL-Liste gelten weiterhin.
Rekonstruierte Historieeinträge stellen keine Rollback-Checkpoints dar.
Die Zielanweisung wird nicht erneut abgespielt: Sie wird nach
``after_warp`` regulär ausgeführt.

Charaktere unterstützen Replay standardmäßig;
``Character(..., warp=False)`` deaktiviert es für einen bestimmten
Charakter. Andere ``say``-Callables werden übersprungen, sofern ihr
Attribut ``warp`` nicht ``True`` ist. Ein aktiviertes Callable wird
normal aufgerufen und kann :func:`renpy.is_warping` nutzen, um
Interaktionen und andere Seiteneffekte zu vermeiden. Eingebaute
Charaktere unterdrücken beim Replay Interaktions-Callbacks, Voice-Hooks
und Say-Übergänge; Textfilter, Substitutionen, dynamische Namen,
History-Callbacks sowie Vorbereitungs-/Abschluss-Hooks von Charakteren
laufen jedoch weiter. Durch Opt-in wird beliebiger Anwendungscode nicht
automatisch replay-sicher.

Löst eine erneut abgespielte ``say``-Anweisung eine gewöhnliche
Exception aus, protokolliert Ren'Py sie, ignoriert die Anweisung und
setzt das Warping fort. Das umfasst auch Fehler beim Auflösen des
Sprechers oder beim Auswerten von Argumenten und Substitutionen.
Beenden, Neustart und andere Engine-Kontrollfluss-Exceptions werden
nicht ignoriert. Temporärer Replay-Zustand wird wiederhergestellt, aber
beliebige Seiteneffekte vor einer Exception lassen sich nicht
rückgängig machen.

Das Warp-Feature hat mehrere recht deutliche Einschränkungen. Erstens
prüft es nur einen einzigen Pfad: Auch wenn dieser für einen
Ausführungsweg repräsentativ sein kann, können auf anderen Routen
Fehler stecken. Im Allgemeinen berücksichtigt der Pfad keine
Spiellogik, sodass auch ein eigentlich unerreichbarer Pfad entstehen
kann (das ist vor allem bei stark verzweigten Spielen mit viel Python
relevant).

Das größte Problem ist jedoch, dass Python vor der angesprungenen
Anweisung nicht ausgeführt wird. Alle Variablen sind dann
uninitialisiert, was bei ihrer Verwendung zu Abstürzen führen kann. Zur
Abhilfe lässt sich ein Label ``after_warp`` definieren, das nach dem
Warp, aber vor der Ausführung der Zielanweisung aufgerufen wird. Dieses
Label kann Variablen im Programm initialisieren und dann in die Vorschau
zurückkehren. Diese Initialisierung erfolgt nach der
Dialog-Rekonstruktion und kann daher fehlgeschlagene vorherige Zeilen
nicht reparieren. Initialisierte Defaults bleiben während des Replays
verfügbar.

Übersetzungen werden verwendet, wenn ein vollständiger
Dialog-Übersetzungsblock erneut abgespielt wird. Schneidet das Ziel oder
das Warp-Limit durch einen mehrteiligen Übersetzungsblock, spielt Warp
das verfügbare Präfix in der Quellsprache ab – es gibt keine allgemeine
Zuordnung von einem Teil eines Quellblocks zu einem Teil seiner
Übersetzung. Wie bei der Routenwahl bleibt dies ein Best-Effort-Ansatz
und kein vollständiger Durchlauf.

Das Warp-Feature erfordert :var:`config.developer` auf ``True``.


Debug-Funktionen (Debug Functions)
----------------------------------

.. include:: inc/debug


.. _launcher-customization:

Launcher-Anpassung (Launcher Customization)
-------------------------------------------

Der Ren'Py-Launcher lässt sich so anpassen, dass die anklickbaren
Dateien und Verzeichnisse gezielt ausgewählt werden können. Erstelle
dazu eine ``project.json`` mit dem folgenden Inhalt::

    {
        "renpy_launcher":
        {
            "open_directory":
            {
                "game": "game",
                "base": ".",
                "images": "game/images",
                "audio": "game/audio",
                "gui": "game/gui"
            },
            "edit_file":
            {
                "script.rpy": "game/script.rpy",
                "options.rpy": "game/options.rpy",
                "gui.rpy": "game/gui.rpy",
                "screens.rpy": "game/screens.rpy"
            }
        }
    }

Existiert die Datei bereits, füge den Schlüssel ``renpy_launcher`` und
die Zeilen darunter ein. Anschließend kannst du die Dictionaries
bearbeiten, um die verfügbaren Dateien und Verzeichnisse zu ändern.
