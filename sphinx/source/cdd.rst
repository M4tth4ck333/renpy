.. _udd:
.. _cdd:

==========================================
Entwicklerdefinierte Displayables (UUD/CDD)
==========================================

Die komplexeste, aber zugleich mächtigste Art, das Verhalten von Ren'Py
anzupassen, ist die Verwendung eines entwicklerdefinierten Displayables
(Creator-Defined Displayable). Ein solches Displayable darf beliebige
:doc:`pygame-Events <pygame_events>` entgegennehmen. Es kann außerdem
andere Displayables rendern und sie an beliebigen Stellen auf dem
Bildschirm platzieren. Dadurch eignet es sich für 2D-Minispiele, die sich
mit den Standardwerkzeugen von Ren'Py nicht abbilden lassen. (Siehe aber
auch den Abschnitt :doc:`Sprites <sprites>`, der einen höherwertigen Weg
für viele dieser Anwendungsfälle beschreibt.)

Entwicklerdefinierte Displayables werden vollständig in Python
programmiert; vor dem Erstellen wird eine solide Praxis in
objektorientierter Python-Programmierung empfohlen.

Beispiel
========

Hier ist ein Beispiel für ein entwicklerdefiniertes Displayable. Es
ändert das Rendering seines Kindes mit einem Alpha-Wert, der durch den
Abstand des Mauszeigers zur Mitte des Kindes bestimmt wird. ::

    init python:

        import math

        class Appearing(renpy.Displayable):

            def __init__(self, child, opaque_distance, transparent_distance, **kwargs):

                # Zusätzliche Properties an den Konstruktor von
                # renpy.Displayable weiterreichen.
                super(Appearing, self).__init__(**kwargs)

                # Das Kind-Displayable.
                self.child = renpy.displayable(child)

                # Der Abstand, bei dem das Kind voll deckend bzw. voll
                # transparent wird. Ersterer muss kleiner sein als letzterer.
                self.opaque_distance = opaque_distance
                self.transparent_distance = transparent_distance

                # Der Alpha-Kanal des Kindes.
                self.alpha = 0.0

                # Breite und Höhe von uns selbst und unserem Kind.
                self.width = 0
                self.height = 0

            def render(self, width, height, st, at):

                # Einen Transform erstellen, der den Alpha-Kanal des
                # Kindes anpassen kann.
                t = Transform(child=self.child, alpha=self.alpha)

                # Ein Render vom Kind erzeugen.
                child_render = renpy.render(t, width, height, st, at)

                # Größe des Kindes ermitteln.
                self.width, self.height = child_render.get_size()

                # Das Render erzeugen, das wir zurückgeben.
                render = renpy.Render(self.width, self.height)

                # Das Render des Kindes in unser Render blitten (zeichnen).
                render.blit(child_render, (0, 0))

                # Render zurückgeben.
                return render

            def event(self, ev, x, y, st):

                # Abstand zwischen der Mitte dieses Displayables und dem
                # Mauszeiger berechnen. x und y liegen relativ zur oberen
                # linken Ecke des Displayables vor.
                distance = math.hypot(x - (self.width / 2), y - (self.height / 2))

                # Anhand des Abstands einen Alpha-Wert bestimmen.
                if distance <= self.opaque_distance:
                    alpha = 1.0
                elif distance >= self.transparent_distance:
                    alpha = 0.0
                else:
                    alpha = 1.0 - 1.0 * (distance - self.opaque_distance) / (self.transparent_distance - self.opaque_distance)

                # Falls sich Alpha geändert hat, ein Neuzeichnen auslösen.
                if alpha != self.alpha:
                    self.alpha = alpha
                    renpy.redraw(self, 0)

                # Event an unser Kind weiterreichen.
                return self.child.event(ev, x, y, st)

            def visit(self):
                return [ self.child ]

Um das entwicklerdefinierte Displayable zu nutzen, können wir eine Instanz
davon erzeugen und sie dem Screen hinzufügen. ::

    screen alpha_magic:
        add Appearing("logo.png", 100, 200):
            xalign 0.5
            yalign 0.5

    label start:
        show screen alpha_magic

        "Kannst du das Logo finden?"

        return


renpy.Displayable
=================

Ein entwicklerdefiniertes Displayable entsteht durch Unterklassenbildung
von ``renpy.Displayable``. Es muss die Methode ``render`` überschreiben
und kann weitere Methoden überschreiben.

Ein Displayable-Objekt muss picklable sein – es darf also keine Referenzen
auf Objekte enthalten, die nicht gepickelt werden können. Vor allem
dürfen ``Render``-Objekte nicht in einem entwicklerdefinierten
Displayable gespeichert werden.

Da wir erwarten, dass du die Methoden der Displayable-Klasse
überschreibst, stellen wir sie mit dem Parameter ``self`` dar.

