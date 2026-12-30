.. _python:

Python-Anweisungen (Python Statements)
======================================

Ren'Py ist in der Programmiersprache Python geschrieben und unterstützt das
Einbetten von Python in Ren'Py-Skripte. Python lässt sich für vieles
einsetzen – vom Setzen eines Flags bis hin zum Erstellen neuer Displayables.
Dieses Kapitel behandelt die Möglichkeiten, über die Ren'Py-Skripte über die
verschiedenen Python-Anweisungen direkt Python aufrufen können.

Seit Version 8.4 unterstützt Ren'Py Python 3.12. Die von Ren'Py verwendete
Python-Version kann in künftigen Releases aktualisiert werden. Ren'Py-Skripte
sollten mit Python 3.12 und neuer kompatibel sein.

.. note::
    Wenn du Python kennst, kannst du davon profitieren. Allerdings lässt sich
    nicht alles, was du über Python weißt, direkt übertragen. Zum Beispiel
    funktionieren Python-Pakete, die nicht mit Ren'Py ausgeliefert werden,
    unter Umständen nicht innerhalb von Ren'Py.

    Es gibt außerdem Python-Konstrukte, die zwar funktionieren, aber beim
    Speichern zu Problemen führen können. Weitere Details findest du auf der
    Seite :doc:`Speichern, Laden und Rollback <save_load_rollback>`,
    insbesondere im Abschnitt :ref:`was nicht gespeichert werden kann <cant-save>`.
    (Vorsicht ist geboten bei Dateien, Sockets, Iteratoren, Tasks, Futures und
    Generatoren.)

    Schließlich gilt: Auch wenn viele Anweisungen Python-Entsprechungen haben,
    können diese unterlegen sein. Ren'Py kann etwa die ``show``-Anweisung
    vorhersagen und Bilder frühzeitig laden, nicht aber die Funktion
    :func:`renpy.show`.

.. _python-statement:

Python
------

Die ``python``-Anweisung nimmt einen Python-Block entgegen und führt ihn
aus, sobald die Steuerung die Anweisung erreicht. Eine einfache
Python-Anweisung kann sehr kurz sein::

    python:
        flag = True

Bei Bedarf können Python-Anweisungen auch komplexer werden::

    python:
        player_health = max(player_health - damage, 0)
        if enemy_vampire:
            enemy_health = min(enemy_health + damage, enemy_max_health)

Es gibt zwei Modifikatoren für die ``python``-Anweisung, die ihr Verhalten
verändern:

``hide``
    Mit dem Modifikator ``hide`` führt die ``python``-Anweisung den
    Python-Block in einem anonymen Geltungsbereich (Scope) aus. Dieser
    Scope geht verloren, sobald der Python-Block endet.

    Das erlaubt es Python, temporäre Variablen zu verwenden, die nicht
    gespeichert werden können – bedeutet aber, dass auf den Store über
    Felder des Store-Objekts statt direkt zugegriffen werden muss.

``in``
   Der Modifikator ``in`` nimmt einen Namen entgegen. Anstatt im
   Standard-Store ausgeführt zu werden, läuft der Python-Code im Store mit
   diesem Namen.

.. _dollar-line:

Einzeilige Python-Anweisung (One-line Python Statement)
-------------------------------------------------------

Ein häufiger Fall ist eine einzelne Python-Zeile, die im Standard-Store
läuft. Ein Python-Einzeiler kann zum Beispiel ein Flag initialisieren oder
aktualisieren. Um das Schreiben solcher Einzeiler bequemer zu machen, gibt
es die einzeilige Python-Anweisung.

Sie beginnt mit dem Dollarzeichen ``$`` und umfasst den gesamten Rest der
Zeile. Hier sind einige Beispiele für Python-Einzeiler::

    # Set a flag.
    $ flag = True

    # Initialize a variable.
    $ romance_points = 0

    # Increment a variable.
    $ romance_points += 1

    # Call a function that exposes Ren'Py functionality.
    $ renpy.movie_cutscene("opening.ogv")

Python-Einzeiler laufen immer im Standard-Store.


.. _init-python-statement:

Init-Python-Anweisung (Init Python Statement)
---------------------------------------------

Die ``init python``-Anweisung führt Python zur Initialisierungszeit aus,
bevor das Spiel geladen wird. Damit lassen sich unter anderem Klassen und
Funktionen definieren oder Styles, Config-Variablen bzw. persistente Daten
initialisieren. ::

    init python:

        def auto_voice_function(ident):
            return "voice/" + ident + ".ogg"

        config.auto_voice = auto_voice_function

        if persistent.endings is None:
            persistent.endings = set()

    init 1 python:

        # The bad ending is always unlocked.
        persistent.endings.add("bad_ending")

