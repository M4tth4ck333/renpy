Labels & Control Flow (Labels und Kontrollfluss)
===============================================

.. _label-statement:

Label-Anweisung (Label Statement)
---------------------------------

Label-Anweisungen ermöglichen es, einem Programmpunkt einen Namen
zuzuweisen. Sie existieren ausschließlich dazu, angesprungen oder
aufgerufen zu werden – entweder aus einem Ren'Py-Skript, aus
Python-Funktionen oder aus Screens heraus::

    label sample1:
        "Here is 'sample1' label."

    label sample2(a="default"):
        "Here is 'sample2' label."
        "a = [a]"

Eine ``label``-Anweisung kann einen zugehörigen Block besitzen. In
diesem Fall tritt die Steuerung beim Erreichen des Labels in den
Block ein und setzt nach dessen Ende mit der Anweisung hinter dem
Label fort: Beim Sprung auf das Label ``origin`` erzeugt der
folgende Code die Sequenz ``a, b, c``::

    label origin:
    "a"
    label hasblock:
        "b"
    "c"
    return

Es gibt zwei Arten von Labels: *globale* und *lokale* Labels.
Globale Labels liegen in einem gemeinsamen Namensraum über alle
Projektdateien hinweg und sollten daher pro Spiel eindeutig sein.
Ein lokales Label bezieht sich hingegen auf ein globales Label,
sodass mehrere lokale Labels im Spiel denselben Namen tragen können,
sofern sie zu unterschiedlichen globalen Labels gehören. Um ein
lokales Label zu deklarieren, stelle seinem Namen einen Punkt (``.``)
voran und platziere es unter dem zugehörigen globalen Label::

    label global_label:
        "Under a global label.."
    label .local_label:
        "..resides a local one."
        jump .another_local
    label .another_local:
        "And another!"
        jump .local_label

Ein lokales Label kann auch über seinen vollständigen Namen
deklariert werden – bestehend aus globalem Label-Namen, Punkt und
lokalem Label-Namen. Das deklariert das globale Label nicht::

    label global_label.yet_another_local:
        "Yet another!"
        jump .local_label

Lokale Labels lassen sich direkt innerhalb desselben globalen Labels
referenzieren oder über ihren vollständigen Namen aus globalem und
lokalem Teil::

    label another_global:
        "Now lets jump inside a local label located somewhere else."
        jump global_label.local_name

Die ``label``-Anweisung kann eine optionale Parameterliste
annehmen. Diese Parameter werden wie in :pep:`570` beschrieben
verarbeitet – mit zwei Ausnahmen:

Erstens werden Standardwerte von Parametern erst zum Zeitpunkt des
Aufrufs ausgewertet.

Zweitens sind die Variablen dynamisch statt lexikalisch gebunden
(scoped). Erhält eine Variable ihren Wert über einen
Label-Parameter, wird sie beim Erreichen einer ``return``-Anweisung
auf ihren vorherigen Zustand zurückgesetzt (auf den früheren Wert
oder auf „nicht vorhanden“). Dadurch kann eine Variable in derselben
Anweisung je nach Ausführungsweg über einen Label-Parameter
belegt sein oder nicht – etwas, das in reinem Python nicht
möglich ist::

    default a = 3

    label start:
        menu:
            "Call":
                call label_with_params(5)
            "Jump":
                jump label_without_params
        jump start

    label label_with_params(a):
    label label_without_params:
        e "a = [a]" # displays 5 or 3 depending on what path was taken
        return

Es ist im Allgemeinen wenig sinnvoll, ein Label mit Parametern per
``jump`` oder aus einer vorangehenden Anweisung heraus zu erreichen.
Ein Beispiel für Labels mit Parametern findet sich bei der
:ref:`call-Anweisung <call-statement>`.


.. _jump-statement:

Jump-Anweisung (Jump Statement)
-------------------------------

Die ``jump``-Anweisung übergibt die Steuerung an das angegebene
Label.

Ist das Schlüsselwort ``expression`` vorhanden, wird der folgende
Ausdruck ausgewertet und der berechnete String als Label-Name für
den Sprung verwendet. Fehlt ``expression``, muss der Label-Name
explizit angegeben werden.

