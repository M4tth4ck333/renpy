Entwicklerdefinierte Anweisungen (Creator-Defined Statements)
============================================================

Entwicklerdefinierte Anweisungen (Creator-Defined Statements, CDS)
ermöglichen es dir, eigene Anweisungen zur Skriptsprache von Ren'Py
hinzuzufügen. Dadurch lassen sich Funktionen umsetzen, die von der
aktuellen Syntax nicht unterstützt werden.

CDS können flexibler sein als die direkte Entsprechung in Python-Code.

Zum Beispiel das zufällige Auswählen einer Dialogzeile::

    label introduction:
        python:
            greetings = ['Hello.', 'Welcome.', 'Can I help you?']
            greeting = renpy.random.choice(greetings)

        "[greeting]"


Der Parser von Ren'Py weiß im Voraus nicht, was im ``python``-Block
geschieht oder wie er ausgeführt werden soll. Er unternimmt bis zur
Ausführung nichts mit diesem Code und löst einen Fehler aus, wenn eine
Exception auftritt.

Mit einer CDS kannst du:

- die Korrektheit der geparsten Syntax prüfen (z. B. sicherstellen, dass
  die Elemente in der Liste für ``renpy.random.choice`` gültigen Text
  enthalten),

- fehlerhafte Daten bei der Ausführung ignorieren (bei unkritischen
  Funktionen ist es oft besser, die Ausführung zu überspringen, als eine
  Exception zu werfen),

- Displayables vorhersagen (Predict), falls die Funktion sie verwendet,

- zusätzliche Informationen während :ref:`lint` ausgeben (falls zur
  Laufzeit ein Fehler ignoriert wurde, kannst du hier einen Bericht
  anzeigen).

Das obige Verhalten als CDS geschrieben::

    python early:
        def parse_random(lexer):
            subblock_lexer = lexer.subblock_lexer()
            choices = []

            while subblock_lexer.advance():
                with subblock_lexer.catch_error():
                    statement = subblock_lexer.renpy_statement()
                    choices.append(statement)

            return choices


        def next_random(choices):
            return renpy.random.choice(choices)


        def lint_random(parsed_object):
            for i in parsed_object:
                    check = renpy.check_text_tags(i.block[0].what)
                    if check:
                        renpy.error(check)


        renpy.register_statement(
            name="random",
            block=True,
            parse=parse_random,
            next=next_random,
            lint=lint_random,
        )


``random`` steht nun als Anweisung zur Verfügung::

    label introduction:
        random:
            "Hello."
            "Welcome."
            "Can I help you?"


Eine CDS garantiert nicht, dass die Ausführung erfolgreich ist – aber je
besser du deine Anweisung programmierst, desto besser „versteht“ Ren'Py,
was du von ihr erwartest.


Verwendung
----------

Entwicklerdefinierte Anweisungen (CDS) müssen den folgenden Regeln
entsprechen:

- Sie müssen in einem ``python early``-Block definiert werden.

- Sie können nicht in derselben Datei verwendet werden, in der sie
  definiert wurden.

- Die Datei mit der CDS muss früher geladen werden als jede Datei, die
  sie verwendet. (Da Ren'Py Dateien in Unicode-Sortierreihenfolge ihres
  Pfads lädt, ist es meist sinnvoll, den Namen einer CDS-Datei mit ``01``
  oder einer anderen kleinen Zahl zu beginnen. Siehe :ref:`early-phase`
  für weitere Informationen zur Ladereihenfolge, inklusive Besonderheiten
  zu ``game/libs/`` und ``game/mods/``.)

CDS werden über die Funktion :func:`renpy.register_statement` registriert.
Diese Funktion nimmt weitere Funktionen entgegen, die Operationen auf dem
Inhalt der CDS ausführen.

Zum Beispiel eine neue Anweisung namens ``line``, mit der sich Textzeilen
ohne Anführungszeichen angeben lassen.

::

    line e "These quotes will show up," Eileen said, "and don't need to be backslashed."

Die ``parse``-Funktion erhält den lexikalisch zerlegten Inhalt zum
Parsen. Die ``execute``-Funktion soll eine Operation auf dem geparsten
Inhalt ausführen. Die ``lint``-Funktion soll Fehler im geparsten Inhalt
melden.

::

    python early:
        def parse_smartline(lexer):
            who = lexer.simple_expression()
            what = lexer.rest()
            return (who, what)

        def execute_smartline(parsed_object):
            who, what = parsed_object
            renpy.say(eval(who), what)

        def lint_smartline(parsed_object):
            who, what = parsed_object
            try:
                eval(who)
            except Exception:
                renpy.error("Character not defined: {}".format(who))

            tte = renpy.check_text_tags(what)
            if tte:
                renpy.error(tte)

        renpy.register_statement(
            "line",
            parse=parse_smartline,
            execute=execute_smartline,
            lint=lint_smartline,
        )


API-Referenz
------------

.. include:: inc/statement_register


