.. _conditional-statements:

Bedingte Anweisungen (Conditional Statements)
=============================================

Ren'Py enthält mehrere Anweisungen, mit denen sich der Kontrollfluss
anhand von Ausdruckswerten steuern lässt. Diese ergänzen die
Anweisungen :ref:`jump <jump-statement>`, :ref:`call <call-statement>`
und :ref:`return <return-statement>`, die den Kontrollfluss
bedingungslos übertragen.

Beachte, dass diese Seite Anweisungen behandelt, die innerhalb von
Ren'Py-Skripten verwendet werden können. In ein Ren'Py-Spiel
eingebettetes Python nutzt die Python-Anweisungen ``while``, ``if`` und
``for``, kann aber keine Ren'Py-Skriptanweisungen einbetten.

.. _if-statement:

If-Anweisung
------------

Die ``if``-Anweisung führt einen Block von Anweisungen bedingt aus, wenn
ein Python-Ausdruck wahr ist. Sie besteht aus einer ``if``-Klausel, null
oder mehr ``elif``-Klauseln sowie einer optionalen ``else``-Klausel.

Jede Klausel sollte in einer eigenen logischen Zeile stehen, gefolgt von
einem Block aus Anweisungen. Auf ``if`` und ``elif`` folgt ein Ausdruck,
während alle Klauseln mit einem Doppelpunkt ``:`` enden.

Beispiele sind::

    if flag:
        e "You've set the flag!"

::

    if points >= 10:
        jump best_ending
    elif points >= 5:
        jump good_ending
    elif points >= 1:
        jump bad_ending
    else:
        jump worst_ending

Die Ausdrücke in der ``if``-Anweisung werden der Reihe nach von vorn
nach hinten ausgewertet. Sobald ein Ausdruck als wahr ausgewertet wird,
wird der zugehörige Block ausgeführt. Erreicht der Kontrollfluss das Ende
des Blocks, geht es mit der Anweisung nach der ``if``-Anweisung weiter.

Werden alle Ausdrücke als falsch ausgewertet, wird – sofern vorhanden –
der Block der ``else``-Klausel ausgeführt.


.. _while-statement:

.. index:: while

While-Anweisung
---------------

Die ``while``-Anweisung führt einen Block von Anweisungen aus, solange
ein Ausdruck als ``True`` ausgewertet wird. Zum Beispiel::

    $ count = 10

    while count > 0:

        "T-minus [count]."

        $ count -= 1

    "Liftoff!"

::

    $ lines = ["sounds/three.mp3", "sounds/two.mp3", "sounds/one.mp3"]
    while lines: # wird als True ausgewertet, solange die Liste nicht leer ist
        play sound lines.pop(0) # entfernt das erste Element
        pause

::

    while True:

        "This is the song that never terminates."
        "It goes on and on, my compatriots."

Der Ausdruck wird beim erstmaligen Erreichen der ``while``-Anweisung
ausgewertet und danach jedes Mal, wenn der Kontrollfluss das Ende des
Blocks erreicht. Liefert der Ausdruck einen falschen Wert, wird die
Anweisung nach der ``while``-Anweisung ausgeführt.

Ren'Py besitzt keine ``continue``-, ``break``- oder ``for``-Anweisungen.
``continue`` und ``break`` lassen sich durch ``jump``-Anweisungen auf
Labels vor bzw. nach der ``while``-Schleife ersetzen. Das erste
Beispiel oben zeigt, wie eine ``while``-Schleife eine einfache
``for``-Schleife ersetzen kann. Das zweite zeigt, wie sie eine
``for``-Schleife über eine Liste ersetzt (in anderen Programmiersprachen
auch als ``foreach``-Schleife bekannt).


.. _pass-statement:

Pass-Anweisung
--------------

Die ``pass``-Anweisung kann verwendet werden, wenn ein Block
erforderlich ist, aber keine Anweisung passt. Sie tut nichts.

Zum Beispiel::

    if points >= 10:
        "You're doing great!"
    elif points >= 1:
        pass
    else:
        "Things aren't looking so good."

::

    # event.step() ist eine Funktion, die True zurückgibt, solange noch
    # Events ausgeführt werden müssen.

    while event.step():
        pass
