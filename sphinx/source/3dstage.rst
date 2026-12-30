.. _3dstage:

3D-Bühne
========

Die 3D-Bühne – benannt nach der Bühne im Theater – ist ein Konzept, mit dem
Displayables im dreidimensionalen Raum positioniert werden können. Ren'Py
rendert die Displayables dann mit korrekter Perspektive und stellt die
z-Dimension zur Verfügung, wodurch Dinge wie Beleuchtung und Tiefenrendering
möglich werden.

Koordinaten
-----------

Das Wichtigste am Koordinatensystem der 3D-Bühne in Ren'Py ist der Bezug zum
2D-System. So werden Displayables in 2D platziert:

.. image:: axes_3d_1.png

In 2D entspricht das Rechteck der Bildschirmgröße; Breite und Höhe des
sichtbaren Bereichs werden über :func:`gui.init` festgelegt (üblicherweise
beim Anlegen eines neuen Spiels).

.. image:: axes_3d_2.png

Die 3D-Bühne erweitert dieses Koordinatensystem um eine neue Achse, die zum
Betrachter hin zeigt: Werte größer als 0 holen ein Bild näher heran (und
machen es größer), Werte kleiner als 0 bewegen es vom Betrachter weg (und
machen es kleiner).

.. image:: axes_3d_3.png

Bei einer Rotation in 3D gelten folgende Richtungen:

- Bei Rotation um Z bewegt sich X in Richtung Y.
- Bei Rotation um X bewegt sich Y in Richtung Z.
- Bei Rotation um Y bewegt sich Z in Richtung X.

Diese Koordinatensysteme bauen auf den gewohnten Ren'Py-Koordinaten auf, sodass
der Wechsel von 2D auf die 3D-Bühne leichtfällt. Beim Importieren von
3D-Modellen können Koordinatentransformationen angewendet werden, damit die
Modellkoordinaten sinnvoll ausgerichtet sind.

Kamera
------

Die anfängliche Positionierung der Kamera wird über die Parameter von
:func:`gui.init` gesteuert. Zunächst berechnet Ren'Py aus `width` und `fov`
den Standard-Abstand `z`. Bei dem Standardwert `fov` von 75 gilt:

- Bei width = 1280 liegt z etwa bei 834
- Bei width = 1920 liegt z etwa bei 1251
- Bei width = 3840 liegt z etwa bei 2502

Der tatsächliche Wert von z liegt knapp unter 1 über den hier genannten Werten.
Die Standard-z-Position lässt sich über die Style-Eigenschaft
:tpref:`perspective` oder die Variable :var:`config.perspective` überschreiben.

Ren'Py wendet automatisch einen Versatz von (`width` / 2, `height` / 2, `z`)
auf die Kamera an und blickt entlang der -Z-Achse.

Der `z`-Abstand ist zugleich der Abstand von der Kamera zu der Ebene, auf der
Pixel am Bildschirm genauso groß sind wie in den Originalbildern (ohne
Fensterskalierung). Erhöht man die z-Position der Kamera, wird alles kleiner;
verringert man sie, wird alles größer.

Schließlich beschreiben :tpref:`perspective` und :var:`config.perspective` die
Near- und Far-Clipping-Ebenen, standardmäßig 100 bzw. 100000. Ist ein Bild
weniger als 100 z-Einheiten von der Kamera entfernt, verschwindet es; ist es
mehr als 100.000 z-Einheiten entfernt, ebenfalls.

.. var:: config.perspective = (100, z, 100000)

    Der Standardwert, wenn :tpref:`perspective` nicht auf ein 3-Tupel gesetzt
    ist. ``z`` hängt wie oben beschrieben von der Spielgröße ab.


Verwendung der 3D-Bühne
-----------------------

Um die 3D-Bühne zu nutzen, aktiviert man sie zuerst für einen Layer über die
``camera``-Anweisung. Ohne Layernamen wird standardmäßig ``master`` verwendet.
Meist sieht das so aus::

    # Aktiviert die 3D-Bühne für den master-Layer.
    camera:
        perspective True

Unter Umständen möchte man zusätzlich eine Standard-Kameraposition angeben
(siehe unten).

Alternativ lässt sich die 3D-Bühne gezielt nur für einen bestimmten Layer
aktivieren::

    # Aktiviert die 3D-Bühne für den background-Layer.
    camera background:
        perspective True

