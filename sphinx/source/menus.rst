.. _menus:

=============
In-Game-Menüs
=============

In vielen Visual Novels muss der Spieler Entscheidungen treffen, die den
Ausgang der Geschichte bestimmen. Die Ren'Py-Sprache enthält eine
``menu``-Anweisung, mit der sich dem Nutzer leicht Auswahlmöglichkeiten
präsentieren lassen.

Hier ist ein Beispiel für eine ``menu``-Anweisung::

    menu:
         "Was soll ich tun?"

         "Kaffee trinken.":
             "Ich trinke den Kaffee, und er ist bis zum letzten Tropfen gut."

         "Tee trinken.":
             $ drank_tea = True

             "Ich trinke den Tee und versuche dabei, kein politisches Statement abzugeben."

         "Niederknien.":
             jump genuflect_ending

    label after_menu:

         "Nach meinem Getränk habe ich meinen Morgen fortgesetzt."

Die ``menu``-Anweisung beginnt mit dem Schlüsselwort ``menu``. Darauf kann ein
Label-Name folgen; in diesem Fall entspricht dies dem Voranstellen dieses
Labels vor das Menü. Zum Beispiel::

    menu drink_menu:
        ...

Auf die ``menu``-Anweisung folgt ein eingerückter Block. Dieser Block kann
eine :ref:`say-Anweisung <say-statement>` enthalten und muss mindestens eine
Menüauswahl enthalten. Falls die ``say``-Anweisung vorhanden ist, wird sie
gleichzeitig mit dem Menü auf dem Bildschirm angezeigt.

**Menüauswahlen (Menu Choices).**
Eine Menüauswahl ist eine Option, die der Nutzer aus dem In-Game-Menü wählen
kann. Eine Menüauswahl beginnt mit einer Zeichenkette. Auf die Zeichenkette
kann eine ``if``-Klausel folgen, wodurch die Auswahl bedingt wird. Die
Menüauswahl endet mit einem Doppelpunkt und muss auf einen Block von
Ren'Py-Anweisungen folgen.

Wenn die Auswahl getroffen wird, wird der Anweisungsblock ausgeführt. Erreicht
die Ausführung das Ende des Blocks, wird mit der Anweisung nach dem Ende der
``menu``-Anweisung fortgefahren.

Eine ``if``-Klausel besteht aus dem Schlüsselwort ``if``, gefolgt von einem
Python-Ausdruck. Die Menüauswahl wird nur angezeigt, wenn der Ausdruck wahr
ist. Im folgenden Menü::

    menu:
        "Nach links gehen.":
            ...
        "Nach rechts gehen.":
            ...
        "Nach oben fliegen." if drank_tea:
            ...

Die dritte Auswahl wird nur angezeigt, wenn die Variable ``drank_tea`` wahr
ist. (Falls die Variable :var:`config.menu_include_disabled` jedoch auf
``True`` gesetzt ist, wird sie als deaktivierte Schaltfläche angezeigt.)

Sind bei allen Menüoptionen die ``if``-Bedingungen nicht erfüllt, wird das
Menü übersprungen und die Steuerung rückt zur nachfolgenden Anweisung vor.


.. _menu-set:

Menu Set
--------

Ein Menü kann eine ``set``-Klausel in einer eigenen Zeile enthalten. Falls
vorhanden, werden nur Einträge angezeigt, deren Beschriftungen nicht in der
Menge (Set) enthalten sind. Wenn eine Auswahl getroffen wird, kann die
Beschriftung dieser Auswahl zur Menge hinzugefügt werden.

Wie bei ``if``-Klauseln rückt die Steuerung zur Anweisung nach dem Menü vor,
falls keine Auswahl verfügbar ist.

Aus historischen Gründen kann das Set entweder ein ``set``-Objekt oder eine
Liste sein.

::

    default menuset = set()


    menu chapter_1_places:

        set menuset
        "Wohin soll ich gehen?"

        "Zum Unterricht gehen.":
            jump go_to_class

        "In die Bar gehen.":
            jump go_to_bar

        "Ins Gefängnis gehen.":
            jump go_to_jail

    label chapter_1_after_places:

        "Wow, was für ein Dienstag."


.. _menu-arguments:

Menü-Argumente (Menu Arguments)
-------------------------------

Es ist möglich, Argumente sowohl an das Menü selbst als auch an die
einzelnen Auswahlen in einem Menü zu übergeben. Um Argumente an das Menü zu
übergeben, füge sie in der ``menu``-Zeile nach dem optionalen Namen und
unmittelbar vor dem Doppelpunkt hinzu. Um Argumente an eine Menüauswahl zu
übergeben, setze sie nach der Menü-Zeichenkette und vor das
``if``-Schlüsselwort oder den Doppelpunkt. ::


    menu ("jfk", screen="airport"):

        "Chicago, IL" (200):
            jump chicago_trip

        "Dallas, TX" (150, sale=True):
            jump dallas_trip

        "Hot Springs, AR" (300) if secret_unlocked:
            jump hot_springs_trip

Menü-Argumente, die an das Menü selbst übergeben werden, werden zu
Argumenten für den Screen – mit Ausnahme des Arguments `screen`, das den
Screen auswählt, und des Arguments `nvl`, das das :ref:`NVL-Modus-Menü <nvl-mode-menu>` auswählt.

Siehe dazu die Dokumentation für :ref:`den Auswahl-Screen <choice-screen>` und
:var:`config.menu_arguments_callback`.
