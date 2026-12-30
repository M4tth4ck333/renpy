.. _model:

Modellbasiertes Rendering (Model-Based Rendering)
=================================================

Während Ren'Py in erster Linie mit zweidimensionalen rechteckigen Bildern
verwendet wird, wie sie in Visual Novels üblich sind, besitzt es unter der
Haube einen modellbasierten Renderer, der Funktionen moderner GPUs nutzt.
Das ermöglicht eine Reihe visueller Effekte, die sonst nicht möglich wären.

Als Warnung vorweg: Dies ist eine der fortgeschrittensten Funktionen in
Ren'Py. In vielen Fällen ist es nicht notwendig zu verstehen, wie das
modellbasierte Rendering im Hintergrund funktioniert – Funktionen wie
:tpref:`matrixcolor` und Live2D-Unterstützung lassen sich nutzen, ohne das
modellbasierte Rendering zu verstehen, und weitere solche Funktionen werden
hinzukommen. Diese Dokumentation richtet sich an sehr fortgeschrittene
Ersteller sowie an Entwickler, die Ren'Py selbst erweitern möchten.

Modellbasiertes Rendering gehört zu den fortgeschrittensten Funktionen in
Ren'Py, und diese Dokumentation kann schwer verständlich sein, ohne zuvor
einen Blick in das OpenGL-, OpenGL-ES-, GLSL- und GLSL-ES-Handbuch zu
werfen. Da Teile der Modelle zudem direkt an die GPU-Treiber übergeben
werden – die unter Umständen fehlerhafte Eingaben akzeptieren –, ist es
wichtig, auf mehreren Hardwaretypen zu testen.


Modelle, Renders und Zeichenoperationen
---------------------------------------

Das grundlegende Element, das Ren'Py auf den Bildschirm zeichnet, ist ein
Modell (Model). Ein Modell besteht aus den folgenden Teilen:

- Einem Mesh aus einem oder mehreren Dreiecken. Ein Dreieck besteht aus drei
  Eckpunkten (Vertices), von denen jeder eine Position im zwei- oder
  dreidimensionalen Raum enthält und zusätzliche Informationen – meist
  Texturkoordinaten – enthalten kann.

- Null oder mehr Texturen, wobei die genau zulässige Anzahl durch die GPUs
  begrenzt ist, auf denen dein Spiel laufen kann. Alle GPUs sollten
  mindestens drei Texturen pro Modell unterstützen. Eine Textur ist ein
  Rechteck mit Bilddaten, die auf die GPU geladen wurden – entweder direkt
  oder über eine Render-to-Texture-Operation.

- Einer Liste von Shader-Teilnamen (Shader-Part-Namen). Ren'Py nutzt diese
  Shader-Teile, um Shader zu erzeugen – also Programme, die auf der GPU
  ausgeführt werden, um das Modell zu rendern. Shader-Teilnamen können mit
  einem ``-`` vorangestellt werden, um die Verwendung dieses Shader-Teils zu
  verhindern.

- Uniform-Werten. Ein Uniform ist eine Zusatzinformation, die im gesamten
  Modell gleich bleibt. Wenn ein Modell beispielsweise eine Volltonfarbe
  darstellt, ist die Farbe ein Uniform.

- GL-Eigenschaften (GL Properties). GL-Eigenschaften sind Flags, die das
  Rendern weiter steuern, etwa Minification-/Magnification-Modi und die
  Farbmaske.

Da Ren'Py normalerweise mehr als ein Element auf den Bildschirm zeichnet,
erstellt es einen Baum aus :class:`Render`-Objekten. Diese Render-Objekte
können Modelle oder andere Renders als Kindelemente haben. (Ein Render-Objekt
kann auch in ein Modell umgewandelt werden, wie unten beschrieben.) Ein
Render enthält:

- Eine Liste von Kindelementen, einschließlich eines zweidimensionalen
  Offsets, das auf jedes Kindelement angewendet wird.

- Eine :class:`Matrix`, die beschreibt, wie die Kindelemente im
  dreidimensionalen Raum transformiert werden.

- Listen von Shader-Teilnamen, Uniforms und GL-Eigenschaften, die beim
  Zeichnen auf die Modelle angewendet werden.

- Flags, die festlegen, ob das Clipping-Polygon im Drawable-Raum
  aktualisiert werden soll.

Ren'Py zeichnet den Bildschirm, indem es eine Tiefensuche (Depth-First-Walk)
durch den Baum aus Renders durchführt, bis ein Modell erreicht wird. Während
dieses Durchlaufs aktualisiert Ren'Py eine Matrix, die die Position des
Modells transformiert, ein Clipping-Polygon sowie Listen von Shader-Teilen,
Uniforms und GL-Eigenschaften. Wird bei diesem Durchlauf ein Modell erreicht,
wird das passende Shader-Programm auf der GPU aktiviert, alle Informationen
werden übertragen und eine Zeichenoperation ausgeführt.


Wo Modelle erstellt werden
---------------------------

Ren'Py erstellt Modelle im Rahmen seines normalen Betriebs automatisch. Der
Hauptgrund zu verstehen, wo Modelle erstellt werden, ist, dass Modelle
Zeichenoperationen entsprechen und damit die Einheiten sind, auf die Shader
angewendet werden.

