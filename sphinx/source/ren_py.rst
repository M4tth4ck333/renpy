=================================================
\_ren.py-Dateien – Ren'Py in Python (\_ren.py Files)
=================================================

In komplexeren Spielen kann es Dateien geben, die größtenteils aus Python
bestehen und nur wenige Ren'Py-Anweisungen – wie ``init python:`` –
enthalten, um den Python-Code in Ren'Py einzubinden. Ren'Py bietet dafür
eine alternative Schreibweise: Dateien, deren Name auf ``_ren.py`` endet,
können in Python-Syntax verfasst werden und werden anschließend in
Ren'Py-Skript transformiert und verarbeitet.

Es gibt zwei Hauptgründe, diese Funktion zu nutzen:

- Die ``_ren.py``-Syntax spart eine zusätzliche Einrückungsebene ein, die
  sonst vor jeder Python-Zeile stehen müsste.
- Editoren können ``_ren.py``-Dateien mit auf Python spezialisierten
  Werkzeugen öffnen und so Codeanalysen sowie Refactoring-Operationen
  ausführen, die für Python-in-Ren'Py nicht verfügbar sind.

Ren'Py-in-Python-Dateien enden auf ``_ren.py``, zum Beispiel
``actions_ren.py``. Sie werden in derselben Unicode-Reihenfolge verarbeitet
wie ``.rpy``-Dateien – ``actions_ren.py`` wird also an derselben Stelle
verarbeitet wie ``actions.rpy``. Es ist ein Fehler, sowohl eine
``_ren.py``- als auch eine ``.rpy``-Datei mit demselben Basisnamen zu
haben: ``actions.rpy`` und ``actions_ren.py`` stehen im Konflikt und
führen zu einem Fehler, wenn beide im selben Verzeichnis liegen.

Syntax und Transformation
-------------------------

Ren'Py-in-Python-Dateien enthalten drei Arten von Abschnitten:

- Ein einzelner ignorierter Abschnitt steht am Anfang der Datei. Er kann
  für Python-Imports und andere Konstrukte genutzt werden, die Editoren und
  anderen Werkzeugen helfen, aber nicht Teil des Spiels sind und von
  Ren'Py nicht ausgeführt werden.

- Ein oder mehrere Ren'Py-Abschnitte, die Ren'Py-Skript enthalten.
  Ren'Py-Skript dient in der Regel dazu, Python-Abschnitte einzuleiten, und
  legt zudem die Einrückung dieses Python-Codes fest.

  Ein Ren'Py-Abschnitt wird durch ``"""renpy`` in einer eigenen Zeile
  eingeleitet und durch ``"""`` in einer eigenen Zeile beendet. Sowohl
  Start als auch Ende müssen am Zeilenanfang stehen – ohne vorherige
  Einrückung. Ist eine der beiden Zeilen eingerückt, wird die Datei nicht
  korrekt verarbeitet.

- Ein oder mehrere Python-Abschnitte. Python-Abschnitte folgen auf
  Ren'Py-Abschnitte und sind auf dieselbe Einrückungsebene eingerückt wie
  die letzte Zeile im Ren'Py-Abschnitt, die weder nur Leerzeichen noch ein
  Kommentar ist. Endet diese Zeile mit einem Doppelpunkt (``:``), wird der
  Python-Code um weitere 4 Leerzeichen eingerückt.

Durch diese Transformation entsteht im Speicher das Äquivalent einer
``.rpy``-Datei, die auf die übliche Weise kompiliert wird. Bemerkenswert
ist, dass Ren'Py in Python im Ren'Py-Store läuft (und nicht in einem
isolierten Modul) und der Python-Code den Transformationen unterliegt, die
Rollback sowie Speichern/Laden ermöglichen – siehe :doc:`python` und
:ref:`rollback`.

Beispiel
--------

Hier ist ein Beispiel für eine ``_ren.py``-Datei::

    # This is not included in the game. It's here so that an editor knows
    # the type of strength.
    strength = 100

    """renpy
    init python:
    """

    class BoostStrength(Action):
        """
        Boosts the strength of the player by 10.
        """

        def __call__(self):
            global strength
            strength += 10
            renpy.restart_interaction()

Diese Datei wird (unter Wegfall einiger Leerzeilen) in Folgendes
transformiert::

    init python:

        class BoostStrength(Action):
            """
            Boosts the strength of the player by 10.
            """

            def __call__(self):
                global strength
                strength += 10
                renpy.restart_interaction()
