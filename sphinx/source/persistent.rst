Persistente Daten (Persistent Data)
====================================

Ren'Py unterstützt persistente Daten – also gespeicherte Daten, die nicht
an einen bestimmten Punkt im Spiel gebunden sind. Auf persistente Daten wird
über Felder des ``persistent``-Objekts zugegriffen, das an die Variable
``persistent`` gebunden ist.

Alle Daten, die über Felder von ``persistent`` erreichbar sind, werden
gespeichert, wenn Ren'Py beendet wird oder :func:`renpy.save_persistent`
aufgerufen wird. Persistente Daten werden beim Start von Ren'Py geladen und
dann, wenn Ren'Py erkennt, dass die persistenten Daten auf dem Datenträger
aktualisiert wurden.

Das ``persistent``-Objekt ist insofern besonders, als der Zugriff auf ein
nicht definiertes Feld den Wert ``None`` liefert, statt eine Ausnahme
auszulösen. Soll der Standardwert eines persistenten Werts etwas anderes als
``None`` sein, sollte die :ref:`default-Anweisung <default-statement>`
verwendet werden::

    default persistent.main_background = "princess_not_saved"

Ein Anwendungsbeispiel für ``persistent`` ist die Erstellung einer
freischaltbaren Bildergalerie. Dazu wird ein Flag in ``persistent``
gespeichert, das festlegt, ob die Galerie freigeschaltet wurde, etwa so::

    label gallery:

        if not persistent.gallery_unlocked:
            show background
            centered "You haven't unlocked this gallery yet."
            $ renpy.full_restart()

        # Actually show the gallery here.

Wenn der Nutzer ein Ende erreicht, durch das die Galerie freigeschaltet
wird, muss das Flag auf ``True`` gesetzt werden::

    $ persistent.gallery_unlocked = True

Da persistente Daten geladen werden, bevor ``init python``-Blöcke
ausgeführt werden, sollten persistente Daten nur Typen enthalten, die in
Python oder Ren'Py nativ sind. Alternativ können Klassen verwendet werden,
die in ``python early``-Blöcken definiert sind, sofern sie gepickled
werden können und Gleichheit (Equality) implementieren.

Felder, die mit zwei Unterstrichen (``__``) beginnen, werden unterstützt,
unterliegen aber dem Name-Mangling-Effekt aus
:ref:`diesem Abschnitt <elements-of-statements>` – das bedeutet, sie sind
spezifisch für die Datei, in der sie definiert sind. Wird die Datei
zwischen zwei Releases umbenannt, bricht der Zugriff auf den Wert, den das
Feld im vorherigen Release hatte.

Zudem sind diese Felder von der Methode :meth:`persistent._clear` nicht
betroffen.

Zur Erinnerung: Felder, die mit einem einzelnen Unterstrich ``_`` beginnen,
sind reserviert und sollten nicht verwendet werden.

Persistente Daten zusammenführen (Merging Persistent Data)
----------------------------------------------------------

In manchen Fällen muss Ren'Py persistente Daten aus zwei Quellen
zusammenführen – zum Beispiel persistente Daten auf einem USB-Laufwerk mit
den persistenten Daten des lokalen Rechners.

Ren'Py führt diese Zusammenführung feldweise durch und übernimmt jeweils
den Wert des Felds, das zuletzt aktualisiert wurde. Ist dieses Verhalten
nicht erwünscht, kann die Funktion :func:`renpy.register_persistent`
verwendet werden.

Haben wir beispielsweise eine Menge (Set) gesehener Enden, möchten wir beim
Zusammenführen die Vereinigungsmenge bilden::

    init python:
        if persistent.endings is None:
            persistent.endings = set()

        def merge_endings(old, new, current):
            if current is None:
                current = set()

            current.update(old or ())
            current.update(new or ())
            return current

        renpy.register_persistent('endings', merge_endings)

.. _persistent-backup:

Persistente Daten, die nicht geladen werden können
--------------------------------------------------

Ren'Py lädt keine persistente Datei, die beschädigt ist oder nicht mit einem
vertrauenswürdigen Schlüssel signiert wurde, wie in :doc:`security`
beschrieben. Da die Datei beim nächsten Speichern der persistenten Daten
ersetzt wird, kopiert Ren'Py sie zuerst in eine Datei im selben Verzeichnis
namens ``persistent-``, gefolgt von 16 Hexadezimalziffern und ``.bak``.
Ren'Py löscht diese Kopien niemals. Sie sind nicht in Ren'Py-Sync-Uploads,
Wavedash-Cloud-Spielständen oder Exporten aus der Web-Version eines Spiels
enthalten. Andere Dienste, die das Speicherverzeichnis sichern oder
synchronisieren, können sie jedoch miterfassen.

Ist die Datei intakt, aber nicht vertrauenswürdig – etwa weil sie von einem
anderen Gerät kopiert wurde –, fragt Ren'Py den Spieler, ob sie geladen
werden soll. Dies geschieht beim Spielstart vor dem Splashscreen sowie nach
einem Ren'Py-Sync-Download. Stimmt der Spieler zu:

- Hat Ren'Py noch keine anderen persistenten Daten geladen, ersetzen die
  Daten aus der Datei die persistenten Daten, und Ren'Py startet neu, damit
  Init-Code mit den neuen Daten läuft. Nach einem Ren'Py-Sync-Download
  geschieht dies nur, wenn sich der Spieler im Hauptmenü befindet und seit
  Spielstart noch keinen Dialog zum ersten Mal gesehen hat. Lassen sich die
  Daten nicht speichern, nutzt Ren'Py sie ohne Neustart.

- Andernfalls werden die Daten aus der Datei in die persistenten Daten
  zusammengeführt, und das Spiel läuft weiter.

Persistente Daten aus einer Synchronisierung von einem vertrauenswürdigen
Gerät werden auf dieselbe Weise verwendet, ohne den Spieler zu fragen.

Lehnt der Spieler ab, läuft das Spiel mit den vorhandenen persistenten
Daten weiter. Der Spieler wird erst beim nächsten Start wieder nach
denselben Daten gefragt – und nur, wenn die Datei noch vorhanden ist.
Meistens wurde sie bereits ersetzt, und es bleibt nur die Kopie. Beendet
der Spieler das Spiel während der Abfrage beim Start, bleibt die Datei an
Ort und Stelle, und er wird beim nächsten Mal erneut gefragt. Während
Testcases laufen, wird nicht gefragt.

Wurde eine Kopie erstellt, enthält ``renpy.session["persistent_backup"]``
den vollständigen Pfad der ersten Kopie, und
``renpy.session["persistent_backup_reason"]`` gibt den Grund an, warum die
Datei nicht geladen wurde:

``"unknown_key"``
    Die Datei ist mit einem ML-DSA-Schlüssel signiert, der nicht
    vertrauenswürdig ist.

``"ecdsa_only"``
    Die Datei besitzt nur eine ECDSA-Signatur, und der Schlüssel ist nicht
    vertrauenswürdig oder :var:`config.save_token_ecdsa` ist ``False``.

``"unsigned"``
    Die Datei ist nicht signiert.

``"bad_signature"``
    Die Datei ist signiert, wurde danach aber verändert. Der Spieler wird
    nicht danach gefragt.

``"damaged"``
    Die Datei konnte nicht gelesen werden. Der Spieler wird nicht danach
    gefragt.

Persistente Funktionen (Persistent Functions)
---------------------------------------------

.. function:: persistent._hasattr(field_name)

    Prüft, ob das persistente Feld `field_name` gesetzt wurde oder nicht.
    So lassen sich Felder, die explizit auf ``None`` gesetzt wurden, von
    Feldern unterscheiden, die nie gesetzt wurden.

.. function:: persistent._clear(progress=False)

    Setzt die persistenten Daten zurück – mit Ausnahme von Feldern, die mit
    ``__`` beginnen.

    `progress`
        Falls wahr, werden auch die Fortschrittsdaten (Progress Data)
        zurückgesetzt, die Ren'Py verwaltet.

    Beachte, dass Standardwerte (Defaults) dabei erneut angewendet werden.

.. include:: inc/persistent

Spieleübergreifende Persistenz (Multi-Game Persistence)
-------------------------------------------------------

Spieleübergreifende Persistenz (Multi-Game Persistence) ist eine Funktion,
mit der Informationen zwischen Ren'Py-Spielen geteilt werden können. Das kann
nützlich sein, wenn du eine Spielereihe planst, deren Teile Informationen
austauschen sollen.

Zur Nutzung multipersistenter Daten muss zur Init-Zeit (vorzugsweise mit
``define``) ein ``MultiPersistent``-Objekt erstellt werden. Der Nutzer kann
dieses Objekt anschließend aktualisieren und durch Aufruf seiner ``save``-
Methode auf dem Datenträger speichern. Undefinierte Felder sind standardmäßig
``None``. Damit das Objekt in einem anderen Spiel wieder geladen werden
kann, wird dringend davon abgeraten, Instanzen benutzerdefinierter Typen
darin zu speichern.

.. class:: MultiPersistent(name, save_on_quit=False)

    Erstellt ein neues ``MultiPersistent``-Objekt. Dies sollte nur zur
    Init-Zeit aufgerufen werden und gibt ein neues ``MultiPersistent``-Objekt
    mit dem angegebenen Namen zurück.

    `name`
        Der Name, über den auf die multipersistenten Daten zugegriffen wird.
        Spiele mit demselben Namen greifen auf dieselben multipersistenten
        Daten zu.

    `save_on_quit`
        Falls ``True``, wird dieses Objekt beim Beenden von Ren'Py
        automatisch gespeichert.

    .. method:: save()

        Speichert die multipersistenten Daten auf dem Datenträger. Muss
        aufgerufen werden, nachdem die Daten geändert wurden.


Als Beispiel dient der erste Teil eines zweiteiligen Spiels::

    define mp = MultiPersistent("demo.renpy.org")

    label start:

        # ...

        # Record the fact that the user beat part 1.

        $ mp.beat_part_1 = True
        $ mp.save()

        e "You beat part 1. See you in part 2!"

Und der zweite Teil::

    define mp = MultiPersistent("demo.renpy.org")

    label start:

        if mp.beat_part_1:
            e "I see you've beaten part 1, so welcome back!"
        else:
            e "Hmm, you haven't played part 1, why not try it first?"