Zwischen ``init`` und ``python`` kann eine Prioritätszahl stehen. Wird keine
Priorität angegeben, gilt ``0``. ``init``-Anweisungen werden in aufsteigender
Prioritätsreihenfolge ausgeführt (niedrigste zuerst). Bei gleicher
Priorität werden sie in Unicode-Reihenfolge nach Dateipfad und innerhalb
einer Datei von oben nach unten ausgeführt.

Um Konflikte mit Ren'Py zu vermeiden, sollten Ersteller Prioritäten im
Bereich von ``-999`` bis ``999`` verwenden. Prioritäten kleiner als ``0``
werden in der Regel für Bibliotheken und Themes genutzt. Normale
``init``-Anweisungen sollten eine Priorität von ``0`` oder höher haben.

``init python``-Anweisungen akzeptieren ebenfalls die Klauseln ``hide`` oder
``in``.

Variablen, deren Wert in einem ``init python``-Block gesetzt wird, werden
nicht gespeichert oder geladen und nehmen nicht am Rollback teil. Sie sollten
daher nach Abschluss von ``init`` nicht mehr verändert werden.

.. warning::

    Klassen, die innerhalb von Ren'Py erstellt werden und nichts erben oder
    explizit von ``object`` erben – sowie Unterklassen dieser Klassen –,
    unterstützen ``__slots__`` nicht. Ein Versuch führt in älteren
    Ren'Py-Versionen zu Fehlverhalten beim Rollback und in neueren
    Versionen zu Fehlern.

    Um Klassen mit Slots zu erstellen, sollten Ersteller explizit von
    ``python_object`` erben, das kein Rollback unterstützt.

.. _define-statement:

Define-Anweisung (Define Statement)
-----------------------------------

Die ``define``-Anweisung weist einer einzelnen Variable zur Init-Zeit einen
Wert zu. Die Variable wird als Konstante behandelt und sollte nach dem
Setzen nicht mehr geändert werden. Zum Beispiel::

    define e = Character("Eileen")

entspricht (abgesehen von einigen Vorteilen, siehe unten)::

    init python:
        e = Character("Eileen")

Die ``define``-Anweisung kann einen optionalen benannten Store (siehe unten)
entgegennehmen, indem er dem Variablennamen mit einem Punkt vorangestellt
wird. Falls der Store noch nicht existiert, wird er angelegt. Zum Beispiel::

    define character.e = Character("Eileen")

Die ``define``-Anweisung kann einen optionalen Index aufnehmen, wodurch sich
Einträge zu einem Dictionary hinzufügen lassen::

    define config.tag_layer["eileen"] = "master"

Neben ``=`` akzeptiert ``define`` zwei weitere Operatoren. Der Operator
``+=`` fügt hinzu und wird typischerweise zum Verketten von Listen genutzt.
Der Operator ``|=`` wird typischerweise zum Vereinigen von Sets genutzt. Zum
Beispiel::

    define config.keymap["dismiss"] += [ "K_KP_PLUS" ]
    define endings |= { "best_ending" }

Die ``define``-Anweisung akzeptiert eine optionale Init-Priorität zwischen
``define`` und dem Variablennamen. Ohne Angabe gilt ``0``. Zum Beispiel::

    define -1 config.image_directories = [ "images", "dlc/images" ]

Ein Vorteil von ``define`` besteht darin, dass Dateiname und Zeilennummer
der Zuweisung erfasst und für die Navigationsfunktion des Launchers
bereitgestellt werden. Ein weiterer Vorteil ist, dass :ref:`lint` definierte
Werte prüfen kann – etwa ob dieselbe Variable doppelt (möglicherweise mit
unterschiedlichen Werten) definiert wurde.

Variablen, die mit ``define`` definiert werden, gelten als konstant, werden
weder gespeichert noch geladen und sollten nicht geändert werden. Dieser
Konstantencharakter erstreckt sich über Feldzugriffe und Indizierung auch auf
Objekte, die über diese Variablen erreichbar sind. (Ren'Py erzwingt dies
nicht, zeigt bei Verstößen aber undefiniertes Verhalten.)

.. _default-statement:

Default-Anweisung (Default Statement)
-------------------------------------

Die ``default``-Anweisung setzt eine einzelne Variable auf einen Wert, falls
sie beim Spielstart noch nicht definiert ist oder nach dem Laden eines neuen
Spiels fehlt. Zum Beispiel::

    default points = 0

Ist ``points`` beim Spielstart nicht definiert, entspricht diese Anweisung
ungefähr::

    label start:
        $ points = 0

