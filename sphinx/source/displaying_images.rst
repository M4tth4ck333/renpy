.. _displaying-images:

======================
Bilder anzeigen (Displaying Images)
======================

Der prägende Aspekt einer Visual Novel – der ihr auch ihren Namen
verleiht – ist die visuelle Darstellung. Ren'Py enthält vier
Anweisungen zur Steuerung der Bildanzeige sowie ein Modell, das die
Reihenfolge festlegt, in der Bilder angezeigt werden. Dadurch lassen
sich Bilder auf eine Weise darstellen, die für Visual Novels und andere
storybasierte Spiele geeignet ist.

Die vier Anweisungen für Bilder sind:

- ``image`` – definiert ein neues Bild.
- ``show`` – zeigt ein Bild auf einem Layer an.
- ``scene`` – leert einen Layer und zeigt optional ein Bild auf diesem
  Layer an.
- ``hide`` – entfernt ein Bild von einem Layer.

Da abrupte Bildwechsel für den Nutzer irritierend sein können, bietet
Ren'Py die ``with``-Anweisung, mit der sich beim Wechsel der Szene
Effekte anwenden lassen.

Die meisten (wenn nicht alle) auf dieser Seite aufgeführten Anweisungen
werden durch :ref:`lint` geprüft, was bei ihren Python-Entsprechungen
nicht der Fall ist.


Konzepte
========

.. _concept-image:

Bild (Image)
------------

Ein Bild ist etwas, das mit der ``show``-Anweisung auf dem Bildschirm
angezeigt werden kann. Es besteht aus einem Namen und einem
Displayable. Wird das Bild auf einem Layer angezeigt, wird das ihm
zugeordnete Displayable auf diesem Layer dargestellt.

Ein :dfn:`Bildname` (image name) besteht aus einem oder mehreren durch
Leerzeichen getrennten Namen. Der erste Bestandteil des Bildnamens
heißt :dfn:`Image-Tag` (image tag). Der zweite und alle weiteren
Bestandteile des Namens sind die :dfn:`Image-Attribute` (image
attributes).

Betrachte zum Beispiel den Bildnamen ``mary beach night happy``. Der
Image-Tag ist ``mary``, während die Image-Attribute ``beach``,
``night`` und ``happy`` sind.

Ein Displayable ist etwas, das auf dem Bildschirm angezeigt werden kann.
Am häufigsten wird ein statisches Bild angezeigt, das als String mit dem
Dateinamen angegeben werden kann. Im obigen Beispiel könnten wir
:file:`mary_beach_night_happy.png` als Dateinamen verwenden. Ein Bild
kann jedoch auf :doc:`jedes von Ren'Py unterstützte Displayable
<displayables>` verweisen, nicht nur auf statische Bilder. Dieselben
Anweisungen, die Bilder anzeigen, lassen sich daher auch für
Animationen, einfarbige Flächen und andere Displayable-Typen nutzen.

Layer
-----

Ein Layer ist eine Liste von Displayables, die auf dem Bildschirm
angezeigt werden. Ren'Py unterstützt mehrere Layer, einschließlich
nutzerdefinierter Layer. Die Reihenfolge der Layer ist innerhalb eines
Spiels fest (gesteuert über die Variable :var:`config.layers`),
während die Reihenfolge der Displayables innerhalb eines Layers durch die
Reihenfolge der ``scene``- und ``show``-Aufrufe sowie die diesen
Anweisungen übergebenen Eigenschaften bestimmt wird.

Die folgenden Layer sind als Teil von Ren'Py definiert:

master
    Der Standard-Layer für die Anweisungen ``scene``, ``show`` und
    ``hide``. Er wird in der Regel für Hintergründe und
    Charakter-Sprites verwendet.

transient
    Der Standard-Layer für ``ui``-Funktionen. Dieser Layer wird am Ende
    jeder Interaktion geleert.

screens
    Dieser Layer wird vom Screen-System verwendet.

overlay
    Der Standard-Layer, wenn eine ``ui``-Funktion aus einer
    Overlay-Funktion heraus aufgerufen wird. Dieser Layer wird geleert,
    wenn eine Interaktion neu gestartet wird.

Zusätzliche Layer lassen sich über :func:`renpy.add_layer` und die
verschiedenen layerbezogenen :doc:`Konfigurationsvariablen <config>`
definieren. Mit der :ref:`camera-Anweisung <camera>` lassen sich ein
oder mehrere Transforms auf einen Layer anwenden.

.. _defining-images:

Bilder definieren
=================

