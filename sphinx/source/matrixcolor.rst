Matrixcolor
===========

Ren'Py unterstützt das Umfärben von Bildern über die Transform-Eigenschaft
:tpref:`matrixcolor`. Diese Eigenschaft kann entweder ein :class:`Matrix`- oder
ein ColorMatrix-Objekt aufnehmen.

Vormultiplizierte Alphafarbe (Premultiplied Alpha Color)
---------------------------------------------------------

Wenn ein Bild geladen wird, dekomprimiert Ren'Py es und kopiert es dann auf
die GPU deines Computers oder Mobilgeräts. Im Rahmen dieses Kopiervorgangs wird
jeder der vier Farbkanäle (Rot, Grün, Blau und Alpha – wobei Alpha für die
Deckkraft steht) auf eine Zahl zwischen ``0.0`` und ``1.0`` skaliert. In
diesem System steht ``1.0`` für den vollen Farbwert bzw. volle Deckkraft,
während ``0.0`` das Fehlen der Farbe bzw. vollständige Transparenz bedeutet.

Ren'Py geht jedoch noch einen Schritt weiter. Sobald die Werte skaliert sind,
werden die Rot-, Grün- und Blaukanäle mit dem Alphakanal multipliziert. Das
bedeutet, dass ein deckend weißes Pixel den Wert ``(1.0, 1.0, 1.0, 1.0)``
hat, ein zu 50 % transparentes rotes Pixel den Wert ``(0.5, 0.0, 0.0, 0.5)``
und ein transparentes Pixel den Wert ``(0.0, 0.0, 0.0, 0.0)``.

Vormultipliziertes Alpha erlaubt es Ren'Py, Bilder hoch- und
herunterzuskalieren, ohne dunkle Artefakte zu erzeugen, die bei einer
direkteren Farbdarstellung entstehen. Das Skalieren von Bildern ähnelt dem
Durchschnittsbilden zweier Pixel. Ohne vormultipliziertes Alpha hätten wir
etwa ein vollweißes Pixel und ein transparentes Pixel –
``(1.0, 1.0, 1.0, 1.0)`` bzw. ``(0.0, 0.0, 0.0, 0.0)``. Der Durchschnitt
ergibt ``(0.5, 0.5, 0.5, 0.5)``, was im Straight-Alpha-System ein zu 50 %
deckendes Grau darstellt.

Da ein vollständig transparentes Pixel jedoch eigentlich keine Farbe hat,
sollte es auch nicht die resultierende Farbe beeinflussen – sondern nur die
resultierende Transparenz. Im System mit vormultipliziertem Alpha sind die
Ausgangswerte gleich, und das Ergebnis ebenfalls – nur dass
``(0.5, 0.5, 0.5, 0.5)`` nun vordefiniert als zu 50 % deckendes Weiß gilt.
Indem Farben so gespeichert werden, kann Ren'Py sie korrekt auf dem
Bildschirm zeichnen und vermeidet seltsame Artefakte beim Skalieren.

Mit einer Matrix Farben ändern
------------------------------

Die :class:`Matrix`-Objekte, die zum Ändern von Farben verwendet werden, können
aus 16 Zahlen bestehen, die wiederum in einem 4×4-Raster angeordnet werden
können. Hier ist eine Möglichkeit, jeder Zahl einen Buchstaben zuzuweisen::

    define mymatrix = Matrix([ a, b, c, d,
                               e, f, g, h,
                               i, j, k, l,
                               m, n, o, p, ])

Auch wenn sie hier als Buchstaben dargestellt sind, handelt es sich in
Wirklichkeit um Zahlen – entweder direkt angegeben oder berechnet.

Diese Werte werden auf die Rot- (R), Grün- (G), Blau- (B) und Alphakanäle (A)
der ursprünglichen Farbe angewendet, um eine neue Farbe ``(R', G', B', A')``
zu erzeugen. Die Formeln dafür lauten:

.. code-block:: none

    R' = R * a + G * b + B * c + A * d
    G' = R * e + G * f + B * g + A * h
    B' = R * i + G * j + B * k + A * l
    A' = R * m + G * n + B * o + A * p

Auch wenn das komplex wirken mag, steckt dahinter ein recht einfacher Aufbau:
Die erste Zeile erzeugt den neuen Rotkanal, die zweite den neuen Grünkanal
und so weiter. Wenn wir also eine Matrix erstellen wollten, die aus irgendeinem
Grund Rot und Grün vertauscht, würden wir schreiben::

    transform swap_red_and green:
        matrixcolor Matrix([ 0.0, 1.0, 0.0, 0.0,
                             1.0, 0.0, 0.0, 0.0,
                             0.0, 0.0, 1.0, 0.0,
                             0.0, 0.0, 0.0, 1.0, ])