Ein lokaler Label-Name kann mit oder ohne ``expression`` übergeben
werden – entweder mit vorangestelltem globalem Label
(``"global_label.local_label"``) oder mit führendem Punkt
(``".local_label"``).

Im Gegensatz zu ``call`` legt ``jump`` die nächste Anweisung nicht
auf den Stack. Daher gibt es keine Möglichkeit, an die
Ausgangsstelle zurückzukehren::

    label loop_start:

        e "Oh no! It looks like we're trapped in an infinite loop."

        jump loop_start

.. _call-statement:

Call-Anweisung (Call Statement)
-------------------------------

Die ``call``-Anweisung übergibt die Steuerung an das angegebene
Label und legt zugleich die nächste Anweisung auf den Call-Stack,
sodass ``return`` an die Stelle nach dem Aufruf zurückkehren kann.

Ist das Schlüsselwort ``expression`` vorhanden, wird der folgende
Ausdruck ausgewertet und der resultierende String als Name des
aufzurufenden Labels genutzt. Fehlt ``expression``, muss der Name
explizit angegeben werden.

Ein lokaler Label-Name kann mit oder ohne ``expression`` übergeben
werden – entweder mit vorangestelltem globalem Label
(``"global_label.local_label"``) oder mit führendem Punkt
(``".local_label"``).

Ist die optionale ``from``-Klausel angegeben, wirkt sie so, als
würde unmittelbar nach der ``call``-Anweisung eine ``label``-Anweisung
mit diesem Namen stehen. Ein explizites Label hilft sicherzustellen,
dass Spielstände mit Return-Stacks nach Skriptänderungen an die
richtige Stelle zurückkehren können.

Die ``call``-Anweisung kann Argumente entgegennehmen, die wie in
:pep:`448` beschrieben verarbeitet werden.

Bei einem ``call expression`` mit Argumentliste muss das
Schlüsselwort ``pass`` zwischen Ausdruck und Argumentliste stehen.
Andernfalls wird die Argumentliste als Teil des Ausdrucks und nicht
als Teil des Aufrufs geparst::

    label start:

        e "First, we will call a subroutine."

        call subroutine

        call subroutine(2)

        call expression "sub" + "routine" pass (count=3)

        return

    # ...

    label subroutine(count=1):

        e "I came here [count] time(s)."
        e "Next, we will return from the subroutine."

        return

.. warning::

    Ein Spiel ohne ``from``-Klauseln an den ``call``-Anweisungen zu
    veröffentlichen ist riskant, falls du später Updates ausliefern
    möchtest. Fehlen solche Klauseln und bearbeitest du die Datei mit
    dem ``call``, können Spielstände, die innerhalb des aufgerufenen
    Labels gespeichert wurden, unbrauchbar werden.

    Die Option „Add from clauses to calls“ beim Erstellen der
    Distribution löst dieses Problem.

.. _return-statement:

Return-Anweisung (Return Statement)
-----------------------------------

Die ``return``-Anweisung entnimmt die oberste Anweisung vom
Call-Stack und übergibt ihr die Steuerung. Ist der Call-Stack leer,
startet ``return`` Ren'Py neu und kehrt zum Hauptmenü zurück.

Wird ``return`` ein optionaler Ausdruck übergeben, wird dieser
ausgewertet und das Ergebnis in der Variable ``_return`` gespeichert.
Diese Variable ist pro Kontext dynamisch gebunden.

.. _special-labels:

Spezielle Labels (Special Labels)
---------------------------------

Die folgenden Labels werden von Ren'Py verwendet:

``start``
    Standardmäßig springt Ren'Py beim Spielstart zu diesem Label.

``quit``
    Falls vorhanden, wird dieses Label in einem neuen Kontext
    aufgerufen, wenn der Nutzer das Spiel beendet.

``after_load``
    Falls vorhanden, wird dieses Label beim Laden eines Spielstands
    aufgerufen. Es kann genutzt werden, um Daten nach einem
    Spiel-Update zu korrigieren. Werden hier Daten geändert, sollte
    :func:`renpy.block_rollback` aufgerufen werden, damit die
    Änderungen beim Zurückrollen über den Ladepunkt hinaus nicht
    rückgängig gemacht werden.