Das Anzeigen von Bildern (Hintergründe und Sprites) funktioniert genauso wie
bei 2D-Koordinaten::

    scene bg washington

    show lucy mad at right

    show eileen happy

Mit Transforms lassen sich diese Displayables jedoch im dreidimensionalen Raum
bewegen::

    scene bg washington:
        xalign 0.5 yalign 1.0 zpos -1000

    show lucy mad:
        xalign 1.0 yalign 1.0 zpos 100

    show eileen happy:
        xalign 0.5 yalign 1.0 zpos 200

Wird eine ATL-Transform angegeben, greift die Standard-Transform nicht mehr,
und :tpref:`xalign` sowie :tpref:`yalign` müssen explizit gesetzt werden, um
das Displayable auf X- und Y-Achse auszurichten. Natürlich lassen sich auch
benannte Transforms einsetzen::

    transform zbg:
        zpos -100

    transform z100:
        zpos 100

    transform z200:
        zpos 200

    scene bg washington at center, zbg

    show lucy mad at right, z100

    show eileen happy at center, z200

Probiert man das aus, entsteht rund um den Hintergrund ein leerer Rand: Durch
das Zurückschieben wird er kleiner und füllt den Bildschirm nicht mehr aus.
Dafür bietet Ren'Py :tpref:`zzoom`. Auf ``True`` gesetzt, skaliert die
Eigenschaft ein Bild um den Faktor, um den es durch ein negatives `zpos`
verkleinert wurde. Das ist vor allem für Hintergründe nützlich::

    transform zbg:
        zpos -100 zzoom True

Auch per ATL lässt sich `zpos` wie `xpos` und `ypos` animieren::

    show eileen happy at center:
        zpos 0
        linear 4.0 zpos 200

Hinweis: `zpos` kann mit Positionen wie ``left`` und ``right`` sowie mit
:propref:`xalign` und :propref:`yalign` unerwartet interagieren. Ren'Py
platziert die Bilder zunächst in einem 3D-Quader und wendet danach die
Perspektive an, wodurch Bildteile aus dem Sichtfeld wandern können.

Über ``camera`` lässt sich auch die Kamera bewegen, zum Beispiel::

    camera:
        perspective True
        xpos 0
        linear 3.0 xpos 500

Dabei sind Hintergrundbilder sinnvoll, die größer als das Fenster sind.

Zeigt `zpos` auf einem Sprite keine Wirkung, fehlt wahrscheinlich die
``perspective``-Angabe in der ``camera``-Transform.

Drehen lässt sich die Kamera mit::

    camera:
        perspective True
        rotate 45

Da sich die Kamera dreht, wirkt die Rotation entgegengesetzt zur Drehung eines
einzelnen Displayables.


Tiefe
-----

Standardmäßig zeigt Ren'Py Bilder in der gewohnten Reihenfolge an, sodass das
zuletzt gezeigte Bild über den anderen liegt. Das kann zu seltsamen Effekten
führen – etwa wenn ein perspektivisch näheres Bild hinter einem entfernteren
erscheint.

Wenn Bilder so in falscher Reihenfolge liegen, kann die GPU über
:tpref:`gl_depth` nach Tiefe sortieren::

    camera:
        perspective True
        gl_depth True

Kleine Rundungsfehler können dazu führen, dass Bilder mit nominell gleicher
Tiefe übereinander flackern oder vertauscht wirken. Das Abflachen (Flatten)
und gemeinsame Anzeigen solcher Bilder kann das lösen.

Matrix-Transforms
-----------------

Über die Transform-Eigenschaft :tpref:`matrixtransform` lässt sich eine Matrix
auf Displayables anwenden, um Bilder im 3D-Raum zu skalieren, zu versetzen und
zu drehen. Sie erwartet ein :func:`Matrix` oder eine TransformMatrix (siehe
unten) und wendet sie auf die Eckpunkte der dargestellten Bilder an.

:tpref:`matrixanchor` erleichtert den Umgang damit. Der Standardwert ist
``(0.5, 0.5)`` und wird nach den üblichen Ren'Py-Anchor-Regeln in einen
Pixelversatz innerhalb des Bildes umgerechnet (Integer oder `absolute` als
Pixel, sonst als Anteil der Bildgröße).