Es gibt zwei Möglichkeiten, Bilder zu definieren: Entweder legst du
eine Bilddatei im Bilderverzeichnis ab, oder du definierst ein Bild mit
der ``image``-Anweisung. Ersteres ist einfach, da nur passend benannte
Dateien in einem Verzeichnis abgelegt werden müssen; letzteres bietet
mehr Kontrolle über die Definition und erlaubt auch Bilder, die keine
klassischen Bilddateien sind.

Bilder, die mit der ``image``-Anweisung definiert wurden, haben
Vorrang vor denen aus dem Bilderverzeichnis.

.. _image-directory:
.. _images-directory:

Bilderverzeichnis (Images Directory)
------------------------------------

Das Bilderverzeichnis heißt ``images`` und liegt unterhalb des
``game``-Verzeichnisses. Wird dort eine Datei mit der Endung ``.jpg``,
``.jpeg``, ``.png``, ``.webp``, ``.avif`` oder ``.svg`` abgelegt, wird
die Endung entfernt, der restliche Dateiname in Kleinbuchstaben
umgewandelt und das Ergebnis als Bildname verwendet – sofern noch kein
Bild mit diesem Namen definiert wurde.

Dieser Vorgang läuft in allen Unterverzeichnissen des
Bilderverzeichnisses ab. Beispielsweise definieren alle folgenden
Dateien das Bild ``eileen happy``::

    game/images/eileen happy.png
    game/images/Eileen Happy.jpg
    game/images/eileen/eileen happy.png

Wird ein Bilddateiname angegeben und das Bild nicht gefunden, wird das
Bilderverzeichnis durchsucht.

Das Bilderverzeichnis lässt sich mit :var:`config.image_directories`
und :var:`config.image_extensions` anpassen. Die Verzeichnisse in
:var:`config.image_directories` werden ebenfalls durchsucht, wenn ein
Bilddateiname angegeben wird.

.. _oversampling:

Oversampling
------------

Standardmäßig bestimmt die Pixelgröße eines Bildes die Größe, die es
bei der Anzeige einnimmt. Ist ein Bild beispielsweise 1920×1080 Pixel
groß und das Spiel über :func:`gui.init` auf 1920×1080 konfiguriert,
füllt das Bild den gesamten Bildschirm.

Ist Oversampling aktiviert, ist die Anzeigengröße kleiner, als die
Bildgröße vermuten ließe. Hat ein Bild etwa 3480×2160 Pixel und ein
Oversampling von 2, wird jede Achse halbiert und das Bild füllt
dasselbe 1920×1080-Fenster.

Das ist nützlich, wenn in ein Bild hineingezoomt werden soll und
zusätzliche Details benötigt werden. Oversampling eignet sich auch in
Kombination mit :var:`config.physical_width` und
:var:`config.physical_height`, um ein Spiel mit höher aufgelösten
Grafiken neu aufzulegen.

Oversampling wird automatisch aktiviert, wenn der Bildname vor der
Endung auf ein ``@`` gefolgt von einer Zahl endet. So ist etwa
:file:`eileen happy@2.png` 2-fach überabgetastet und
:file:`eileen happy@3.png` 3-fach. Alternativ lässt sich Oversampling
über das Schlüsselwortargument ``oversample`` von :func:`Image`
aktivieren.

Auch ein Verzeichnis kann festlegen, wie stark die darin liegenden
Bilder überabgetastet werden. Beispielsweise wird
:file:`images/@2/eileen happy.png` 2-fach überabgetastet.

.. _automatic-oversampling:

Ist auf ein Bild kein Oversampling angewendet, versucht Ren'Py
automatisch, überabgetastete Varianten zu finden. Wird das Spiel
beispielsweise mit einem Faktor größer als 1× und kleiner oder gleich
2× skaliert, sucht Ren'Py beim Laden von :file:`eileen happy.png` nach
:file:`eileen happy@2.png` und nutzt diese Datei, falls vorhanden. Bei
einer Skalierung größer als 2× sucht Ren'Py nach
:file:`eileen happy@4.png`, :file:`eileen happy@3.png` und
:file:`eileen happy@2.png`, nutzt den ersten Treffer und fällt sonst auf
:file:`eileen happy.png` zurück.

.. _image-statement:

Image-Anweisung
---------------

Die ``image``-Anweisung definiert ein Bild. Sie besteht aus einer
einzigen logischen Zeile, die mit dem Schlüsselwort ``image`` beginnt,
gefolgt von einem Bildnamen, einem Gleichheitszeichen ``=`` und einem
Displayable. Zum Beispiel::

    image eileen happy = "eileen_happy.png"
    image black = "#000"
    image bg tiled = Tile("tile.jpg")

    image eileen happy question = VBox(
        "question.png",
        "eileen_happy.png",
        )