Bilder und Bildmanipulatoren (Images and Image Manipulators)
    Diese erstellen ein Modell mit einem Mesh aus zwei Dreiecken, das das
    Rechteck des Bildes abdeckt. Das Mesh enthält Texturkoordinaten. Das
    Modell verwendet den Shader ``"renpy.texture"``.

:func:`Solid`
    Das Solid-Displayable erstellt ein Mesh aus zwei Dreiecken ohne
    Texturkoordinaten. Das Modell verwendet den Shader ``"renpy.solid"``,
    wobei die Farbe im Uniform ``u_renpy_solid_color`` abgelegt wird.

:func:`Dissolve`, :func:`ImageDissolve`, :func:`AlphaDissolve`, :func:`Pixellate`, :func:`AlphaMask`, :func:`Flatten`
    Jede dieser Transformationen und Displayables erstellt ein Modell mit
    Mesh, Shadern und Uniforms, wie es für ihren Zweck benötigt wird.

Live2D
    Live2D-Displayables können beim Rendern mehrere Modelle erstellen – in
    der Regel ein Modell pro Ebene.

:func:`Transform` und ATL
    Ein Transform erstellt ein Modell, falls :tpref:`mesh` ``True`` ist oder
    :tpref:`blur` verwendet wird. In diesem Fall werden die Kindelemente des
    Transforms in Texturen gerendert, wobei das Mesh der ersten Textur als
    Mesh des Modells verwendet wird.

    Nicht jedes Transform erstellt ein Modell. Manche Transforms fügen einem
    Render lediglich Shader und Uniforms hinzu (etwa Transforms, die
    :tpref:`blur` oder :tpref:`alpha` nutzen). Andere beeinflussen nur die
    Geometrie.

:class:`Render`
    Ein Transform erstellt ein Modell, falls sein ``mesh``-Attribut ``True``
    ist. In diesem Fall werden die Kindelemente des Renders in Texturen
    gerendert, wobei das Mesh der ersten Textur als Mesh des Modells
    verwendet wird.

Es ist zu erwarten, dass Ren'Py künftig weitere Möglichkeiten zur Erstellung
von Modellen hinzufügt.

Shader-Programm-Generierung
---------------------------

Ren'Py generiert ein Shader-Programm, indem es zuerst eine Liste von
Shader-Teilnamen zusammenstellt. Diese Liste besteht aus
``"renpy.geometry"``, der Liste der Shader-Teile aus den Renders und der
Liste der Shader-Teile aus dem gezeichneten Modell.

Die Shader-Teile werden anschließend dedupliziert – mit Ausnahme von
:ref:`wiederholbaren Shader-Teilen <repeatable-shader-parts>`, die für jedes
Render oder Modell, das sie aufführt, einmal erhalten bleiben. Beginnt ein
Shader-Teil mit ``"-"``, wird er aus der Liste entfernt – ebenso wie jede
Kopie dieses Teils ohne führendes ``"-"``. (``"-renpy.geometry"`` entfernt
also sich selbst und ``"renpy.geometry"``.)

Ren'Py nimmt dann die Liste der Shader-Teile und ruft Listen von Variablen,
Funktionen, Vertex-Shader-Teilen und Fragment-Shader-Teilen ab. Daraus wird
wiederum der Quellcode für die Shader generiert, wobei die Teile der Vertex-
und Fragment-Shader in aufsteigender Prioritätsreihenfolge (niedrige Zahl vor
hoher Zahl) eingefügt werden. Die ``_first``- und ``_last``-Teile
wiederholbarer Shader-Teile werden vor bzw. nach all diesen eingefügt – in
der Reihenfolge, in der die Transforms verschachtelt sind.

Das bedeutet, dass jede Variable, die von einem der Shader erzeugt wird, für
jedes andere Fragment jedes anderen Shaders in der Liste der Shader-Teile
zugänglich ist. Es gibt keinen Geltungsbereich (Scope) wie bei
Python-Funktionen, der vor gegenseitiger Beeinflussung zwischen Shadern
schützt.

Ren'Py führt in ``game/cache/shaders.txt`` einen Cache aller jemals
verwendeten Kombinationen von Shader-Teilen und lädt diese beim Start. Bei
größeren Änderungen an der Shader-Nutzung sollte diese Datei bearbeitet oder
gelöscht werden, damit sie mit gültigen Daten neu erstellt werden kann.

Auf Systemen, die OpenGL-Programmb binaries unterstützen, kann Ren'Py für jede
Kombination auch das gelinkte Programm cachen. Dieser Cache ist spezifisch
für den Grafiktreiber; ändern sich Shader-Teile oder die GLSL-Version oder
lehnt der Treiber ein gecachtes Programm ab, kompiliert Ren'Py den Shader
automatisch neu aus dem Quellcode und ersetzt das gecachte Programm.

Wenn :var:`config.predict_shaders` wahr ist, werden Shader-Kombinationen,
die durch vorhergesagte Displayables offengelegt werden, während der
aufwendigen Idle-Vorhersage kompiliert.

Dynamische Systeme, die die von ihnen verwendete Shader-Kombination kennen,
können sie mit :func:`renpy.start_predict_shader` registrieren und mit
:func:`renpy.stop_predict_shader` wieder entfernen.


.. _custom-shaders:

Einen benutzerdefinierten Shader erstellen
------------------------------------------

Neue Shader-Teile lassen sich durch Aufruf der Funktion
``renpy.register_shader`` und Bereitstellen von Teilen von GLSL-Shadern
erstellen.

