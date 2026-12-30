.. _character-callbacks:

Charakter-Callbacks (Character Callbacks)
=========================================

Ren'Py bietet die Möglichkeit, Callbacks auszuführen, wenn während des
Dialogs bestimmte Ereignisse auftreten. Dazu übergibst du das Argument
``callback`` an :func:`Character` oder setzt die Variablen
:var:`config.character_callback` bzw.
:var:`config.all_character_callbacks`.

Der Charakter-Callback wird mit einem einzelnen Positionsargument
aufgerufen: dem aufgetretenen Ereignis. Mögliche Ereignisse sind:

"begin"
    Wird zu Beginn einer ``say``-Anweisung aufgerufen.

"show"
    Wird vor dem Anzeigen jedes Dialogsegments aufgerufen. Dialoge können
    durch die Text-Tags ``{w}`` oder ``{p}`` in mehrere Segmente geteilt
    sein, bestehen aber immer aus mindestens einem Segment.

"show_done"
    Wird nach dem Anzeigen jedes Dialogsegments aufgerufen.

"slow_done"
    Wird aufgerufen, sobald langsamer Text (slow text) vollständig
    angezeigt wurde. Beachte, dass dieses Ereignis auch nach ``"end"``
    auftreten kann, wenn ein Dialog keine Interaktion auslöst.

"interact_done"
    Wird nach dem Ende der Interaktion aufgerufen. Beachte, dass das
    Betreten eines neuen Kontexts (wie des Spielmenüs) die Interaktion
    nicht beendet.

"end"
    Wird am Ende einer ``say``-Anweisung aufgerufen.

Der Callback wird mit folgenden Schlüsselwortargumenten aufgerufen:

``interact``
    Ist ``True``, wenn der Dialog eine Interaktion auslöst.

``type``
    Der Typ des Charakters (z. B. ``"nvl"``, ``"adv"``, ``"bubble"``).

``what``
    Der Text, der an das ``what``-Displayable übergeben wird.

``multiple``
    Das Argument ``multiple`` von :func:`Character`.

Die Callbacks ``"show"``, ``"slow_done"`` und ``"interact_done"``
erhalten zusätzlich folgende Schlüsselwortargumente:

``start``
    Der Anfang des aktuellen Dialogsegments im String ``what``.

``end``
    Das Ende des aktuellen Dialogsegments im String ``what``.

``delay``
    Die Zeitspanne, die Ren'Py nach der Anzeige des aktuellen
    Dialogsegments pausiert, oder ``None``, wenn Ren'Py wartet, bis der
    Spieler klickt.

``last_segment``
    ``True``, wenn dies das letzte Dialogsegment der ``say``-Anweisung
    ist, sonst ``False``.

Der Callback ``"interact_done"`` erhält ein zusätzliches
Schlüsselwortargument:

``exception``
    ``True``, wenn die Interaktion aufgrund einer Exception beendet wurde,
    sonst ``False``. Zu den Exceptions zählen etwa das Laden des Spiels
    und Rollback.

Dem Callback können weitere Werte für das Positionsargument sowie
zusätzliche Schlüsselwortargumente übergeben werden. Der Callback sollte
so geschrieben sein, dass er unbekannte Schlüsselwortargumente ignoriert.

Beispiel
--------

Dieses Beispiel spielt Pieptöne anstelle einer Charakterstimme ab, wenn
langsamer Text aktiviert ist::

    init python:
        def beepy_voice(event, interact=True, **kwargs):
            if not interact:
                return

            if event == "show_done":
                renpy.sound.play("beeps.ogg")
            elif event == "slow_done":
                renpy.sound.stop()

    define pike = Character("Christopher Pike", callback=beepy_voice)

    label start:

        pike "Also, ich hänge auf Talos IV ab, kümmere mich um meinen eigenen Kram, als..."

Um einen allgemeinen Callback für bestimmte Charaktere zu spezialisieren,
kannst du der Callback-Funktion Argumente mit dem Präfix ``cb_``
übergeben::

    init python:
        def boopy_voice(event, interact=True, boopfile="normal_boop.ogg", **kwargs):
            if not interact:
                return

            if event == "show_done":
                renpy.sound.play(boopfile)
            elif event == "slow_done":
                renpy.sound.stop()

    define chrisjen = Character("Chrisjen", callback=boopy_voice)
    define nagata = Character("Naomi", callback=boopy_voice, cb_boopfile="sfx-blipmale.ogg")