Liegt eine Bilddatei nicht direkt im ``game``-Verzeichnis, musst du die
darunterliegenden Verzeichnisse angeben. Befindet sich das Bild etwa
unter :file:`game/eileen/happy.png`, schreibst du::

    image eileen happy = "eileen/happy.png"

Die ``image``-Anweisung wird zur Init-Zeit ausgeführt, bevor Menüs
angezeigt werden oder das ``start``-Label läuft. Steht sie nicht in
einem ``init``-Block, verhält sie sich wie ein ``init``-Block mit der
Priorität ``500``.

Siehe auch die :ref:`ATL-Variante der image-Anweisung <atl-image-statement>`.


.. _show-statement:

Show-Anweisung
==============

Die ``show``-Anweisung zeigt ein Bild auf einem Layer an. Sie besteht
aus einer einzigen logischen Zeile, die mit dem Schlüsselwort ``show``
beginnt, gefolgt von einem Bildnamen sowie null oder mehr
Eigenschaften.

Stimmt der Name exakt mit einem vorhandenen Bild überein, wird dieses
angezeigt. Andernfalls versucht Ren'Py, ein eindeutiges Bild zu finden,
das:

- denselben Tag wie in der ``show``-Anweisung hat,
- alle angegebenen Attribute besitzt und
- – falls bereits ein Bild mit demselben Tag angezeigt wird – die
  größte Anzahl gemeinsamer Attribute mit diesem Bild teilt.

Lässt sich kein eindeutiges Bild finden, tritt eine Exception auf.

Wird bereits ein Bild mit demselben Image-Tag auf dem Layer angezeigt,
ersetzt das neue Bild es. Andernfalls wird es über allen anderen
Bildern des Layers platziert (also am nächsten zum Nutzer). Diese
Reihenfolge lässt sich über ``zorder`` und ``behind`` ändern.

Die ``show``-Anweisung löst keine Interaktion aus. Damit das Bild dem
Nutzer tatsächlich angezeigt wird, muss eine Anweisung mit Interaktion
ausgeführt werden (wie ``say``, ``menu``, ``pause`` oder ``with``).

Die ``show``-Anweisung akzeptiert folgende Eigenschaften:

``as``
    Nimmt einen Namen entgegen. Dieser Name wird anstelle des
    Image-Tags verwendet, wenn das Bild angezeigt wird. Dadurch kann
    dasselbe Bild zweimal auf dem Bildschirm erscheinen.

``at``
    Nimmt ein oder mehrere durch Komma getrennte einfache Ausdrücke
    entgegen. Jeder Ausdruck muss zu einem Transform ausgewertet werden.
    Die Transforms werden von links nach rechts auf das Bild angewendet.

    Fehlt eine ``at``-Klausel, behält Ren'Py bereits angewendete
    Transforms bei, sofern sie mit ATL oder :class:`Transform` erstellt
    wurden. Ist kein Transform angegeben, wird das Bild mit dem
    :var:`default`-Transform angezeigt.

    Siehe :ref:`Ersetzen von Transforms <replacing-transforms>`, wie
    das Ersetzen der einem Tag zugeordneten Transforms die
    Transform-Eigenschaften verändern kann.

``behind``
    Nimmt eine durch Komma getrennte Liste aus einem oder mehreren
    Namen entgegen, die als Image-Tags interpretiert werden. Das Bild
    wird hinter allen aktuell angezeigten Bildern mit diesen Tags
    platziert.

``onlayer``
    Nimmt einen Namen entgegen und zeigt das Bild auf dem angegebenen
    Layer an.

``zorder``
    Nimmt eine Ganzzahl entgegen. Sie legt die relative Reihenfolge der
    Bilder innerhalb eines Layers fest (größere Zahlen liegen näher am
    Nutzer). In Ren'Py-Spielen wird dies selten benötigt, kann aber beim
    Portieren aus anderen Engines oder für ein Bild über späteren Bildern
    ohne ``zorder`` hilfreich sein.

Angenommen, folgende Bilder sind definiert::

    image mary night happy = "mary_night_happy.png"
    image mary night sad = "mary_night_sad.png"
    image moon = "moon.png"

Beispiele für ``show``-Anweisungen::

    # Einfaches show.
    show mary night sad

    # Da 'mary night sad' angezeigt wird, entspricht die folgende
    # Anweisung:
    # show mary night happy
    show mary happy

    # Bild auf der rechten Bildschirmseite anzeigen.
    show mary night happy at right

    # Dasselbe Bild zweimal anzeigen.
    show mary night sad as mary2 at left

    # Ein Bild hinter anderen anzeigen.
    show moon behind mary, mary2

    # Ein Bild auf einem nutzerdefinierten Layer anzeigen.
    show moon onlayer user_layer

