======================
Sprachgrundlagen
======================

Bevor wir die Ren'Py-Sprache beschreiben können, müssen wir zunächst
die Struktur eines Ren'Py-Skripts erläutern. Dazu gehört, wie Dateien
in Blöcke aus Zeilen zerlegt werden und wie diese Zeilen in die
Elemente aufgeteilt werden, aus denen Anweisungen bestehen.

Dateien
=======

Das Skript eines Ren'Py-Spiels besteht aus allen Dateien unterhalb
des Verzeichnisses :file:`game/`, die auf :file:`.rpy` enden.
Ren'Py berücksichtigt jede dieser Dateien und verwendet deren Inhalt
als Skript.

Im Allgemeinen gibt es keinen Unterschied zwischen einem Skript in
einer einzigen großen Datei und einem Skript, das auf mehrere Dateien
aufgeteilt ist. Der Kontrollfluss lässt sich innerhalb des Skripts
(einschließlich zwischen Dateien) übergeben, indem man zu einem
:doc:`Label <label>` in einer anderen Datei springt oder es aufruft.
Die Aufteilung eines Skripts auf Dateien ist daher eine Frage des
persönlichen Stils: Manche Entwickler bevorzugen kleine Dateien
(etwa eine pro Ereignis oder pro Tag), während andere ein einziges
großes Skript vorziehen.

Um die Ladezeit zu verkürzen, kompiliert Ren'Py die
:file:`.rpy`-Dateien beim Start in :file:`.rpyc`-Dateien. Wird eine
:file:`.rpy`-Datei geändert, wird die :file:`.rpyc`-Datei beim Start
von Ren'Py aktualisiert. Existiert jedoch eine :file:`.rpyc`-Datei
ohne zugehörige :file:`.rpy`-Datei, wird die :file:`.rpyc`-Datei
verwendet. Das kann zu Problemen führen, wenn eine
:file:`.rpy`-Datei gelöscht, umbenannt oder verschoben wird, ohne die
:file:`.rpyc`-Datei zu löschen: Das darin enthaltene Skript wird
dann trotzdem ausgeführt.

Dateinamen müssen mit einem Buchstaben oder einer Zahl beginnen,
dürfen aber nicht mit ``"00"`` beginnen, da Ren'Py solche Dateien für
eigene Zwecke verwendet.

Basisverzeichnis (Base Directory)
---------------------------------

Das Basisverzeichnis ist das Verzeichnis, das alle Dateien enthält,
die mit dem Spiel verteilt werden (auch wenn nicht alle Dateien im
Basisverzeichnis üblicherweise verteilt werden). Siehe auch:
:doc:`build`. Dateien wie READMEs sollten im Basisverzeichnis liegen.

Das Basisverzeichnis wird innerhalb des „Projects Directory“
angelegt, das beim Erstellen eines neuen Spiels im Launcher
festgelegt werden kann. Heißt dein Projects Directory beispielsweise
:file:`renpygames` und dein Spiel „HelloWorld“, lautet das
Basisverzeichnis :file:`renpygames/HelloWorld`.

Spielverzeichnis (Game Directory)
---------------------------------

Das Spielverzeichnis ist ein Verzeichnis namens ``game`` innerhalb
des Basisverzeichnisses. Lautet das Basisverzeichnis etwa
:file:`renpygames/HelloWorld`, ist das Spielverzeichnis
:file:`renpygames/HelloWorld/game`.

Das Spielverzeichnis enthält alle vom Spiel genutzten Dateien. Es
(einschließlich aller Unterverzeichnisse) wird nach
:file:`.rpy`- und :file:`.rpyc`-Dateien durchsucht, die zusammen das
Spielskript bilden. Außerdem wird es nach :file:`.rpa`-Archiven
durchsucht, die automatisch vom Spiel verwendet werden. Wenn Ren'Py
einen Dateipfad entgegennimmt oder auswertet, ist dieser (mit sehr
wenigen Ausnahmen) relativ zum Spielverzeichnis (wobei
:var:`config.searchpath` dies ändern kann).