.. class:: renpy.Displayable

    Basisklasse für entwicklerdefinierte Displayables.

    .. method:: __init__(**properties)

        Eine Unterklasse kann den Konstruktor überschreiben und dabei
        gegebenenfalls neue Parameter hinzufügen. In diesem Fall sollte sie
        alle unbekannten Schlüsselwortargumente mit folgendem Aufruf an den
        Konstruktor von ``renpy.Displayable`` weiterreichen::

            super(MyDisplayable, self).__init__(**properties)

    .. method:: render(self, width, height, st, at)

        Unterklassen müssen diese Methode überschreiben, um ein
        :class:`renpy.Render`-Objekt zurückzugeben. Das Render-Objekt
        legt fest, was (falls überhaupt etwas) auf dem Bildschirm
        angezeigt wird.

        ``width``, ``height``
            Der für dieses Displayable verfügbare Platz in Pixeln.

        ``st``
            Ein ``float``: die gezeigte Zeitbasis (shown timebase) in
            Sekunden. Sie beginnt, wenn dieses Displayable erstmals auf
            dem Bildschirm angezeigt wird.

        ``at``
            Ein ``float``: die Animations-Zeitbasis (animation timebase) in
            Sekunden. Sie beginnt, wenn ein Bild mit demselben Tag ohne
            zwischenzeitliches Verbergen angezeigt wurde. (Wird das
            Displayable ohne Tag angezeigt, entspricht dies der shown
            timebase.)

        Die Methode ``render`` wird aufgerufen, wenn das Displayable
        erstmals angezeigt wird. Sie kann erneut aufgerufen werden, wenn
        :func:`renpy.redraw` für dieses Objekt aufgerufen wird.

    .. method:: event(self, ev, x, y, st)

        Die Methode ``event`` wird aufgerufen, um ein Pygame-Event an das
        entwicklerdefinierte Displayable zu übergeben. Gibt ``event`` einen
        Wert ungleich ``None`` zurück, wird dieser als Ergebnis der
        Interaktion zurückgegeben. Gibt sie ``None`` zurück, wird das Event
        an andere Displayables weitergereicht.

        Um das Event zu ignorieren, ohne ``None`` zurückzugeben, löse
        :exc:`renpy.IgnoreEvent`.

        Die Methode ``event`` existiert auch auf anderen Displayables,
        sodass das entwicklerdefinierte Displayable das Event
        weiterreichen kann.

        ``ev``
            Ein `Event-Objekt <http://www.pygame.org/docs/ref/event.html>`_.
            Die Event-Typen und ihre Felder sind in
            :doc:`pygame_events` aufgeführt.

        ``x``, ``y``
            Die x- und y-Koordinaten des Events relativ zur oberen linken
            Ecke des Displayables. Diese sollten Positionsangaben aus den
            Pygame-Event-Objekten vorgezogen werden.

        ``st``
            Ein ``float``: die gezeigte Zeitbasis in Sekunden.

        Zu Beginn jeder Interaktion wird ein Event erzeugt; mit
        :func:`renpy.timeout` lässt sich ein weiteres Event auslösen.

    .. method:: per_interact(self)

        Diese Methode wird zu Beginn jeder Interaktion aufgerufen. Sie kann
        zum Auslösen eines Neuzeichnens genutzt werden und sollte das
        vermutlich auch tun, wenn das Objekt am Rollback teilnimmt.

    .. method:: _get_mouse(self)

        Gibt den Namen des Mauszeigers zurück, der verwendet werden soll,
        wenn dieses Displayable den Fokus hat, oder ``None``, um den
        nächsten verfügbaren Cursor zu nutzen. Die Standardimplementierung
        gibt die Style-Eigenschaft :propref:`mouse` des Displayables
        zurück.

    .. method:: visit(self)

        Hat das Displayable Kind-Displayables, sollte diese Methode
        überschrieben werden, um eine Liste dieser Displayables
        zurückzugeben. Das stellt sicher, dass deren ``per_interact``-
        Methoden aufgerufen werden, und erlaubt zudem die Vorhersage
        (Prediction) der von ihnen verwendeten Bilder.

    .. method:: place(self, dest, x, y, width, height, surf, main=True)

        Platziert ein Render (das zu diesem Displayable gehören muss)
        innerhalb eines Begrenzungsbereichs. Gibt ein Tupel ``(x, y)``
        mit der Position zurück, an der das Displayable platziert wurde.

        ``dest``
            Falls nicht ``None``, wird ``surf`` an den berechneten
            Koordinaten auf ``dest`` geblittet.

        ``x``, ``y``, ``width``, ``height``
            Der Begrenzungsbereich.

        ``surf``
            Das zu platzierende Render.

        ``main``
            Wird an ``Render.blit()`` übergeben.

renpy.Render
============

Entwicklerdefinierte Displayables arbeiten mit ``renpy.Render``-Objekten.
Render-Objekte werden durch Aufruf der Funktion :func:`renpy.render` auf
einem Displayable zurückgegeben. Ein entwicklerdefiniertes Displayable
sollte in seiner ``render``-Methode ein Render-Objekt durch Aufruf von
:class:`renpy.Render` erzeugen.

Da das Render-Objekt nicht für Unterklassenbildung vorgesehen ist, lassen
wir den impliziten Parameter ``self`` weg.

