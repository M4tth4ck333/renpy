.. _canvas:

Canvas Displayable
==================

Das Canvas-Displayable zeichnet Linien und Formen wie Rechtecke, Kreise,
Kreisbögen, Polygone und Bézierkurven. Alles, was auf ein Canvas gezeichnet
wird, wird Teil eines einzigen Mesh, das Ren'Py in einem einzigen Vorgang
zeichnet. Dadurch wird ein Canvas mit tausenden Formen schnell dargestellt
und bleibt scharf, wenn das Fenster in der Größe geändert oder das Canvas
gezoomt wird. Ein Canvas kann mit flachen oder überblendeten Farben, mit
einer Textur oder mit eigenen Shadern gezeichnet werden. Zum Beispiel::

    init python:

        def gauge(fraction):
            c = Canvas((200, 200))

            # Die Spur und anschließend der gefüllte Teil davon.
            c.circle((100, 100), 80, fill=False, width=12, color="#444")
            c.arc((100, 100), 80, 80, -90, -90 + 360 * fraction, width=12,
                cap=Canvas.ROUND, color="#0c8")

            return c

    screen gauge(fraction):
        add gauge(fraction) align (0.5, 0.5)

Auf ein Canvas wird durch Aufrufen seiner Methoden gezeichnet. Sobald ein
Canvas angezeigt wurde, kann es nicht mehr verändert werden, und der Aufruf
einer Methode, die es verändern würde, löst eine Exception aus. Um das
Gezeichnete zu ändern, erstelle ein neues Canvas oder rufe
:meth:`Canvas.copy` auf und zeichne auf der Kopie. Aufrufe, die auf ein
Canvas zeichnen, werden durch Rollback nicht rückgängig gemacht; ein in
einer Variable gespeichertes Canvas sollte daher vollständig durch die
Anweisung gezeichnet werden, die es erzeugt.

Ein Canvas wird vom modellbasierten Renderer gezeichnet. :doc:`model`
beschreibt die Meshes, Shader und Attribute, die hier erwähnt werden.

.. include:: inc/canvas

Attribute und Farben
--------------------

Jeder Vertex des Mesh eines Canvas besitzt Attribute, die an die Shader
übergeben werden. Jedes Canvas verfügt über das Attribut ``a_color`` – die
Farbe, mit der die Standard-Shader zeichnen. Weitere Attribute lassen sich
deklarieren, indem man dem Canvas Schlüsselwortargumente übergibt, die mit
``a_`` beginnen. Der übergebene Wert ist der Standardwert des Attributs
und bestimmt seinen Typ:

- ``True`` oder ``False`` deklariert ein ``float`` mit ``1.0`` oder ``0.0``.
- Eine Zahl deklariert ein ``float``.
- Eine Sequenz aus 2, 3 oder 4 Zahlen deklariert ein ``vec2``, ``vec3`` oder
  ``vec4``.
- Eine Farbe, angegeben als String wie ``"#f80"`` oder als :class:`Color`,
  deklariert ein ``vec4``.

Es können höchstens 12 Attribute deklariert werden. ``a_color`` kann
deklariert werden, um seinen Standardwert (deckendes Weiß) zu ändern. Ein
Shader, der ein Attribut nutzt, muss es mit dem hier angegebenen Typ
deklarieren.

``color`` ist ein anderer Name für ``a_color``, überall dort, wo ein
Attribut angegeben werden kann; ``color="#f00"`` zeichnet also in Rot. Es
kann immer nur einer der beiden Namen gleichzeitig angegeben werden.

Jede Zeichenmethode nimmt die Attribute als Schlüsselwortargumente entgegen.
Eine Methode, die eine Form zeichnet, nutzt für jedes nicht angegebene
Attribut den Standardwert, während :meth:`Canvas.stamp` ein nicht
angegebenes Attribut so belässt, wie es gezeichnet wurde. Einem
``vec4``-Attribut kann immer eine Farbe übergeben werden, die in
vormultipliziertes Alpha (premultiplied alpha) umgerechnet wird.
Ein als Zahlen angegebenes Attribut wird unverändert verwendet; eine als
Zahlen angegebene Farbe sollte daher bereits vormultipliziert sein.

Die meisten Methoden erlauben es zudem, für ein Attribut eine Sequenz von
Werten zu übergeben – etwa einen Wert für jeden Punkt einer Linie oder
jede Ecke eines Rechtecks –, die dann zwischen diesen Punkten überblendet
werden::

    # Eine Linie, die entlang ihrer Länge ausblendet.
    c.line((0, 50), (200, 50), width=4, color=["#fff", "#fff0"])

Texturkoordinaten
------------------