Ren'Py verschiebt das Bild zunächst so, dass der Anchor bei ``(0, 0, 0)``
liegt, wendet die Transform an und verschiebt es um denselben Betrag zurück.
Mit den Standardwerten wirkt die Matrix also auf die Bildmitte.

Beispiel::

    show eileen happy at center:
        matrixtransform RotateMatrix(45, 0, 0)

Das dreht das Bild um die waagerechte Linie durch seine Mitte: Der obere Rand
wandert nach hinten, der untere nach vorn.

Matrizen lassen sich durch Multiplikation verketten; am leichtesten liest man
sie von rechts nach links. Im Beispiel::

    show eileen happy at center:
        matrixtransform RotateMatrix(45, 0, 0) * OffsetMatrix(0, -300, 0)

wird das Bild zuerst um 300 Pixel nach oben verschoben und dann um die
X-Achse gedreht.

Strukturelle Ähnlichkeit
^^^^^^^^^^^^^^^^^^^^^^^^

Bei der Interpolation von :tpref:`matrixtransform` in ATL müssen die
TransformMatrix-Objekte strukturell ähnlich sein – also dieselben Typen in
derselben Multiplikationsreihenfolge.

Beispiel für Drehen, Versetzen und Zurückkehren::

    show eileen happy at center:
        matrixtransform RotateMatrix(0, 0, 0) * OffsetMatrix(0, 0, 0)
        linear 2.0 matrixtransform RotateMatrix(45, 0, 0) * OffsetMatrix(0, -300, 0)
        linear 2.0 matrixtransform RotateMatrix(0, 0, 0) * OffsetMatrix(0, 0, 0)

Die erste Zuweisung von `matrixtransform` wirkt zwar überflüssig, wird aber als
Ausgangsbasis für die erste lineare Interpolation benötigt; ohne sie würde
diese übersprungen.


TransformMatrix
---------------

Matrix-Objekte eignen sich für statische Transformationen, aber weniger für
animierte Übergänge. Zudem ist es praktisch, häufige Matrizen kapseln und
parametrisieren zu können.

TransformMatrix ist eine Basisklasse, von der mehrere Matrix-erzeugende
Klassen erben. Ren'Py ruft Instanzen von TransformMatrix auf und erhält
Matrix-Objekte zurück. Durch die ATL-Integration sind Animationen über
`matrixtransform` gut abgedeckt::

    transform xrotate:
        matrixtransform RotateMatrix(0.0, 0.0, 0.0)
        linear 4.0 matrixtransform RotateMatrix(360.0, 0.0, 0.0)
        repeat

Unterklassen von TransformMatrix sollen ``__call__`` implementieren. Die
Methode erhält:

- Ein altes Objekt als Ausgangspunkt für die Interpolation (beliebige Klasse
  oder `None`, falls keines existiert).
- Einen Wert zwischen 0.0 und 1.0 für den Interpolationspunkt (0.0 = komplett
  altes Objekt, 1.0 = komplett neues Objekt).

Eingebaute TransformMatrix-Unterklassen
-------------------------------------

.. seealso:: :class:`SplineMatrix`, das mit TransformMatrix-Unterklassen zusammenarbeitet.

Die folgende Liste zeigt die in Ren'Py eingebauten TransformMatrix-Unterklassen.

.. include:: inc/transform_matrix


Transform-Eigenschaften
-----------------------

Die folgenden Transform-Eigenschaften werden von der 3D-Bühne verwendet.

.. transform-property:: matrixanchor

    :type: (position, position)
    :default: (0.5, 0.5)

    Legt die Position des Matrix-Anchors relativ zum Bild fest. Floats gelten
    relativ zur Kindgröße, sonst als absolute Pixel.

    Bestimmt den Punkt ``(0, 0, 0)``, auf den `point_to`, `orientation`,
    `xrotate`, `yrotate`, `zrotate` und `matrixtransform` ihre Transformationen
    anwenden.

