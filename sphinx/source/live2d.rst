.. _live2d:

Live2D Cubism
=============

.. include:: third-party

`Live2D Cubism <https://www.live2d.com/en/>`_ ist ein System, mit dem sich
2D-Bilder animieren lassen – etwa Charakter-Sprites in einer Visual Novel.
Diese Bilder werden in einer Reihe von Ebenen gezeichnet, zum Beispiel einer
Ebene für Pupillen und Iris, einer Ebene für das Augenweiß, einer Ebene für
die Augenbrauen und so weiter.

Die Live2D-Software erlaubt es, jeder dieser Ebenen Meshes zuzuordnen und
festzulegen, wie die Meshes verformt werden (also wie sich die Form jedes
Meshs ändert), wenn Parameter angepasst werden. Mit der Live2D-Software
lassen sich Bewegungsdateien (Motion-Dateien) erstellen, die bestimmen, wie
diese Parameter im Zeitverlauf angepasst werden, sowie Ausdrucksdateien
(Expression-Dateien), die Gesichtsausdrücke festlegen.

Die Live2D-Integration von Ren'Py nimmt die von Live2D erzeugten Dateien und
verwendet sie, um Animationen zu definieren, die in Ren'Py angezeigt werden
können. Ren'Py verarbeitet die Bewegungen und Ausdrücke, um die Werte der
Parameter zu ermitteln. Diese werden an das Cubism SDK for Native
übergeben, das Ren'Py eine Liste der anzuzeigenden Meshes zurückgibt. Ren'Py
rendert diese Meshes anschließend, und das Ergebnis ist ein Live2D-Charakter
auf dem Bildschirm.

Ren'Py unterstützt Live2D-Animationen in den Formaten Cubism 3, 4 und 5. Es
unterstützt die Wiedergabe von Ausdrücken, Bewegungen, Posen und Physik.

Ren'Py unterstützt außerdem die in Cubism 5.3 eingeführten Blend-Modi und das
Offscreen-Zeichnen. Diese erfordern den Cubism Core aus dem Cubism SDK for
Native 5-r.5 oder neuer. Mit einem älteren Core werden Modelle, die diese
Funktionen nutzen, ohne sie gezeichnet. Modelle, die Blend-Modi oder
Offscreens verwenden, benötigen mehr Zeit zum Rendern, da jede Verwendung das
Zeichnen eines Teils des Modells in eine Textur erfordert.

.. warning::

    Die Installation von Live2D unter iOS erfordert das manuelle Kopieren der
    statischen Bibliotheken in dein iOS-Projekt.

Live2D installieren
--------------------

Bevor du Live2D verwenden kannst, musst du das Cubism SDK for Native von der
`Live2D-Website <https://www.live2d.com/en/download/cubism-sdk/download-native/>`_
herunterladen und installieren. Bitte beachte, dass du möglicherweise eine
Lizenz für Live2D erwerben musst, wenn dein Unternehmen im Jahr mehr als einen
bestimmten Betrag umsetzt.

Sobald du Live2D heruntergeladen hast, kannst du es über den Ren'Py-Launcher
installieren. Gehe dazu auf „Preferences“ und klicke auf „Install
libraries“. Lege die Datei :file:`CubismSdkForNative-5-r.5.zip` im
Ren'Py-SDK-Verzeichnis ab, das über die Schaltfläche unten rechts auf dem
Bildschirm „Install libraries“ geöffnet werden kann. Klicke anschließend auf
„Install Live2D Cubism SDK for Native“. Nach kurzer Zeit ist Live2D
installiert.

Animationen definieren
----------------------

Live2D-Animationen werden mithilfe des Live2D-Displayables und der
``image``-Anweisung definiert:

.. function:: Live2D(filename, zoom=None, top=0.0, base=1.0, height=1.0, aliases=None, loop=False, fade=None, seamless=None, attribute_function=None, attribute_filter=None, update_function=None, default_fade=1.0, old_beziers=None, deduplication_key=None, pose=None, physics=None, **properties)

    Dieses Displayable zeigt eine Live2D-Animation an.

    `filename`
        Dies kann entweder eine ``model3.json``-Datei sein, die eine
        Live2D-Animation definiert, oder ein Verzeichnis, das diese Animation
        enthält. Im letzteren Fall wird die letzte Komponente des
        Verzeichnisses genommen und mit ``.model3.json`` ergänzt, um die Datei
        zu finden.

        Beispielsweise sind ``"Resources/Hiyori"`` und
        ``"Resources/Hiyori/Hiyori.model3.json"`` äquivalent.

    `zoom`
        Falls nicht ``None``, ein Zoomfaktor, der angewendet wird. Dies hat
        Vorrang vor `top` und `base`.

    `top`
        Die Oberkante des Bildes für Skalierungszwecke. Dies ist ein Anteil des
        Bildes, wobei ``0.0`` oben und ``1.0`` unten ist.

    `base`
        Die Unterkante des Bildes für Skalierungszwecke. Dies ist ein Anteil des
        Bildes, wobei ``0.0`` oben und ``1.0`` unten ist. Dies wird zudem zum
        Standardwert von ``yanchor``.

        Teile des Modells oberhalb von `top` oder unterhalb von `base` werden
        durch Transform-Eigenschaften wie :tpref:`blur` abgeschnitten. Siehe
        :ref:`live2d-sizing`.

    `height`
        Die Höhe, auf die das Bild skaliert wird. Dies ist ein Anteil der
        virtuellen Bildschirmhöhe.

    `loop`
        ``True``, falls die letzte Bewegung in einer Schleife abgespielt werden
        soll, sonst ``False``.

    `aliases`
        Ein Dictionary, das Aliase den Bewegungen oder Ausdrücken zuordnet,
        für die sie stehen.

    `fade`
        ``True``, falls Bewegungsüberblendungen (Motion Fading) aktiviert sein
        sollen, ``False``, falls sie deaktiviert sein sollen, und ``None``, um
        den Wert von :var:`_live2d_fade` zu verwenden.

    `nonexclusive`
        Falls nicht ``None``, sollte dies eine Liste mit Namen nicht-exklusiver
        Ausdrücke sein. Standardmäßig sind Ausdrücke exklusiv, sodass jeweils
        nur einer angezeigt wird. Wenn sie hier aufgeführt sind, können
        beliebig viele nicht-exklusive Ausdrücke zusätzlich zu einem
        exklusiven Ausdruck angezeigt werden.

    `seamless`
        Legt fest, ob nahtloses Looping verwendet werden soll. Nahtloses
        Looping vermeidet das Ein-/Ausblenden zwischen Durchläufen einer
        einzelnen Bewegung. Dies kann ``True`` sein (dauerhaft aktiviert),
        ``False`` (dauerhaft deaktiviert) oder eine Menge (Set) von
        Bewegungen, die geloopt werden sollen.

    `default_fade`
        Die Standarddauer in Sekunden, die zum Ein- oder Ausblenden einer
        Bewegung oder eines Ausdrucks verwendet wird. Dies ist gemäß Live2D
        standardmäßig ``1.0``, was zu unerwarteten Überblendungen führen kann.
        Setze diesen Wert auf ``0.0``, um sicherzustellen, dass Überblendungen
        nur dann erfolgen, wenn sie explizit angefordert wurden.

    `attribute_function`
        Falls nicht ``None``, eine Funktion, die ein Tupel von Attributen
        entgegennimmt und ein zweites Tupel von Attributen zurückgibt. Damit
        lassen sich Attribute ausschließlich für die Anzeige ersetzen – die
        zurückgegebenen Attribute werden nicht verwendet, wenn ein Bild
        angezeigt wird. Sie sollte sicherstellen, dass höchstens ein Attribut
        übergeben wird, das einem Ausdruck entspricht.

    `attribute_filter`
        Falls nicht ``None``, eine Funktion, die ein Tupel von Attributen
        entgegennimmt und ein zweites Tupel von Attributen zurückgibt. Damit
        werden in der Regel nicht-exklusive Attribute herausgefiltert, die in
        Konflikt zueinander stehen. Die Attribute sind so geordnet, dass
        kürzer angeforderte Attribute zuerst kommen, was bedeutet, dass im
        Konfliktfall das erste Attribut gewinnen sollte.

    `update_function`
        Falls nicht ``None``, eine Funktion, die beim Rendern der Animation
        aufgerufen wird, nachdem die Parameter durch die aktuelle Bewegung und
        die Ausdrücke aktualisiert wurden. Die Funktion wird mit zwei
        Argumenten aufgerufen:

- Das Live2D-Objekt.
- Die angezeigte Zeitbasis (shown timebase) in Sekunden.

        Diese Funktion wird verwendet, um Parameter dynamisch über die
        Methode `blend_parameter` des übergebenen Live2D-Objekts zu ändern.
        Die Funktion sollte eine Verzögerung in Sekunden zurückgeben, nach der
        sie erneut aufgerufen wird, oder ``None``, um erst zu Beginn der
        nächsten Interaktion erneut aufgerufen zu werden. Die Funktion wird
        außerdem immer dann aufgerufen, wenn das Displayable neu gerendert
        wird.

    `old_beziers`
        Falls ``True``, wird das alte Bézierkurven-Verhalten verwendet, das
        Easing nutzt. Falls ``False``, wird die Cardano-Interpretation von
        Bézierkurven verwendet. Falls ``None``, wird der Wert von
        :var:`config.live2d_old_beziers` verwendet.

    `deduplication_key`
        Falls nicht ``None``, ein Schlüssel zur Deduplizierung von
        Live2D-Displayables, die auf denselben `filename` verweisen, aber
        unterschiedliche Werte für `aliases`, `nonexclusive`, `seamless`,
        `default_fade`, `attribute_function`, `attribute_filter` und/oder
        `update_function` haben.

    `pose`
        Falls ``True``, wird die Pose-Datei des Modells verwendet. Falls
        ``False``, wird die Pose-Datei ignoriert. Falls ``None``, wird der
        Wert von :var:`config.live2d_pose` verwendet. Siehe
        :ref:`live2d-poses`.

    `physics`
        Falls ``True``, wird die Physik-Datei des Modells verwendet. Falls
        ``False``, wird die Physik-Datei ignoriert. Falls ``None``, wird der
        Wert von :var:`config.live2d_physics` verwendet. Siehe
        :ref:`live2d-physics`.

    Der Unterschied zwischen `attribute_function` und `attribute_filter`
    besteht darin, dass Ersteres im Allgemeinen zur Berechnung von Ersetzungen
    verwendet wird – das Vorhandensein zweier Attribute bedeutet, dass eines
    durch ein drittes ersetzt werden soll. Letzteres dient zur Auflösung von
    Konflikten zwischen Attributen, etwa bei einer Gruppe von Attributen, von
    denen nur eines gültig ist.

    Nur `filename` sollte positionell übergeben werden; alle anderen Argumente
    sollten als Schlüsselwortargumente (Keyword Arguments) übergeben werden.

    Die Werte von `alias`, `fade`, `nonexclusive`, `seamless`, `default_fade`,
    `attribute_function`, `attribute_filter` und `update_function` werden
    zwischen allen Live2D-Objekten geteilt, die denselben `filename` teilen,
    sodass diese nur einmal als Teil des ersten Live2D-Objekts angegeben werden
    müssen, das `filename` verwendet. Live2D-Objekte mit Physik und solche
    ohne Physik behalten separate Kopien dieser Werte.

    .. method:: blend_parameter(name, blend, value, weight=1.0)

        Diese Methode mischt den aktuellen Wert des Parameters mit `value`.
        Außerhalb von `update_function` hat dies keine Wirkung.

        `name`
            Eine Zeichenkette mit dem Namen des zu ändernden Parameters.

        `blend`
            Einer der Werte ``"Add"``, ``"Multiply"`` oder ``"Overwrite"``,
            der die verwendete Mischart angibt.

        `value`
            Ein Float-Wert, der eingemischt wird.

        `weight`
            Ein Float zwischen ``0.0`` und ``1.0``, mit dem der neue Wert den
            aktuellen Wert verändert.

    .. method:: blend_opacity(name, blend, value, weight=1.0)

        Diese Methode mischt den aktuellen Wert der Teil-Deckkraft (Part
        Opacity) mit `value`. Außerhalb von `update_function` hat dies keine
        Wirkung.

        `name`
            Name des zu ändernden Parameters, der für dieses Modell definiert
            ist.

        `blend`
            Einer der Werte ``"Add"``, ``"Multiply"`` oder ``"Overwrite"``,
            der die verwendete Mischart angibt.

        `value`
            Ein Float-Wert, der den Deckkraftwert einmischt.

        `weight`
            Ein Float zwischen ``0.0`` und ``1.0``, mit dem der neue Wert den
            aktuellen Wert verändert.