Das Argument ``tex_coords`` von Canvas, das jede formzeichnende Methode
überschreiben kann, legt fest, wie das Attribut ``a_tex_coord`` jedes
Vertex bestimmt wird:

``Canvas.CANVAS``
    Die Position des Vertex auf dem Canvas, wobei ``(0.0, 0.0)`` die obere
    linke Ecke des Canvas und ``(1.0, 1.0)`` die untere rechte ist. Eine
    mit :meth:`Canvas.texture` hinzugefügte Textur scheint durch alles
    Gezeichnete hindurch, als wären die Formen Löcher in einem Blatt, das
    sie abdeckt. Dies ist der Standard.

``Canvas.SHAPE``
    Die Position des Vertex in der Bounding-Box der Punkte, die dem
    Aufruf zum Zeichnen übergeben wurden, bevor die Transformation des
    Canvas angewendet wird, sodass jede Form die gesamte Textur zeigt. Hat
    die Bounding-Box keine Breite oder Höhe, ist diese Koordinate ``0.0``.

``Canvas.STROKE``
    Bei Linien ist die erste Koordinate die Distanz entlang der Linie in
    virtuellen Pixeln (in jedem Aufruf bei ``0.0`` beginnend) und die
    zweite läuft von ``0.0`` auf der einen Seite der Linie bis ``1.0`` auf
    der anderen. Dadurch kann ein Shader gestrichelte Linien zeichnen oder
    eine Textur entlang einer Linie wiederholen. Gefüllte Formen und
    :meth:`Canvas.triangles` nutzen stattdessen ``Canvas.SHAPE``.

``Canvas.EXPLICIT``
    Die Koordinaten werden vom Aufrufer angegeben. Jeder Punkt, der einer
    formzeichnenden Methode übergeben wird, ist ``(x, y, u, v)`` statt
    ``(x, y)``, und Methoden ohne Punktangabe wie :meth:`Canvas.rect` und
    :meth:`Canvas.circle` nehmen ein Argument ``tex`` entgegen, das die
    Koordinaten der Ecken der Bounding-Box der Form angibt.

Stamps (Stempel)
----------------

:meth:`Canvas.stamp` zeichnet alles, was auf ein anderes Canvas gezeichnet
wurde, an jedem Punkt einer Punkteliste – optional gedreht und optional mit
eigenen Attributwerten an jedem Punkt. Die Formen werden nur einmal
berechnet, weshalb dies der schnellste Weg ist, viele Kopien desselben
Objekts zu zeichnen (z. B. Partikel eines Effekts oder Punkte eines
Diagramms). Das Ergebnis bleibt Teil desselben einzelnen Mesh::

    init python:

        def stars(points, colors):
            star = Canvas((40, 40))
            star.polygon([ (0, -20), (6, -6), (20, 0), (6, 6),
                (0, 20), (-6, 6), (-20, 0), (-6, -6) ])

            c = Canvas((1280, 720))
            c.stamp(star, points, color=colors)

            return c

Das gestempelte Canvas sollte um seinen Ursprung ``(0, 0)`` gezeichnet
werden, der an jedem Punkt platziert wird. Verwendet wird nur, was darauf
gezeichnet wurde. Seine Größe, ``antialias``, ``tolerance``, Texturen und
Shader werden ignoriert; stattdessen gelten die des Ziel-Canvas, wobei die
Formen den Texturkoordinaten-Modus behalten, mit dem sie gezeichnet wurden.
Texte und Displayables, die ihm hinzugefügt wurden, werden nicht gestempelt.
Beide Canvases müssen dieselben Attribute mit denselben Standardwerten
deklarieren, und ein Canvas, auf das selbst gestempelt wurde, kann nicht
gestempelt werden.

Ein Stamp sieht genauso aus wie seine Formen, wenn sie direkt an Ort und
Stelle gezeichnet worden wären, auch wenn eine Kurve aus etwas mehr oder
weniger Linien bestehen kann. Wenn das Ziel-Canvas horizontal und vertikal
unterschiedlich skaliert wurde, müssen die Formen jedes Mal neu berechnet
werden, wenn sich die Drehung von einem Stamp zum nächsten ändert; Stamps
mit derselben Drehung sollten daher in der Liste nebeneinander stehen.

Text und Displayables
---------------------