Kommentare
==========

Eine Ren'Py-Skriptdatei kann Kommentare enthalten. Ein Kommentar
beginnt mit einem Rautenzeichen (``#``) und endet am Ende der
Zeile, die den Kommentar enthält. Als Ausnahme darf ein Kommentar
nicht Teil eines Strings sein.

::

    # This is a comment.
    show black # this is also a comment.

    "# This isn't a comment, since it's part of a string."

Ren'Py ignoriert Kommentare, sodass das Skript so behandelt wird, als
wäre der Kommentar nicht vorhanden.


Logische Zeilen (Logical Lines)
===============================

Eine Skriptdatei wird in :dfn:`logische Zeilen` unterteilt. Eine
logische Zeile beginnt immer am Anfang einer Zeile in der Datei. Sie
endet am Ende der Zeile, es sei denn:

- Das letzte Zeichen der Zeile ist ein Backslash (``\``).

- Die Zeile enthält ein öffnendes Klammerzeichen (``(``, ``{`` oder
  ``[``), zu dem noch kein passendes schließendes Klammerzeichen
  (\ ``)``, ``}`` bzw. ``]``) gehört.

- Das Zeilenende tritt innerhalb eines Strings auf – *jedes* Strings,
  selbst mit einfachen Anführungszeichen, im Gegensatz zu den
  Python-Regeln.

Sobald eine logische Zeile endet, beginnt die nächste logische Zeile
am Anfang der nächsten Zeile.

Die meisten Anweisungen in der Ren'Py-Sprache bestehen aus einer
einzigen logischen Zeile.

::

   "This is one logical line"

   "Since this line contains a string, it continues
    even when the line ends."

   $ a = [ "Because of parenthesis, this line also",
           "spans more than one line." ]

Leere Zeilen werden ignoriert und zählen nicht als logische Zeilen.


Einrückung und Blöcke
=====================

:dfn:`Einrückung` bezeichnet den Leerraum am Anfang jeder logischen
Zeile, mit dem Ren'Py-Anweisungen ausgerichtet werden. In Ren'Py
darf die Einrückung ausschließlich aus Leerzeichen bestehen.

Einrückung dient dazu, Anweisungen zu :dfn:`Blöcken`
zusammenzufassen. Ein Block ist eine Gruppe von Zeilen und häufig
eine Gruppe von Anweisungen. Die Regeln für die Aufteilung einer
Datei in Blöcke lauten:

- Am Anfang einer Datei ist ein Block geöffnet.

- Ein neuer Block beginnt, sobald eine logische Zeile weiter
  eingerückt ist als die vorherige logische Zeile.

- Alle logischen Zeilen innerhalb eines Blocks müssen dieselbe
  Einrückung haben.

- Ein Block endet, wenn eine nicht leere logische Zeile mit
  geringerer Einrückung als die Zeilen im Block auftritt.

Einrückung ist in Ren'Py – genau wie in Python – sehr wichtig und
kann bei Fehlern zu Syntax- oder Logikfehlern führen. Gleichzeitig
ist die Verwendung von Einrückung für die Blockstruktur weit
einfacher als in anderen Sprachen mit anderen Begrenzern.

::

    "This statement, and the if statement that follows, are part of a block."

    if True:

        "But this statement is part of a new block."

        "This is also part of that new block."

    "This is part of the first block, again."


.. _elements-of-statements:

Bestandteile von Anweisungen
============================

Ren'Py-Anweisungen bestehen aus einigen Grundelementen.

:dfn:`Schlüsselwort (Keyword)`
    Ein Schlüsselwort ist ein Wort, das wörtlich im Skript des Spiels
    erscheinen muss. Schlüsselwörter leiten typischerweise
    Anweisungen und Eigenschaften ein.

:dfn:`Name`
    Ein Name beginnt mit einem Buchstaben oder Unterstrich, gefolgt
    von null oder mehr Buchstaben, Zahlen und Unterstrichen. Für
    diesen Zweck gelten Unicode-Zeichen zwischen ``U+00a0`` und
    ``U+fffd`` als Buchstaben.

    Wird ein Name als Python-Variable verwendet, gelten stattdessen die
    Bezeichnerregeln von Python, wie unter „Variable“ in
    :ref:`python-basics` beschrieben.

    .. warning::

        Namen, die mit einem einzelnen Unterstrich (``_``) beginnen,
        sind – sofern nicht anders dokumentiert – für die interne
        Verwendung durch Ren'Py reserviert.

        Beginnt ein Name mit zwei Unterstrichen (``__``), endet aber
        nicht mit zwei Unterstrichen, wird er in eine
        dateispezifische Version dieses Namens umgewandelt.

:dfn:`Bildname (Image Name)`
    Ein :dfn:`Bildname` besteht aus einer oder mehreren durch
    Leerzeichen getrennten Komponenten. Die erste Komponente heißt
    :dfn:`Image-Tag`, die zweite und weitere Komponenten heißen
    :dfn:`Image-Attribute`. Eine Bildkomponente besteht aus einer
    Folge von Buchstaben, Zahlen und Unterstrichen.

    Betrachte zum Beispiel den Bildnamen ``mary beach night happy``.
    Der Image-Tag ist ``mary``, während die Image-Attribute
    ``beach``, ``night`` und ``happy`` sind.

    Die Wörter ``at``, ``as``, ``behind``, ``onlayer``, ``with`` und
    ``zorder`` dürfen nicht als Teil eines Bildnamens verwendet
    werden.

:dfn:`String`
    Ein String beginnt mit einem Anführungszeichen (``"``, ``'`` oder
    ``\```), enthält eine Zeichenfolge und endet mit demselben
    Anführungszeichen.

    Der Backslash (``\``) dient zum Maskieren von
    Anführungszeichen sowie Sonderzeichen wie ``%`` (als ``\%``),
    ``[`` (als ``\[``) und ``{`` (als ``\{``). Außerdem wird er für
    Zeilenumbrüche über ``\n`` verwendet.

    Innerhalb eines Ren'Py-Strings werden aufeinanderfolgende Folgen
    aus Whitespace und Zeilenumbrüchen zu einem einzigen Leerzeichen
    zusammengefasst, sofern einem Leerzeichen kein Backslash
    vorangestellt ist::

        'Strings can\'t contain their delimiter, unless you escape it.'

        "There will be a space between the two following
         words."

        "There will be a line break between\nthese."

        "And there will be three spaces between\ \ \ these."

    Das Präfix ``r`` wird unterstützt und folgt mehr oder weniger den
    Python-Regeln. Andere Präfixe wie ``u``, ``b`` oder ``f`` werden
    nicht unterstützt. Strings in dreifachen Anführungszeichen werden
    an Stellen, an denen ein normaler String erwartet wird, im
    Allgemeinen nicht akzeptiert – und wenn doch, liefern sie meist
    ein anderes Ergebnis (siehe :ref:`monologue-mode` als Beispiel).

    .. note::

        Dies gilt für Strings, die *direkt* im Ren'Py-Skript stehen,
        etwa in :ref:`say-statement` oder :doc:`menus`. Strings in
        :ref:`python-Anweisungen <python-statement>` oder in
        Ausdrücken (siehe unten) folgen den üblichen Python-Regeln.

:dfn:`Einfacher Ausdruck (Simple Expression)`
    Ein einfacher Ausdruck ist ein Python-Ausdruck, der dazu dient,
    Python in bestimmten Teilen des Ren'Py-Skripts einzubetten. Er
    beginnt mit:

- Einem Namen.
- Einem String.
- Einer Zahl.
- Einem beliebigen Python-Ausdruck in Klammern.

    Darauf kann eine beliebige Anzahl aus folgenden Elementen folgen:

- Einem Punkt gefolgt von einem Namen.
- Einem geklammerten Python-Ausdruck.

    So sind ``3``, ``(3 + 4)``, ``foo.bar`` und ``foo(42)`` allesamt
    einfache Ausdrücke. ``3 + 4`` hingegen nicht, da der Ausdruck am
    Ende eines Strings endet.

:dfn:`Python-Ausdruck (Python Expression)`
    Ein Python-Ausdruck ist ein beliebiger Python-Ausdruck, der keinen
    Doppelpunkt enthalten darf. Solche Ausdrücke werden für die
    Bedingungen in :ref:`if-Anweisungen <if-statement>` und
    :ref:`while-Anweisungen <while-statement>` verwendet.


Gemeinsame Anweisungssyntax
===========================

Die meisten Ren'Py-Anweisungen teilen sich eine gemeinsame Syntax.
Mit Ausnahme der :ref:`say-Anweisung <say-statement>` beginnen sie
mit einem Schlüsselwort, das die Anweisung einleitet. Auf dieses
Schlüsselwort folgt gegebenenfalls ein Parameter.

Auf den Parameter folgen ein oder mehrere Properties. Properties
können in beliebiger Reihenfolge angegeben werden, sofern jede
Property nur einmal vorkommt. Eine Property beginnt mit einem
Schlüsselwort. Bei den meisten Properties folgt auf den Namen eine
der oben genannten Syntaxelemente.

Nimmt die Anweisung einen Block entgegen, endet die Zeile mit einem
Doppelpunkt (``:``). Andernfalls endet die Zeile einfach.


.. _python-basics:

Python-Ausdruckssyntax
======================

.. note::

    Es ist möglicherweise nicht nötig, diesen Abschnitt jetzt sofort
    gründlich zu lesen. Spring stattdessen weiter und komm zurück,
    falls dir ein Beispiel unklar ist oder du verstehen möchtest, wie
    etwas im Detail funktioniert.

Viele Teile von Ren'Py akzeptieren Python-Ausdrücke. Das Definieren
eines neuen Characters beinhaltet beispielsweise einen Aufruf der
Funktion :func:`Character`. Obwohl Python-Ausdrücke sehr mächtig
sind, wird für ein einfaches Ren'Py-Spiel nur ein Bruchteil davon
benötigt.

Hier ist ein Überblick über Python-Ausdrücke:

:dfn:`Integer`
    Eine Ganzzahl ohne Dezimalpunkt. ``3`` und ``42`` sind Integers.

:dfn:`Float`
    Eine Gleitkommazahl mit Dezimalpunkt. ``.5``, ``7.`` und ``9.0``
    sind Floats.

:dfn:`String`
    Python-Strings beginnen mit ``"`` oder ``'`` und enden mit
    demselben Zeichen. ``\`` maskiert das Endzeichen und leitet
    Sonderzeichen wie Zeilenumbrüche (``\n``) ein. Im Gegensatz zu
    Ren'Py-Strings können Python-Strings nicht über mehrere Zeilen
    gehen oder durch ``\``` begrenzt werden.

:dfn:`True, False, None`
    Drei besondere Werte: ``True`` ist ein Wahrheitswert, ``False``
    ein Falschwert, und ``None`` steht für das Fehlen eines Werts.

:dfn:`Tuple`
    Tupel stellen Container dar, bei denen die Anzahl der Elemente
    wichtig ist – etwa ein 2-Tupel (Paar) für Breite und Höhe oder
    ein 4-Tupel ``(x, y, width, height)`` für ein Rechteck.

    Tupel beginnen mit ``(``, bestehen aus null oder mehr durch Kommas
    getrennten Python-Ausdrücken und enden mit ``)``. Als Sonderfall
    muss ein ein-elementiges Tupel ein Komma nach dem Element haben,
    zum Beispiel::

        ()
        (1,)
        (1, "#555")
        (32, 24, 200, 100)

:dfn:`List`
    Listen stellen Container dar, deren Elementanzahl variieren kann.
    Eine Liste beginnt mit ``[``, enthält eine durch Kommas getrennte
    Liste von Ausdrücken und endet mit ``]``, zum Beispiel::

        []
        [1]
        [1, 2]
        [1, 2, 3]

:dfn:`Variable`
    Python-Ausdrücke können Variablen verwenden, deren Werte über die
    :ref:`define-Anweisung <define-statement>` oder die
    :ref:`default-Anweisung <default-statement>` definiert wurden. Ein
    Variablenname folgt den Python-Regeln für `Bezeichner
    <https://docs.python.org/3/reference/lexical_analysis.html#names-identifiers-and-keywords>`_,
    die erlauben:

- Groß- und Kleinbuchstaben (``A-Z`` und ``a-z``),
- den Unterstrich (``_``),
- Ziffern (``0`` bis ``9``), jedoch nicht als erstes Zeichen, sowie
- Nicht-ASCII-Zeichen, die als Buchstaben oder Ziffern gelten.

    Beispiele für gültige Variablennamen sind::

        playername
        love_love_points
        trebuchet2_range

:dfn:`Feldzugriff (Field Access)`
    Python-Module und -Objekte besitzen Felder, auf die man zugreift,
    indem auf einen Ausdruck (meist eine Variable) ein Punkt und der
    Feldname folgen. Zum Beispiel::

       config.screen_width

    besteht aus einer Variable (``config``) gefolgt von einem
    Feldzugriff (``screen_width``).

:dfn:`Aufruf (Call)`
    Python-Ausdrücke können eine Funktion aufrufen, die einen Wert
    zurückgibt. Sie beginnen mit einem Ausdruck (meist einer
    Variable), gefolgt von einer öffnenden Klammer, einer durch
    Kommas getrennten Argumentliste und einer schließenden Klammer.
    Die Argumentliste beginnt mit Positionsargumenten (Python-Ausdrücke),
    gefolgt von Schlüsselwortargumenten (Argumentname, ``=`` und
    Ausdruck). In diesem Beispiel::

        Character("Eileen", type=adv, color="#0f0")

    rufen wir die Funktion :func:`Character` auf. Sie erhält ein
    Positionsargument (den String ``"Eileen"``) sowie zwei
    Schlüsselwortargumente: ``type`` mit dem Wert der Variable
    ``adv`` und ``color`` mit dem String ``"#0f0"``.

    Auch andere Objekte als Funktionen lassen sich aufrufen und sind
    allgemein als :dfn:`Callables` bekannt.

Beim Lesen dieser Dokumentation begegnet dir unter Umständen eine
Funktionssignatur wie::

.. function:: Sample(name, delay, position=(0, 0), **properties)

    Eine Beispielfunktion, die in Ren'Py gar nicht existiert, sondern
    nur in der Dokumentation verwendet wird.

Diese Funktion:

- trägt den Namen ``Sample``,
- hat zwei Positionsparameter: ``name`` und ``delay``. Bei einer
  echten Funktion würden die Typen dieser Parameter aus der
  Dokumentation hervorgehen.
- hat ein Schlüsselwortargument ``position`` mit dem Standardwert
  ``(0, 0)``.

Endet die Funktion mit ``**properties``, kann sie
:doc:`Style-Eigenschaften <style_properties>` als zusätzliche
Schlüsselwortargumente entgegennehmen. Weitere besondere Einträge
sind ``*args`` (beliebig viele Positionsargumente) und ``**kwargs``
(eine breite Palette von Schlüsselwortparametern, die meist in der
Funktionsdokumentation erläutert werden).

Steht in einer Funktionssignatur ein einzelnes ``/``, sind die
Parameter davor reine Positionsargumente und dürfen nicht als
Schlüsselwort übergeben werden. Steht umgekehrt ein einzelnes ``*``,
sind die Parameter *danach* reine Schlüsselwortargumente und müssen
mit der Syntax ``name=value`` übergeben werden.

Python ist deutlich mächtiger, als in diesem Handbuch Platz hat.
Für eine vertiefte Einführung empfehlen wir das Python-Tutorial auf
`python.org <https://docs.python.org/3/tutorial/index.html>`__.
Tiefes Python-Wissen ist für Ren'Py zwar nicht zwingend nötig,
Grundkenntnisse zu Python-Anweisungen und -Ausdrücken sind aber oft
hilfreich.