.. transform-property:: point_to

    :type: (float, float, float), Camera, or None
    :default: None

    Gibt ein Ziel an, auf das ausgerichtet wird. Kamera oder transformiertes
    Displayable drehen sich zu diesem Punkt – auch wenn sich ihre eigene
    Position ändert.

    Bei `None` erfolgt keine Ausrichtung auf ein Ziel.

    Sonst ein 3-Tupel oder eine Instanz von :func:`Camera`. Ein ``(x, y, z)``-
    Tupel bezeichnet den Zielpunkt, eine Camera-Instanz die Kamera selbst.

    Hinweis: `point_to` wird nicht automatisch aktualisiert. Für laufende
    Nachführung schreibt man etwa::

        # Eileen zeigt immer auf die Kamera.
        show eileen happy at center:
            point_to Camera()
            0
            repeat

    .. include:: inc/point_to_camera

.. transform-property:: orientation

    :type: (float, float, float) or None
    :default: None

    Dreht Kamera oder Displayable. Die drei Werte sind X-, Y- und
    Z-Rotation in Grad – bei Displayables in der Reihenfolge X, Y, Z, bei der
    Kamera in der Reihenfolge Z, Y, X.

    Bei Interpolation von `orientation` wird der kürzeste Weg zwischen alter
    und neuer Ausrichtung gewählt.

    Bei `None` erfolgt keine Orientierungsrotation.

.. transform-property:: xrotate

    :type: float or None
    :default: None

    Dreht Kamera oder Displayable um die X-Achse (in Grad). Reihenfolge:
    X, Y, Z für Displayables, Z, Y, X für die Kamera.

    Bei `None` erfolgt keine Rotation um die X-Achse.

.. transform-property:: yrotate

    :type: float or None
    :default: None

    Dreht Kamera oder Displayable um die Y-Achse (in Grad). Reihenfolge:
    X, Y, Z für Displayables, Z, Y, X für die Kamera.

    Bei `None` erfolgt keine Rotation um die Y-Achse.

.. transform-property:: zrotate

    :type: float or None
    :default: None

    Dreht Kamera oder Displayable um die Z-Achse (in Grad). Reihenfolge:
    X, Y, Z für Displayables, Z, Y, X für die Kamera.

    Bei `None` erfolgt keine Rotation um die Z-Achse.

.. transform-property:: matrixtransform

    :type: None or Matrix or TransformMatrix
    :default: None

    Falls nicht `None`, eine Matrix zum Transformieren der Eckpunkte des
    Kind-Displayables (von Bildschirmkoordinaten in Koordinaten des Kinds).

    Interpolation wird nur für TransformMatrix unterstützt, sofern die Werte
    wie oben beschrieben strukturell ähnlich sind.

.. transform-property:: perspective

    :type: True or False or Float or (Float, Float, Float)
    :default: None

    Aktiviert perspektivisches Rendering für eine Transform. Erwartet ein
    Tripel aus Near-Ebene, z-Abstand zur 1:1-Ebene und Far-Ebene.

    Bei einem einzelnen Float stammen Near und Far aus :var:`config.perspective`.
    Bei `True` werden alle drei Werte aus dieser Variable übernommen.

    Ist `perspective` nicht falsch, kehrt sich die Wirkung von :tpref:`xpos`,
    :tpref:`ypos`, :tpref:`zpos` und :tpref:`rotate` um – so, als würde die
    Kamera statt des Kinds positioniert.

    Da die Perspektive auf das Fenster ausgerichtet ist, ist ein Versetzen mit
    :tpref:`xanchor`, :tpref:`yanchor` oder entsprechenden Eigenschaften
    (`anchor`, `align`, `center` usw.) nicht sinnvoll.

.. transform-property:: zpos

    :type: float
    :default: 0

    Versetzt das Kind entlang der Z-Achse. Ist `perspective` falsch, wird der
    Wert direkt genutzt, sonst mit -1 multipliziert.

    Verschwindet das Kind dadurch, wird die Transform vermutlich bei einem
    Displayable eingesetzt, bei dem `zpos` auf False steht.

.. transform-property:: zzoom

    :type: bool
    :default: False

    Ist dies wahr, wird der z-Abstand zur 1:1-Ebene (`zone`) zusammen mit
    `zpos` ermittelt und das Kind auf X- und Y-Achse mit
    (`zone` - `zpos`) / `zone` skaliert.

    Gedacht für Hintergründe mit negativem `zpos`, die sonst zu klein wären:
    Mit `True` erscheinen sie wieder in 1:1-Größe.