Lexer-Objekt
~~~~~~~~~~~~

Die ``parse``-Funktion einer eigenen Anweisung erhält eine Instanz eines
``Lexer``-Objekts.

.. class:: Lexer

    .. property:: init

        Ist ``True``, wenn sich der Lexer innerhalb einer ``init``-Anweisung
        befindet, sonst ``False``.

    .. property:: init_priority

        Falls ``init`` ``True`` ist, die Priorität des ``init``-Blocks.

    .. method:: error(msg)

        :param str msg: Meldung, die zur Liste der erkannten Parse-Fehler
            hinzugefügt wird.

        Fügt ``msg`` (mit der aktuellen Position) zur Liste der erkannten
        Parse-Fehler hinzu. Dies unterbricht das Parsen der aktuellen
        Anweisung, verhindert aber nicht das weitere Parsen.

    .. method:: require(thing, name=None)

        Versucht, ``thing`` zu parsen, und meldet einen Fehler, falls das
        nicht gelingt.

        Ist ``thing`` ein String, wird versucht, ihn über :func:`match` zu
        parsen.

        Andernfalls muss ``thing`` eine andere Methode dieses
        Lexer-Objekts sein, die ohne Argumente aufgerufen wird.

        Ist ``name`` nicht angegeben, wird der Name der Methode in der
        Meldung verwendet (bzw. ``thing``, falls es ein String ist), sonst
        ``name``.

    .. method:: eol()

        :return: ``True``, wenn der Lexer am Zeilenende steht, sonst
            ``False``.
        :rtype: bool

    .. method:: expect_eol()

        Löst einen Fehler aus, wenn nicht am Zeilenende.

    .. method:: expect_noblock(stmt)

        Gibt an, dass diese Anweisung keinen Block erwartet. Wird ein Block
        gefunden, wird ein Fehler ausgelöst. ``stmt`` sollte ein String
        sein und wird in die Fehlermeldung eingefügt.

    .. method:: expect_block(stmt)

        Gibt an, dass die Anweisung einen nicht-leeren Block erfordert.
        ``stmt`` sollte ein String sein und wird in die Fehlermeldung
        eingefügt.

    .. method:: has_block()

        :return: ``True``, wenn die aktuelle Zeile einen nicht-leeren Block
            hat, sonst ``False``.
        :rtype: bool

    .. method:: match(re)

        Gleicht einen beliebigen regulären Ausdruck (Regexp) ab.

        Alle Lexer-Methoden zum Abgleichen basieren auf dieser Funktion.
        Sie überspringen zuerst Leerzeichen und versuchen dann den Abgleich
        gegen die Zeile. Bei Erfolg wird der übereinstimmende Text
        zurückgegeben; sonst ``None``, und der Zustand des Lexers bleibt
        unverändert.

    .. method:: keyword(s)

        Gleicht ``s`` als Schlüsselwort ab.

    .. method:: name()

        Gleicht einen Namen ab. Built-in-Schlüsselwörter werden nicht
        erkannt.

    .. method:: word()

        :return: Der Text des erkannten Worts.
        :rtype: str

        Erkennt jedes Wort, einschließlich Schlüsselwörtern.

    .. method:: image_name_component()

        Erkennt einen Bestandteil eines Bildnamens. Im Gegensatz zu einem
        Wort darf ein Bestandteil eines Bildnamens mit einer Zahl beginnen.

    .. method:: string()

        Erkennt einen Ren'Py-String.

    .. method:: integer()

        :return: String mit der gefundenen Ganzzahl.
        :rtype: str

        Erkennt eine Ganzzahl.

    .. method:: float()

        :return: String mit der gefundenen Gleitkommazahl.
        :rtype: str

        Erkennt eine Gleitkommazahl.

    .. method:: label_name(declare=False)

        Erkennt einen Label-Namen (absolut oder relativ). Ist ``declare``
        ``True``, wird der globale Label-Name gesetzt. (Das deklariert das
        Label nicht tatsächlich – die Anweisung muss das tun, indem sie es
        aus der ``label``-Funktion zurückgibt.)

    .. method:: simple_expression(expr=None)

        Erkennt einen einfachen Python-Ausdruck und gibt ihn als String
        zurück. Wird oft verwendet, wenn ein Variablenname erwartet wird.
        Es wird nicht empfohlen, das Ergebnis zu verändern; stattdessen
        sollte es später ausgewertet werden.

        ``expr`` steuert, wann Syntaxfehler im Ausdruck gemeldet werden.
        Bei ``True`` wird beim Laden des Spiels ein Syntaxfehler gemeldet
        und der Start verhindert. Bei ``None`` entscheidet das Argument
        ``strict_expression`` von :func:`renpy.register_statement`. Bei
        ``False`` wird der Ausdruck als reiner, ungeprüfter String
        zurückgegeben.

    .. method:: delimited_python(delim, expr=None)

        Erkennt einen Python-Ausdruck, der mit ``delim`` endet (z. B.
        ``':'``). Wird oft für Bedingungen bis zum Trennzeichen
        verwendet. Es wird nicht empfohlen, das Ergebnis zu verändern;
        stattdessen sollte es später ausgewertet werden. Löst einen Fehler
        aus, wenn vor ``delim`` das Zeilenende erreicht wird.

        ``expr`` verhält sich wie bei ``simple_expression``.

    .. method:: arguments()

        Muss vor den Klammern der Argumentliste aufgerufen werden. Sind
        keine angegeben, wird ``None`` zurückgegeben; sonst ein Objekt für
        die Argumente eines Funktionsaufrufs. Es besitzt eine Methode
        ``evaluate``, die optional ein ``scope``-Dictionary annimmt und ein
        Tupel aus Positionsargumenten (Tuple) und Schlüsselwortargumenten
        (Dict) zurückgibt. Syntaxfehler werden wie durch
        ``strict_expression`` bei :func:`renpy.register_statement`
        gesteuert.

    .. method:: rest(strict=None)

        Überspringt Leerzeichen und gibt den Rest der Zeile zurück.

        ``strict`` steuert, wann Syntaxfehler im Ergebnis gemeldet werden,
        falls es als Python ausgewertet wird. Bei ``True`` wird beim Laden
        ein Syntaxfehler gemeldet und der Start verhindert. Bei ``False``
        nur, wenn das Ergebnis ausgewertet wird (der Text muss also kein
        Python sein). Bei ``None`` entscheidet ``strict_expression`` von
        :func:`renpy.register_statement`.

    .. method:: checkpoint()

        Gibt ein opakes Objekt zurück, das den aktuellen Zustand des
        Lexers repräsentiert.

    .. method:: revert(o)

        Setzt den Zustand des Lexers auf den Stand zurück, den er beim
        Aufruf von ``checkpoint()`` hatte (wird für Backtracking genutzt).

    .. method:: subblock_lexer()

        :return: Ein ``Lexer`` für den zur aktuellen Zeile gehörenden
            Block.

    .. method:: advance()

        Rückt in einem Subblock-Lexer zur nächsten Zeile vor. Muss vor der
        ersten Zeile aufgerufen werden, um sie parsen zu können. Gibt
        ``True`` zurück, wenn eine Zeile im Block erreicht wurde, sonst
        ``False``.

    .. method:: renpy_statement()

        Parst die aktuelle Zeile als Ren'Py-Skriptanweisung und erzeugt
        bei Unmöglichkeit einen Fehler. Gibt ein opakes Objekt zurück, das
        von der ``next``-Funktion aus :func:`renpy.register_statement`
        zurückgegeben oder an :func:`renpy.jump` bzw. :func:`renpy.call`
        übergeben werden kann. Es sollte nur als Teil des Parse-Ergebnisses
        gespeichert werden.

        Ist die zurückgegebene Anweisung beendet, geht die Steuerung an
        die Anweisung nach der CDS über (bzw. an die über
        ``post_execute`` erzeugte Anweisung).

    .. method:: renpy_block(empty=False)

        Parst alle verbleibenden Zeilen im aktuellen Block als
        Ren'Py-Skript und gibt ein ``SubParse``-Objekt für die erste
        Anweisung im Block zurück. Der Block wird so verkettet, dass alle
        Anweisungen ausgeführt werden und danach die Steuerung an die
        Anweisung nach der CDS übergeht.

        Hinweis: Dies parst den aktuellen Block. Für den häufigeren Fall,
        den Subblock der aktuellen Anweisung zu parsen, ist der richtige
        Weg::

            def mystatement_parse(l):

                l.require(':')
                l.expect_eol()
                l.expect_block("mystatement")

                child = l.subblock_lexer().renpy_block()

                return { "child" : child }

        ``empty``
            Bei ``True`` darf ein leerer Block geparst werden (entspricht
            einem Block mit einer einzelnen ``pass``-Anweisung).

            Bei ``False`` löst ein leerer Block einen Fehler aus.

    .. method:: catch_error()

        Ein Kontext-Dekorator für die ``with``-Anweisung, der
        Lexer-Fehler innerhalb seines Blocks abfängt und meldet und
        danach fortfährt.

        Beispiel zum Melden mehrerer Fehler in einem Subblock::

            def mystatement_parse(l):

                l.require(':')
                l.expect_eol()
                l.expect_block("mystatement")

                strings = [ ]
                ll = l.subblock_lexer()

                while ll.advance():
                    with ll.catch_error():
                        strings.append(ll.require(ll.string))
                        ll.expect_noblock("string inside mystatement")
                        ll.expect_eol()

                return { "strings" : strings }

Eine Funktion erlaubt das Lexen beliebiger Strings:

.. include:: inc/lexer


Lint-Hilfsfunktionen
~~~~~~~~~~~~~~~~~~~~

Diese Funktionen sind nützlich beim Schreiben von ``lint``-Funktionen.

.. include:: inc/lint