Tatsächlich wird die Variable vor dem Splashscreen und dem Hauptmenü
gesetzt. Ist ``points`` beim Laden eines Spielstands nicht definiert,
entspricht es ungefähr::

    label after_load:
        $ points = 0

Die ``default``-Anweisung kann einen optionalen benannten Store (siehe unten)
entgegennehmen, indem er dem Variablennamen mit einem Punkt vorangestellt
wird. Falls der Store noch nicht existiert, wird er angelegt. Zum Beispiel::

    default schedule.day = 0

Wie bei ``define`` bietet :ref:`lint` Prüfungen und Optimierungen im
Zusammenhang mit ``default``.

.. note::

    Es wird dringend empfohlen, jede Variable im Spiel, die sich ändern kann,
    mit ``default`` zu initialisieren. Deklarierst du eine Variable mit
    ``init python`` oder ``define`` und ein Spieler ändert sie, kehrt ins
    Hauptmenü zurück und startet ein neues Spiel, hat die Variable nicht mehr
    den Wert aus ``init python`` – der alte Spielstand „leakt“ also in den
    neuen. Legst du solche Variablen stattdessen im ``start``-Label an,
    fehlen sie beim Laden älterer Spielstände.

Namen im Store (Names in the Store)
------------------------------------

Der Standardort, an dem Ren'Py Python-Variablen ablegt, heißt Store. Es ist
wichtig sicherzustellen, dass sich die im Store verwendeten Namen nicht
kollidieren.

Die ``define``-Anweisung weist einer Variable einen Wert zu – auch wenn sie
einen Charakter definiert. Dadurch ist es nicht möglich, denselben Namen für
einen Charakter und ein Flag zu verwenden.

Das folgende fehlerhafte Skript::

    define e = Character("Eileen")

    label start:

        $ e = 0

        e "Hello, world."

        $ e += 1
        e "You scored a point!"

funktioniert nicht, weil ``e`` sowohl als Charakter als auch als Flag
verwendet wird. Weitere Elemente, die üblicherweise im Store landen, sind
Transitions und Transforms.

Namen, die mit einem Unterstrich ``_`` beginnen, sind für die interne
Verwendung durch Ren'Py reserviert. Zusätzlich gibt es ein
:doc:`Verzeichnis reservierter Namen <reserved>`.

.. _named-stores:

Weitere benannte Stores (Other Named Stores)
--------------------------------------------

Benannte Stores bieten eine Möglichkeit, Python-Funktionen und -Variablen in
Modulen zu organisieren. Durch das Platzieren von Python-Code in benannten
Stores sinkt die Wahrscheinlichkeit von Namenskonflikten. Jeder Store
entspricht einem Python-Modul. Der Standard-Store ist ``store``, während auf
einen benannten Store als ``store.named`` zugegriffen wird.

Benannte Stores lassen sich über ``python in``-Blöcke (sowie deren
``init python``- oder ``python early``-Varianten) oder über ``default``-,
``define``- bzw. :ref:`transform <transform-statement>`-Anweisungen
erzeugen. Variablen darin können einzeln mit
``from store.named import variable`` importiert werden, ein benannter Store
selbst mit ``from store import named``.

Auf benannte Stores kann zugegriffen werden, indem ``python``, ``init python``
oder ``python early`` mit der ``in``-Klausel versehen werden; alle diese
Blöcke führen ihren Python-Code im angegebenen benannten Store aus.

Zum Beispiel::

    init python in mystore:

        serial_number = 0

        def serial():

            global serial_number
            serial_number += 1
            return serial_number

    default character_stats.chloe_substore.friends = {"Eileen",}

    label start:
        $ serial = mystore.serial()

        if "Lucy" in character_stats.chloe_substore.friends:
            chloe "Lucy is my friend !"
        elif character_stats.chloe_substore.friends:
            chloe "I have friends, but Lucy is not one of them."

        python in character_stats.chloe_substore:
            friends.add("Jeremy")

Beachte, dass Imports wie in Python Namen neu binden und keine Aliase
erzeugen. Das Aktualisieren einer aus einem benannten Store importierten
Variable ändert nicht die Variable im Store. Zum Beispiel::

    init python in mystore:

        value = 0

    init python:
        from store.mystore import value

    label start:

        $ value = 1

        "[value] equals 1, but [mystore.value] remains 0."

Aus einem ``python in``-Block heraus lässt sich auf den äußeren
Standard-Store entweder über ``renpy.store`` oder über ``import store``
zugreifen.

