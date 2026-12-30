.. _displayables:

Displayables
============

Ein Displayable ist ein Objekt, das dem Nutzer angezeigt werden kann.
Ren'Py-Displayables lassen sich auf vielfältige Weise einsetzen:

- Zuweisung an einen Bildnamen über die ``image``-Anweisung.
- Hinzufügen zu einem Screen über die ``add``-Anweisung der
  Screen-Sprache.
- Zuweisung an bestimmte ``config``-Variablen.
- Zuweisung an bestimmte Style-Eigenschaften.

Erwartet eine Ren'Py-Funktion oder -Variable ein Displayable, können
verschiedene Werte übergeben werden:

- Ein Objekt vom Typ ``Displayable``, erzeugt durch den Aufruf einer der
  unten genannten Funktionen.
- Ein String mit einem Doppelpunkt ``:``. Solche Fälle sind selten;
  siehe dazu den Abschnitt :ref:`Displayable-Präfixe <displayable-prefix>`
  weiter unten.
- Ein String mit einem Punkt ``.``. Ein solcher String wird von
  :func:`Image` als Dateiname interpretiert.
- Eine Farbe. Sie kann als hexadezimaler Farbstring in der Form
  ``"#rgb"``, ``"#rgba"``, ``"#rrggbb"`` oder ``"#rrggbbaa"``, als
  :class:`Color` oder als Tupel ``(r, g, b, a)`` mit Ganzzahlen von
  ``0`` bis ``255`` angegeben werden. Farben werden an :func:`Solid`
  übergeben.
- Ein Bildname. Jeder andere String wird als Verweis auf ein Bild
  interpretiert – entweder über die ``image``-Anweisung definiert oder
  automatisch aus dem :ref:`images-Verzeichnis <images-directory>`
  übernommen.
- Eine Liste. Wird eine Liste übergeben, wird jedes Element wie unten
  beschrieben expandiert und geprüft, ob es mit einem Dateinamen oder
  Bildnamen übereinstimmt. Bei einem Treffer endet die Expansion und
  das gefundene Objekt wird wie oben beschrieben verarbeitet.

Strings können eine oder mehrere Ersetzungen in eckigen Klammern
enthalten, etwa ``"eileen [mood]"`` oder
``"eileen_[outfit]_[mood].png"``. Wird ein solcher String übergeben,
entsteht ein dynamisches Bild. Bei einem dynamischen Bild wird zu
Beginn jeder Interaktion (etwa bei ``say``-Anweisungen und Menüs) eine
:ref:`Text-Interpolation <text-interpolation>` durchgeführt. Der
entstehende String wird anschließend nach den obigen Regeln verarbeitet.

Enthält ein String ``"[prefix_]"``, wird diese Ersetzung durch jedes
der Style-Präfixe ersetzt, die dem aktuellen Displayable zugeordnet
sind.

.. _images:

Bilder (Images)
---------------

Das am häufigsten verwendete Displayable ist ``Image``, das eine Datei
vom Datenträger lädt und anzeigt. Da ``Image`` so häufig genutzt wird,
wird automatisch ein ``Image`` erzeugt, wenn in einem Kontext, der ein
Displayable erwartet, ein Dateiname als String steht. ``Image`` muss nur
dann direkt verwendet werden, wenn ein Bild mit Style-Eigenschaften
erzeugt werden soll.

.. include:: inc/im_image

::

    # Diese beiden Zeilen sind äquivalent.
    image logo = "logo.png"
    image logo = Image("logo.png")

    # Mit Image lässt sich eine Standardposition als Teil eines Bildes
    # festlegen.
    image logo right = Image("logo.png", xalign=1.0)

Wir empfehlen vor allem vier Bilddateiformate:

- AVIF
- WEBP
- PNG
- JPG

Sowie ein Vektorbildformat:

- SVG

Nicht-animierte GIF- und BMP-Dateien werden ebenfalls unterstützt,
sollten in modernen Spielen aber nicht mehr verwendet werden.

Das Laden eines ``Image`` von der Festplatte und dessen Dekodierung für
die Bildschirmausgabe dauert vergleichsweise lange. Auch wenn es nur
um Zehntel- oder Hundertstelsekunden geht, kann dies eine flüssige
Framerate verhindern und den Nutzer stören.

Da ein ``Image`` eine feste Größe hat und nicht auf Eingaben, den
Spielzustand oder den verfügbaren Platz reagiert, kann es vorab geladen
und in einem Speicherbereich abgelegt werden, der als Bild-Cache
(Image Cache) bekannt ist. Sobald ein ``Image`` dekodiert im Cache
liegt, lässt es sich schnell zeichnen.

Ren'Py versucht, künftig benötigte Bilder vorherzusagen, und lädt sie
vor ihrer Verwendung in den Bild-Cache. Wird Speicher für andere Bilder
benötigt, entfernt Ren'Py nicht mehr verwendete Bilder.

