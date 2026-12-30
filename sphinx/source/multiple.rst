Dialog mehrerer Charaktere (Multiple Character Dialogue)
========================================================

Ren'Py unterstützt die gleichzeitige Anzeige von Dialogen mehrerer
Charaktere. Ein Mehrfachdialog wird ausgelöst, indem den Dialogzeilen das
Argument ``multiple`` übergeben wird. Zum Beispiel::

    e "Ren'Py supports displaying multiple lines of dialogue simultaneously." (multiple=2)
    l "About bloody time! I've been waiting for this for years." (multiple=2)

Ausgelöst wird ein Mehrfachdialog, indem einer Dialogzeile das Argument
`multiple` mit der Anzahl der zu kombinierenden Dialogzeilen übergeben wird.
(Bei ``multiple=3`` würden also drei Dialogblöcke zusammengefasst.)

Ein Mehrfachdialog funktioniert, indem der ``say``-Screen mehrmals mit
unterschiedlichen Stilen (Styles) angezeigt wird. Jeder ``say``-Screen ist
für die Anzeige des Dialogs eines einzelnen Charakters zuständig.

Für Mehrfachdialoge gelten einige Einschränkungen:

- Bei der Anzeige von Mehrfachdialogen funktionieren Text-Tags, die den Text
  anhalten – wie ``{p}`` und ``{w}`` –, nicht richtig. Das liegt daran, dass
  jeder Screen nur einmal angezeigt wird, diese Tags aber erfordern, dass
  Screens mehrmals angezeigt werden, um zu funktionieren.

- Der Auto-Forward-Modus funktioniert nur beim letzten Textblock. Das ist in
  den meisten Fällen unproblematisch, kann aber zu Problemen führen, wenn der
  letzte Textblock kürzer als die übrigen ist, da Auto-Forward dann zu früh
  auslösen kann.

- ``extend`` funktioniert nicht. (Es wird nur auf den letzten Textblock
  angewendet.)

Styles
------

Im Allgemeinen funktioniert ein Mehrfachdialog so, dass der ``say``-Screen
mehrfach angezeigt wird und die Styles verschiedener Displayables systematisch
umbenannt werden, um die Blocknummer und die Gesamtzahl der Blöcke
widerzuspiegeln.

Genauer gesagt verwendet ein Mehrfachdialog Styles mit Namen der Form
``block``\ `n`\ ``_multiple``\ `m`\ ``_``\ `stylename`\ , wobei `n` die
Nummer des Blocks (beginnend bei ``1``, nicht ``0``) und `m` die Anzahl der
gleichzeitig angezeigten Dialogblöcke ist.

Im obigen Beispiel erhalten die Fenster (Windows), die zu den jeweiligen
Dialogblöcken gehören, die Namen:

- ``block1_multiple2_say_window``
- ``block2_multiple2_say_window``

Dieses Namensschema wird für den Dialog, den Namen und die Namebox sowie für
das Fenster verwendet. Es ist so ausgelegt, dass Style-Vererbung hier
sinnvoll genutzt werden kann. Für die Fenster-Styles haben wir dann:

``say_window``
    Wird für den Normalfall eines einzelnen Dialogfensters verwendet und kann
    als Basis für alle Dialogfenster dienen.

``multiple2_say_window``
    Kann für Eigenschaften genutzt werden, die beiden Dialogfenstern gemeinsam
    sind – etwa das Ändern des Hintergrunds sowie das Verringern von Margin
    und Padding.

``block1_multiple2_say_window``
    Könnte verwendet werden, um das erste der beiden Dialogfenster zu
    positionieren, zum Beispiel mit ``xalign 0.0`` auf der linken Seite.

``block2_multiple2_say_window``
    Entsprechend kann dies verwendet werden, um das zweite Fenster zu
    positionieren, wobei ``xalign 1.0`` es auf der rechten Seite platziert.

Der Multiple-Say-Screen
-----------------------

Für mehr Kontrolle gibt es den Screen ``multiple_say``. Wenn er existiert,
wird der ``multiple_say``-Screen anstelle des normalen ``say``-Screens
verwendet. Er nimmt ein drittes Argument `multiple` entgegen, das ein Tupel
ist. Die erste Komponente des Tupels ist die Blocknummer und die zweite die
Gesamtzahl der Screens.


NVL-Modus (NVL-Mode)
--------------------

Standardmäßig zeigt der NVL-Modus mehrere Textblöcke übereinander an. Dies
lässt sich anpassen, indem der :ref:`nvl-Screen <nvl-screen>` geändert wird,
dem eine Liste von Objekten mit dem Argument ``multiple`` übergeben wird, die
neu angeordnet und dargestellt werden können.