Attributverwaltung
------------------

Wie oben gezeigt, lassen sich Attribute setzen, hinzufügen und
ersetzen.

Mit einem Minuszeichen können sie auch entfernt werden::

    # susan neutral anzeigen
    show susan

    # susan fröhlich anzeigen
    show susan happy

    # susan wieder neutral anzeigen
    show susan -happy

.. _show-expression-statement:

Show mit Ausdruck (Show expression)
-----------------------------------

Eine Variante der ``show``-Anweisung ersetzt den Bildnamen durch das
Schlüsselwort ``expression``, gefolgt von einem einfachen Ausdruck.
Dieser muss zu einem Displayable ausgewertet werden. Um es zu
verbergen, muss mit ``as`` ein Tag angegeben werden.

Zum Beispiel::

    show expression "moon.png" as moon

Show Layer
----------

Die ``show layer``-Anweisung wird zusammen mit der
:ref:`camera-Anweisung <camera>` weiter unten behandelt.

.. _scene-statement:

Scene-Anweisung
===============

Die ``scene``-Anweisung entfernt alle Displayables von einem Layer und
zeigt anschließend ein Bild auf diesem Layer an. Sie besteht aus dem
Schlüsselwort ``scene``, einem Bildnamen sowie null oder mehr
Eigenschaften. Das Bild wird wie bei ``show`` angezeigt und akzeptiert
dieselben Eigenschaften.

``scene`` wird häufig genutzt, um ein Bild auf dem Hintergrund-Layer
anzuzeigen. Zum Beispiel::

    scene bg beach

**Scene-Ausdruck.**
Wie ``show`` kann auch ``scene`` Ausdrücke anstelle von Bildnamen
entgegennehmen.

**Layer leeren.**
Wird der Bildname vollständig weggelassen, leert ``scene`` alle
Displayables eines Layers, ohne ein anderes Displayable anzuzeigen.

.. _hide-statement:

Hide-Anweisung
==============

Die ``hide``-Anweisung entfernt ein Bild von einem Layer. Sie besteht
aus dem Schlüsselwort ``hide``, einem Bildnamen sowie einer optionalen
Eigenschaft. Sie entnimmt dem Bildnamen den Image-Tag und verbirgt jedes
Bild auf dem Layer mit diesem Tag.

``hide``-Anweisungen sind selten nötig. Steht ein Sprite für einen
Charakter, wird ``hide`` nur benötigt, wenn der Charakter die Szene
verlässt. Ändert sich nur die Emotion, ist ``show`` vorzuziehen, da es
ein Bild mit demselben Tag automatisch ersetzt.

Die ``hide``-Anweisung akzeptiert folgende Eigenschaft:

``onlayer``
    Nimmt einen Namen entgegen und verbirgt das Bild auf dem angegebenen
    Layer.

Zum Beispiel::

    e "I'm out of here."

    hide eileen

Du solltest niemals schreiben::

    hide eileen
    show eileen happy

Schreibe stattdessen einfach::

    show eileen happy


.. _with-statement:

With-Anweisung
==============

Die ``with``-Anweisung wendet beim Wechsel der Szene einen
Übergangseffekt an, sodass das Ein- und Ausblenden von Bildern weniger
abrupt wirkt. Sie besteht aus dem Schlüsselwort ``with``, gefolgt von
einem einfachen Ausdruck, der zu einem Transition-Objekt oder dem
Sonderwert ``None`` ausgewertet wird.

Der Übergangseffekt wirkt zwischen dem Bildschirminhalt am Ende der
vorherigen Interaktion (ohne temporäre Screens und Displayables) und
dem aktuellen Szeneninhalt nach Ausführung der ``show``- und
``hide``-Anweisungen.

Die ``with``-Anweisung löst eine Interaktion aus. Deren Dauer wird vom
Nutzer gesteuert und kann vorzeitig beendet werden.

Eine vollständige Liste verwendbarer Übergänge findest du im Kapitel
:doc:`Übergänge <transitions>`.

Ein Beispiel für die ``with``-Anweisung::

    show bg washington
    with dissolve

    show eileen happy at left
    show lucy mad at right
    with dissolve

Das löst zwei Übergänge aus. Der erste nutzt ``dissolve``, um vom
vorherigen Bild auf den Washington-Hintergrund zu wechseln (standardmäßig
ein 0,5-Sekunden-Dissolve).

