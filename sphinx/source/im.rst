:orphan:

Image-Manipulatoren (Image Manipulators)
========================================

Ein Image-Manipulator ist ein Displayable, das ein Bild oder einen
anderen Image-Manipulator entgegennimmt und es entweder lädt oder eine
Operation darauf ausführt. Image-Manipulatoren können ausschließlich
Bilder oder andere Image-Manipulatoren als Eingabe verarbeiten.

Ein Image-Manipulator kann überall dort eingesetzt werden, wo ein
Displayable erwartet wird, aber nicht umgekehrt. Ein :func:`Image` ist
eine Art Image-Manipulator und kann daher überall dort verwendet
werden, wo ein Image-Manipulator erforderlich ist.

.. warning::

    Die Verwendung von Image-Manipulatoren ist historisch. Mehrere in
    der Vergangenheit dokumentierte Image-Manipulatoren sollten nicht
    mehr genutzt werden, da sie grundlegende Probleme aufweisen; im
    Allgemeinen bietet das :func:`Transform`-Displayable (außer für
    :func:`im.Data`) ähnliche Funktionen und behebt diese Probleme.

.. include:: inc/im_im

im.MatrixColor
--------------

.. warning::

    Der Image-Manipulator ``im.MatrixColor`` wurde durch Transforms
    und ATL-Transforms mit der Eigenschaft ``matrixcolor`` ersetzt. Für
    jeden ``im.matrix``-Generator gibt es nun eine entsprechende
    ``Matrix``-Entsprechung, die in der
    :doc:`Matrixcolor-Dokumentation <matrixcolor>` zu finden ist.

Der Image-Manipulator ``im.MatrixColor`` nutzt eine Matrix, um zu
steuern, wie die Farben eines Bildes transformiert werden. Die
verwendete Matrix kann ein ``im.matrix``-Objekt sein, das eine
5×5-Matrix in einem Objekt mit Unterstützung für Matrixmultiplikation
kodiert und von einer Reihe von Funktionen zurückgegeben wird.
``im.matrix``-Objekte lassen sich miteinander multiplizieren, um ein
zweites Objekt zu erhalten, das beide Operationen ausführt. Zum
Beispiel::

    image city blue = im.MatrixColor(
        "city.jpg",
        im.matrix.desaturate() * im.matrix.tint(0.9, 0.9, 1.0))

entsättigt das Bild zuerst und färbt es anschließend blau ein. Wird das
Zwischenbild nicht benötigt, ist die Multiplikation von Matrizen
sowohl zeitlich als auch im Hinblick auf den Bild-Cache deutlich
effizienter als zwei verschachtelte ``im.MatrixColor``-Aufrufe.

.. warning::

    Die neuen ``Matrix``-Objekte multiplizieren in der umgekehrten
    Reihenfolge wie die von ``im.MatrixColor``. Steht ``X`` für die
    ``Matrix`` zu ``im.MatrixColor.x``, entspricht ``C*B*A`` dem
    Ausdruck ``im.a*im.b*im.c``.

.. include:: inc/im_matrixcolor
.. include:: inc/im_matrix
