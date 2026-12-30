==============
Layered Images
==============

Wenn ein Sprite-Set einen gewissen Komplexitätsgrad erreicht, kann es
unhandlich werden, jede mögliche Kombination zu definieren. Ein
Charakter mit 4 Outfits, 4 Frisuren und 6 Emotionen hat bereits 96
mögliche Kombinationen. Für jede einzelne Kombination statische
Bilder anzulegen, würde viel Speicherplatz und Programmierzeit
verbrauchen.

Um diesen Anwendungsfall abzudecken, bietet Ren'Py eine Möglichkeit,
ein Bild aus mehreren Sprites zu definieren, die in Ebenen
(Layers) organisiert sind. (Gemeint sind hier Ebenen wie in einem
Bildbearbeitungsprogramm wie Photoshop oder GIMP – nicht die Ebenen,
die an anderer Stelle in Ren'Py verwendet werden.) Elemente dieser
Ebenen lassen sich über :ref:`Attribute <concept-image>` auswählen,
die dem Bild übergeben werden, oder über Bedingungen, die zur
Laufzeit ausgewertet werden.

Solche Bilder lassen sich über die ``layeredimage``-Anweisung in einer
eigenen Syntax deklarieren. Das Objekt :func:`LayeredImage` ist die
Python-Alternative dazu; es ist kein :doc:`Displayable <displayables>`,
kann aber einer ``image``-Anweisung zugewiesen und wie ein solches
verwendet werden.

Am Ende dieser Seite finden sich Hinweise und Anwendungsbeispiele.

Layered Images definieren
=========================

Die Sprache zum Definieren von Layered Images besteht nur aus wenigen
Anweisungen für die Ebenen. Das folgende Beispiel ist zwar wenig
praxisnah, aber technisch korrekt und umreißt die
``layeredimage``-Syntax::

    layeredimage augustina:
        zoom 1.4
        at recolor_transform

        always:
            "augustina_base"

        attribute base2 default

        group outfit:
            attribute dress default:
                "augustina_dress"
            attribute uniform
            attribute psychedelic:
                image:
                    "augustina_dress"
                    matrixcolor TintMatrix("#f00")
                    linear 1 matrixcolor TintMatrix("#0f0")
                    linear 1 matrixcolor TintMatrix("#00f")
                    repeat

        group face auto:
            pos (100, 100)
            attribute neutral default

    label start:
        show augustina # displaying dress and neutral
        aug "I like this dress."

        show augustina happy # auto-defined in the auto group
        aug "But what I like even more..."

        show augustina uniform -happy # uniform replaces dress, neutral replaces happy
        aug "Is this uniform !"

.. _layeredimage-statement:

Layeredimage
------------

Die ``layeredimage``-Anweisung eröffnet den Reigen. Sie ist Teil der
Ren'Py-Skriptsprache und läuft zur :ref:`Init-Zeit <init-phase>`.
Wie die :ref:`ATL-Image-Anweisung <atl-image-statement>` nimmt sie
einen Bildnamen entgegen und öffnet einen Block, dessen Inhalt sich
allerdings stark unterscheidet. Der Bildname darf wie jeder andere
Bildname in Ren'Py Leerzeichen enthalten.

In den Block passen die weiter unten beschriebenen Anweisungen sowie
die folgenden optionalen Eigenschaften:

`image_format`
    Ist ein angegebenes Bild ein String und wird diese Eigenschaft
    übergeben, wird der Bildname in ``image_format`` interpoliert, um
    eine Bilddatei zu bilden. ``"sprites/eileen/{image}.png"`` sucht
    das Bild beispielsweise in einem Unterverzeichnis von ``sprites``.
    (Wird nicht von ``auto``-Gruppen verwendet, da diese nach
    definierten Bildern und nicht nach Bilddateien suchen.)

`format_function`
    Eine Funktion, die anstelle von
    :func:`layeredimage.format_function` genutzt wird, um die
    Bildinformationen bei der Bilddefinition zur Init-Zeit in ein
    Displayable zu formatieren.

`attribute_function`
    Eine Funktion oder ein Callable, mit dem sich anpassen lässt,
    welche Attribute am Ende angezeigt werden. Sie wird mit der Menge
    der an das Bild übergebenen Attribute aufgerufen und soll die
    Menge der Attribute zurückgeben, die zur Ebenenauswahl genutzt
    werden soll. Damit lassen sich komplexe Abhängigkeiten zwischen
    Attributen ausdrücken oder Attribute zufällig wählen. Siehe
    :ref:`attribute-selection-process` für Details dazu, wann und wie
    sie aufgerufen wird.

`at`
    Ein Transform oder eine Liste von Transforms, die auf das
    Layered Image angewendet werden. Kann auch als ``at transform:``
    gefolgt von einem ATL-Block verwendet werden, um ein
    ATL-Transform für das Layered Image zu definieren.

:ref:`Transform-Eigenschaften <transform-properties>`
    Falls angegeben, wird daraus ein Transform konstruiert und auf das
    Displayable angewendet.

`offer_screen`
    Ist dies ``True``, platziert und skaliert das Layered Image seine
    Kinder mit variabler Größe so, als stünde ihm die gesamte
    Bildschirmfläche des Spiels zur Verfügung. Ist es ``False``,
    berücksichtigt es die tatsächlich verfügbare Fläche (die etwa in
    einer ``hbox`` mit anderen Elementen kleiner ist), sodass die
    Darstellung nicht bei jedem Anzeigen identisch ist.

    Bei ``None`` (Standard) greift der Wert auf
    :var:`config.layeredimage_offer_screen` zurück (standardmäßig
    ``True``).

Always
------

Die ``always``-Anweisung deklariert ein Bild, das innerhalb des
Layered Images immer angezeigt wird und keinem Attribut zugeordnet
ist. Sie muss ein Displayable erhalten und kann zusätzlich
Eigenschaften annehmen. Beide können in derselben Zeile oder in einem
Block stehen. Das Displayable lässt sich über das Schlüsselwort
``image:`` gefolgt von einem ATL-Block deklarieren (ähnlich der
:ref:`ATL-Image-Anweisung <atl-image-statement>`).

Die ``always``-Anweisung akzeptiert folgende Eigenschaften:

`when`
    Ein :ref:`when`-Ausdruck in Klammern. Falls angegeben, wird diese
    Ebene nur angezeigt, wenn die für das Layered Image aufgerufenen
    Attribute den ``when``-Ausdruck erfüllen.

:ref:`Transform-Eigenschaften <transform-properties>`
    Falls angegeben, wird daraus ein Transform konstruiert und auf das
    Displayable angewendet.

`at`
    Ein Transform oder eine Liste von Transforms, die auf das
    angegebene Displayable angewendet werden. Kann auch als
    ``at transform:`` gefolgt von einem ATL-Block verwendet werden.

If
^^

Die ``if``-Anweisung (bzw. ``if``-``elif``-``else``) erlaubt es,
eine oder mehrere Bedingungen anzugeben, die zur Laufzeit
ausgewertet werden. Jeder Bedingung ist ein Displayable zugeordnet;
es wird das Displayable der ersten wahren Bedingung angezeigt. Ist
keine Bedingung wahr, wird – falls angegeben – die ``else``-Ebene
angezeigt.

Ein vollständigeres Beispiel für eine ``if``-Anweisung::

    if glasses == "evil":
        "augustina_glasses_evil"
    elif glasses == "normal":
        "augustina_glasses"
    elif glasses == "funky":
        "augustina_glasses_clown"
    else:
        "augustina_nose_mark"

Jeder Zweig muss ein Displayable erhalten (optional mit der oben
beschriebenen ``image:``-Syntax) und kann folgende Eigenschaften
annehmen:

`when`
    Ein :ref:`when`-Ausdruck in Klammern.

:ref:`Transform-Eigenschaften <transform-properties>`
    Falls vorhanden, wird daraus ein Transform konstruiert und auf das
    Displayable angewendet.

`at`
    Ein Transform oder eine Liste von Transforms, die auf das
    Displayable angewendet werden.

Beim Ausführen der ``layeredimage``-Anweisung wird die
``if``-Anweisung in ein :func:`ConditionSwitch` umgewandelt.

.. var:: layeredimage.predict_all = None

    Legt den Wert von ``predict_all`` für die ``ConditionSwitch``-Objekte
    fest, die aus ``if``-Anweisungen in Layered Images entstehen.

Solange ``predict_all`` nicht wahr ist, sollte die Bedingung der
``if``-Anweisung nicht geändert werden, während das Layered Image
angezeigt wird oder gleich angezeigt werden soll, da dies zu einem
nicht vorhergesagten Bildladen führt. Gedacht ist dies für
Charakter-Anpassungen, die sich selten ändern.

Attribute
---------

Die ``attribute``-Anweisung fügt ein Displayable hinzu, das Teil des
entstehenden Bildes ist, wenn das angegebene Attribut zum Anzeigen
verwendet wird. Im obigen Beispiel sorgt ``show augustina dress``
dafür, dass ``"augustina_dress"`` als Teil von ``"augustina"``
angezeigt wird.

Eine ``attribute``-Klausel nimmt einen Attributnamen entgegen (ein
Wort bzw. eine Bildnamenskomponente, siehe
:ref:`elements-of-statements`). Sie kann außerdem zwei
Schlüsselwörter enthalten: ``default`` gibt an, dass das Attribut
standardmäßig aktiv ist, sofern kein Attribut derselben Gruppe
aufgerufen wird. ``null`` verhindert, dass der Klausel ein
Displayable zugewiesen wird – nützlich für Buchführung und
bedingte Anzeige über ``when``, ``attribute_function``,
:var:`config.adjust_attributes` oder
:var:`config.default_attribute_callbacks`.

Derselbe Attributname kann in mehreren ``attribute``-Klauseln (sowie
in automatisch definierten Attributen von ``auto``-Gruppen)
verwendet werden; alle zugehörigen Displayables werden dann
gleichzeitig angezeigt (steuern lässt sich das über ``when``).

Ein Displayable kann (optional mit ``image:``) angegeben werden. Wird
keines explizit genannt, wird es aus dem Namen des Layered Images,
der Gruppe (falls vorhanden), der Variante der Gruppe oder des
Attributs (falls vorhanden) und dem Attribut berechnet. Siehe
:ref:`pattern <layeredimage-pattern>`.

Die ``attribute``-Anweisung akzeptiert folgende Eigenschaften:

`when`
    Ein :ref:`when`-Ausdruck in Klammern.

:ref:`Transform-Eigenschaften <transform-properties>`
    Falls vorhanden, wird daraus ein Transform konstruiert und auf die
    Ebene angewendet.

`at`
    Ein Transform oder eine Liste von Transforms, die auf die Ebene
    angewendet werden.

`variant`
    Ein Wort, das bei der Suche nach einem Displayable für das
    Attribut (mit Unterstrich) vorangestellt wird. Nur gültig für
    Attribute ohne eigenes Displayable, die nicht bereits in einer
    Gruppe mit Variante liegen.

Die Prüfung der ``when``-Klausel basiert auf der Attributliste des
resultierenden Bildes (wie :ref:`hier <concept-image>` erläutert),
**verändert diese Liste aber nicht**::

    layeredimage eileen:
        attribute a
        attribute b default when not a
        attribute c default when not b

Hier sind ``b`` und ``c`` *immer* Teil der Attributliste (durch
``default``). Bei ``show eileen a`` wird ``a`` angezeigt und ``b``
wegen ``when`` nicht – ``b`` bleibt aber in der Attributliste,
sodass auch ``c`` nicht angezeigt wird.

Group
-----

Die ``group``-Anweisung fasst Attribute zusammen und macht sie
gegenseitig ausschließend. Stehen ``a`` und ``b`` in derselben
Gruppe, ist es ein Fehler, beide gleichzeitig anzugeben (z. B.
``show eileen a b``), außer die Gruppe ist ``multiple``. Beim
Aufruf von ``a`` wird ``b`` ausgeblendet und umgekehrt. Mehrere
``attribute``-Klauseln mit demselben Namen sind jedoch *auch
innerhalb derselben Gruppe* zulässig und gelten als ein Attribut mit
mehreren Sprites (siehe Ende dieses Abschnitts).

Die ``group``-Anweisung nimmt einen Namen entgegen. Dieser wird vor
allem zur Erzeugung der Standardnamen der Attribute in der Gruppe
verwendet.

Der Gruppenname ``multiple`` ist reserviert und macht die Gruppe zu
einer ``multiple``-Gruppe. Dann greift keine Exklusivität für die
darin deklarierten Attribute. Das ist praktisch, um mehrere nicht
exklusive Attribute automatisch zu definieren oder gemeinsame
Eigenschaften zuzuweisen. Es steht im Konflikt mit ``default`` an
einem Attribut. Beachte, dass sich ``multiple``-Gruppen stark von
normalen Gruppen unterscheiden und insbesondere als namenlos gelten.

Auf den Namen kann das Schlüsselwort ``auto`` folgen. Nach dem
Deklarieren aller expliziten Attribute scannt Ren'Py dann die
Bildliste nach Treffern für das Muster der Gruppe (siehe
:ref:`unten <layeredimage-pattern>`), wobei die an das
Layered Image übergebene ``format_function`` ignoriert wird. Alle
gefundenen Bilder (außer denen expliziter Attribute) werden dann
wie per ``attribute``-Anweisung zur Gruppe hinzugefügt. Siehe
:ref:`layeredimage-examples`.

Nach diesem optionalen Schlüsselwort können in der ersten Zeile
Eigenschaften stehen, und es kann ein Block mit Eigenschaften und
Attributen folgen.

Die ``group``-Anweisung akzeptiert dieselben Eigenschaften wie
``attribute`` (``when``, ``at`` usw.) und reicht sie an die
Attribute weiter, sofern diese sie nicht überschreiben. Zwei
Eigenschaften sind für Gruppen spezifisch:

`variant`
    Ähnlich wie bei ``attribute``, darf aber nicht sowohl an der
    Gruppe *als auch* an Attributen darin stehen. Dient zur
    automatischen Erzeugung von Bildnamen für Attribute ohne eigenes
    Displayable sowie im Suchmuster für ``auto``-Gruppen.

`prefix`
    Ein Präfix, das mit Unterstrich mit manuell oder automatisch
    definierten Attributnamen verknüpft wird. Bei ``prefix leftarm``
    und ``attribute hip`` zeigt ``show eileen leftarm_hip`` das
    Attribut an.

Ein Attribut kann auch Teil mehrerer Gruppen sein und ist dann mit
jedem anderen Attribut aus jeder dieser Gruppen inkompatibel. Das
hilft etwa bei einem ``dress``-Attribut, damit es sowohl Oberteil
als auch Hose ausblendet::

    layeredimage eileen:
        attribute base default
        group bottom:
            attribute jeans default
            attribute dress null
        group top:
            attribute shirt default
            attribute dress

Werden mehrere ``group``-Blöcke mit demselben Namen in demselben
Layered Image definiert, gelten sie als Teile einer einzigen Gruppe.
Beispiel::

    layeredimage eileen sitting:
        attribute base default
        group arms variant behind:
            attribute on_hips
            attribute on_knees
            attribute mixed
        attribute table default
        group arms variant infront:
            attribute on_table default
            attribute holding_margarita
            attribute mixed

Hier enthält ``eileen_sitting_arms_behind_mixed.png`` ihren linken
Arm hinter dem Tisch und ``eileen_sitting_arms_infront_mixed.png``
ihren rechten Arm auf dem Tisch. Bei ``show eileen sitting mixed``
werden beide Bilder gleichzeitig angezeigt. ``on_hips`` und
``on_table`` sind inkompatibel, weil sie zur selben Gruppe
gehören.

.. _when:

When
====

Ein ``when``-Ausdruck beschreibt eine boolesche Bedingung über die
aktuell aktiven Attribute des Layered Images.

Er besteht aus einem oder mehreren Attributnamen, verknüpft mit
``and`` und ``or`` sowie optional negiert mit ``not``. Klammern
legen die Priorität fest.

Beispiel::

    always:
        "eileen_red_dress"
        when b and not c
        # the image will be shown when attribute b is active and attribute c is not

    if var:
        "eileen_blue_ribbon"
        when not (a or b)
        # the image will be shown when the var variable is true
        # and neither attributes a nor b are active

    attribute a:
        "eileen_a"
        when b or e
        # the image will be shown when attribute "a" is active
        # and either attribute "b" or "e" are active

Veraltete Eigenschaften (Deprecated Properties)
----------------------------------------------

Die folgenden Eigenschaften von ``always``, ``if`` und
``attribute`` sind veraltet, können aber in älteren Spielen vor
Einführung von ``when`` vorkommen. Sie funktionieren noch, ``when``
wird jedoch bevorzugt.

`if_all`
    String oder Liste von Strings mit Attributnamen. Die Ebene wird
    nur angezeigt, wenn alle genannten Attribute aktiv sind.

`if_any`
    String oder Liste von Strings mit Attributnamen. Die Ebene wird
    nur angezeigt, wenn mindestens eines der genannten Attribute aktiv
    ist.

`if_not`
    String oder Liste von Strings mit Attributnamen. Die Ebene wird
    nur angezeigt, wenn keines der genannten Attribute aktiv ist.

Zur Umstellung auf ``when`` lässt sich::

  if_any ["a", "b"]
  if_all ["c", "d"]
  if_not ["e", "f"]

kürzer schreiben als::

  when (a or b) and c and d and not (e or f).


.. _layeredimage-pattern:

Muster und Format-Funktion (Pattern and format function)
========================================================

Das Muster, mit dem Bilder für Attribute ohne explizites
Displayable gesucht werden, besteht aus:

- dem Namen des Layered Images (Leerzeichen durch Unterstriche
  ersetzt),
- dem Namen der Gruppe (falls in einer Nicht-``multiple``-Gruppe),
- dem Namen der Variante (falls vorhanden),
- dem Namen des Attributs,

alles mit Unterstrichen verbunden. Bei einem Layered Image namens
``"augustina work"`` und der Gruppe ``"eyes"`` passt das Muster
``augustina_work_eyes_<Attribut>``. Mit der Variante ``blue`` passt
``augustina_work_eyes_blue_<Attribut>``. Im Beispiel::

    layeredimage augustina work:
        group eyes variant blue:
            attribute closed

ist das Attribut mit dem Bild ``"augustina_work_eyes_blue_closed"``
verknüpft (z. B. :file:`augustina_work_eyes_blue_closed.png` oder
explizit per :ref:`image-statement` definiert).

Dieses Musterverhalten lässt sich über eine ``format_function``
ändern; intern nutzt Ren'Py :func:`layeredimage.format_function`.

.. include:: inc/li_ff

Beachte, dass eine übergebene ``format_function`` **nicht** ändert,
wie ``auto``-Gruppen ihre Bilder suchen: Sie verwenden stets das oben
beschriebene Muster.

Proxying Layered Images
=======================

Manchmal ist es sinnvoll (oder nötig), ein Layered Image per Proxy
an mehreren Stellen zu nutzen – etwa für eine transformierte
Variante oder als Side-Image.

Das Objekt :func:`LayeredImageProxy` dupliziert ein Layered Image.
Beispiel::

    image dupe = LayeredImageProxy("augustina")

Es akzeptiert auch ein Transform-Argument, was sich für Side-Images
anbietet::

    image side augustina = LayeredImageProxy("augustina", Transform(crop=(0, 0, 362, 362), xoffset=-80))

Vergleiche::

    image sepia_augustina_one = Transform("augustina", matrixcolor=SepiaMatrix())
    image sepia_augustina_two = LayeredImageProxy("augustina", Transform(matrixcolor=SepiaMatrix()))

``sepia_augustina_one`` ist eine Sepia-Version der
*Originalversion* von ``"augustina"`` (ohne Attribute).
``sepia_augustina_two`` nimmt dagegen beliebige Attribute von
``"augustina"`` entgegen und wendet den Sepia-Effekt auf das
Ergebnis an. Kannst du::

    show augustina happy eyes_blue dress

aufrufen, dann gilt:

- ``show sepia_augustina_one happy eyes_blue dress`` funktioniert
  nicht, weil ``Transform`` keine Attribute annimmt.
- ``show sepia_augustina_two happy eyes_blue dress`` funktioniert
  und zeigt ``"augustina happy eyes_blue dress"`` in Sepia.

.. include:: inc/li_proxy

.. _attribute-selection-process:

Auswahl der anzuzeigenden Attribute
===================================

Mehrere Faktoren beeinflussen, was nach einer
:ref:`show-statement`-Anweisung angezeigt wird. In dieser Reihenfolge
läuft die Attributauswahl ab:

- Die ``show``-Anweisung liefert die anfängliche Attributmenge nach
  dem Image-Tag.
- Existiert eine passende Funktion in
  :var:`config.adjust_attributes`, wird sie aufgerufen und kann die
  Menge ersetzen.
- Existiert ein passender Callback in
  :var:`config.default_attribute_callbacks` und sind dessen
  Auslösebedingungen erfüllt, kann er Attribute hinzufügen.

Diese Schritte sind nicht spezifisch für Layered Images; erst danach
bestimmt Ren'Py, welches Bild (Layered Image, Live2D usw.)
angezeigt wird.

- Danach werden die Attribute mit denen des Layered Images
  zusammengeführt (unbekannte Attribute lösen Fehler aus). Dabei
  greifen bereits einige Inkompatibilitäten (z. B. Gruppen), aber
  noch nicht ``when``-Klauseln.
- Wurde eine ``attribute_function`` angegeben, wird sie mit der
  verbleibenden Attributmenge aufgerufen.
- Abschließend werden alle Inkompatibilitätsregeln des Layered Images
  vollständig angewendet und die verbleibenden Attribute angezeigt.

Hinweise
========

**Unterstriche in Bilddateinamen verwenden.**

Standardmäßig trennen Layered Images Namensbestandteile mit
Unterstrichen. Leerzeichen in Dateinamen können später zu Problemen
führen, weil Ren'Py bei exakt passendem Namen direkt das einzelne
Sprite anzeigt und das Layered Image umgeht. Mit einem eigenen Tag
für jedes Sprite entfällt dieses Problem.

**Zuschneiden der Ebenen ist nicht nötig.**

Ren'Py schneidet Bilder vor dem Laden in den RAM automatisch auf die
Bounding-Box nicht transparenter Pixel zu. Bei korrekter Vorhersage
bringen manuelle Zuschnitte meist kaum Vorteile.

**Layered Images sollten keine Daten nutzen, die sich zur Laufzeit ändern.**

Abgesehen von den Bedingungen in ``if``-Anweisungen werden alle
Ausdrücke in einem ``layeredimage``-Block zur Init-Zeit ausgewertet
(das gilt auch für ``format_function``, nicht aber für ATL-Transforms,
:var:`config.adjust_attributes`,
:var:`config.default_attribute_callbacks` oder
``attribute_function``).

**Die richtige Syntax wählen**

- Immer sichtbares Sprite: ``always`` oder ``attribute x default``.
- Abhängig von ``show``-Attributen: ``attribute`` (in/außerhalb von
  ``group`` oder implizit in ``auto``).
- Abhängig von einer Python-Variable/Bedingung: ``if``.
- Abhängig von beidem: alle Varianten als Attribute deklarieren und
  :var:`config.adjust_attributes` verwenden.


.. _layeredimage-examples:

Beispiele
=========

**Muster und auto-Gruppen**

Aus den folgenden Dateien in ``images/`` (oder einem Unterordner)
und dem Skript:

.. code-block:: none

    francis_base.png
    francis_face_neutral.png
    francis_face_angry.png
    francis_face_happy.png
    francis_face_very_happy.png
    francis_face annoyed.png
    francis_supersad.png

::

    layeredimage francis:
        attribute base default
        group face auto:
            attribute neutral default
        attribute supersad image:
            "#00c3"
            xysize (100, 100)

deklariert ``francis`` das Standardattribut ``base`` und verknüpft
es über das :ref:`Muster <layeredimage-pattern>` mit
``"francis_base"``.

In der Gruppe ``face`` erhält das explizite Attribut ``neutral``
``"francis_face_neutral"``.

Da ``face`` eine ``auto``-Gruppe ist, werden anschließend passende
Bilder gesucht: ``"francis_face_angry"``, ``"francis_face_happy"``
und ``"francis_face_very_happy"`` werden als ``angry``, ``happy``
und ``very_happy`` ergänzt. ``annoyed`` wird nicht definiert, weil
``"francis_face annoyed"`` ein Leerzeichen statt eines Unterstrichs
enthält.

Für ``supersad`` ist explizit ein Displayable angegeben, sodass kein
Muster gesucht wird. ``"francis_supersad"`` und
``"francis_face annoyed"`` werden zwar über das normale
:ref:`Protokoll <images-directory>` automatisch definiert, aber im
Layered Image nicht verwendet.

So spart das Muster Code und erlaubt geometrisches Wachstum des
Sprite-Sets ohne Skriptänderungen.


**Dynamik in Attributen**

Beispiel für variablenabhängige Attribute (wie unter „Hinweise“)::

    layeredimage eileen:
        attribute base default
        group outfit auto
        group ribbon prefix ribbon:
            attribute red
            attribute blue

    default eileen_ribbon_color = "red"

    init python:
        def eileen_adjuster(names):
            atts = set(names[1:])
            if "ribbon" in atts:
                atts.remove("ribbon")
                atts.add("ribbon_" + eileen_ribbon_color)
            return names[0], *atts

    define config.adjust_attributes["eileen"] = eileen_adjuster


**Gruppen in when einbeziehen**

Die Eigenschaft ``when`` erlaubt keinen Gruppennamen. Hat eine Gruppe
kein Standardattribut, lässt sich ein ``null default``-Attribut
ergänzen, das aktiv ist, solange kein anderes Attribut der Gruppe
angezeigt wird::

    layeredimage eliza:
        attribute head_and_hair default
        group top auto
        group headtop prefix headtop:
            attribute notop null default
            attribute hat
            attribute cap
        attribute hair_patch when notop

Hier zeigt ``hair_patch`` genau dann zusätzlichen Haarbereich über
dem Oberteil, wenn kein Hut/keine Mütze aktiv ist.