Im Allgemeinen sollten Shader-Teile die Form ``"namespace.part"`` haben, etwa
``"mygame.recolor"`` oder ``"mylibrary.warp"``. Namen, die mit ``"renpy."``
oder ``"live2d."`` beginnen, sind für Ren'Py reserviert – ebenso Namen, die
mit ``_`` beginnen.

.. include:: inc/register_shader

Ren'Py unterstützt nur die folgenden Variablentypen:

- ``float`` (ein Python-Float)
- ``vec2`` (ein Tupel aus 2 Floats)
- ``vec3`` (ein Tupel aus 3 Floats)
- ``vec4`` (ein Tupel aus 4 Floats)
- ``int`` (ein Python-Integer)
- ``ivec2`` (ein Tupel aus 2 Integers)
- ``ivec3`` (ein Tupel aus 3 Integers)
- ``ivec4`` (ein Tupel aus 4 Integers)
- ``bool`` (ein Python-Boolean)
- ``bvec2`` (ein Tupel aus 2 Booleans)
- ``bvec3`` (ein Tupel aus 3 Booleans)
- ``bvec4`` (ein Tupel aus 4 Booleans)
- ``type[n]`` (ein Array aus ``[n]`` Elementen des Typs ``[type]`` aus den oben genannten Typen; zum Beispiel wäre ``int[5]`` ein Array aus 5 Integers)
- ``mat2`` (eine :class:`Matrix`)
- ``mat3`` (eine :class:`Matrix`)
- ``mat4`` (eine :class:`Matrix`)
- ``sampler2D`` (ein Displayable – einschließlich Zeichenketten, die Displayables angeben – oder ein Render)

Uniform-Variablen sollten mit ``u_`` beginnen, Attribute mit ``a_`` und
Varying-Variablen mit ``v_``. Namen, die mit ``u_renpy_``, ``a_renpy`` und
``v_renpy`` beginnen, sind reserviert – ebenso die unten aufgeführten
Standardvariablen.

Als grobe Orientierung für Prioritätsstufen gilt: Priorität ``100`` richtet
die Geometrie ein, Priorität ``200`` bestimmt die anfängliche Fragmentfarbe
(``fragment_color`` bzw. ``gl_FragColor``, wenn ``glsl=100`` verwendet wird),
und höhere Prioritäten können Effekte anwenden, um diese Farbe zu verändern.

Hier ist ein Beispiel für einen benutzerdefinierten Shader-Teil, der einen
Verlauf über jedes Modell anwendet, zu dessen Rendern er genutzt wird::

    init python:

        renpy.register_shader("example.gradient", variables="""
            uniform vec4 u_gradient_left;
            uniform vec4 u_gradient_right;
            uniform vec2 u_model_size;
            out float v_gradient_done;
            in vec4 a_position;
        """, vertex_300="""
            v_gradient_done = a_position.x / u_model_size.x;
        """, fragment_300="""
            float gradient_done = v_gradient_done;
            fragment_color *= mix(u_gradient_left, u_gradient_right, gradient_done);
        """)

Der benutzerdefinierte Shader kann dann über ein Transform angewendet
werden::

    transform gradient:
        shader "example.gradient"
        u_gradient_left (1.0, 0.0, 0.0, 1.0)
        u_gradient_right (0.0, 0.0, 1.0, 1.0)

    show eileen happy at gradient

Wie bereits erwähnt, ist die Variable ``gradient_done`` aus dem Shader
``example.gradient`` für alle anderen Shader aus derselben Liste zugänglich.
Das kann bei optionalen Teilen innerhalb eines Shader-Systems nützlich sein,
kann bei zwei unabhängigen Shadern aber auch zu Namenskollisionen führen.

.. _glsl-version:

**GLSL-Version.**
Shader-Teile werden in einer von zwei Versionen geschrieben: Auf dieser Seite
wird GLSL ES 3.00 beschrieben.

In GLSL ES 3.00 werden Variablen mit ``uniform`` deklariert, mit ``in`` für
einen Wert aus dem Mesh und mit ``out`` für einen Wert, den der Vertex-Shader
an den Fragment-Shader weitergibt. Texturen werden mit ``texture`` abgetastet,
und ein Fragment-Shader schreibt seine Farbe nach ``fragment_color``.

.. var:: config.glsl_version = 300

    Die Version, die von Shader-Teilen verwendet wird, die ``glsl`` nicht an
    :func:`renpy.register_shader` übergeben. Dies ist in neuen Spielen
    standardmäßig ``300`` und in Spielen, die Kompatibilität zu Ren'Py 8.5
    oder älter deklarieren, ``100``.

Ein einzelner Teil kann dies überschreiben, indem er ``glsl`` an
:func:`renpy.register_shader` übergibt.

Wenn :var:`config.glsl_version` ``300`` ist, wird ein Teil, der ``glsl``
nicht übergibt, aber ein Konstrukt verwendet, das nur in GLSL ES 1.00
existiert (``attribute``, ``varying``, ``gl_FragColor``, ``texture2D`` usw.),
als in GLSL ES 1.00 geschrieben behandelt, und ein Hinweis wird in
``log.txt`` geschrieben. Die Übergabe von ``glsl=100`` macht dies explizit
und unterdrückt den Hinweis. Ein Teil, der ``glsl`` nicht übergibt und ein
Konstrukt verwendet, das erst in einer neueren Version als der durch
:var:`config.glsl_version` gewählten verfügbar ist, löst eine Ausnahme aus.