.. var:: config.live2d_old_beziers = False

    Falls ``True``, verwendet Live2D standardmäßig das alte
    Bézierkurven-Verhalten mit Easing. Falls ``False``, wird die
    Cardano-Interpretation von Bézierkurven verwendet.

.. var:: config.live2d_pose = True

    Falls ``True``, verwenden Live2D-Displayables die Pose-Datei ihres
    Modells, sofern das Argument `pose` von :func:`Live2D` nichts anderes
    vorgibt. Falls ``False``, werden Pose-Dateien standardmäßig ignoriert.
    Siehe :ref:`live2d-poses`.

.. var:: config.live2d_physics = True

    Falls ``True``, verwenden Live2D-Displayables die Physik-Datei ihres
    Modells, sofern das Argument `physics` von :func:`Live2D` nichts anderes
    vorgibt. Falls ``False``, werden Physik-Dateien standardmäßig ignoriert.
    Siehe :ref:`live2d-physics`.

.. var:: config.live2d_mask_clipping = True

    Falls ``True``, werden die Texturen, die Live2D für Clipping-Masken
    verwendet, auf die Grenzen der Maskengeometrie zugeschnitten, was weniger
    Speicher verbraucht. Falls ``False``, deckt jede Maskentextur die gesamte
    Leinwand des Modells ab.

Eine Config-Variable kann beim Debuggen helfen, welche Bewegungen und
Ausdrücke aus ``.model3.json``-Dateien geladen wurden:

.. var:: config.log_live2d_loading = False

    Falls ``True``, werden der geladene Pfad sowie verwendete Bewegungen und
    Ausdrücke beim Start in ``log.txt`` geschrieben.

Live2D-Displayables sollten einer ``image``-Anweisung zugewiesen werden::

    image hiyori = Live2D("Resources/Hiyori", base=.6)

Es ist auch möglich, Attribute zu definieren; das ist sehr nützlich, wenn
unterschiedliche Zoom- und Skalierungsfaktoren festgelegt werden sollen. ::

    image hiyori close = Live2D("Resources/Hiyori", base=.6)
    image hiyori far = Live2D("Resources/Hiyori", base=.9)

Bedenke, dass die Hardware des Nutzers Live2D unter Umständen nicht
initialisieren kann; in diesem Fall verhindert ein einzelner Aufruf von
``Live2D()`` das Laden des gesamten Projekts. Falls dein Spiel auch ohne
Live2D funktionieren soll, kannst du einen Wrapper oder Workaround verwenden,
zum Beispiel::

    init python:
        def MyLive2D(*args, fallback=Placeholder(text="no live2d"), **kwargs):
            if renpy.has_live2d():
                return Live2D(*args, **kwargs)
            else:
                return fallback

    image kobayashi = MyLive2D(...)
    image eileen moving = MyLive2D(..., fallback="eileen happy")

Animationen verwenden
---------------------

Die übliche Art, ein Live2D-Bild anzuzeigen, ist die ``show``-Anweisung.
Zusätzlich zu den Attributen, die Teil der ``image``-Anweisung sind, können
die Namen von Ausdrücken und Bewegungen verwendet werden.

Einige Beispiele::

    show natori exp_00 mtn_01
    show hiyori m10
    show hiyori m10 m01

Diese verwenden die Standardnamen aus den Beispielen des Cubism SDK. Die
Namen der Bewegungen und Ausdrücke werden aus den Live2D-Dateien übernommen,
in Kleinbuchstaben umgewandelt, und falls sie mit dem Namen der
``model3.json``-Datei (ohne Verzeichnisse oder Erweiterungen) gefolgt von
einem Unterstrich beginnen, wird dieses Präfix entfernt. (Beispielsweise wird
``"Hiyori_Motion01"`` einfach zu ``motion01``.)

Es kann höchstens ein exklusiver Ausdruck verwendet werden, und eine
beliebige Anzahl nicht-exklusiver Ausdrücke sowie Bewegungen. Wenn mehr als
eine Bewegung angegeben wird, werden die Bewegungen der Reihe nach
abgespielt, und die letzte Bewegung wird geloopt, falls `loop` ``True`` ist.
Dadurch kann zuerst eine Bewegung abgespielt werden, gefolgt von einer
Idle-Animation. Jede Bewegung kann nur einmal vorkommen, es sei denn, es
wurden mehrere Aliase für diese Bewegung angelegt.