Standardmäßig cached Ren'Py vorausschauend Bilddaten im Umfang von bis
zu 8 Bildschirmen. (Bei einer Auflösung von 800×600 entspricht ein
Bildschirm einem 800×600-Bild, zwei 400×600-Bildern usw.) Dies lässt
sich über die Konfigurationsvariable :var:`config.image_cache_size`
ändern.

Auch wenn der genaue Verbrauch von Implementierungsdetails abhängt und
erheblicher Overhead entsteht, gilt als Faustregel: Jedes Pixel im
Bild-Cache belegt 4 Bytes Hauptspeicher und 4 Bytes Videospeicher.

SVG-Bilder
----------

Ren'Py unterstützt viele SVG-1.0-Bilder über die Bibliothek NanoSVG.
Zu den nicht unterstützten Funktionen gehören:

- ``text``-Elemente werden ignoriert. Wird der Text in einen Pfad
  umgewandelt, wird er gerendert.
- Eingebettete Bitmaps werden ignoriert.
- Skripte werden ignoriert.
- Animationen werden ignoriert.

Eine Liste der von NanoSVG unterstützten Funktionen findet sich
`hier <https://core.tcl-lang.org/tips/doc/trunk/tip/507.md>`__.

Es wird empfohlen, alles in einem SVG-Bild, das nicht korrekt gerendert
wird, in Pfade umzuwandeln.

Ren'Py rendert SVG-Bilder so, als hätte der virtuelle Bildschirm
96 DPI. Wird das Fenster vergrößert oder verkleinert, wird das
SVG-Bild entsprechend skaliert und :ref:`Oversampling <oversampling>`
verwendet, um es in der korrekten virtuellen Größe darzustellen.

So bleibt das SVG scharf, solange es nicht skaliert wird.

Bildähnliche Displayables (Image-Like Displayables)
---------------------------------------------------

Wir nennen diese Displayables „bildähnlich“, weil sie einen
rechteckigen Bereich auf dem Bildschirm einnehmen und nicht auf
Eingaben reagieren. Sie unterscheiden sich von normalen Bildern dadurch,
dass sie ihre Größe anpassen, um einen Bereich zu füllen (``Frame``,
``Tile`` und ``Solid``), oder dass der Nutzer ihre Größe festlegen kann
(``Composite``, ``Crop``, ``Null``). Es handelt sich nicht um
Image-Manipulatoren.

Bildähnliche Displayables akzeptieren
:ref:`Positions-Style-Eigenschaften <position-style-properties>`.

.. include:: inc/disp_imagelike

Text-Displayables
-----------------

Siehe :ref:`text-displayables`.


Dynamische Displayables
-----------------------

Dynamische Displayables zeigen anhand des Spielzustands ein
Kind-Displayable an.

Beachte, dass diese dynamischen Displayables stets ihren aktuellen
Zustand anzeigen. Daher nimmt ein dynamisches Displayable nicht an
einem Übergang teil (genauer gesagt zeigt es im alten und neuen Zustand
des Übergangs dasselbe an).

Konzeptuell sind dynamische Displayables für Inhalte gedacht, die sich
selten ändern, wenn ein so definiertes Bild außerhalb des Sichtbereichs
liegt (etwa ein Charakter-Editor). Für häufig wechselnde Dinge wie
Gesichtsausdrücke sind sie nicht ausgelegt.

.. include:: inc/disp_dynamic


Layer-Displayables
------------------

Layer-Displayables zeigen den Inhalt eines Layers anhand des
Spielzustands an. Sie sind für die Verwendung mit
:var:`config.detached_layers` vorgesehen.

Ähnlich wie dynamische Displayables zeigen die darin dargestellten
Layer stets ihren aktuellen Zustand. Deshalb nimmt der Inhalt eines
Layer-Displayables nicht an einem Übergang teil, es sei denn, der
Übergang zielt direkt auf den angezeigten Layer.

.. include:: inc/disp_layer

::

    # Ein neuer abgetrennter Layer für die Inhalte einer Übertragung.
    define config.detached_layers += [ "broadcast" ]

    # Ein Layer-Displayable, das einen Fernseher darstellt und den Broadcast-Layer zeigt.
    image tv = Window(Layer("broadcast"), background='#000', padding=(10, 10), style="default")

    image living_room = Placeholder('bg', text='living_room')
    image studio = Solid('7c7')
    image eileen = Placeholder('girl')

    label example:
        pause

        # Broadcast-Szene einrichten.
        scene studio onlayer broadcast
        with None

        # Neue Szene im Wohnzimmer beginnen.
        scene living_room

        # Fernseher in der unteren rechten Ecke des Bildschirms anzeigen.
        show tv:
          align (.75, .75) zoom .3

        # Eileen in der Übertragung anzeigen.
        show eileen onlayer broadcast

        # In das Wohnzimmer überblenden, während Eileen von rechts in den Fernseher tritt.
        with {'master': dissolve, 'broadcast': moveinright}
        pause