Ren'Py übersetzt zwischen beiden Versionen, sodass in einer der beiden
Versionen geschriebene Teile im selben Shader kombiniert werden können; eine
Variable, die von zwei Teilen in verschiedenen Versionen deklariert wird, gilt
als dieselbe Variable. GLSL ES 3.00 wird bevorzugt und für neue Shader-Teile
empfohlen.

Ren'Py gibt Shader auf Mobilgeräten und im Web als GLSL ES 3.00 aus, wo ein
OpenGL-ES-3.0-Kontext erforderlich ist. Auf dem Desktop gibt es GLSL 3.30 aus,
sofern ein OpenGL-3.3-Kontext verfügbar ist, und GLSL 1.20, falls nicht
(z. B. macOS).

Ren'Py deklariert Variablen mit ``highp``-Genauigkeit, was Gleitkommazahlen
im Bereich von 2\ :sup:`-62` bis 2\ :sup:`62` unterstützt. Gleitkommazahlen
ungleich null sollten einen Betrag zwischen 2\ :sup:`-62` und 2\ :sup:`62`
haben. Integer sind in GLSL ES 3.00 32 Bit breit, während GLSL 1.20 nur
16 Bit Integer-Genauigkeit garantiert. Reale Hardware unterstützt oft einen
größeren Bereich, garantiert ist dies jedoch nicht.

Es gibt eine Variable, die beim Debuggen benutzerdefinierter Shader helfen
kann:

.. var:: config.log_gl_shaders = False

    Falls wahr, wird der Quellcode der GLSL-Shader-Programme beim Start in
    ``log.txt`` geschrieben.


.. _shader-local-variables:

Shader-Teil-lokale Variablen
----------------------------

Variablen können als shader-lokal deklariert werden, indem eines der Präfixe
``u__``, ``a__``, ``v__`` oder ``l__`` verwendet wird. Dabei werden die
doppelten Unterstriche durch den Shader-Namen ersetzt, in dem alle Punkte
durch Unterstriche ersetzt wurden. Ist der Shader-Name beispielsweise
``example.gradient``, wird das Präfix ``u__`` durch
``u_example_gradient_`` ersetzt.

Dies wird hauptsächlich bei :doc:`Text-Shadern <textshaders>` verwendet, wo
die meisten Uniforms shader-lokal sind. Außerdem sollten lokale Variablen
innerhalb des Shaders mit ``l__`` deklariert werden.


.. _repeatable-shader-parts:

Wiederholbare Shader-Teile (Repeatable Shader Parts)
----------------------------------------------------

Normalerweise läuft ein Shader-Teil höchstens einmal, wenn ein Modell
gezeichnet wird. Wenn verschachtelte Transforms denselben Shader-Teil
aufführen, wird der Effekt nur einmal angewendet – mit den Uniforms, die das
innerste Transform gesetzt hat.

Die Übergabe von ``local`` an :func:`renpy.register_shader` macht einen
Shader-Teil wiederholbar. Ein wiederholbarer Shader-Teil läuft einmal für
jedes verschachtelte Transform, das ihn aufführt, und jede dieser Instanzen
hat ihren eigenen Wert für die in ``local`` genannten Uniforms. Alle
Instanzen laufen in einer einzigen Zeichenoperation; das ist daher schneller,
als :tpref:`mesh` zu nutzen, um jeden Effekt einzeln anzuwenden. Zum
Beispiel::

    init python:

        renpy.register_shader("example.tint", local=["u_tint"], variables="""
            uniform vec4 u_tint;
        """, fragment_300="""
            fragment_color *= u_tint;
        """, default_u_tint=(1.0, 1.0, 1.0, 1.0))

    transform tint(c):
        shader "example.tint"
        u_tint c

    show eileen happy at tint((1.0, 0.5, 0.5, 1.0)), tint((0.5, 1.0, 0.5, 1.0))

**Uniforms.** Ein lokales Uniform wird an die Instanz übergeben, die durch das
Transform erzeugt wurde, das es setzt – das Transform muss den Shader-Teil
also ebenfalls aufführen. Tut es dies nicht, ist das Uniform ein gewöhnliches,
das keine Instanz verwendet. Eine Instanz, der kein Wert gegeben wurde,
verwendet den Standardwert aus ``default_`` plus dem Namen des Uniforms, und
es ist ein Fehler, falls keiner existiert. Sie verwendet niemals den Wert, der
einer anderen Instanz gegeben wurde.

Uniforms, die nicht in ``local`` stehen – einschließlich solcher, die mit
``u__`` beginnen –, werden von allen Instanzen geteilt, wobei der Wert des
innersten Transforms verwendet wird. Attribute werden immer geteilt.
``local`` kann eine leere Liste sein, falls der Shader-Teil ohne lokale
Uniforms wiederholt werden soll.

Wird ein Uniform mit einer Operation verwendet, wie ``u_color__premul`` oder
``u_mask__res``, sollte ``local`` den Namen ohne Operation enthalten, also
``u_color`` oder ``u_mask``. Die Eigenschaften ``gl_texture_wrap_`` und
``gl_texture_scaling_`` eines lokalen Samplers werden von allen Instanzen
geteilt.

