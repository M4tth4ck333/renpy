.. _gesture:

Gesten (Gestures)
=================

Ren'Py enthält eine Gestenerkennung, die bei Verwendung eines
Touchscreens aktiviert ist. Dadurch lassen sich Gesten Funktionen
zuordnen, die sonst Tastatur und Maus erfordern würden.

Die Gestenerkennung klassifiziert Wischbewegungen zunächst in 8
Himmelsrichtungen: ``"n"``, ``"ne"``, ``"e"``, ``"se"``, ``"s"``,
``"sw"``, ``"w"`` und ``"nw"``. Norden liegt dabei in Richtung des
oberen Bildschirmrands. Anschließend verkettet sie die Wischbewegungen
mit ``"_"`` als Trennzeichen zu einem String. Wischt der Spieler zum
Beispiel nach unten und nach rechts, entsteht der String ``"s_e"``.

Vorausgesetzt :var:`config.dispatch_gesture` ist ``None``, wird die
Geste danach über :var:`config.gestures` einem Event zugeordnet. Wird
sie gefunden, wird sie mit :func:`renpy.queue_event` in die Warteschlange
eingereiht; andernfalls wird die Geste ignoriert.

Die Gestenerkennung ist nur aktiv, wenn ``"touch"`` in
:var:`config.variants` enthalten ist – was bei der Ausführung auf
einem Touchscreen-Gerät der Fall sein sollte.

.. var:: config.gestures = { "n_s_w_e_w_e" : "progress_screen" }

    Zuordnung von einer Geste zu dem durch sie ausgelösten Event.

.. var:: config.dispatch_gesture : Callable

    Die Funktion, die zum Weiterleiten (Dispatching) von Gesten
    verwendet wird. Ihr wird der rohe Gesten-String übergeben. Gibt sie
    einen Wert ungleich ``None`` zurück, endet die Interaktion.

.. include:: inc/gesture
