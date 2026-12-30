===================================
Die Ren'Py Visual-Novel-Engine
===================================

https://www.renpy.org

Branches

Die folgenden Branches sind die interessantesten.

fix
Der fix-Branch wird für Fehlerbehebungen an der aktuellen Version von
Ren'Py verwendet, die keine riskanten Änderungen erfordern. Der fix-Branch
ist außerdem die Quelle für die Dokumentation auf https://www.renpy.org/.
Dieser Branch wird regelmäßig automatisch in master gemergt.

Pull Requests, die Fehlerbehebungen oder Dokumentationsverbesserungen
enthalten, sollten gegen den ``fix``-Branch erstellt werden. Wenn ein
Feature-Release veröffentlicht wird (zum Beispiel beim Wechsel von 8.6.x auf
8.7.0), wird der ``master``-Branch in den ``fix``-Branch kopiert. Fix-Releases
werden aus diesem Branch erstellt.


master
Der master-Branch ist der Ort, an dem der Hauptfokus der Entwicklung
liegt. Aus diesem Branch wird schließlich die nächste Version von Ren'Py.

Pull Requests mit neuen Funktionen, inkompatiblen Änderungen oder größeren
Eingriffen in die Internals von Ren'Py sollten auf den ``master``-Branch
abzielen.

Feature-Releases werden aus diesem Branch erstellt.


work/
Arbeits-Branches (Work Branches) enthalten Arbeiten, die in master oder
fix gemergt werden sollen – also Pull Requests oder künftige Pull
Requests. Diese Branches sollten mit work/<username>/ beginnen oder mit
work/shared/ für Arbeiten, die gleichberechtigt von mehreren
Mitwirkenden geteilt werden.

Eine GitHub-Regel erzwingt, dass neue Branches mit ``work/`` beginnen müssen.


history/
Branches, die mit history/ beginnen, enthalten Commits, die aus
verschiedenen Gründen nicht in der GitHub-Oberfläche enthalten sind.

Erste Schritte

Ren'Py hängt von einer Reihe von Python-Modulen ab, die in Cython und C
geschrieben sind. Für Änderungen an Ren'Py, die nur Python-Module betreffen,
können Sie die Module aus dem neuesten Nightly-Build verwenden. Andernfalls
müssen Sie die Module selbst kompilieren.

Die Entwicklungsskripte laufen unter Linux, macOS und Windows.

Nightly Build

Nightly-Builds können heruntergeladen werden unter:

https://nightly.renpy.org

Beachten Sie, dass sich der neueste Nightly-Build am Ende der Liste befindet.
Sobald Sie das Nightly-Archiv entpackt haben, wechseln Sie in dieses Repository
und führen Sie aus::

./after_checkout.sh <pfad-zum-nightly>


Sobald dieses Skript abgeschlossen ist, sollten Sie Ren'Py je nach Plattform mit
renpy.sh, renpy.app oder renpy.exe starten können.

Falls der aktuelle Nightly-Build nicht funktioniert, warten Sie bitte 24 Stunden
auf einen neuen Build. Falls dieser Build ebenfalls nicht funktioniert, wenden
Sie sich an Tom (pytom at bishoujo.us oder @renpytom auf Twitter/X),
um herauszufinden, was das Problem ist.

Der Symlink doc bleibt ungültig (dangling), bis die Dokumentation wie unten
beschrieben erstellt wurde.

Module kompilieren

Das Erstellen der Module setzt voraus, dass die Abhängigkeiten auf Ihrem System
installiert sind. Unter Ubuntu und Debian lassen sich diese Abhängigkeiten mit
folgendem Befehl installieren::

sudo apt install python3-dev libassimp-dev libavcodec-dev libavformat-dev libavutil-dev \
    libswresample-dev libswscale-dev libharfbuzz-dev libfreetype-dev libfribidi-dev \
    libsdl3-dev libsdl3-image-dev libpng-dev pkg-config


Wir empfehlen dringend, einen Paketmanager zu verwenden, um eine virtuelle
Umgebung zu erstellen und Abhängigkeiten zu verwalten. Wir haben mit
uv <https://docs.astral.sh/uv/>_ getestet, andere Paketmanager sollten aber
ebenfalls funktionieren. Um eine virtuelle Umgebung zu erstellen und
Abhängigkeiten zu installieren, öffnen Sie ein neues Terminal und führen Sie aus::