**Andere Namen.** Namen, die mit ``v__`` und ``l__`` beginnen, sind in jeder
Instanz getrennt. Andere Varyings, GLSL-Variablen und Funktionen sollten in
``local`` aufgeführt werden, falls jede Instanz eigene benötigt. Eine
GLSL-Variable, die in einem wiederholbaren Shader-Teil deklariert wird, muss
getrennt sein, da sie sonst mehrfach deklariert würde.

``vertex_functions`` und ``fragment_functions`` werden einmal eingefügt,
falls sie keine lokalen Namen verwenden, und sonst einmal für jede Instanz. Im
zweiten Fall müssen alle Funktionen in der Zeichenkette Namen haben, die mit
``l__`` beginnen oder in ``local`` aufgeführt sind.

**Reihenfolge.** Text mit einer Priorität, wie ``fragment_300``, läuft vom
innersten Transform zum äußersten. Wie bei anderen Shader-Teilen kommen
Prioritäten zuerst, sodass ``fragment_300`` jeder Instanz vor
``fragment_400`` einer beliebigen Instanz läuft. Verschiedene Shader-Teile
mit derselben Priorität laufen in der Reihenfolge ihrer Namen, unabhängig
davon, wie die Transforms verschachtelt sind.

Um einen Effekt jeweils ein Transform pro Schritt auszuführen, kann ein
wiederholbarer Shader-Teil seinen Text anstelle einer Priorität als
``vertex_first``, ``fragment_first``, ``vertex_last`` oder
``fragment_last`` angeben. Die ``_first``- und ``_last``-Texte laufen in
umgekehrter Reihenfolge:

- ``_first``-Text läuft vor allem Text mit Priorität, vom äußersten Transform
  zum innersten.
- ``_last``-Text läuft nach allem Text mit Priorität, vom innersten Transform
  zum äußersten.

Wenn beispielsweise ``a``, ``b`` und ``c`` Transforms sind, die Shader-Teile
mit ``_first``- und ``_last``-Text aufführen, und
``a(b(c("eileen happy")))`` angezeigt wird, laufen die Shader wie folgt:

#. Den ``_first``-Text von ``a``, dann ``b``, dann ``c``.
#. Den Text mit Priorität, in Prioritätsreihenfolge.
#. Den ``_last``-Text von ``c``, dann ``b``, dann ``a``.

Das folgt der Verschachtelung der Transforms – egal, ob sie denselben
Shader-Teil oder verschiedene aufführen. Der ``_last``-Text jedes Transforms
läuft vor dem des Transforms außerhalb davon; dort steht deshalb meist ein
Effekt, der Position oder Farbe ändert. Der ``_first``-Text läuft, bevor
Ren'Py ``gl_Position`` und ``fragment_color`` setzt, und sollte daher nur
Variablen vorbereiten, die späterer Text nutzt.

Dieser Shader-Teil dunkelt die Farbe einmal für jedes Transform ab, das ihn
aufführt – mit dem jeweiligen ``u_amount`` des Transforms::

    init python:

        renpy.register_shader("example.fade", local=["u_amount"], variables="""
            uniform float u_amount;
        """, fragment_last="""
            fragment_color = mix(fragment_color, vec4(0.0, 0.0, 0.0, 1.0), u_amount);
        """, default_u_amount=0.0)

Führt ein Transform mehr als einen dieser Shader-Teile auf, werden sie so
behandelt, als wären sie in der angegebenen Reihenfolge verschachtelt, wobei
der erste am weitesten außen liegt. Ein Shader-Teil muss ``local`` erhalten
haben, um ``_first`` oder ``_last`` zu nutzen.

**Limits.** Ein Transform, das einen Shader-Teil mehrmals aufführt, erzeugt
nur eine Instanz. Das Aufführen des Namens mit führendem ``"-"`` entfernt
jede Instanz. Etwas, das in eine Textur gerendert wird – etwa durch
:tpref:`mesh`, :tpref:`blur` oder :func:`Flatten` –, wird eigenständig
gezeichnet und teilt sich daher keine Instanzen mit den Transforms, die es
enthalten. Es gibt kein Limit für die Anzahl der Instanzen, aber viele davon
können die Anzahl der von der GPU unterstützten Uniforms oder Texturen
überschreiten.

Wenn ein Transform ein anderes ersetzt, erbt es die Werte lokaler Uniforms
genauso wie andere Transform-Eigenschaften.

Die Namen von Uniforms sollten nicht ``_LOCAL_`` enthalten, da dies für
Ren'Py reserviert ist.


Transforms und modellbasiertes Rendering
----------------------------------------

Modellbasiertes Rendering fügt ATL und :func:`Transform` die folgenden
Eigenschaften hinzu:

.. transform-property:: mesh

    :type: None or True or tuple
    :default: None

    Falls nicht ``None``, wird dieses Transform als Modell gerendert. Das
    bedeutet:

- Ein Mesh wird erstellt. Falls dies ein 2-komponentiges Tupel ist, wird es
      als Anzahl der Punkte im Mesh in X- und Y-Richtung genommen. (Jede
      Dimension muss mindestens ``2`` betragen.) Falls ``True``, wird das Mesh
      vom Kindelement übernommen.
- Das Kindelement dieses Transforms wird in eine Textur gerendert.
- Der Shader ``renpy.texture`` wird hinzugefügt.

    Standardmäßig erhält die vom Mesh verwendete Textur keine Mipmaps. Sind
    Mipmaps erwünscht, sollte :tpref:`gl_mipmap` auf ``True`` gesetzt werden.

