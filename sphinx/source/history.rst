.. _history:

Dialoghistorie (Dialogue History)
=================================

Ren'Py enthält ein System für die Dialoghistorie, das jede angezeigte
Dialogzeile speichert, damit sie später abgerufen und erneut gezeigt
werden kann.

Gesteuert wird das System über zwei Variablen:
:var:`config.history_length` legt die maximale Anzahl gespeicherter
Einträge fest und muss gesetzt sein, um die Historie überhaupt zu
aktivieren. Über :var:`_history` lässt sich die Aufzeichnung vorübergehend
deaktivieren und wieder einschalten.

Schließlich hält :var:`_history_list` die eigentliche Historie als Liste
von ``HistoryEntry``-Objekten vor. Deren Felder sind nachfolgend
beschrieben.

.. class:: HistoryEntry

    .. attribute:: kind

        Die Charakterart, die diesen Eintrag erzeugt hat. Während der
        Anzeige setzt Ren'Py den Wert auf ``"current"`` und danach auf
        ``"adv"`` oder ``"nvl"``.

    .. attribute:: who

        Ein String mit dem Namen des sprechenden Charakters oder ``None``,
        falls keiner vorhanden ist.

    .. attribute:: what

        Ein String mit dem Dialogtext.

    .. attribute:: who_args

        Ein Dictionary mit den Eigenschaften, die beim ursprünglichen
        Anzeigen an das ``who``-Text-Widget übergeben wurden.

    .. attribute:: what_args

        Ein Dictionary mit den Eigenschaften, die beim ursprünglichen
        Anzeigen an das ``what``-Text-Widget übergeben wurden.

    .. attribute:: window_args

        Ein Dictionary mit den Eigenschaften, die beim ursprünglichen
        Anzeigen an das Dialogfenster übergeben wurden.

    .. attribute:: show_args

        Ein Dictionary mit den Eigenschaften, die beim ursprünglichen
        Anzeigen an den ``say``-Screen übergeben wurden.

    .. attribute:: image_tag

        Der an :func:`Character` übergebene Image-Tag oder ``None``,
        falls keiner angegeben wurde.

    .. attribute:: voice

        Das von :func:`_get_voice_info` zurückgegebene Objekt mit
        Informationen zur aktuell abgespielten Sprachausgabe.

    .. attribute:: rollback_identifier

        Ein Bezeichner, der an die Aktion :func:`RollbackToIdentifier`
        übergeben werden kann, um zu der Skriptzeile zurückzuspringen,
        die diesen Eintrag erzeugt hat. Ein Rollback erfolgt nur, solange
        die Position noch im Skriptprotokoll liegt; sonst ist die Aktion
        inaktiv.


Nach dem Erzeugen wird ein ``HistoryEntry`` an alle Callbacks in
:var:`config.history_callbacks` übergeben, sodass eigener Code
zusätzliche Felder ergänzen kann.