``before_load``
    Falls vorhanden, wird dieses Label in einem neuen Kontext kurz
    vor dem Laden eines Spielstands aufgerufen. Es eignet sich zur
    Vorbereitung (z. B. Musikwechsel oder Animation).

    Nach Rückkehr aus diesem Label führt Ren'Py den Ladevorgang aus.
    Der Screen wird erst nach Abschluss des Ladens aktualisiert,
    Animationen laufen bis dahin also nicht. Sobald das Laden fertig
    ist, wird der Spielzustand durch den geladenen Zustand ersetzt;
    Änderungen aus diesem Label gehen dabei verloren.

``splashscreen``
    Falls vorhanden, wird dieses Label beim ersten Start des Spiels
    vor dem Hauptmenü aufgerufen (siehe
    :ref:`Adding a Splashscreen <adding-a-splashscreen>`).

``before_main_menu``
    Falls vorhanden, wird dieses Label vor dem Hauptmenü aufgerufen.
    Es wird in seltenen Fällen zur Vorbereitung des Hauptmenüs
    genutzt, etwa um ein Hintergrundvideo zu starten.

``main_menu``
    Falls vorhanden, wird dieses Label anstelle des Hauptmenüs
    aufgerufen. Kehrt es zurück, startet Ren'Py das Spiel am
    ``start``-Label. So startet der folgende Code das Spiel sofort
    ohne Hauptmenü::

        label main_menu:
            return

``after_warp``
    Falls vorhanden, wird dieses Label nach einem Warp, aber vor der
    Ausführung der Zielanweisung aufgerufen (siehe
    :ref:`Warping to a line <warping_to_a_line>`).

``hide_windows``
    Falls vorhanden, wird dieses Label aufgerufen, wenn der Spieler
    die Fenster mit der rechten Maustaste oder der ``H``-Taste
    ausblendet. Gibt es einen wahren Wert zurück, wird das
    Ausblenden abgebrochen (es wird angenommen, dass es bereits
    erfolgt ist); andernfalls fährt Ren'Py fort.

Außerdem nutzt Ren'Py die folgenden Labels, um einige der
:doc:`Spezial-Screens <screen_special>` anzuzeigen:

- ``main_menu_screen``
- ``load_screen``
- ``save_screen``
- ``preferences_screen``
- ``joystick_preferences_screen``

Labels- und Kontrollfluss-Funktionen
------------------------------------

.. include:: inc/label

.. _context:

Kontexte (Contexts)
-------------------

Kontexte werden von Ren'Py intern genutzt, um den veränderbaren und
speicherbaren Zustand des Spiels zu verwalten. Zu einem Kontext
gehören:

- die aktuell laufende Ren'Py-Anweisung,
- der Call-Stack (wie oben beschrieben) sowie Namen und frühere
  Werte dynamischer Variablen aus :func:`renpy.dynamic`,
- die aktuell angezeigten Bilder (inklusive Informationen wie
  Attributen und angewendeten Transforms),
- die angezeigten Screens und deren Variablen,
- das aktuell abgespielte oder in der Warteschlange liegende Audio.

Meistens ist nur ein einziger Kontext aktiv, und von jedem dieser
Elemente existiert nur eine Instanz. Das ändert sich beim Betreten
des Haupt- oder Spielmenüs: Alles oben Genannte kann verändert
werden und wird beim Verlassen des Menü-Kontexts wiederhergestellt.
Einige Änderungen geschehen automatisch, etwa das Leeren der
Screen-Ebene beim Eintritt in einen Kontext.

Ren'Py erzeugt außerdem neue Kontexte im Rahmen von
:ref:`Replays <replay>` sowie beim
:func:`Ausblenden der Oberfläche <HideInterface>`.

Durch die Einführung der :ref:`Screen-Sprache <screens>` ist der
Bedarf, eigene Kontexte zu erzeugen, deutlich gesunken.

Rollback ist nur im Basiskontext aktiv (also wenn nur ein Kontext
vorliegt), und nur der Basiskontext wird gespeichert – weshalb das
Spielmenü einen eigenen Kontext nutzt.

.. include:: inc/context