.. class:: renpy.Render(width, height)

    Erzeugt ein neues ``Render``-Objekt.

    ``width``, ``height``
        Breite und Höhe des Render-Objekts in Pixeln.


    .. method:: blit(source, pos, main=True)

        Zeichnet ein anderes Render-Objekt in dieses Render-Objekt.

        ``source``
            Das zu zeichnende Render-Objekt.

        ``pos``
            Die Zielposition als Tupel ``(x, y)`` in Pixeln relativ zur
            oberen linken Ecke des Ziel-Renders.

        ``main``
            Ein reiner Schlüsselwortparameter (keyword-only). Ist er
            ``True``, wird ``source`` im Style-Inspektor angezeigt.

    .. method:: place(d, x=0, y=0, width=None, height=None, st=None, at=None, render=None, main=True)

        Rendert das Displayable ``d`` und platziert es mit Ren'Pys
        Standard-Platzierungsalgorithmus in dem Rechteck aus ``x``, ``y``,
        ``width`` und ``height``. Gibt ein Tupel ``(x, y)`` mit der
        Position zurück, an der das Displayable platziert wurde. Die
        Position wird durch Aufruf von ``Displayable.place()`` berechnet.

        ``x``, ``y``, ``width``, ``height``
            Das Zielrechteck. Sind ``width`` oder ``height`` ``None``,
            gelten Breite bzw. Höhe dieses Renders.

        ``st``, ``at``
            Die an ``Render`` übergebenen Zeiten. Bei ``None`` werden die
            Zeiten verwendet, die an die aufrufende ``render``-Methode
            übergeben wurden.

        ``render``
            Falls nicht ``None``, wird dies anstelle des Renderns von ``d``
            verwendet.

        ``main``
            Wie bei ``.blit()``.

    .. method:: canvas()

       Gibt ein Canvas-Objekt zurück. Ein Canvas-Objekt besitzt Methoden,
       die den `pygame.draw <http://www.pygame.org/docs/ref/draw.html>`_-
       Funktionen entsprechen – ohne den ersten Parameter (die Surface).

       In Ren'Py sind die Funktionen ``arc`` und ``ellipse`` nicht
       implementiert.

       Canvas-Objekte haben außerdem eine Methode ``get_surface()``, die
       die zugrunde liegende Pygame-Surface zurückgibt.

    .. method:: get_size()

        Gibt ein Tupel ``(width, height)`` mit der Größe dieses Renders
        zurück.

    .. method:: subsurface(rect)

        Gibt ein Render zurück, das aus einem ausgeschnittenen Rechteck
        dieses Renders besteht.

        ``rect``
            Ein Tupel ``(x, y, width, height)``.

    .. method:: zoom(xzoom, yzoom)

        Legt den Zoomfaktor der Kinder dieses Displayables auf horizontaler
        und vertikaler Achse fest. Gezoomt werden nur die Kinder des
        Displayables – Breite, Höhe und Blit-Koordinaten werden nicht
        gezoomt.

    Die folgenden Attribute und Methoden werden nur verwendet, wenn das
    modellbasierte Rendering aktiviert ist:

    .. attribute:: mesh

        Aktiviert das modellbasierte Rendering für dieses ``Render``. Wenn
        ``True``:

        Wenn auf ``True`` gesetzt:

- Alle Kinder dieses Displayables werden in Texturen gerendert.
- Ein Mesh in der Größe des ersten Kindes wird diesem Displayable
          zugeordnet.
- Aus dem Mesh, den Shadern, Uniforms und Properties dieses ``Render``
          wird ein Model erzeugt.

        Das Model wird anschließend in einem einzigen Vorgang gezeichnet.

    .. method:: add_shader(shader)

        Bewirkt, dass der Shader-Teil ``shader`` beim Zeichnen dieses
        Renders oder seiner Kinder verwendet wird. Der Teil sollte ein
        String sein oder mit ``"-"`` beginnen, um das Zeichnen eines
        Shaders zu verhindern.

    .. method:: add_uniform(name, value)

        Bewirkt, dass das Uniform ``name`` beim Zeichnen dieses Renders oder
        seiner Kinder den Wert ``value`` hat.

    .. method:: add_property(name, value)

        Bewirkt, dass die GL-Property ``name`` beim Zeichnen dieses Renders
        oder eines seiner Kinder den Wert ``value`` hat.



Hilfsfunktionen und -klassen
=============================

.. include:: inc/udd_utility

.. function:: renpy.redraw(d, when)

    Veranlasst, dass das Displayable ``d`` neu gezeichnet wird (die
    ``render``-Methode aufgerufen wird), sobald ``when`` Sekunden
    vergangen sind. Das Displayable kann schon vorher neu gezeichnet
    werden (z. B. wenn ein Kind neu gezeichnet wird); in diesem Fall
    wird ein ausstehendes Neuzeichnen verworfen.

.. exception:: renpy.IgnoreEvent

    Eine Exception, die – wenn ausgelöst – Ren'Py dazu veranlasst, das
    Event zu ignorieren. Schreibe innerhalb der ``event``-Methode::

        raise renpy.IgnoreEvent()