Benannte Stores nehmen auf dieselbe Weise wie der Standard-Store am
Speichern, Laden und Rollback teil. Spezielle Namensräume wie
``persistent``, ``config``, ``renpy`` … unterstützen das Anlegen von
Sub-Stores in ihnen nicht und haben es nie unterstützt.


.. _constant-stores:

Konstante Stores (Constant Stores)
----------------------------------

Ein benannter Store kann als konstant deklariert werden, indem eine Variable
namens ``_constant`` auf einen wahren Wert gesetzt wird – zum Beispiel::

    init python in mystore:
        _constant = True

Ist ein Store konstant, werden Variablen darin nicht gespeichert, und
Objekte, die ausschließlich über diese Variablen erreichbar sind, nehmen
nicht am Rollback teil.

Variablen in einem konstanten Store dürfen während der Init-Phase geändert
werden. Erst nach Abschluss von ``init`` (einschließlich Anweisungen wie
``define``, ``transform`` usw.) muss der Store als konstant behandelt
werden.

Da Ren'Py dies nicht erzwingen kann, liegt es in der Verantwortung des
Erstellers sicherzustellen, dass Variablen in einem konstanten Store nach der
Init-Phase nicht mehr verändert werden.

Der Grund für das Deklarieren eines Stores als konstant liegt darin, dass
jeder Store und jede Variable einen geringen Overhead für Speichern, Laden
und Rollback verursachen. Ein konstanter Store vermeidet diesen Overhead.

Die folgenden Stores sind standardmäßig als konstant deklariert::

    _errorhandling
    _gamepad
    _renpysteam
    _warper
    audio
    achievement
    build
    director
    iap
    layeredimage
    updater


.. _jsondb:

JSONDB
------

.. include:: inc/jsondb


.. _python-modules:

Eigene und Drittanbieter-Python-Module und -Pakete (First and Third-Party Python Modules and Packages)
------------------------------------------------------------------------------------------------------

Ren'Py kann reine Python-Module und -Pakete importieren. Eigene Module und
Pakete – also solche, die für das Spiel geschrieben wurden – können direkt im
``game``-Verzeichnis abgelegt werden. Drittanbieter-Pakete gehören in das
Verzeichnis ``game/python-packages``.

Um beispielsweise das Paket ``python-dateutil`` zu installieren, wechselt man
in das Basisverzeichnis des Spiels und führt aus::

    pip install --target game/python-packages python-dateutil

In beiden Fällen kann das Modul oder Paket aus einem ``init python``-Block
importiert werden::

    init python:
        import dateutil.parser

Nicht alle Python-Pakete sind mit Ren'Py kompatibel. Es liegt an dir, die
installierten Pakete zu prüfen und sicherzustellen, dass sie funktionieren.


Rollback und Isinstance
-----------------------

Python-Code, der in ``.rpy``-Dateien definiert wird, wird transformiert,
damit Rollback funktioniert. Python-Code, der aus ``.py``-Dateien
importiert wird, wird nicht transformiert. Infolgedessen funktionieren
Objekte, die in solchem Python-Code erzeugt werden, nicht mit Rollback und
sollten nach der Erstellung wohl nicht mehr geändert werden.

Im Rahmen dieser Transformation ersetzt Ren'Py die Klassen ``dict``, ``list``
und ``set`` durch eigene Versionen, die Rollback unterstützen. Diese Klassen
sind Unterklassen der eingebauten Klassen, sodass alle Methoden
funktionieren. Sie stimmen jedoch bei Instanzprüfungen nicht mit den
eingebauten Python-Klassen ``dict``, ``list`` und ``set`` überein.

Um dieses Problem zu beheben, stellt Ren'Py die entsprechenden
Python-Klassen bereit.

.. class:: python_dict

    Die Klasse ``python_dict`` ist die eingebaute Python-Klasse ``dict``.

.. class:: python_list

    Die Klasse ``python_list`` ist die eingebaute Python-Klasse ``list``.

.. class:: python_set

    Die Klasse ``python_set`` ist die eingebaute Python-Klasse ``set``.

Interaktiver Python-Gebrauch (IPython)
--------------------------------------

Die englische Vorlage enthält hier noch keinen eigenen ``IPython``-Abschnitt.
Für die deutsche Übersetzung kann bei Bedarf ein entsprechender Abschnitt
ergänzt werden – etwa mit dem Hinweis, dass Ren'Py-Skripte und Stores in
interaktiven Python-/IPython-Umgebungen (z. B. über Debug-Konsole oder
eingebettete Shells) inspiziert werden können, sofern die jeweiligen
Python-Pakete in der Laufzeitumgebung verfügbar sind (dabei jedoch
Rollback- und Store-Spezifika beachten).