Es gibt zwei spezielle Attribute: ``null`` und ``still``. Das Attribut
``null`` bedeutet, dass keine exklusive Ausdrucksdatei angewendet werden
soll, wodurch der Standardausdruck des Charakters angezeigt wird. Die
Bewegung ``still`` stoppt jede Bewegung.

Nicht-exklusive Ausdrücke bleiben bestehen, bis sie durch Attributnegation
entfernt werden::

    show hiyori -wave

.. _live2d-sizing:

Skalierung
----------

Viele Live2D-Modelle sind in hohen Auflösungen definiert – zumindest im
internen Koordinatensystem, das die Modelle verwenden. Um das auszugleichen,
bietet Ren'Py zwei Möglichkeiten, das Live2D-Modell zu verkleinern.

Die erste ist das Argument `zoom`. Damit lässt sich der Zoomfaktor des
Modells direkt festlegen. Wird `zoom` verwendet, werden die anderen
Skalierungsparameter ignoriert.

Andernfalls werden die Argumente `top`, `base` und `height` verwendet. Die
ersten beiden legen zwei Linien relativ zur Ober- und Unterkante des Bildes
fest. (Wie überall in Ren'Py ist ``0.0`` oben und ``1.0`` unten.) Wenn diese
Argumente verwendet werden, geschehen zwei Dinge:

- Das Bild wird so skaliert, dass der Bereich zwischen `top` und `base` den
  Anteil `height` des Bildschirms einnimmt.
- Der Anker (Anchor) wird so angepasst, dass `base` am unteren Bildschirmrand
  liegt.

Wenn ich herausfinden möchte, wie eine Live2D-Animation skaliert werden soll,
passe ich zuerst den Parameter `base` an, bis der richtige Teil der Animation
mit dem unteren Bildschirmrand abschließt. Danach:

- Ist das Bild zu groß, reduziere `height`, bis es die richtige Größe hat.
- Ist das Bild zu klein, erhöhe `top`, um den Leerraum oberhalb der Animation
  zu verringern.

Wenn `top` oder `base` einen Teil des Modells abschneiden, umfasst die Größe
des Displayables nur den Bereich zwischen ihnen, und der Rest des Modells wird
außerhalb dieses Bereichs gezeichnet. Transform-Eigenschaften, die das
Displayable zuerst in eine Textur rendern – wie :tpref:`blur`, :tpref:`mesh`
und :tpref:`shader` –, enthalten nur den Bereich zwischen `top` und `base`,
sodass die Teile des Modells oberhalb von `top` oder unterhalb von `base`
abgeschnitten werden. Wenn du diese Eigenschaften nutzen möchtest, verwende
stattdessen `zoom` zur Skalierung des Modells oder nutze :tpref:`mesh_pad`,
um Platz für die Teile außerhalb des Displayables zu schaffen. ::

    image hiyori = Live2D("Resources/Hiyori", zoom=0.25)

Bewegungsüberblendung (Motion Fading)
-------------------------------------

Die Live2D-Unterstützung von Ren'Py umfasst Bewegungsüberblendungen.
Normalerweise ist der Übergang abrupt, wenn Ren'Py von einer Animation zur
nächsten wechselt – eine Animation wird gestoppt und die andere startet.
Findet ein Übergang statt, werden beide Animationen gleichzeitig abgespielt.

Live2D unterstützt ein anderes Modell, bei dem die alte Animation durch
Interpolation der Parameter weich in die neue überblendet werden kann. Stell
dir das so vor, als würde ein Charakter seine Arme in Position bewegen,
anstatt von einer Position in die andere zu verblassen.

Bewegungsüberblendungen werden über das Argument `fade` gesteuert. Ist es
``True``, wird Motion Fading verwendet; ist es ``False``, erfolgen abrupte
Wechsel. Bei ``None`` wird das Motion Fading durch die Variable
``_live2d_fade`` gesteuert:

.. var:: _live2d_fade = True

    Falls ``True``, verwenden Live2D-Animationen Bewegungsüberblendungen.
    Falls ``False``, werden Animationen abrupt gewechselt.

.. _live2d-poses:

Posen
-----

Ein Live2D-Modell kann eine Pose-Datei haben, die über den Eintrag ``Pose``
in seiner ``.model3.json``-Datei benannt ist. Eine Pose-Datei unterteilt Teile
des Modells in Gruppen von Alternativen – etwa zwei Versionen eines Arms –,
sodass pro Gruppe jeweils nur ein Teil sichtbar ist.

Ren'Py beginnt damit, dass jeweils der erste Teil jeder Gruppe sichtbar ist.
Eine Bewegung oder ein Ausdruck kann einen anderen Teil auswählen, indem die
Deckkraft (Opacity) der Teile in der Gruppe gesetzt wird. Eine Bewegung kann
Part-Opacity-Kurven oder Parameterkurven mit denselben IDs wie die Teile
verwenden, während ein Ausdruck einen Parameter mit derselben ID wie das Teil
verwendet. Der erste Teil in der Gruppe mit einem Wert ungleich null wird
ausgewählt, und ein bereits ausgewählter Teil behält seinen Wert, bis er
geändert wird; um einen späteren Teil auszuwählen, muss also die Deckkraft
des aktuellen Teils auf ``0`` gesetzt werden.

Wenn sich der ausgewählte Teil ändert, blenden die Teile über die in der
Pose-Datei angegebene Zeit (standardmäßig ``0.5`` Sekunden) ineinander über.
Der Teil bleibt auch nach Ende der Bewegung oder des Ausdrucks ausgewählt,
bis eine andere Bewegung oder ein anderer Ausdruck ihn ändert – auch dann,
wenn das Bild ausgeblendet und erneut angezeigt wird.

Welcher Teil ausgewählt ist, wird nicht gespeichert und durch Rollback nicht
geändert. Nach dem Laden eines Spielstands beginnt jede Gruppe mit ihrem
ersten Teil sichtbar.

Eine `update_function` läuft, nachdem die Pose angewendet wurde, sodass ihre
Methode ``blend_opacity`` verwendet werden kann, um das Ergebnis zu ändern.

.. _live2d-physics:

Physik
------

Ein Live2D-Modell kann eine Physik-Datei haben, die über den Eintrag
``Physics`` in seiner ``.model3.json``-Datei benannt ist. Eine Physik-Datei
beschreibt Pendel – etwa Haare oder Kleidung –, die auf Eingabeparameter wie
den Kopfwinkel reagieren, sowie die Parameter, die sie ihrerseits steuern.
Ren'Py simuliert diese Pendel, solange das Modell angezeigt wird, und zeichnet
das Modell so lange neu, bis sie zur Ruhe kommen.

Physik wird nach Bewegungen, Ausdrücken, Posen und der `update_function`
angewendet und reagiert somit auf die dort gesetzten Parameter. Jeder von ihr
gesteuerte Parameter wird entsprechend der in der Physik-Datei angegebenen
Gewichtung mit dem dortigen Wert gemischt. Bei der üblichen Gewichtung von
``100`` ersetzt der simulierte Wert den Wert aus der Bewegung.

Das bedeutet, dass Bewegungen, die diese Parameter selbst animieren – etwa
Bewegungen mit eingebackener Physik –, diese Animation verlieren. Für ein
solches Modell lässt sich die Physik abschalten, indem ``False`` als
Argument `physics` an :func:`Live2D` übergeben wird, oder standardmäßig über
:var:`config.live2d_physics`, das in Spielen mit deklarierter Kompatibilität
zu Ren'Py 8.5 oder älter ``False`` ist. Das Argument `physics` hat Vorrang
vor der Config-Variable.

Aliase
------

Mit dem Parameter `alias` kannst du eigene Namen für Bewegungen festlegen,
die sonst automatisch definiert würden. Zum Beispiel könnte man schreiben::

    image hiyori = Live2D("Resources/Hiyori", base=.6, aliases={"idle" : "m01"})

Um dann Folgendes verwenden zu können::

    show hiyori idle

Anstelle von::

    show hiyori m01


Looping und Bildvorhersage (Image Prediction)
--------------------------------------------

Die Live2D-Unterstützung von Ren'Py kann die finale Animation loopen, wenn
der Parameter `loop` auf ``True`` gesetzt ist. Wenn die Animation geloopt
wird, ist es wichtig, Pausen von mehr als ``0.2`` Sekunden einzufügen, die
Ren'Py für aufwendige Bildvorhersage (Image Prediction) nutzen kann. (Das
ist unter Umständen nicht nötig, wenn Bildvorhersage und Laden zu anderen
Zeitpunkten erfolgen können.)

Funktionen
----------

.. include:: inc/live2d