Layout-Boxen und Grids
----------------------

Layout-Boxen sind Displayables, die ihre Kinder auf dem Bildschirm
anordnen. Sie können die Kinder horizontal oder vertikal ausrichten
oder den Standard-Positionierungsalgorithmus verwenden.

Box-Displayables akzeptieren beliebig viele Positions- und
Schlüsselwortargumente. Positionsargumente sollten Displayables sein,
die als Kinder zur Box hinzugefügt werden. Schlüsselwortargumente sind
Style-Eigenschaften, die auf die Box angewendet werden.

Boxen akzeptieren :ref:`Positions-Style-Eigenschaften <position-style-properties>`
und :ref:`Box-Style-Eigenschaften <box-style-properties>`.

.. include:: inc/disp_box

::

    # Zwei Logos nebeneinander anzeigen.
    image logo hbox = HBox("logo.png", "logo.png")

    # Zwei Logos übereinander anzeigen.
    image logo vbox = VBox("logo.png", "logo.png")

    # Zwei Logos anzeigen. Da beide standardmäßig in der oberen linken
    # Ecke liegen, nutzen wir Image, um sie zu platzieren.
    image logo fixed = Fixed(
        Image("logo.png", xalign=0.0, yalign=0.0),
        Image("logo.png", xalign=1.0, yalign=1.0))


Das ``Grid``-Layout stellt seine Kinder in einem Raster auf dem
Bildschirm dar. Es akzeptiert
:ref:`Positions-Style-Eigenschaften <position-style-properties>` und die
Style-Eigenschaft :propref:`spacing`.

.. include:: inc/disp_grid

Effekte (Effects)
-----------------

Diese Displayables dienen zum Erzeugen bestimmter visueller Effekte.

.. include:: inc/disp_effects

Image-Manipulatoren (Image Manipulators)
----------------------------------------

:doc:`Image-Manipulatoren <im>` sind eine historische Art von
Displayables, die Transformationen oder Operationen ausschließlich auf
andere Bilder oder Image-Manipulatoren anwenden – nicht jedoch auf
andere Displayable-Arten.

Ein Image-Manipulator kann überall dort eingesetzt werden, wo ein
Displayable erwartet wird, aber nicht umgekehrt. Ein :func:`Image` ist
eine Art Image-Manipulator und kann daher überall dort verwendet werden,
wo ein Image-Manipulator erforderlich ist.

Ihre Verwendung ist historisch. Mehrere in ferner Vergangenheit
dokumentierte Image-Manipulatoren sollten nicht mehr genutzt werden, da
sie grundlegende Probleme aufweisen; im Allgemeinen bietet das
:func:`Transform`-Displayable (außer für :func:`im.Data`) ähnliche
Funktionen und behebt diese Probleme.

Eine Liste der Image-Manipulatoren findest du in der Dokumentation zu
:doc:`Image-Manipulatoren <im>`.

Platzhalter (Placeholders)
--------------------------

Das ``Placeholder``-Displayable wird verwendet, um bei Bedarf
Hintergrund- oder Charakterbilder darzustellen. Platzhalter werden im
Entwicklermodus automatisch genutzt, wenn ein undefiniertes Bild
verwendet wird. Sie lassen sich auch manuell einsetzen, wenn die
Standardwerte unpassend sind::

    # Standardmäßig wird der girl-Platzhalter verwendet.
    image sue = Placeholder("boy")

    label start:
        show sue angry
        "Sue" "How do you do? Now you gonna die!"

.. include:: inc/placeholder

.. _displayable-prefix:

Displayable-Präfixe (Displayable Prefixes)
------------------------------------------

Displayable-Präfixe ermöglichen es Entwicklern, eigene Displayables zu
definieren und sie überall dort in Ren'Py zu referenzieren, wo ein
Displayable verwendet werden kann. Ein Displayable mit Präfix ist ein
String mit einem Doppelpunkt. Links vom Doppelpunkt steht das Präfix,
rechts davon das Argument. Die Variable
:var:`config.displayable_prefix` ordnet ein Präfix einer Funktion zu.
Diese nimmt das Argument entgegen und gibt entweder ein Displayable
oder ``None`` zurück.

Beispielsweise lässt dieses Präfix ``big`` ein Bild doppelt so groß wie
das Original zurückgeben::

    init -10 python:
        def embiggen(s):
            return Transform(s, zoom=2)

        config.displayable_prefix["big"] = embiggen

``init -10`` stellt sicher, dass das Präfix definiert ist, bevor
irgendein Bild es verwendet. Danach lässt sich das Präfix bei der
Bilddefinition nutzen::

    image eileen big = "big:eileen happy"

oder an jeder anderen Stelle, an der ein Displayable benötigt wird.

Siehe auch
----------

:doc:`displaying_images` : Die Grundlagen, wie all diese Displayables
auf dem Bildschirm erscheinen.