.. transform-property:: mesh_pad

    :type: None or tuple
    :default: None

    Falls nicht ``None``, kann dies ein 2- oder 4-komponentiges Tupel sein.
    Falls ``mesh`` ``True`` ist und dies angegeben wird, wendet dies Padding
    auf die Größe der Texturen an, die vom Mesh verwendet werden. Ein
    2-komponentiges Tupel wendet Padding rechts und unten an, während ein
    4-komponentiges Tupel Padding links, oben, rechts und unten anwendet.

    Dies kann in Verbindung mit der Eigenschaft ``gl_pixel_perfect`` genutzt
    werden, um Text in ein Mesh zu rendern. In Ren'Py wird Text in
    Bildschirmauflösung gerendert, was die Grenzen der Textur, die auf das
    Mesh angewendet wird, überschreiten kann. Das Hinzufügen einiger Pixel
    Padding vergrößert die Textur, sodass alle Pixel angezeigt werden. Zum
    Beispiel::

        transform adjust_text:
            mesh True
            mesh_pad (10, 0)
            gl_pixel_perfect True
            shader "shaders.adjust_text"

    stellt sicher, dass die an den Shader übergebene Textur alle Pixel des
    Texts enthält.

.. transform-property:: shader

    :type: None or str or list of str
    :default: None

    Falls nicht ``None``, ein Shader-Teilname oder eine Liste von
    Shader-Teilnamen, die auf dieses Render (falls ein Modell erstellt wird)
    oder die über dieses Render erreichbaren Modelle angewendet werden.

.. transform-property:: blend

    :type: None or str
    :default: None

    Falls nicht ``None``, sollte dies eine Zeichenkette sein. Diese
    Zeichenkette wird in :var:`config.gl_blend_func` nachgeschlagen, um den
    Wert für die Eigenschaft ``gl_blend_func`` zu erhalten. Sie wird genutzt,
    um alternative Blend-Modi zu verwenden.

    Die standardmäßig unterstützten Blend-Modi sind ``"normal"``, ``"add"``,
    ``"multiply"``, ``"min"`` und ``"max"``.


Zusätzlich stehen Uniforms, die mit ``u_``, aber nicht mit ``u_renpy``
beginnen, als Transform-Eigenschaften zur Verfügung. GL-Eigenschaften stehen
als Transform-Eigenschaften beginnend mit ``gl_`` zur Verfügung. Zum Beispiel
ist die Eigenschaft ``color_mask`` als ``gl_color_mask`` verfügbar.

Blend-Funktionen (Blend Functions)
----------------------------------

.. var:: config.gl_blend_func = { ... }

    Ein Dictionary, das einen Blend-Modus-Namen einer Blend-Funktion zuordnet.
    Die Blend-Modi werden an die unten aufgeführte Eigenschaft
    :ref:`gl_blend_func <gl-blend-func>` übergeben.

Die Standard-Blend-Modi sind::

    gl_blend_func["normal"] = (GL_FUNC_ADD, GL_ONE, GL_ONE_MINUS_SRC_ALPHA, GL_FUNC_ADD, GL_ONE, GL_ONE_MINUS_SRC_ALPHA)
    gl_blend_func["add"] = (GL_FUNC_ADD, GL_ONE, GL_ONE, GL_FUNC_ADD, GL_ZERO, GL_ONE)
    gl_blend_func["multiply"] = (GL_FUNC_ADD, GL_DST_COLOR, GL_ONE_MINUS_SRC_ALPHA, GL_FUNC_ADD, GL_ZERO, GL_ONE)
    gl_blend_func["min"] = (GL_MIN, GL_ONE, GL_ONE, GL_MIN, GL_ONE, GL_ONE)
    gl_blend_func["max"] = (GL_MAX, GL_ONE, GL_ONE, GL_MAX, GL_ONE, GL_ONE)

Da Ren'Py vormultipliziertes Alpha verwendet, können die Ergebnisse einiger
dieser Modi unintuitiv wirken, wenn ein Pixel nicht deckend ist. Auf der GPU
wird die Farbe ``(r, g, b, a)`` als ``(r * a, g * a, b * a, a)`` dargestellt,
und die Blend-Funktion verwendet diese vormultiplizierten Farben. Das kann zu
einem anderen Ergebnis führen, als man es für diese Blend-Modi in einem
Malprogramm erhält, wenn das Gezeichnete nicht vollständig deckend ist.

.. _model-uniforms:

Float-, Sample- und Vektor-Uniforms
-----------------------------------

Die folgenden Uniforms stehen allen Modellen zur Verfügung.

``vec2 u_model_size``
    Breite und Höhe des Modells, wie an Ren'Py übergeben. Dies ist nur für
    2D-Modelle verfügbar, die eine Größe angeben, und beträgt ``(0, 0)`` für
    3D-Modelle.

.. _u-lod-bias:

``float u_lod_bias``
    Der Detailgrad-Bias (Level-of-Detail-Bias), der auf Texturabfragen
    angewendet wird. Dies kann in einem Transform gesetzt werden. Der
    Standardwert aus :var:`config.gl_lod_bias` (standardmäßig ``-0.5``)
    veranlasst Ren'Py, stets die nächstgrößere Stufe zu wählen und sie
    herunterzuskalieren.

``float u_time``
    Die Zeit des Frames. Der Startpunkt (Epoch) ist undefiniert; behandle
    dies daher am besten als Zahl, die pro Sekunde um eins steigt. Die Zeit
    ist modulo ``86400`` und wird daher einmal am Tag auf ``0.0``
    zurückgesetzt.