Ein Canvas zeichnet Formen, keinen Text. Um Gezeichnetes zu beschriften,
fügt :meth:`Canvas.text` Text zum Canvas hinzu und :meth:`Canvas.add`
jedes andere Displayable (z. B. ein Bild). Beide nehmen den Punkt entgegen,
an dem das Element platziert wird; darauf wirkt die aktuelle Transformation
genauso wie auf die Punkte einer Form. So lassen sich dieselben Koordinaten
für Formen und ihre Beschriftungen nutzen::

    init python:

        def chart(values):
            c = Canvas((440, 260))

            c.text("Sales", xalign=0.5, size=18)
            c.text("Units", (12, 130), anchor=(0.5, 0.5), rotate=-90, size=14)

            # Ab hier ist (0, 0) unten links im Diagramm, und y wächst nach oben.
            c.translate(40, 230)
            c.scale(1, -1)

            c.polyline([ (0, 200), (0, 0), (380, 0) ], width=2)

            for i in range(0, 201, 50):
                c.line((-5, i), (0, i), width=2)
                c.text(str(i), (-8, i), anchor=(1.0, 0.5), size=14)

            for i, value in enumerate(values):
                c.rect(20 + 60 * i, 0, 40, value, color="#0c8")
                c.text(str(value), (40 + 60 * i, value + 4), anchor=(0.5, 1.0), size=14)

            return c

Die Transformation verschiebt nur den Punkt. Was hinzugefügt wird, wird von
ihr niemals skaliert, gespiegelt oder gedreht, sodass Text aufrecht und in
seiner eigenen Größe bleibt – wie im Beispiel, obwohl das Canvas gespiegelt
wurde. Das Argument ``rotate`` dreht das Hinzugefügte um seinen Ankerpunkt.

Das Argument ``anchor`` gibt den Punkt des Texts oder Displayables an, der
auf die Position gelegt wird – genau wie die Style-Eigenschaft
:propref:`anchor`. Fehlt ``anchor`` oder die Position, werden stattdessen
die eigenen Positionseigenschaften des Displayables verwendet, wobei es im
Canvas wie in einem :ref:`fixed <sl-fixed>` derselben Größe platziert wird.
Der Titel im Beispiel wird über sein :propref:`xalign` platziert. Text wird
über seine Grundlinie platziert, indem man ihm ein :propref:`yanchor` von
``renpy.BASELINE`` und kein ``anchor`` gibt.

Alles, was einem Canvas hinzugefügt wird, wird entweder über oder unter
allen Formen gezeichnet (gesteuert über das Argument ``below``) und kann
nicht zwischen zwei Formen gezeichnet werden. Hinzugefügte Elemente sind
nicht interaktiv; ein zum Canvas hinzugefügter Button kann also nicht
angeklickt werden. Text wird an der Breite des Canvas umgebrochen.

Die Shader, Uniforms und Texturen eines Canvas zeichnen nur seine Formen.
Diejenigen eines :func:`Transform`, in dem das Canvas angezeigt wird,
wirken auch auf das Hinzugefügte – genau wie auf die Kinder jedes anderen
Displayables. Ein Shader, der ``v_canvas_coverage`` oder ein vom Canvas
deklariertes Attribut nutzt, kann keinen Text oder Bilder zeichnen und muss
daher über :meth:`Canvas.shader` übergeben werden, wenn dem Canvas etwas
hinzugefügt wurde.

Shader und Antialiasing
-----------------------

Ein Canvas ohne zugewiesenen Shader wird mit dem Shader-Teil
``renpy.canvas`` gezeichnet, der jede Form in ihrem ``a_color`` darstellt.
Hat das Canvas eine Textur erhalten, wird zusätzlich der Teil
``renpy.canvas_texture`` genutzt, der die Farbe mit ``tex0`` multipliziert.
Ein Aufruf von :meth:`Canvas.shader` ersetzt beide, wobei jeder von ihnen
namentlich angegeben werden kann.