Der zweite Übergang folgt, nachdem Eileen und Lucy angezeigt wurden. Er
blendet vom reinen Hintergrund in die Szene mit allen drei Bildern über
– sodass beide neuen Figuren gleichzeitig einzublenden scheinen.

.. _with-none:

With None
---------

Im obigen Beispiel gibt es zwei Dissolves. Was aber, wenn der
Hintergrund sofort erscheinen soll und danach nur die beiden
Charaktere einblenden? Das bloße Weglassen des ersten ``with`` würde
alle drei Bilder gemeinsam einblenden – wir brauchen also einen Weg, das
sofortige Erscheinen auszudrücken.

Bei dem Sonderwert ``None`` ändert ``with`` sein Verhalten:
``with None`` löst eine verkürzte Interaktion aus, ohne das sichtbare
Bild zu verändern. Der nächste Übergang startet dann ab dem Zustand am
Ende dieser verkürzten Interaktion.

Im Beispiel::

    show bg washington
    with None

    show eileen happy at left
    show lucy mad at right
    with dissolve

findet nur ein einziger Übergang statt – vom Washington-Hintergrund zur
Szene mit allen drei Bildern.

With-Klausel von Scene-, Show- und Hide-Anweisungen
---------------------------------------------------

``show``, ``scene`` und ``hide`` akzeptieren eine optionale
``with``-Klausel am Ende derselben logischen Zeile, um einen Übergang
mit dem Ein- oder Ausblenden zu kombinieren. Sie beginnt mit ``with``,
gefolgt von einem einfachen Ausdruck.

Die Klausel entspricht einem vorangestellten ``with None`` gefolgt von
einer :ref:`with-Anweisung <with-statement>` mit dem Text der Klausel.
Zum Beispiel entspricht::

    show eileen happy at left with dissolve
    show lucy mad at right with dissolve

diesem Code::

    with None
    show eileen happy at left
    with dissolve

    with None
    show lucy mad at right
    with dissolve

Beachte, dass dies zwar auch für :ref:`show-screen-statement` und
:ref:`hide-screen-statement` gilt, :ref:`call-screen-statement` sich
aber anders verhält.

.. _camera:

Camera- und Show-Layer-Anweisungen
==================================

Die ``camera``-Anweisung erlaubt es, einen Transform oder
ATL-Transform auf einen gesamten Layer (etwa ``"master"``) anzuwenden,
mit einer Syntax wie::

    # Der flip-Transform muss einmal zu Spielbeginn definiert werden.
    transform flip:
        xzoom -1 yzoom -1

::

    camera at flip

oder::

    camera:
        xalign 0.5 yalign 0.5 rotate 180

Um Transforms von dem Layer zu entfernen, verwende::

    camera

Die ``camera``-Anweisung akzeptiert einen optionalen Layernamen
zwischen ``camera`` und ``at`` bzw. ``:``::

    camera mylayer at flip

Die ``show layer``-Anweisung ist eine ältere Version von ``camera`` mit
einigen Unterschieden, aber weiterhin nützlich::

    show layer master:
        blur 10

Die Unterschiede sind:

- ``camera`` propagiert den Transform-Zustand, während ``show layer``
  ihn zurücksetzt.

- Transforms aus ``show layer`` werden bei der nächsten
  ``scene``-Anweisung gelöscht, während ``camera``-Transforms bis zum
  expliziten Löschen erhalten bleiben.

- ``show layer`` erfordert einen Layernamen, während ``camera``
  standardmäßig den ``master``-Layer verwendet.


Fenster verbergen und anzeigen
==============================

Die ``window``-Anweisung steuert, ob ein Fenster angezeigt wird, wenn
kein Charakter spricht (etwa bei Übergängen und Pausen). ``window show``
blendet das Fenster ein, ``window hide`` blendet es aus.

Wird der optionale Übergang angegeben, wird er zum Ein- bzw. Ausblenden
genutzt; sonst gelten :var:`config.window_show_transition` und
:var:`config.window_hide_transition`. ``None`` als Übergang verhindert
den Übergang.

Das Fenster selbst wird über :var:`config.empty_window` angezeigt;
standardmäßig lässt dies den Erzähler einen leeren String sagen::

    show bg washington
    show eileen happy
    with dissolve

    window show dissolve

    "I can say stuff..."

    show eileen happy at right
    with move

    "... and move, while keeping the window shown."

    window hide dissolve

Bildfunktionen (Image Functions)
================================

.. include:: inc/image_func

Siehe auch
==========

:doc:`statement_equivalents` : Wie sich die meisten hier beschriebenen
Funktionen in einem Python-Kontext nutzen lassen.

:doc:`displayables` : Weitere Objekte zur Anzeige, vielfältiger als
einfache Bilder.
