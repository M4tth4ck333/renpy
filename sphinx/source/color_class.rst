Farbklasse (Color Class)
========================

Ren'Py besitzt eine ``Color``-Klasse, mit der sich Farben zwischen
verschiedenen Farbräumen umrechnen oder verschiedene
farbtheoretische Operationen ausführen lassen. Farben sind unveränderlich
(immutable) und können überall dort verwendet werden, wo ein Farbtupel
erwartet wird.

Farbtupel arbeiten in einem von drei Farbräumen:

- RGB – Rot, Grün, Blau (Red, Green, Blue)
- HLS – Farbton, Helligkeit, Sättigung (Hue, Lightness, Saturation)
- HSV – Farbton, Sättigung, Wert (Hue, Saturation, Value)

Als Beispiel für mögliche Berechnungen ergeben alle folgenden Aufrufe ein
kräftiges Grün::

    # Standard-Ren'Py-Farben.
    Color("#0f0")
    Color("#00ff00")
    Color((0, 255, 0, 255))

    # Umrechnung aus anderen Farbräumen.
    Color(hls=(.333, 0.5, 1.0))
    Color(hsv=(.333, 1.0, 1.0))

    # Wandelt Rot über eine Methode, die eine neue Farbe zurückgibt, in Grün um.
    Color("#f00").rotate_hue(.333)

.. include:: inc/color
