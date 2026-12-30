Skripte
=======

Tests für diese Werkzeuge liegen unter ``scripts/tests`` und nutzen pytest.
Starte sie aus dem Repository-Root mit ``uv run pytest scripts/tests``. Sie
benötigen keine Engine-Initialisierung und keine kompilierten Ren'Py-Erweiterungen.
``uv run pytest`` führt standardmäßig nur die Python-Tests der Engine aus.

add_all.sh
----------

Führt add.py mit dem Python aus lib/ und der Option ``--real`` aus. add.py
taggt und veröffentlicht ein Release und verweigert dies, falls die Datei
updates.json in dl/ nicht zur aktuellen Version passt.
Mit ``-n`` (``--no-tag``) muss der aktuelle Ren'Py-Commit bereits ein Tag haben.

alter_translations.py
---------------------

Kann verwendet werden, um eine String-Übersetzung durch eine andere zu ersetzen.
Wird genutzt, wenn sich ein String von `old` zu `new` ändert, die Übersetzungen
aber voraussichtlich korrekt bleiben.

check_copyright.py
------------------

Prüft, ob der Copyright-Hinweis vorhanden ist.

checksums.py
------------

Wird von add.py verwendet. Berechnet die Prüfsummen einer veröffentlichten
Ren'Py-Version und signiert sie mit GPG.

distribute_all.sh
-----------------

Erstellt ein Release. Prüft den Git-Baum, aktualisiert und baut die
Ren'Py- und renpy-build-Checkouts, baut die Dokumentation und führt dann
distribute.py aus. Dessen Argumente werden an distribute.py weitergereicht.
Die wahrscheinlich nützlichsten sind:

``--allow-dirty``
    Erlaubt einen vollständigen Build aus einem Git-Baum mit uncommitteten
    Änderungen.

``--nosign``
    Signiert die macOS-App nicht und erstellt kein DMG. Updates werden
    weiterhin signiert.

distribute.py prüft die erstellten Dateien und schlägt fehl, wenn eine fehlt
oder nicht zur Version passt. Das Flag ``--fast`` baut nur das SDK ohne
Updates und legt es unter ``dl/<version>-fast`` ab.

fetch_prism.py
--------------

Lädt die eigenständigen Shared Libraries der Prism-Laufzeit für Windows,
macOS und Linux über HTTP-Range-Anfragen aus GitHub Releases nach
``lib/py3-*``.

fix_translations.py
-------------------

Entfernt BOMs und TODO-Kommentare aus Übersetzungen.

generate_pyi.py
---------------

Muss mit einem Python inklusive Ren'Py ausgeführt werden, nachdem die Module
gebaut wurden. Erzeugt .pyi-Dateien in typings/ und renpy, damit Werkzeuge
Ren'Py analysieren können.

generate_update_keys.py
-----------------------

Generiert Update-Schlüssel für den Ren'Py-Updater.

mac/
----

Skripte zum Signieren von macOS-Apps.

pyi/
----

.pyi-Dateien, die von generate_pyi.py verwendet werden.

relative_imports.py
--------------------

Erzeugt die relativen Import-Abschnitte in ``__init__.py``-Dateien. Diese
imitieren die Imports, sodass Typing-Werkzeuge ganz Ren'Py finden können.

release_changes.py
------------------

Zeigt, wie sich Dateigrößen zwischen Releases verändert haben.

rt/
---

Enthält ein Testspiel als Vorlage.

rt.py
-----

Ein Werkzeug zum Erstellen und Ausführen von Testspielen.

run_testcases.py
----------------

Führt die Test-Suites der Projekte testcases, tutorial, the_question und
launcher auf jedem ausgewählten Ziel parallel aus und gibt eine kombinierte
Zusammenfassung auf stdout aus. Ziele können im Repository, in einer privaten
Kopie des Baums (nativ oder unter Wine) oder auf einem anderen Rechner per
rsync und ssh laufen. Sie starten wie normale Spiele, sofern sie nicht als
headless konfiguriert sind. Mit ``--project`` lassen sich einzelne Projekte
ausführen, was Testfilter erfordern.

Der Testfall ``build_project`` des Launchers baut signierte PC- und
Mac-Updates für sein temporäres Spiel. Er installiert beide Updates aus den
erzeugten RPU-Dateien und prüft ausführbare Datei, Spielskript, Lizenz und
Python-Laufzeit gegen die Desktop-ZIPs.

Neben den Projekten führt jedes Ziel – außer Source-Zielen – auch den
Updater-Test aus, der unter run_updater_test.py beschrieben ist. Er wird mit
``--project updater`` gewählt und in der Zusammenfassung als ``updater`` und
``updater:the_question`` geführt. Wenn er als Einziges ausgewählt ist, nimmt
er ``--version``, ``--variant`` und ``--channel`` von run_updater_test.py
nach ``--`` entgegen, etwa als
``run_testcases.py -p updater -- --version 8.6.1``.

Ohne diese Angaben aktualisiert er das SDK der Version dieses Repositories.
Falls dieses SDK nicht in dl/ gebaut wurde, wird der Updater-Test als XFAIL
gemeldet (erwarteter Fehlschlag, der den Lauf nicht fehlschlagen lässt). Eine
mit ``--version`` angegebene Version, die nicht gebaut wurde, ist ein Fehler.

Fehlerberichte enthalten Assertion-Meldungen und Tracebacks, einschließlich
Fehlern in Test-Hooks. Reguläre Testausgaben bleiben in den Logs, und
erwartete Fehlschläge geben keine Diagnosen aus.

Ziele werden in ``~/.renpy/dev/testcases.toml`` definiert. Zum Anlegen
``run_testcases.example.toml`` kopieren und anpassen, dort ist das Format
dokumentiert. Logs und Artefakte liegen unter ``tmp/run-testcases/``.

run_updater_test.py
-------------------

Testet den Updater. run_testcases.py führt diesen Test ebenfalls aus, dieses
Skript startet ihn einzeln. Auf jedem Ziel von run_testcases.py – außer
Source-Zielen – entpackt es das unter ``dl/<version>`` gebaute SDK,
aktualisiert es über dessen Launcher auf einen Nightly-Build und prüft, ob der
Launcher mit der neuen Version neu startet und die Tests von the_question
darin bestehen. Die Version ist standardmäßig die dieses Repositories,
``--version`` wählt eine andere. Der Update-Kanal ist standardmäßig Nightly Fix
für eine Version in der Serie, die Fixes erhält, sonst Nightly;
``--channel`` wählt einen anderen.

Das Update wird von den echten Update-Servern geladen, jedes Ziel muss diese
also erreichen können. Auf einem Rechner per ssh liegt das SDK im Verzeichnis
``updater-test`` innerhalb des Zielpfads. Logs liegen unter
``tmp/run-updater-test/``.

sign_update.py
---------------

Signiert Updates für den Ren'Py-Updater.

update_copyright.py
-------------------

Aktualisiert die Copyright-Zeile beim Jahreswechsel.

update_piglatin.sh
------------------

Aktualisiert die Pig-Latin-Übersetzung.

utflf.py
--------

Korrigiert Zeilenenden und ergänzt eine UTF-8-BOM bei allen ``.rpy``-Dateien
in einem Verzeichnis.