Die Kanten des Gezeichneten werden geglättet, indem sie von einem schmalen
Rand (Fringe) umgeben werden. Jedes Canvas wird außerdem immer mit dem
Shader-Teil ``renpy.canvas_fringe`` gezeichnet, unabhängig davon, welche
anderen Shader zugewiesen wurden. Dieser Teil verschiebt die Vertices des
Rands so, dass er immer dieselbe Breite in Pixeln hat – egal wie groß das
Canvas gezeichnet wird –, und setzt ``v_canvas_coverage``, ein ``float``,
das über den Rand von ``1.0`` auf ``0.0`` fällt. Es ist außerdem kleiner
als ``1.0`` für Linien, Rechtecke, Kreise, Ellipsen oder gefüllte
Kreisbögen, die schmaler als der Rand sind, sodass sie ausblenden, wenn sie
zu klein zum Erkennen werden. Ein gefülltes Polygon oder eine Bézierkurve
blendet auf diese Weise nicht aus. Der Shader-Teil ``renpy.canvas``
multipliziert die Farbe damit. Ein Shader, der ``renpy.canvas`` ersetzt,
sollte dasselbe mit seiner eigenen vormultiplizierten Farbe tun – im
Fragment-Shader oder in einem Vertex-Shader mit einer Priorität größer als
10 –, sonst macht der Rand alles ein wenig größer::

    init python:

        renpy.register_shader("example.stripes", variables="""
            out float v_canvas_coverage;
            in float a_stripes;
            in vec2 a_tex_coord;
            out float v_stripes;
            out vec2 v_tex_coord;
        """, vertex_300="""
            v_stripes = a_stripes;
            v_tex_coord = a_tex_coord;
        """, fragment_300="""
            float stripe = step(0.5, fract(v_tex_coord.x * v_stripes));
            fragment_color = vec4(stripe, stripe, stripe, 1.0) * v_canvas_coverage;
        """)

        def striped():
            c = Canvas((300, 100), tex_coords=Canvas.SHAPE, a_stripes=4.0)
            c.shader("example.stripes")
            c.rect(0, 0, 140, 100, radius=20)
            c.rect(160, 0, 140, 100, radius=20, a_stripes=8.0)
            return c

Das Argument ``antialias`` ist die Breite des Rands in Pixeln des Fensters,
in dem das Spiel gezeichnet wird, bzw. der Textur, wenn das Canvas in eine
Textur gezeichnet wird. Der Rand behält diese Breite bei, wenn sich die
Fenstergröße ändert und wenn ein :func:`Transform` das Canvas zoomt, sodass
ein hineingezoomtes Canvas scharfe Kanten behält. Dafür gibt es einige
Einschränkungen:

- Wird ein Canvas horizontal und vertikal unterschiedlich gedehnt oder
  perspektivisch dargestellt, ist der Rand nur ungefähr so breit und an
  manchen Kanten breiter als an anderen.
- Eine Linie mit flachen oder eckigen Enden, die kürzer als ``antialias``
  Canvas-Einheiten ist, hat beim Hineinzoomen weichere Kanten als sie
  sollte und wirkt blass, wenn sie zudem dünner ist. Zeichne längere
  Linien oder nutze runde Enden für Dinge, die gezoomt werden.
- Wo ein :tpref:`crop` oder ein Viewport eine Form abschneidet, kann der
  Schnitt bis zur Breite des Rands auf beiden Seiten von der eigentlichen
  Position abweichen. Bei Ecken spitzer als etwa 30 Grad (z. B. der Spitze
  eines schmalen Tortendiagramm-Stücks oder der Innenseite einer Linie, die
  zurückläuft) kann er sogar mehrere Pixel daneben liegen.
- Wird ein Canvas deutlich kleiner als seine Größe gezeichnet, können
  abgerundete Ecken unter einem Pixel bei nicht deckenden Farben etwas zu
  dunkel dargestellt werden.

Der Shader-Teil ``renpy.canvas_fringe`` kann nicht von einem Canvas
entfernt werden, und das von ihm genutzte Uniform ``u_canvas_antialias``
kann nicht über :meth:`Canvas.uniform` gesetzt werden. Ein Transform, das
diesen Teil von einem enthaltenen Canvas entfernt, führt zu falschen
Kantenbreiten des Canvas.

Grenzen (Limits)
----------------

- Ein Canvas ohne deklarierte Attribute kann etwa 6.700.000 Dreiecke und
  13.400.000 Vertices enthalten. Jede Komponente eines deklarierten
  Attributs senkt beide Grenzen – bis auf etwa 1.150.000 Dreiecke und
  2.300.000 Vertices bei einem Canvas mit zwölf ``vec4``-Attributen. Ein
  Aufruf, der eine der Grenzen überschreiten würde, löst eine Exception
  aus und zeichnet nichts.
- Koordinaten, Größen und Attributwerte müssen endlich sein und dürfen im
  Betrag höchstens ``1e9`` betragen.
- :meth:`Canvas.push` kann bis zu 64 Transformationen gleichzeitig
  speichern.
- Die Kanten eines gefüllten Polygons oder einer Bézierkurve dürfen sich
  nicht überschneiden. Tun sie es doch, wird zwar etwas gezeichnet, aber
  nicht die gewünschte Form. Die Zeit zum Füllen wächst mit der Anzahl der
  Punkte schnell an; Formen mit tausenden Punkten sollten daher in Stücken
  oder mit :meth:`Canvas.triangles` gezeichnet werden.
- ``tolerance`` ist ein Zielwert. Jede Kurve wird mit einer begrenzten
  Anzahl an Linien gezeichnet, sodass eine sehr große Kurve weiter von
  ihrer wahren Form abweichen kann.
