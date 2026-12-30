=============================
Eigene Text-Tags (Custom Text Tags)
=============================

Ren'Py unterstützt das Definieren eigener Text-Tags. Diese Text-Tags
können den darin enthaltenen Text sowie darin enthaltene Text-Tags
manipulieren – einschließlich des Hinzufügens und Entfernens von Text
und anderen Text-Tags.

Eigene Text-Tags werden erstellt, indem einem Eintrag in einem der
folgenden Dictionaries eine Text-Tag-Funktion zugewiesen wird. Ein Tag
darf nur in einem der beiden Dictionaries stehen, nicht in beiden.

.. var:: config.custom_text_tags = { }

    Ordnet Text-Tag-Namen Text-Tag-Funktionen zu, wenn der Text-Tag
    anderen Text umschließen kann.

.. var:: config.self_closing_custom_text_tags = { }

    Ordnet Text-Tag-Namen selbstschließenden Text-Tag-Funktionen zu, wenn
    der Text-Tag keinen anderen Text umschließt.

.. warning::

    Die Funktionen können im Rahmen des Prediction-Prozesses jederzeit
    aufgerufen werden. Aus diesem Grund sollte ihr Verhalten nicht vom
    Spielzustand (typischerweise globalen Variablen) abhängen und keine
    Seiteneffekte auslösen (z. B. das Aufrufen von
    :doc:`statement_equivalents` oder das Verändern globaler Variablen).

Eine Text-Tag-Funktion nimmt drei Argumente entgegen: den Tag selbst,
das Argument für den Tag sowie eine Liste von Inhaltstupeln (Content
Tuples). Zum Beispiel für den Text::

    "{big=2}Hello, {b}World{/b}{/big}"

Hier ist der Tag ``"big"``, das Argument der String ``"2"`` und die
Liste der Inhaltstupel::

    [
        (renpy.TEXT_TEXT, "Hello, "),
        (renpy.TEXT_TAG, "b"),
        (renpy.TEXT_TEXT, "World"),
        (renpy.TEXT_TAG, "/b"),
    ]

Die Text-Tag-Funktion soll eine neue Liste von Inhaltstupeln
zurückgeben, die den Text-Tag und seinen Inhalt ersetzt.

Inhaltstupel bestehen aus zwei Komponenten. Die erste Komponente ist eine
der Konstanten aus der folgenden Liste. Die zweite Komponente hängt von
der ersten ab, wie unten beschrieben:

renpy.TEXT_TEXT
    Die zweite Komponente ist Text, der dem Nutzer angezeigt werden soll.

renpy.TEXT_TAG
    Die zweite Komponente ist der Inhalt eines Text-Tags ohne die
    umschließenden geschweiften Klammern.

renpy.TEXT_DISPLAYABLE
    Die zweite Komponente ist ein Displayable, das in den Text
    eingebettet werden soll.

renpy.TEXT_PARAGRAPH
    Steht für einen Absatzumbruch; die zweite Komponente ist undefiniert
    (muss aber vorhanden sein).

Eine selbstschließende Text-Tag-Funktion funktioniert ähnlich, nimmt aber
das dritte Argument nicht entgegen.

Token-Listen können an :func:`Text` übergeben werden, wenn dessen
Argument ``tokenized`` auf ``True`` gesetzt ist.

.. warning::

    Die Dialog-Text-Tags ``{p}``, ``{w}``, ``{nw}`` und ``{fast}`` werden
    vor eigenen Text-Tags verarbeitet und sollten entweder nicht innerhalb
    eines eigenen Text-Tags vorkommen oder unverändert durchgereicht
    werden.

Beispiele
---------

Der Beispiel-Text-Tag ``big`` funktioniert wie der Text-Tag ``{size}``,
wendet aber einen Multiplikator auf sein Argument an::

    init python:

        def big_tag(tag, argument, contents):

            size = int(argument) * 20

            return [
                    (renpy.TEXT_TAG, u"size={}".format(size)),
                ] + contents + [
                    (renpy.TEXT_TAG, u"/size"),
                ]

        config.custom_text_tags["big"] = big_tag


    "This is {big=3}BIG!{/big}"

Der Beispiel-Text-Tag ``rot13`` wendet die ROT13-Transformation auf den
Text an. Beachte, dass ROT26 – also zweimal angewendetes ROT13 –
einfach normaler Text ist::

    init python:

        def rot13_transform(s):

            ROT13 = { }

            for i, j in zip("ABCDEFGHIJKLM", "NOPQRSTUVWXYZ"):
                 ROT13[i] = j
                 ROT13[j] = i

                 i = i.lower()
                 j = j.lower()

                 ROT13[i] = j
                 ROT13[j] = i

            return "".join(ROT13.get(i, i) for i in s)

        def rot13_tag(tag, argument, contents):
            rv = [ ]

            for kind, text in contents:

                if kind == renpy.TEXT_TEXT:
                    text = rot13_transform(text)

                rv.append((kind, text))

            return rv

        config.custom_text_tags["rot13"] = rot13_tag

    "Rot0. {rot13}Rot13. {rot13}Rot26. {/rot13}Rot13. {/rot13}Rot0."

Der Text-Tag ``bang`` fügt ein bestimmtes Bild bzw. eine formatierte
Ausgabe in den Text ein und benötigt keinen schließenden Tag::

    init python:
        def bang_tag(tag, argument):
            return [ ( renpy.TEXT_TAG, "size=40"), (renpy.TEXT_TEXT, "!"), (renpy.TEXT_TAG, "/size") ]

        config.self_closing_custom_text_tags["bang"] = bang_tag

    "This is awesome{bang}"