Auch wenn dies ein einfaches Beispiel ist, lässt sich damit ein Großteil der
Farbtheorie ausdrücken. Matrizen können durch Multiplikation kombiniert
werden; dabei werden die Matrizen von rechts nach links verknüpft.

.. _colormatrix:

ColorMatrix
-----------

Während Matrix-Objekte für statische Farbänderungen geeignet sind, sind sie
für das Animieren von Farbänderungen nicht nützlich. Außerdem ist es
praktisch, häufig benötigte Matrizen so zu kapseln, dass sie parametrisiert
werden können.

``ColorMatrix`` ist eine Basisklasse, die von einer Reihe von
Matrix-erzeugenden Klassen erweitert wird. Instanzen von ``ColorMatrix``
werden von Ren'Py aufgerufen und geben Matrizen zurück. ``ColorMatrix`` ist
gut in ATL integriert und ermöglicht ``matrixcolor``-Animationen. ::

    transform red_blue_tint:
        matrixcolor TintMatrix("#f00")
        linear 3.0 matrixcolor TintMatrix("#00f")
        linear 3.0 matrixcolor TintMatrix("#f00")
        repeat

Die Klasse ``ColorMatrix`` kann beerbt werden, wobei Unterklassen ihre
``__call__``-Methode ersetzen. Diese Methode erhält:

- Ein altes Objekt, von dem aus interpoliert wird. Dieses Objekt kann von
  beliebiger Klasse sein und ``None``, falls kein altes Objekt existiert.
- Einen Wert zwischen ``0.0`` und ``1.0``, der den Interpolationspunkt
  angibt. ``0.0`` entspricht vollständig dem alten Objekt, ``1.0``
  vollständig dem neuen Objekt.

Und sie sollte eine :class:`Matrix` zurückgeben.

Als Beispiel für eine ``ColorMatrix`` folgt hier die Implementierung von
Ren'Pys ``TintMatrix``-Klasse. ::

    class TintMatrix(ColorMatrix):
        def __init__(self, color):

            # Speichert die als Parameter übergebene Farbe.
            self.color = Color(color)

        def __call__(self, other, done):

            if type(other) is not type(self):

                # Wenn keine alte Farbe verwendet wird, können wir r, g, b
                # und a aus self.color entnehmen.
                r, g, b = self.color.rgb
                a = self.color.alpha

            else:

                # Andernfalls müssen wir aus self.color und other.color
                # extrahieren und die Ergebnisse interpolieren.
                oldr, oldg, oldb = other.color.rgb
                olda = other.color.alpha
                r, g, b = self.color.rgb
                a = self.color.alpha

                r = oldr + (r - oldr) * done
                g = oldg + (g - oldg) * done
                b = oldb + (b - oldb) * done
                a = olda + (a - olda) * done

            # Um vormultipliziertes Alpha korrekt zu behandeln, müssen die
            # Farbkanäle mit dem Alphakanal multipliziert werden.
            r *= a
            g *= a
            b *= a

            # Gibt eine Matrix zurück.
            return Matrix([ r, 0, 0, 0,
                            0, g, 0, 0,
                            0, 0, b, 0,
                            0, 0, 0, a ])


Strukturelle Ähnlichkeit (Structural Similarity)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

In ATL erfordert das Interpolieren der Eigenschaft :tpref:`matrixcolor` die
Verwendung von ColorMatrix-Objekten mit struktureller Ähnlichkeit. Das
bedeutet dieselben Typen von ``ColorMatrix``, in derselben Reihenfolge
miteinander multipliziert.

Als Beispiel interpoliert der folgende Code von normal zu einem entsättigten
Blauton und kehrt dann zu normal zurück. ::

    show eileen happy at center:
        matrixcolor TintMatrix("#ffffff") * SaturationMatrix(1.0)
        linear 2.0 matrixcolor TintMatrix("#ccccff") * SaturationMatrix(0.0)
        linear 2.0 matrixcolor TintMatrix("#ffffff") * SaturationMatrix(1.0)

Auch wenn das erste Setzen von ``matrixcolor`` unnötig erscheinen mag, ist es
erforderlich, um eine Basis für die erste lineare Interpolation bereitzustellen.
Ohne sie würde diese Interpolation übersprungen.


Integrierte ColorMatrix-Unterklassen
------------------------------------

Im Folgenden ist die Liste der ``ColorMatrix``-Unterklassen aufgeführt, die in
Ren'Py integriert sind.

.. include:: inc/colormatrix
