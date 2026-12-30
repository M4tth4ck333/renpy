# Ren'Py Agent Guide

Dieser Checkout ist die Ren'Py-**Engine**, kein Spiel. Er enthält die Engine (`renpy/`), den Launcher (selbst ein Ren'Py-Spiel) sowie mitgelieferte Spiele. Änderungen werden an Tausende bestehende Spiele ausgeliefert – Kompatibilität mit vorhandenen Skripten, Spielständen und kompilierten Dateien wiegt daher schwerer als Eleganz.

Führe Befehle aus dem Repository-Root aus.

## Pull Requests, Issues und Commits

Diese Regeln gelten beim Öffnen oder Aktualisieren von Upstream-Pull-Requests, -Issues oder -Commits (nicht beim Umsetzen lokaler Änderungen, die der Nutzer in einer interaktiven Session anfordert).

* **Substanzielle menschliche Mitwirkung vor PRs einfordern.** Ein Mensch muss das Design gelenkt sowie den Code und seine Auswirkungen geprüft und verstanden haben ([Contribution Policy](https://www.google.com/search?q=README.rst%23efficiency-tools-including-language-models)). Bei Änderungen ohne substanzielle menschliche Mitwirkung stattdessen ein Issue mit Problem und bevorzugter Lösung öffnen und die Implementierung den Maintainern überlassen.
* **Menschliches Review beschreiben.** In Pull Requests und Issues angeben, was ein Mensch gelesen, getestet oder entschieden hat und was der Agent ungeprüft erzeugt hat. Nutze den Abschnitt „Human Oversight“ im [Pull-Request-Template](https://www.google.com/search?q=.github/pull_request_template.md); suggeriere kein Review, das nicht stattgefunden hat.
* **Richtigen Ziel-Branch wählen.** Fixes und Dokumentation zielen auf `fix`; Features und riskante interne Änderungen auf `master`. Beitrags-Branches heißen `work/<username>/...` ([Branch Policy](https://www.google.com/search?q=README.rst%23branches)).
* **Nur Menschen in Commits nennen.** Füge niemals einen `Co-authored-by`-Trailer für einen KI-Agenten oder eine andere nicht-menschliche Entität hinzu, auch nicht, wenn Tooling ihn automatisch ergänzt.

## Code-Übersicht

| Was | Wo |
| --- | --- |
| Start | [renpy.py](renpy.py) → [renpy/bootstrap.py](https://www.google.com/search?q=renpy/bootstrap.py) → [renpy/main.py](https://www.google.com/search?q=renpy/main.py); Modul-Importreihenfolge und Reload in [renpy/__init__.py](https://www.google.com/search?q=renpy/__init__.py) |
| Skriptsprache | [lexer.py](https://www.google.com/search?q=renpy/lexer.py), [parser.py](https://www.google.com/search?q=renpy/parser.py) → [ast.py](https://www.google.com/search?q=renpy/ast.py)-Knoten; Laden/`.rpyc` in [script.py](https://www.google.com/search?q=renpy/script.py); Ausführung in [execution.py](https://www.google.com/search?q=renpy/execution.py) |
| Benutzerdefinierte Anweisungen (CDS) | [renpy/statements.py](https://www.google.com/search?q=renpy/statements.py); viele „eingebaute“ Anweisungen sind CDS in [renpy/common/000statements.rpy](https://www.google.com/search?q=renpy/common/000statements.rpy) |
| Python in Skripten, Stores | [renpy/python.py](https://www.google.com/search?q=renpy/python.py), [renpy/defaultstore.py](https://www.google.com/search?q=renpy/defaultstore.py), [renpy/pyanalysis.py](https://www.google.com/search?q=renpy/pyanalysis.py) |
| Öffentliche `renpy.*`-API | [renpy/exports/](https://www.google.com/search?q=renpy/exports/) (`*exports.py`-Module, namentlich re-exportiert in `__init__.py`) |
| Config-Variablen | [renpy/config.py](https://www.google.com/search?q=renpy/config.py), dokumentiert in [config.rst](https://www.google.com/search?q=sphinx/source/config.rst) |
| Engine-Code in Ren'Py | [renpy/common/](https://www.google.com/search?q=renpy/common/) `.rpy`/`_ren.py` (Actions, Preferences, Compat, GUI-Defaults, Statements) |
| ATL | [renpy/atl.py](https://www.google.com/search?q=renpy/atl.py), [renpy/display/transform.py](https://www.google.com/search?q=renpy/display/transform.py) |
| Screen-Sprache | [renpy/sl2/](https://www.google.com/search?q=renpy/sl2/) (`slparser`, `slast`, `sldisplayables`), Laufzeit in [renpy/display/screen.py](https://www.google.com/search?q=renpy/display/screen.py) |
| Displayables, Interaktionsschleife | [renpy/display/](https://www.google.com/search?q=renpy/display/) (`displayable.py`, `core.py`, `layout.py`, `behavior.py`, `render.pyx`, `predict.py`) |
| GPU-Renderer, Text, Audio | [renpy/gl2/](https://www.google.com/search?q=renpy/gl2/), [renpy/text/](https://www.google.com/search?q=renpy/text/), [renpy/audio/](https://www.google.com/search?q=renpy/audio/) |
| Spielstände, Persistent, Rollback | [loadsave.py](https://www.google.com/search?q=renpy/loadsave.py), [persistent.py](https://www.google.com/search?q=renpy/persistent.py), [rollback.py](https://www.google.com/search?q=renpy/rollback.py), [revertable.py](https://www.google.com/search?q=renpy/revertable.py), [compat/pickle.py](https://www.google.com/search?q=renpy/compat/pickle.py) |
| SDL3-Bindings, C-Code | [renpy/pygame/](https://www.google.com/search?q=renpy/pygame/) (Cython, importiert als `renpy.pygame`), [src/](https://www.google.com/search?q=src/); [pygame_events.rst](https://www.google.com/search?q=sphinx/source/pygame_events.rst) dokumentiert Namen, Standard-Aktivierung, Felder und pygame-ce-Unterschiede jedes Events und muss bei Änderungen mitaktualisiert werden |
| Nativer Build | [setup.py](setup.py), [scripts/setuplib.py](https://www.google.com/search?q=scripts/setuplib.py), [run.sh](run.sh) |
| Launcher | [launcher/game/](https://www.google.com/search?q=launcher/game/) |
| Vorlage für neue Projekte | [gui/](https://www.google.com/search?q=gui/) (wird in neue Spiele kopiert; Änderungen erreichen bestehende Spiele nicht) |
| Mitgelieferte Spiele | [tutorial/](https://www.google.com/search?q=tutorial/), [the_question/](https://www.google.com/search?q=the_question/) |
| Tests | [testcases/pytests/](https://www.google.com/search?q=testcases/pytests/) (Engine-pytest), [scripts/tests/](https://www.google.com/search?q=scripts/tests/) (pytest für `scripts/`-Tools und Build-System), [testcases/](https://www.google.com/search?q=testcases/) (Ren'Py-Testcase-Projekt), Runner in [renpy/test/](https://www.google.com/search?q=renpy/test/) |
| Doku | [sphinx/source/](https://www.google.com/search?q=sphinx/source/) |

Nicht getrackte lokale Verzeichnisse wie `lib/`, `web/`, `vscode/`, `tmp/`, `scratch/`, `c/`, `cg/` und `*-dists/` sind Build- oder persönliche Artefakte; dort keinen Engine-Code bearbeiten oder durchsuchen. Streuende `.pyc`-/.pyo-/.rpyc-Dateien ignorieren.

## Wie Ren'Py läuft

Lies das vor Änderungen am Engine-Verhalten – die meisten Ren'Py-Bugs entstehen durch Verstöße gegen einen dieser Punkte.

1. **Laden.** Jede `.rpy`- und `_ren.py`-Datei im Spiel und in `renpy/common/` wird in AST-Knoten geparst und als `.rpyc` gepickelt (mit [renpy/compat/pickle.py](https://www.google.com/search?q=renpy/compat/pickle.py)). Spätere Läufe laden `.rpyc`, wenn die Quelle unverändert ist, und veröffentlichte Spiele enthalten teils nur `.rpyc`. **AST-Klassen sind daher ein persistiertes Dateiformat.**
Eine `_ren.py`-Datei (z. B. [renpy/common/00db_ren.py](https://www.google.com/search?q=renpy/common/00db_ren.py)) ist als Python geschriebenes Ren'Py-Skript ([ren_py.rst](https://www.google.com/search?q=sphinx/source/ren_py.rst)). Alles vor dem ersten `"""renpy`-Block wird von Ren'Py ignoriert und existiert nur für Editoren und Type-Checker (Imports, Stub-Zuweisungen). Jeder `"""renpy` … `"""`-Block enthält Ren'Py-Anweisungen (meist `init python:`), und das Python danach wird zum eingerückten Rumpf dieser Anweisung. Der Code läuft also in einem Ren'Py-Store – nicht als importierbares Modul – und erhält dieselbe Revertable-Umschreibung wie anderes Skript-Python. Beide Begrenzer müssen in Spalte 0 stehen, und `x_ren.py` kollidiert im selben Verzeichnis mit `x.rpy`.
2. **Init-Phase.** `init`-Blöcke, `define`, `image`, `screen`, `transform`, `style` und `init python` laufen einmal, sortiert nach Init-Priorität (Engine-Common-Dateien nutzen negative Prioritäten wie `init -1500`). `default`-Werte werden beim Spielstart oder Laden eines Spielstands gesetzt. Displayables dürfen während Init nicht gerendert werden.
3. **Config sperrt nach Init.** `config.*` ist ein Proxy ([defaultstore.py](https://www.google.com/search?q=renpy/defaultstore.py)); nach Init wirft das Setzen unbekannter Namen einen Fehler. Behandle Config als Init-Zeit-Konfiguration, sofern die Doku keine Laufzeitänderung erlaubt. Engine-Code darf Config-Variablen nach Ende der Init-Phase (das Auflösen von Defaults in `renpy.config.post_init()` gehört dazu) nicht verändern – auch nicht temporär. Muss Engine-Code eine Einstellung zur Laufzeit überschreiben oder aktualisieren, kopiere sie am Ende von Init in Modul- oder Thread-lokalen Zustand (z. B. `renpy.display.im.thread_local`) und ändere diesen.
4. **Stores.** Skript-Python läuft in `store` (`renpy.store`) oder benannten Stores wie `store.gui`. Für Spiele sichtbare Engine-Variablen beginnen mit `_` (z. B. `_window`, `_rollback`), um Kollisionen mit Spielnamen zu vermeiden. Mit `define` gesetzte Variablen und Stores mit `_constant = True` sind Konstanten: Sie werden nicht gespeichert und nicht zurückgerollt und dürfen nach Init nicht mutiert werden. Skript-Code sieht `renpy` als `renpy.exports`.
5. **Spielphase.** Ein [Context](https://www.google.com/search?q=renpy/execution.py) (`renpy.game.context()`) durchläuft AST-Knoten über `Node.execute()`. Anweisungen, die auf den Spieler warten, rufen `renpy.ui.interact()`, was `Interface.interact` in [core.py](https://www.google.com/search?q=renpy/display/core.py) ausführt: Screens anzeigen, rendern, Events verarbeiten, Schleife bis ein Displayable einen Wert zurückgibt. Spielmenü und `renpy.call_in_new_context` laufen in einem neuen Kontext über dem aktuellen.
6. **Rollback.** `say`- und `menu`-Anweisungen erzeugen Checkpoints (`renpy.exports.checkpoint`). Rollback stellt Store-Variablen und Objekte wieder her, die von Typen aus [revertable.py](https://www.google.com/search?q=renpy/revertable.py) abgeleitet sind. Skript-Python wird durch `WrapNode` in [python.py](https://www.google.com/search?q=renpy/python.py) umgeschrieben, sodass `list`/`dict`/`set`-Literale und Klassen revertable werden; **Engine-`.py`-Code wird nicht umgeschrieben**, daher müssen im Store abgelegte Engine-Objekte explizit revertable Typen nutzen (oder immutable sein).
7. **Spielstände** pickeln Store, Rollback-Log, Kontexte und die angezeigten Szenenlisten – einschließlich Displayable- und Transform-Objekten. **Displayable-Klassen sind daher Spielstand-Formatklassen.**
8. **Rendering.** `Displayable.render(width, height, st, at)` liefert ein `Render`; `event()` verarbeitet Eingaben; `visit()` listet Kindobjekte (genutzt von Prediction und `visit_all`, das bei jeder Interaktion `per_interact()` auf jedem Displayable aufruft). `renpy.display.render.render()` cached Renders, daher wird `render` nicht zwingend pro Frame aufgerufen und ein zurückgegebenes `Render` darf nicht verändert werden. Neuzeichnungen mit `renpy.display.render.redraw(d, delay)` anfordern und `renpy.display.render.invalidate(d)` nutzen, wenn gecachte Ausgaben veraltet sind.
9. **Prediction.** Ren'Py prognostiziert kommende Anweisungen (`Node.predict`) und Screens (`renpy.display.predict.predicting` ist `True`), um Bilder vorzuladen. Screen-Code, Displayable-Konstruktoren und `visit()` können während Prediction laufen – wiederholt oder für nie angezeigte Screens.
10. **Screens.** `sl2` parst Screens in `slast`-Knoten, analysiert konstante Ausdrücke ([pyanalysis.py](https://www.google.com/search?q=renpy/pyanalysis.py)) und wiederverwendet Displayables zwischen Updates. Screen-Ausdrücke werden häufig neu ausgewertet; Zustandsänderungen gehören in Actions (`renpy/common/00action_*.rpy`).
11. **Reload (Shift+R).** `Backup` in [renpy/__init__.py](https://www.google.com/search?q=renpy/__init__.py) pickelt nach dem Import die Globals jedes `renpy.*`-Moduls und stellt sie beim Reload wieder her. Neue Modul-Globals müssen picklable sein, oder Modul/Name müssen dort auf die Blacklists. Zustand, der Reload überleben muss, nicht in Modul-Globals halten – dafür gibt es `renpy.session`.

## Kompatibilitätsregeln

Das sind die Änderungen, die echte Spiele brechen. Prüfe jeden zutreffenden Punkt.

* **Kompatibilität bei jeder Verhaltensänderung bewerten.** Ergänze einen Compat-Schalter, wenn bestehende Spiele vernünftigerweise vom alten Verhalten abhängen; normale Bugfixes brauchen nicht automatisch einen. Falls nötig: Variable in [renpy/config.py](https://www.google.com/search?q=renpy/config.py) mit neuem Verhalten als Standard anlegen, alten Wert für ältere Spiele in `_set_script_version` in [renpy/common/00compat.rpy](https://www.google.com/search?q=renpy/common/00compat.rpy) wiederherstellen (`if version <= (X, Y, 99):` oder Point-Release-Tupel, neueste zuerst – oberste Release-Reihe nutzen, nicht den Platzhalter `8.99.99` aus `pyproject.toml`) und in [config.rst](https://www.google.com/search?q=sphinx/source/config.rst) dokumentieren. Inkompatible Änderungen in [incompatible.rst](https://www.google.com/search?q=sphinx/source/incompatible.rst) und Features in [changelog.rst](https://www.google.com/search?q=sphinx/source/changelog.rst) nach bestehenden Einträgen dokumentieren.
* **AST-/.rpyc-Format.** Knoten in [ast.py](https://www.google.com/search?q=renpy/ast.py), [atl.py](https://www.google.com/search?q=renpy/atl.py) und [sl2/slast.py](https://www.google.com/search?q=renpy/sl2/slast.py) werden gepickelt. `ast.py`-Knoten nutzen [cslots](https://www.google.com/search?q=renpy/cslots.pyx): Ein annotiertes Klassenattribut ist ein Slot, dessen Klassenwert den Default bildet. Gib jedem neuen Feld einen Klassen-Default, der das alte Verhalten reproduziert, damit alte `.rpyc`-Dateien laden. Knotenklassen oder ihre Module nicht umbenennen oder verschieben. Statement-Benennung nicht ändern; Spielstände referenzieren die aktuelle Anweisung über den Knotennamen.
* **Gespeicherte Objekte.** Klassen in Spielständen (Displayables, Transforms, Characters, Actions, Store-Objekte, alles in `renpy.revertable`) müssen unter demselben Modul- und Klassennamen importierbar bleiben. Für neue Attribute einen Klassen-Default hinzufügen. Bei größeren Änderungen bietet [renpy.object.Object](https://www.google.com/search?q=renpy/object.py) `__version__` + `after_upgrade`, `nosave` und `after_setstate`. Niemals offene Dateien, Threads, Surfaces/Texturen, Generatoren, Lambdas oder lokale Funktionen auf gespeicherten Objekten ablegen. `renpy.compat.pickle.find_bad_reduction` findet nicht pickelbare Werte.
* **Rollback.** `NoRollback`/`SlottedNoRollback` ([rollback.py](https://www.google.com/search?q=renpy/rollback.py)) klinken nur Rollback aus; solche Objekte werden weiterhin gespeichert und müssen pickelbar bleiben. Persistente Daten ([persistent.py](https://www.google.com/search?q=renpy/persistent.py)) erkennen Änderungen über Gleichheit und `deepcopy` und brauchen daher sinnvolles `__eq__`.
* **Öffentliche API.** Eine neue `renpy.*`-Funktion gehört in ein `renpy/exports/*exports.py`-Modul **und** in die explizite Importliste in [renpy/exports/__init__.py](https://www.google.com/search?q=renpy/exports/__init__.py). Positionsargumente von `renpy.*`-Funktionen, Config-Variablen, Actions, Screen-Properties, Statement-Syntax oder `store`-Namen nicht umbenennen, entfernen oder umordnen; stattdessen Keyword-Argumente ergänzen. Unbenutzt wirkende Imports in `renpy/exports/` und `renpy/defaultstore.py` sind oft absichtlich öffentlich.
* **Kontrollfluss-Ausnahmen.** `jump`, `call`, `quit`, `restart` und Replay-Ende sind `Exception`-Unterklassen in `renpy.game.CONTROL_EXCEPTIONS`. Jedes `except Exception` um Skript-, Python- oder Interaktionscode muss sie zuerst weiterwerfen: `except renpy.game.CONTROL_EXCEPTIONS: raise`. Rollback, Restart und Reset nutzen `RollbackException`, `UnfreezeException`, `RestartContext`, `RestartTopContext` und `ResetAllContexts` (`BaseException`) – dort also auch kein nacktes `except:` oder `except BaseException`. `run_context` behandelt Unfreeze, Restart-Top und Reset nur im Top-Kontext und Rollback nur in einem Kontext mit eigenem Rollback-Log (Top-Kontext oder Replay); sonst wird weitergeworfen.
* **Engine-`.rpy`-Dateien** in `renpy/common/` laufen in jedem Spiel. Neue Store-Namen mit `_` präfixen (oder benannten Store nutzen), neue Init-Blöcke mit zur Datei passender Priorität versehen und bedenken, dass Spiele definierte Screens, Styles und `config`-Werte überschreiben können.

## Konventionen

* Nur Python 3.12 ([pyproject.toml](pyproject.toml)); Ruff-Zeilenlänge 120; viele Dateien beginnen noch mit `from __future__ ...` und `from renpy.compat import ...` – beibehalten, wo vorhanden, und zum bestehenden Dateistil passen. Dateien nicht pauschal neu formatieren.
* Bestehenden Zeilenumbruch und Einrückung in der Ren'Py-Dokumentation erhalten (inkl. `sphinx/source/*.rst` und `README.rst`). Neue Prosa an Nachbarabsätze anpassen, Inline-Literale und Rollen zusammenhalten, unbeteiligte Absätze unverändert lassen.
* Engine-Module nutzen meist `import renpy` und vollqualifizierte Namen (`renpy.display.render.render(...)`). Das vermeidet Importzyklen; die Modul-Importreihenfolge ist in `import_all` in [renpy/__init__.py](https://www.google.com/search?q=renpy/__init__.py) festgelegt. Ein neues Modul muss dort importiert und anschließend über `uv run python scripts/relative_imports.py` in den `TYPE_CHECKING`-Blöcken von [renpy/__init__.py](https://www.google.com/search?q=renpy/__init__.py) und Paket-`__init__.py`-Dateien registriert werden.
* MIT-Copyright-Header auf Quelldateien belassen; bei neuen Dateien aus einer Nachbardatei kopieren.
* API-Referenzdoku entsteht aus Docstrings mit `:doc: <section>` (Format in [README.rst](https://www.google.com/search?q=README.rst%23format)). Bei Änderungen an dokumentierten Funktionen Docstring anpassen, bei neuen Funktionen taggen.
* `.pyx`/`.pxd` sind Cython. Änderungen an `.pxd` oder `cdef`-Signaturen erfordern einen Rebuild aller abhängigen Extensions (`./run.sh --build`; bei entfernten Modulen oder Altlasten in `.so`/`tmp/gen` `./run.sh --clean --build`). Nach Änderungen an Cython-Signaturen oder -Klassen git-ignorierte `.pyi`-Stubs neu erzeugen: `uv run python scripts/generate_pyi.py`.

## Generiert oder vendoriert – nicht manuell bearbeiten

| Pfad | Source of Truth |
| --- | --- |
| `sphinx/source/inc/` | Docstrings mit `:doc:`-Tags; wird beim Doku-Build neu erzeugt |
| `doc/`, `doc-web/` | Sphinx-Ausgabe |
| `renpy/styledata/style_*functions.pyx`, `styleclass.pyx`, `stylesets.py`, `styleconstants.pxd` | [scripts/generate_styles.py](https://www.google.com/search?q=scripts/generate_styles.py), ausgeführt durch `setup.py` |
| `.pyi`-Dateien mit `# Generated by scripts/generate_pyi.py` | [scripts/generate_pyi.py](https://www.google.com/search?q=scripts/generate_pyi.py) (git-ignoriert; nach `./run.sh --build` ausführen; es gibt auch handgeschriebene `.pyi` – Header prüfen) |
| `renpy/display/matrix_functions.pxi` | [scripts/generate_matrix_functions.py](https://www.google.com/search?q=scripts/generate_matrix_functions.py) |
| `renpy/uguu/gl.pyx`, `renpy/uguu/gl.pxd`, `renpy/uguu/uguu.pyx` | `scripts/uguu/*.in` über [scripts/uguu/xml_to_pyx.py](https://www.google.com/search?q=scripts/uguu/xml_to_pyx.py) |
| `renpy/gl2/gl2functions.py` | [scripts/uguu/generate_required_functions.py](https://www.google.com/search?q=scripts/uguu/generate_required_functions.py) |
| `renpy/pygame/sdl.pxd`, `renpy/pygame/sdl_image.pxd` | [scripts/sdl3/main.py](https://www.google.com/search?q=scripts/sdl3/main.py) ([scripts/sdl3/generate.sh](https://www.google.com/search?q=scripts/sdl3/generate.sh)) |
| `renpy/text/emoji_trie.py`, `renpy/text/linebreak.pxi` | [scripts/unicode/make_emoji_trie.py](https://www.google.com/search?q=scripts/unicode/make_emoji_trie.py), [scripts/unicode/generate_linebreak.py](https://www.google.com/search?q=scripts/unicode/generate_linebreak.py) |
| `src/Setup`, `src/Setup.tfd` | `generate_setup_files()` in [scripts/setuplib.py](https://www.google.com/search?q=scripts/setuplib.py), ausgeführt durch `setup.py` |
| Text unter `# Generated by scripts/relative_imports.py` in `__init__.py`-Dateien | [scripts/relative_imports.py](https://www.google.com/search?q=scripts/relative_imports.py) |
| `cubism/`, `src/libhydrogen/`, `src/mldsa-native/`, `src/tinyfiledialogs/` | Vendorierter Drittanbieter-Code |
| `*.rpyc`, `*.so`, `tmp/` | Build-Ausgabe |
| `launcher/game/tl/`, `*/game/tl/` | Übersetzungen (von Übersetzern gepflegt); nur anfassen, wenn die Aufgabe Übersetzungen betrifft |

## Build, Ausführung und Tests

Das Projekt nutzt `uv`. `uv sync` erzeugt `.venv`; `run.sh` nutzt `$RENPY_VIRTUAL_ENV`, sonst ein aktives Virtualenv, sonst `.venv`, und schlägt ohne keines fehl. Unter Linux und macOS benötigen native Builds die Entwicklungsbibliotheken für `sdl3`, `sdl3-image`, `libpng`, `assimp`, FFmpeg, FreeType, HarfBuzz und FriBidi über `pkg-config` (Ubuntu/Debian-Paketliste siehe [README.rst](https://www.google.com/search?q=README.rst%23compiling-the-modules)).

Unter Windows zuerst `llvm-mingw` und `windev` wie in [.agents/docs/windows.md](https://www.google.com/search?q=.agents/docs/windows.md) einrichten.

```sh
./run.sh --build                      # geänderte Cython-/C-Extensions neu bauen, nicht starten
./run.sh --clean --build              # kompilierte .so-Dateien und tmp/gen löschen, dann neu bauen
./run.sh                              # neu bauen, dann Launcher öffnen
./run.sh <project-dir>                # neu bauen, dann Spiel starten (z. B. tutorial, the_question, testcases)
./run.sh <project-dir> lint --error-code  # Ren'Py-Linter; Exit-Code != 0 bei Fehlern
./run.sh <project-dir> compile        # Skripte ohne Start nach .rpyc kompilieren
./scripts/run-headless.sh <args>      # gleiche Argumente wie run.sh, auf virtuellem Display mit Dummy-Audio

```

Unter Windows die entsprechenden PowerShell-Befehle mit `.\run.ps1` verwenden.

`run.sh` baut veraltete Extensions standardmäßig neu. Mit `--no-build` lässt sich mit vorhandenen Extensions starten (wie beim parallelen Source-Testcase-Runner nach einem gemeinsamen Build). `run-headless.sh` benötigt Weston, `xvfb-run` oder `Xvfb`; bei Fehlern das Skript lesen.

Prüfe das betroffene Projekt per Lint (z. B. `launcher`, `tutorial` oder `the_question`), nicht immer `testcases`. Lint überspringt Common-Skript-Knoten in seinen Hauptprüfungen und ersetzt daher keine Laufzeitabdeckung für Änderungen in `renpy/common/`.

### Tests

Lies vor dem Schreiben, Ändern oder Reviewen von Tests [.agents/docs/testing.md](https://www.google.com/search?q=.agents/docs/testing.md) (Wann ein neuer Test nötig ist, Namens- und Qualitätsregeln, pytest-Konventionen und Runtime-Testcases in Ren'Pys Testsprache).

```sh
uv run pytest                                   # Engine-Python-Tests (Standard)
uv run pytest scripts/tests                     # Skript-Tools ohne Engine-Start
uv run pytest testcases/pytests/test_display_predict.py  # einzelnes Modul
./scripts/run-headless.sh testcases test        # alle Runtime-Testcases
./scripts/run-headless.sh testcases test <suite>.<case> --report-detailed

```

Ein Runtime-Testcase gilt nur als bestanden, wenn der Runner-Bericht Passes zeigt und der Prozess mit 0 endet – das Starten des Spiels reicht nicht. In unbeaufsichtigten Läufen niemals `--persist` übergeben (wirkt nach `Status: PASSED` wie ein Hänger).

### Welche Checks ausführen

Führe die jeweils zutreffenden Prüfungen aus, entscheide anhand von [When to add or update tests](https://www.google.com/search?q=.agents/docs/testing.md%23when-to-add-or-update-tests) über fehlende Abdeckung und melde nicht verfügbare Validierung.

| Änderung | Ausführen |
| --- | --- |
| Engine-Python | Passende Python-Tests, komplettes `uv run pytest`, `ruff check` auf geänderte Dateien |
| Statements, Screens, Display, Input, ATL | Wie oben plus relevante Runtime-Testcases |
| Projekt-`.rpy` oder `_ren.py` | `./run.sh <affected-project-dir> lint --error-code` plus relevante Runtime-Testcases |
| Skripte in `renpy/common/` | Relevante Runtime-Testcases; betroffenes Projekt mit `--error-code` linten (Integrationsprobleme, keine Abdeckung von Common-Knoten) |
| Cython/C | `./run.sh --build` (und `uv run python scripts/generate_pyi.py` bei Signaturänderungen), danach wie oben |
| Spielstände | Betroffenen Zustand über Ren'Py speichern und laden; Werte und Verhalten prüfen |
| Rollback | Betroffenen Zustand über einen Checkpoint mutieren, zurückrollen, Wiederherstellung und Weiterlauf prüfen |
| Persistente Daten | Wert ändern, Persistent speichern, neu starten, Fortbestand prüfen |
| Saved-Object- oder AST-/.rpyc-Schema | Zusätzlich zu Laufzeitchecks mit altem Format speichern/pickeln und mit neuem laden; Defaults oder Migration prüfen |
| RST- oder `:doc:`-Docstrings | `(cd sphinx && ./build.sh)` bei laufender Engine; schreibt `sphinx/source/inc/`, `doc/` und `doc-web/` neu |

## Typische Stolpersteine

| Symptom | Wahrscheinliche Ursache |
| --- | --- |
| `config.x is not a known configuration variable` | Variable nicht in [renpy/config.py](https://www.google.com/search?q=renpy/config.py) definiert |
| Alte Spielstände oder `.rpyc` laden nicht, `AttributeError` beim Laden | Neues Attribut ohne Klassen-/Slot-Default |
| Änderung funktioniert bis zum Rollback | Engine-Code legte plain `list`/`dict`/Objekt im Store statt eines revertable Typs ab |
| `Cannot pickle renpy.x = ...` beim Start | Nicht pickelbares Modul-Global; siehe Reload-Backup in [renpy/__init__.py](https://www.google.com/search?q=renpy/__init__.py) |
| `jump`/`call`/`quit` still ignoriert | Zu breites `except` verschluckte eine Kontrollfluss-Exception |
| Displayable zeigt veralteten Inhalt | Gecachtes Render; `renpy.display.render.redraw` oder `invalidate` aufrufen |
| Seiteneffekt tritt seltsam oder doppelt auf | Code lief während Prediction oder Screen-Neuauswertung |
| Bearbeitung an `sphinx/source/inc/` oder `doc/` verschwunden | Generierte Datei; stattdessen Docstring oder `sphinx/source/*.rst` bearbeiten |
| `ImportError` für `.so`-Modul oder Cython-Signaturkonflikt | Extensions veraltet; `./run.sh --build` (bzw. `./run.sh --clean --build` bei Altlasten in `.so`/`tmp/gen`) ausführen |
| `run.sh`: „Please use 'uv sync'“ | Kein Virtualenv; `uv sync` ausführen |

## Pflege dieser Datei

Diese Datei wird automatisch von Agenten unterschiedlicher Leistungsfähigkeit geladen. Halte sie Ren'Py-spezifisch (keine allgemeinen Programmier-Ratschläge), wörtlich und gegen den Code verifiziert; aktualisiere sie, wenn sich hier ein Pfad, Befehl oder eine Regel ändert. [CLAUDE.md](CLAUDE.md) importiert ausschließlich diese Datei.