``vec4 u_random``
    Vier Zufallszahlen zwischen ``0.0`` und ``1.0``, die (mit extrem hoher
    Wahrscheinlichkeit) von Frame zu Frame unterschiedlich sind.

``vec4 u_viewport``
    Gibt den aktuellen Viewport an, in den gezeichnet wird. ``u_viewport.xy``
    sind die Koordinaten der unteren linken Ecke des Viewports relativ zur
    unteren linken Ecke des Fensters. ``u_viewport.pq`` sind Breite und Höhe
    des Viewports.

``float u_pixels_per_unit``
    Die Anzahl der Pixel des Framebuffers, in den gezeichnet wird, pro
    Einheit des gerenderten Renders (horizontal). Beim Zeichnen auf den
    Bildschirm ist dies die Anzahl der drawable Pixel pro virtuellem Pixel,
    was sich beim Verändern der Fenstergröße und auf High-DPI-Displays ändert.
    Beim Zeichnen in eine Textur – etwa für ein Mesh oder :func:`Flatten` –
    ist dies die Anzahl der Texel pro Einheit des darin gezeichneten
    Displayables.

``vec2 u_virtual_size``

    Die virtuelle Größe des Spiels (:var:`config.screen_width`,
    :var:`config.screen_height`). Damit lässt sich von ``gl_Position`` in
    virtuelle Koordinaten umrechnen:

    .. code-block:: glsl

        v_position = u_virtual_size * vec2(gl_Position.x * .5 + .5, -gl_Position.y * .5 + .5)

``vec2 u_drawable_size``
    Die Größe des zeichenbaren Bereichs des Fensters in Pixeln bei der
    Auflösung, mit der das Spiel läuft. Wird beispielsweise ein
    1280×720-Spiel auf 1980×1080 hochskaliert, ist dies ``(1920, 1080)``.

``sampler2D tex0``, ``sampler2D tex1``, ``sampler2D tex2``
    Falls Texturen verfügbar sind, werden die entsprechenden Sampler in
    diesen Variablen abgelegt.

``vec2 res0``, ``vec2 res1``, ``vec2 res2``
    Falls Texturen verfügbar sind, werden die Größen der Texturen in diesen
    Variablen abgelegt. Wenn die Textur von der Festplatte geladen wird, ist
    dies die Größe der Bilddatei. Nach einem Render-to-Texture ist es die
    Anzahl der drawable Pixel, die die gerenderte Textur abgedeckt hat.

Ist ein Sampler-Uniform verfügbar, liefert das Anhängen von ``__res`` einen
``vec2`` mit der zugrunde liegenden Texturgröße. Beispielsweise liefert
``u_markup__res`` die Größe der Textur ``u_markup``.

Ist ein Sampler-Uniform verfügbar, liefert das Anhängen von
``__virtual_size`` einen ``vec2`` mit der Größe der Textur in virtuellen
Pixeln. Anders als ``__res`` hängt dies nicht von der Auflösung ab, mit der
die Textur gerendert oder geladen wurde, und ändert sich daher nicht beim
Skalieren des Fensters. Beispielsweise liefert ``u_markup__virtual_size`` die
virtuelle Größe der Textur ``u_markup``.

Ist ein ``vec4``-Uniform verfügbar, liefert das Anhängen von ``__premul``
einen ``vec4`` mit der vormultiplizierten Farbe. Beispielsweise liefert
``u_color__premul`` einen ``vec4``, bei dem die Rot-, Grün- und Blaukanäle
mit dem Alphakanal multipliziert sind.

Matrix-Uniforms
---------------

Die folgenden Uniforms stehen allen Modellen zur Verfügung. Dabei wird
angenommen, dass nur ein Transform mit der Eigenschaft :tpref:`perspective`
verwendet wird, um ein Modell zu rendern. Werden mehrere Transforms mit
:tpref:`perspective` verwendet, definiert die innerste Transformation mit
gesetzter Perspektive den Welt- und View-Raum.

``mat4 u_projection``
    Eine Matrix, die Koordinaten aus dem View-Raum in den OpenGL-Viewport
    transformiert. Sie wird von Ren'Py gesendet und durch Transforms mit der
    Eigenschaft :tpref:`perspective` aktualisiert, um deren Auswirkungen
    abzubilden.

``mat4 u_view``
    Eine Matrix, die Vertex-Koordinaten aus dem Welt-Raum in den View-Raum
    transformiert. Dies ist standardmäßig die Identitätsmatrix, kann aber
    durch Transforms mit :tpref:`perspective` gesetzt werden; in diesem Fall
    sind Positionierung, Rotation und Skalierung in dieser Matrix
    gekapselt.

``mat4 u_model``
    Eine Matrix, die Vertex-Koordinaten aus dem Modell-Raum in den Welt-Raum
    transformiert.

``mat4 u_projectionview``
    Diese Matrix enthält ``u_projection * u_view``. Sie existiert, um die
    Anzahl der an die GPU zu sendenden Uniforms sowie den Rechenaufwand im
    Shader zu minimieren.

``mat4 u_transform``
    Entspricht ``u_projectionview * u_model``. Das ist die Matrix, die
    Vertex-Koordinaten direkt in den OpenGL-Viewport transformiert. Sie
    existiert, um die Anzahl der an die GPU zu sendenden Uniforms und den
    Rechenaufwand im Shader zu minimieren sowie zur Kompatibilität mit
    älteren Ren'Py-Versionen.