uv sync


Kompilieren Sie anschließend die Erweiterungsmodule und starten Sie Ren'Py mit
dem Befehl::

./run.sh


Windows

Unter Windows übernimmt run.ps1 dieselbe Aufgabe wie run.sh. Vor der
Nutzung benötigen Sie llvm-mingw. Laden Sie ein llvm-mingw-*-ucrt-ZIP
aus den llvm-mingw-Releases <https://github.com/mstorsjo/llvm-mingw/releases>_
herunter, entpacken Sie es und fügen Sie das bin-Verzeichnis zu PATH
hinzu.

Außerdem benötigen Sie ein windev-Verzeichnis. Falls Sie keines haben,
laden Sie renpy-*-windev.zip aus den
current-8 Nightly-Builds <https://nightly.renpy.org/current-8>_ herunter und
entpacken Sie es in das Stammverzeichnis Ihres Checkouts; dadurch entsteht
lib\py3-windows-x86_64\dev. Wenn Sie am fix-Branch arbeiten, verwenden
Sie stattdessen die
current-8-fix Nightly-Builds <https://nightly.renpy.org/current-8-fix/>_.
Mischen Sie keine Archive aus master und fix. Falls die Kompilierung
fehlschlägt, laden Sie das neueste windev-Archiv für Ihren Branch erneut
herunter und entpacken Sie es.

Führen Sie anschließend in PowerShell aus::

.\run.ps1


Andere Plattformen

Wo unterstützt, versucht Ren'Py, Include-Verzeichnisse und Bibliothekspfade
über pkg-config zu finden. Falls pkg-config nicht vorhanden ist, können
Include- und Bibliothekspfade über CFLAGS und LDFLAGS angegeben werden.

Falls RENPY_CFLAGS in der Umgebung gesetzt ist und CFLAGS nicht, setzt
setup.py CFLAGS auf den Wert von RENPY_CFLAGS. Dasselbe gilt für
RENPY_LDFLAGS, RENPY_CC, RENPY_CXX und RENPY_LD.

setup.py unterstützt kein Cross-Compiling. Unter
https://github.com/renpy/renpy-build finden Sie Software, die Ren'Py für viele
Plattformen cross-kompiliert. Das renpy-build-System enthält außerdem einige
Laufzeitkomponenten für Android, iOS und das Web.

Dokumentation

Erstellen

Das Erstellen der Dokumentation setzt voraus, dass Ren'Py funktioniert. Sie müssen
entweder einen Nightly-Build verknüpfen oder die Module wie oben beschrieben
kompilieren. Außerdem benötigen Sie den Dokumentationsgenerator
Sphinx <https://www.sphinx-doc.org>_. Falls pip funktioniert,
installieren Sie Sphinx mit::

pip install -U sphinx sphinx_rtd_theme sphinx_rtd_dark_mode sphinx-tabs


Sobald Sphinx installiert ist, wechseln Sie in das Verzeichnis sphinx
innerhalb Ihres Ren'Py-Checkouts und führen Sie aus::

./build.sh


Format

Die Dokumentation von Ren'Py besteht aus reStructuredText-Dateien im Ordner
sphinx/source sowie generierter Dokumentation aus Docstrings von Funktionen,
die über den Code verteilt sind. Bearbeiten Sie die Dateien im Ordner
sphinx/source/inc nicht direkt, da sie überschrieben werden.

Docstrings können in den ersten Zeilen Tags enthalten:

:doc: section kind
Gibt an, dass diese Funktion dokumentiert werden soll. section gibt den
Namen der Include-Datei an, in der die Funktion dokumentiert wird, während
kind die Art des zu dokumentierenden Objekts angibt (eines von
function, method oder class. Falls weggelassen, wird kind
automatisch erkannt.
:name: name
Der Name der Funktion. Funktionsnamen werden normalerweise erkannt, daher ist
dies nur notwendig, wenn eine Funktion mehrere Aliase hat.
:args: args
Überschreibt die automatisch erkannte Argumentliste. Dies kann genutzt
werden, wenn einige Argumente der Funktion veraltet (deprecated) sind.

Zum Beispiel::

def warp_speed(factor, transwarp=False):
    """
    :doc: warp
    :name: renpy.warp_speed
    :args: (factor)

    Exceeds the speed of light.

    `factor`
        The warp factor. See Sternbach (1991) for details.

    `transwarp`
        If True, use transwarp. This does not work on all platforms.
    """

    renpy.engine.warp_drive.engage(factor)


Übersetzen

Empfohlene Vorgehensweisen für das Übersetzen des Launchers und des
Template-Spiels finden Sie hier:

https://lemmasoft.renai.us/forums/viewtopic.php?p=321603#p321603

Mitwirken

Für Fehlerbehebungen, Dokumentationsverbesserungen und einfache Änderungen
erstellen Sie einfach einen Pull Request. Bei nicht-trivialen Änderungen
eröffnen Sie bitte zuerst ein Issue, damit wir die geplante Änderung besprechen
können.

Effizienz-Werkzeuge (einschließlich Sprachmodelle)

Das Ziel von Ren'Py ist es, Werkzeuge bereitzustellen, die menschliche
Kreativität in Form von Visual Novels und ähnlichen Spielformen ermöglichen. Im
Dienste dieses Ziels dürfen Entwickler Werkzeuge nutzen, die ihre Effizienz
steigern, einschließlich Werkzeugen, die Sprachmodelle verwenden.

Jede Änderung an Ren'Py muss von einem Menschen erstellt werden, der sowohl die
Änderung als auch die betroffenen Teile von Ren'Py sowie die
urheberrechtlichen Auswirkungen der Änderung versteht. Beispiele für aus
unserer Sicht angemessene Verwendungen von Effizienz-Werkzeugen sind
Vervollständigungen, bei denen der Mensch nur Vorschläge übernimmt, die er
versteht und die korrekt sind, sowie Prompts, die Änderungen hervorrufen, die
sofort von einem Menschen auf Korrektheit überprüft werden können. Größere
Änderungen können erstellt werden, indem in kleineren Schritten gepromptet wird
und bei jedem Schritt eine Prüfung erfolgt.

Wir akzeptieren keine Änderungen, bei denen ein Mensch die Änderung und ihre
Auswirkungen auf Ren'Py nicht vollständig versteht. Große Änderungen mit
minimaler menschlicher Prüfung („Vibe Coding“) sind nicht akzeptabel. Wenn Sie
eine solche Änderung vorschlagen möchten, bringen Sie die Idee am besten einfach
auf GitHub ein und lassen Sie uns die Änderung umsetzen. Änderungen, die von
Agenten ohne menschliche Prüfung vorgenommen wurden, sind nicht akzeptabel.

Unser Einsatz von KI ist so ausgelegt, dass er keine Offenlegung in der
Steam Content Survey <https://partner.steamgames.com/doc/gettingstarted/contentsurvey#5>_
erfordern sollte. Insbesondere verwenden wir keine Diffusionsmodelle oder
andere Techniken, um Spielinhalte zu generieren, die von Spielern konsumiert
werden, und wir verlangen von Erstellern nicht, KI-Tools zu nutzen, noch stellen
wir solche Tools für Ersteller bereit.

Als Sonderfall erlauben wir maschinelle Übersetzung von Systemmeldungen, wenn
es keinen menschlichen Übersetzer für die Sprache gibt. Sobald ein menschlicher
Übersetzer zur Verfügung steht, hat dessen Arbeit Vorrang. Diese Ausnahme
ermöglicht die Übersetzung von Systemmeldungen zur Verbesserung der
Barrierefreiheit.

Lizenz

Die vollständigen Lizenzbedingungen finden Sie unter:

https://www.renpy.org/doc/html/license.html

Durch Ihre Mitwirkung an Ren'Py erklären Sie sich damit einverstanden, Ihre
Beiträge unter der MIT-Lizenz zu lizenzieren. Beim Mitwirken können Sie
wählen:

Das Urheberrecht an Ihrem Beitrag zu behalten. In diesem Fall fügen Sie bitte
„Copyright (year) Your Name “ in den Copyright-Vermerk jeder von
Ihnen geänderten Datei ein.

Das Urheberrecht an Ihrem Beitrag an Tom Rothamel pytom@bishoujo.us zu
übertragen. Dies wird standardmäßig angenommen, sofern Sie nichts anderes
angeben.