Zusätzlich zu diesen Methoden kann Ren'Py Matrizen mit bestimmten Funktionen
synthetisieren, wenn Suffixe an die Matrix angehängt werden:

``__inverse``
    Angehängt an eine Matrix liefert dies die Inverse der Matrix.
    Beispielsweise ist ``u_projection__inverse`` die Inverse der
    Projektionsmatrix.

``__transpose``
    Angehängt an eine Matrix liefert dies die Transponierte der Matrix.
    Beispielsweise ist ``u_view__transpose`` die Transponierte der
    View-Matrix.

``__inverse_transpose``
    Angehängt an eine Matrix liefert dies die Inverse der Transponierten der
    Matrix. Beispielsweise ist ``u_model__inverse_transpose`` die Inverse der
    Transponierten der Modellmatrix. Das ist nützlich zum Transformieren von
    Normalen.

Attribute (Attributes)
----------------------

Das folgende Attribut steht allen Modellen zur Verfügung:

``vec4 a_position``
    Die Position des gerenderten Vertex. Dies liegt in virtuellen Pixeln vor,
    relativ zur oberen linken Ecke der Textur.

Falls Texturen verfügbar sind, steht auch das folgende Attribut zur
Verfügung:

``vec2 a_tex_coord``
    Die Koordinate, auf die dieser Vertex innerhalb der Texturen projiziert.

Falls Normalen verfügbar sind, steht auch das folgende Attribut zur
Verfügung:

``vec3 a_normal``
    Die Normale des gerenderten Vertex.

Falls Tangenten verfügbar sind, stehen auch die folgenden Attribute zur
Verfügung:

``vec3 a_tangent``
    Die Tangente des gerenderten Vertex.

``vec3 a_bitangent``
    Die Bitangente des gerenderten Vertex.

.. _gl-properties:

GL-Eigenschaften (GL Properties)
--------------------------------

GL-Eigenschaften ändern den globalen Zustand von OpenGL oder des
modellbasierten Renderers. Diese Eigenschaften können mit einem Transform oder
mit der Funktion :func:`Render.add_property` verwendet werden.

.. _gl-blend-func:

``gl_blend_func``
    Falls vorhanden, wird ein Tupel aus sechs Komponenten erwartet, das die
    Gleichung zum Mischen des gezeichneten Pixels mit dem Zielpixel sowie die
    Parameter dieser Gleichung festlegt.

    Genauer gesagt sollte dies ``(rgb_equation, src_rgb, dst_rgb, alpha_equation, src_alpha, dst_alpha)``
    sein. Diese werden für den Aufruf verwendet::

        glBlendEquationSeparate(rgb_equation, alpha_equation)
        glBlendFuncSeparate(src_rgb, dst_rgb, src_alpha, dst_alpha)

    Siehe die OpenGL-Dokumentation für die genaue Wirkung dieser Funktionen.
    OpenGL-Konstanten können aus ``renpy.uguu`` importiert werden::

        init python:
            from renpy.uguu import GL_ONE, GL_ONE_MINUS_SRC_ALPHA

    Die Transform-Eigenschaft :tpref:`blend` ist im Allgemeinen ein
    einfacher Weg, dies zu nutzen.

``gl_color_mask``
    Erwartet ein 4-Tupel aus Booleans entsprechend den vier Kanälen eines
    Pixels (Rot, Grün, Blau und Alpha). Ist ein Kanal ``True``, schreibt die
    Zeichenoperation in dieses Pixel; sonst nicht.

``gl_cull_face``
    Falls nicht ``None``, aktiviert dies Face Culling – also das Entfernen von
    Dreiecken, die von der Kamera abgewandt sind. Dafür muss bekannt sein,
    welche Seite die Vorder- und welche die Rückseite ist. Die Vorderseite
    wird über die Wicklungsrichtung (Winding Order) der Vertices bestimmt,
    die entweder ``"cw"`` (im Uhrzeigersinn) oder ``"ccw"`` (gegen den
    Uhrzeigersinn) ist. Die Werte beziehen sich auf das
    Ren'Py-Koordinatensystem (mit ``+Y`` nach unten), was dem
    OpenGL-Koordinatensystem entgegengesetzt ist.

``gl_depth``
    Falls ``True``, leert dies den Depth-Buffer und aktiviert anschließend
    Depth-Rendering für dieses Displayable und dessen Kindelemente.

    Beachte, dass das Zeichnen beliebiger Pixel – selbst transparenter Pixel –
    den Depth-Buffer aktualisiert. Daher kann die Verwendung mit Bildern, die
    Transparenz enthalten, zu unerwarteten Problemen führen. (Als Alternative
    kommen die Klauseln ``zorder`` und ``behind`` der ``show``-Anweisung in
    Frage.)

``gl_pixel_perfect``
    Falls ``True``, verschiebt Ren'Py das Mesh so, dass der erste Vertex an
    einem Pixel auf dem Bildschirm ausgerichtet ist. Dies wird meist in
    Verbindung mit Text verwendet, um sicherzustellen, dass der Text scharf
    bleibt.

``gl_anisotropic``
    Falls angegeben, legt dies fest, ob die auf ein Mesh angewendeten
    Texturen anisotrop gefiltert werden.
