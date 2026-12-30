=======================
Konfigurationsvariablen
=======================

Konfigurationsvariablen steuern das Verhalten der Ren'Py-Implementierung
und erlauben es, Ren'Py auf vielfältige Weise anzupassen – von häufigen
Änderungen (wie der Bildschirmgröße) bis hin zu speziellen Funktionen
(wie dem Hinzufügen neuer Archivformate).

Ren'Py geht davon aus, dass sich Konfigurationsvariablen nach der
Initialisierung des GUI-Systems nicht mehr ändern. Das Ändern von
Konfigurationsvariablen außerhalb von ``init``-Blöcken kann zu
undefiniertem Verhalten führen. Konfigurationsvariablen sind kein Teil
der Spielstände.

Die meisten Konfigurationsvariablen lassen sich einfach über eine
``define``-Anweisung setzen::

    define config.rollback_enabled = False

Dict- und List-Variablen können über ``define`` oder in einem
``init python``-Block befüllt werden::

    define config.preload_fonts += ["OrthodoxHerbertarian.ttf"]
    define config.adjust_attributes["eileen"] = eileen_adjust_function

    init python hide:
        def inter_cbk():
            # this is a terrible callback
            renpy.notify("Interacting !")

        config.interact_callbacks.append(inter_cbk)


Projektinformationen
--------------------

.. var:: config.name = ""

    Ein String mit dem Namen des Spiels. Er erscheint in Tracebacks und
    anderen Logdateien und hilft dabei, die verwendete Spielversion zu
    identifizieren.

.. var:: config.version = ""

    Ein String mit der Version des Spiels. Er erscheint in Tracebacks und
    anderen Logdateien und hilft dabei, die verwendete Spielversion zu
    identifizieren.

.. var:: config.window_icon = None

    Falls nicht ``None``, wird hier der Dateiname eines Bildes erwartet,
    das als Icon für das Hauptfenster des Spiels dient. Dies legt nicht
    das Icon für Windows-Executables und Mac-Apps fest; diese werden über
    :ref:`special-files` gesteuert.

.. var:: config.window_title = None

    Der statische Teil des Fenstertitels des Ren'Py-Spiels. Daran wird
    :var:`_window_subtitle` angehängt, um den vollständigen Titel zu
    erhalten.

    Ist der Wert ``None`` (Standard), entspricht er :var:`config.name`.




Auto-Forward-Modus
------------------

.. var:: config.afm_bonus = 25

    Die Anzahl an Bonuszeichen, die bei aktivem Auto-Forward-Modus zu
    jedem String addiert werden.

.. var:: config.afm_callback = None

    Falls nicht ``None``, eine Python-Funktion, die aufgerufen wird, um
    festzustellen, ob ein automatisches Weiterblättern sicher ist. Bei
    ``None`` verhindert eine interne Funktion das Weiterblättern, solange
    Sprachausgabe läuft – es sei denn, :var:`preferences.wait_voice` ist
    auf ``False`` gesetzt.

.. var:: config.afm_characters = 250

    Die Anzahl an Zeichen in einem String, ab der die in der
    Auto-Forward-Einstellung festgelegte Verzögerung greift, bevor der
    Modus weiterschaltet.

.. var:: config.afm_voice_delay = .5

    Die Anzahl an Sekunden nach Ende einer Sprachdatei, bevor AFM den
    Text weiterschaltet.


Callbacks
---------

Diese Variablen nehmen Funktionen entgegen, die bei bestimmten Ereignissen
aufgerufen werden. Das sind nicht alle Callbacks – spezifischere
Callbacks stehen im jeweiligen Abschnitt des Features.

Callbacks lassen sich über :func:`renpy.callback` registrieren, einen
Python-Dekorator, der eine Funktion anhand ihres Namens (automatisch
pluralisiert) in der passenden Callback-Liste einträgt. Zum Beispiel::

    @renpy.callback
    def start_callback():
        import time
        global actual_start_time
        actual_start_time = time.time()


.. var:: config.after_default_callbacks = [ ... ]

    Eine Liste von Funktionen, die (ohne Argumente) aufgerufen werden,
    wenn ``default``-Anweisungen verarbeitet werden. Diese laufen nach
    der Init-Phase, aber vor Spielstart, beim Laden eines Spielstands,
    nach Rollback, vor Lint und gegebenenfalls zu anderen Zeitpunkten.

    Ähnlich wie die ``default``-Anweisung sind diese Callbacks ein guter
    Ort, um fehlende, aber benötigte Spieldaten zu ergänzen.

    Diese Callbacks laufen ebenfalls zwischen Init-Phase und Spielstart und
    können daher zur Initialisierung von Callbacks genutzt werden, die
    ausgeführt werden müssen, wenn ...

.. var:: config.after_init_callbacks = [ ... ]

    Eine Liste von Funktionen, die (ohne Argumente) ganz am Ende der
    Init-Phase aufgerufen werden, bevor die normale Ausführung des Spiels
    erstmals startet. Sie laufen nach :var:`config.after_default_callbacks`
    und sind daher der richtige Ort, um Callbacks einzurichten, die
    Zugriff auf Default-Daten benötigen. (Der Unterschied besteht darin,
    dass dies nur einmal geschieht, während
    :var:`config.after_default_callbacks` auch nach Rollback und Laden
    läuft.)

    Empfohlen wird dies zum Einrichten anderer Callbacks mit Zugriff auf
    Default-Daten. Andere Operationen funktionieren dort unter Umständen
    nicht – da dies nach dem Zeitpunkt läuft, ab dem die meisten
    Config-Variablen nicht mehr geändert werden sollten, haben
    Änderungen hier möglicherweise nicht den gewünschten Effekt, bevor die
    eigentliche Spielausführung beginnt.

.. var:: config.context_callbacks = [ ]

    Callbacks, die ohne Argumente aufgerufen werden, wenn Ren'Py einen
    neuen Kontext betritt – etwa zu Spielbeginn, beim Wechsel ins Spiel-
    oder Hauptmenü oder beim Start eines Replays.

.. var:: config.interact_callbacks = [ ... ]

    Eine Liste von Funktionen, die (ohne Argumente) aufgerufen werden,
    wenn eine Interaktion gestartet oder neu gestartet wird.

.. var:: config.label_callbacks = [ ]

    Eine Liste von Callbacks, die beim Erreichen jedes Labels
    aufgerufen werden. Sie erhalten zwei Argumente: den Namen des Labels
    und ``True``, falls das Label per ``jump``, ``call`` oder durch das
    Erzeugen eines neuen Kontexts erreicht wurde, sonst ``False``.

.. var:: config.periodic_callbacks = [ ... ]

    Eine Liste von Funktionen, die ohne Argumente etwa mit 20 Hz
    aufgerufen werden.

.. var:: config.python_callbacks = [ ... ]

    Eine Liste von Funktionen, die ohne Argumente aufgerufen werden,
    sobald ein Python-Block außerhalb der Init-Phase ausgeführt wird.

    Ein möglicher Einsatzzweck ist eine Funktion, die eine Variable bei
    jeder Änderung in einem bestimmten Bereich hält.

    Die Funktionen können bereits beim Starten von Ren'Py aufgerufen
    werden – vor dem eigentlichen Spielstart und möglicherweise bevor die
    Variablen initialisiert sind, von denen sie abhängen. Sie müssen
    damit umgehen können, z. B. mit ``hasattr(store, 'varname')``.

.. var:: config.python_exit_callbacks = [ ]

    Eine Liste von Funktionen, die aufgerufen werden, kurz bevor Ren'Py
    zum Betriebssystem zurückkehrt. Gedacht zum Deinitialisieren von
    Python-Modulen.

    Große Teile von Ren'Py sind zu diesem Zeitpunkt bereits
    deinitialisiert, sodass Ren'Py-Funktionen hier nicht sicher sind.

.. var:: config.scene_callbacks = [ ... ]

    Eine Liste von Funktionen, die bei Ausführung der ``scene``-Anweisung
    oder von :func:`renpy.scene` aufgerufen werden. Sie erhalten als
    einziges Argument den Layer, auf dem ``scene`` aufgerufen wurde – nach
    dem Leeren des Layers, aber vor dem Hinzufügen eines optionalen
    Bildes.

    Da Ren'Py ``renpy.scene`` auch intern aufruft, sollte der Layer-Name
    vor einer Aktion geprüft werden.

.. var:: config.start_callbacks = [ ... ]

    Eine Liste von Callback-Funktionen, die ohne Argumente nach der
    Init-Phase, aber vor dem Spiel (einschließlich Splashscreen)
    aufgerufen werden. Gedacht für Frameworks zur Initialisierung von
    Variablen, die gespeichert werden.

    Der Standardwert enthält intern genutzte Callbacks von Ren'Py (z. B.
    für den NVL-Modus). Neue Callbacks sollten angehängt, bestehende aber
    nicht entfernt werden.

.. var:: config.start_interact_callbacks = [ ... ]

    Eine Liste von Funktionen, die (ohne Argumente) beim Start einer
    Interaktion aufgerufen werden – nicht jedoch bei einem Neustart der
    Interaktion.

.. var:: config.statement_callbacks = [ ... ]

    Eine Liste von Funktionen, die bei der Ausführung einer Anweisung
    aufgerufen werden. Sie erhalten in der Regel den Namen der
    betreffenden Anweisung, mit einigen Sonderfällen:

    "say"
        Normale ``say``-Anweisungen.

    "say-nvl"
        ``say``-Anweisungen im NVL-Modus.

    "say-bubble"
        ``say``-Anweisungen im Bubble-Modus.

    "say-centered"
        ``say``-Anweisungen mit dem Charakter :var:`centered`.

    "menu"
        Normale ``menu``-Anweisungen.

    "menu-nvl"
        ``menu``-Anweisungen im NVL-Modus.

    "menu-with-caption"
        ``menu``-Anweisungen mit Caption.

    "menu-nvl-with-caption"
        ``menu``-Anweisungen mit Caption im NVL-Modus.

    In dieser Liste befindet sich standardmäßig ein Callback zur
    Implementierung von ``window auto``.

    Ein Callback kann mit :func:`renpy.get_rollback_identifier` eine
    Kennung abrufen, um später zu dieser Anweisung zurückzurollen.

.. var:: config.with_callback = None

    Falls nicht ``None``, eine Funktion, die bei einer
    :ref:`with-Anweisung <with-statement>` aufgerufen wird. Sie kann
    temporäre Elemente während des Übergangs anzeigen und erhält zwei
    Argumente: den laufenden Übergang und den gepaarten Übergang
    (letzterer ist ``None``, außer bei einem impliziten ``None``-Übergang
    durch ein Inline-``with``, wo er den Inline-Übergang liefert). Sie soll
    einen Übergang zurückgeben.




Charaktere und Dialog
---------------------

.. var:: config.all_character_callbacks = [ ... ]

    Eine Liste von Callbacks, die von allen Charakteren aufgerufen
    werden. Sie wird den charakterspezifischen Callbacks vorangestellt.
    Ren'Py legt eigene Callbacks an den Anfang dieser Liste.

.. var:: config.character_callback = None

    Der Standardwert für den Parameter ``callback`` von
    :class:`Character`.

.. var:: config.character_id_prefixes = [ ... ]

    Eine Liste von Style-Eigenschaftspräfixen für :func:`Character`. Wird
    ein Style mit einem solchen Präfix angegeben, wird er auf das
    Displayable mit diesem Präfix als ID angewendet.

    Die Standard-GUI fügt etwa ``"namebox"`` hinzu. Erhält ein Charakter
    ``namebox_background``, setzt dies :propref:`background` auf dem
    Displayable mit der ID ``"namebox"`` im ``say``-Screen.

.. var:: config.say_allow_dismiss = None

    Falls nicht ``None``, eine Funktion ohne Argumente, die beim Versuch
    aufgerufen wird, eine :ref:`say-Anweisung <say-statement>`
    wegzuklicken. Gibt sie ``True`` zurück, wird das Wegklicken erlaubt,
    sonst ignoriert.

.. var:: config.say_arguments_callback = None

    Falls nicht ``None``, eine Funktion, die den sprechenden Charakter
    sowie Positions- und Schlüsselwortargumente entgegennimmt. Sie wird
    bei jeder ``say``-Anweisung aufgerufen – auch ohne explizite
    Argumente. Enthalten sind stets ``interact`` sowie ggf. die
    Argumente der Anweisung.

    Sie soll ein Paar aus einem Tupel von Positionsargumenten (fast immer
    leer) und einem Dict von Schlüsselwortargumenten (fast immer
    mindestens mit ``interact``) zurückgeben, die die übergebenen
    Argumente ersetzen.

    Zum Beispiel::

        def say_arguments_callback(who, interact=True, color="#fff"):
            return (), { "interact" : interact, "what_color" : color }

        config.say_arguments_callback = say_arguments_callback

.. var:: config.say_sustain_callbacks = [ ... ]

    Eine Liste von Funktionen ohne Argumente, die vor der zweiten und
    jeder weiteren Interaktion einer Dialogzeile mit Pausen aufgerufen
    werden. Dient dazu, die Stimme über Pausen hinweg aufrechtzuerhalten.


Auswahlmenüs (Choice Menus)
----------------------------

.. var:: config.auto_choice_delay = None

    Falls nicht ``None``, die Anzahl an Sekunden, die Ren'Py in einem
    Menü wartet, bevor es eine zufällige Auswahl trifft. In fertigen
    Releases sollte dies ``None`` sein; Zahlenwerte ermöglichen
    automatisierte Demos.

.. var:: config.menu_arguments_callback = None

    Falls nicht ``None``, eine Funktion, die Positions- und/oder
    Schlüsselwortargumente entgegennimmt und bei jeder
    ``menu``-Anweisung mit deren Argumenten aufgerufen wird.

    Sie soll ein Paar aus Positionsargument-Tupel (fast immer leer) und
    Schlüsselwortargument-Dict zurückgeben.

.. var:: config.menu_include_disabled = False

    Ist diese Variable gesetzt, werden mit ``if`` deaktivierte Auswahlen
    als deaktivierte Schaltflächen einbezogen.

.. var:: config.menu_window_subtitle = ""

    Wert, auf den :var:`_window_subtitle` beim Betreten des Haupt- oder
    Spielmenüs gesetzt wird.

.. var:: config.narrator_menu = True

    Bei ``True`` wird Erzählertext innerhalb eines Menüs über den
    ``narrator``-Charakter angezeigt, sonst als Captions im Menü selbst.


Anzeige (Display)
-----------------

.. var:: config.adjust_view_size = None

    Falls nicht ``None``, eine Funktion mit zwei Argumenten (Breite und
    Höhe des physischen Fensters), die ein Tupel aus Breite und Höhe des
    OpenGL-Viewports zurückgibt – also des Bereichs, in den Ren'Py
    zeichnet.

    Damit lassen sich nur bestimmte Fenstergrößen erlauben. Das folgende
    Beispiel erlaubt nur ganzzahlige Vielfache der ursprünglichen
    Bildschirmgröße::

        init python:

            def force_integer_multiplier(width, height):
                multiplier = min(width / config.screen_width, height / config.screen_height)
                multiplier = max(int(multiplier), 1)
                return (multiplier * config.screen_width, multiplier * config.screen_height)

            config.adjust_view_size = force_integer_multiplier

.. var:: config.automatic_oversampling = 4

    Die höchste Stufe des :ref:`automatischen Oversamplings <automatic-oversampling>`,
    die Ren'Py verwendet. Bei ``None`` ist automatisches Oversampling
    deaktiviert.

.. var:: config.blur_virtual_pixels = True

    Bei ``True`` wird die Transform-Eigenschaft :tpref:`blur` in virtuellen
    Pixeln gemessen, sodass der Weichzeichner bei Fenstergrößenänderungen
    relativ zum Spiel gleich stark bleibt. Bei ``False`` wird er wie in
    Ren'Py 8.5 und früher in drawable Pixeln gemessen.

.. var:: config.display_start_callbacks = [ ]

    Eine Liste von Funktionen, die aufgerufen werden, nachdem Ren'Py ein
    Fenster anzeigt, aber vor dem Rendern des ersten Frames. Dient vor
    allem Bibliotheken, um nach Initialisierung der GUI auf Ressourcen wie
    OpenGL-Funktionen zuzugreifen.

.. var:: config.gl_clear_color = "#000"

    Die Farbe, mit der das Fenster vor dem Zeichnen von Bildern geleert
    wird. Sichtbar vor allem bei Letterbox- oder Pillarbox-Rändern, wenn
    das Seitenverhältnis nicht übereinstimmt.

.. var:: config.gl_lod_bias = -0.6

    Standardwert des Uniforms :ref:`u_lod_bias <u-lod-bias>`, das die
    verwendete Mipmap-Stufe steuert.

.. var:: config.gl_program_cache = False

    Bei ``True`` cached Ren'Py kompilierte OpenGL-Programme auf der
    Festplatte zur Wiederverwendung bei späteren Starts. Das kann die
    Shader-Ladezeit auf unterstützten nativen Renderern verkürzen.

.. var:: config.gl_resize = True

    Legt fest, ob der Benutzer ein OpenGL-gezeichnetes Fenster in der
    Größe ändern darf.

.. var:: config.gl_test_image = "black"

    Name des Bildes für den OpenGL-Leistungstest beim Start. Es wird für
    5 Frames oder 0,25 Sekunden angezeigt und danach automatisch
    ausgeblendet.

.. var:: config.mesh_oversample = 8.0

    Legt fest, wie stark Mesh-Texturen überabgetastet (oversampled) werden
    dürfen – und damit die maximale Skalierung eines Mesh, bevor
    zusätzliche Unschärfe entsteht.

    Meshes, die durch :tpref:`blur` erzeugt werden, werden nie
    überabgetastet.

.. var:: config.minimum_presplash_time = 0.0

    Mindestdauer in Sekunden, für die ein Presplash, Android-Presplash
    oder iOS-LaunchImage angezeigt wird.

.. var:: config.mipmap = True

    Steuert, ob Ren'Py Mipmaps für Bilder erzeugt. ``True``: immer;
    ``"auto"``: nur wenn das Fenster kleiner als 75 % der virtuellen
    Bildschirmgröße ist; ``False``: nie.

.. var:: config.nearest_neighbor = False

    Verwendet standardmäßig Nearest-Neighbor-Filterung (z. B. für
    Pixel-Art).

.. var:: config.physical_height = None

    Falls gesetzt, die Standardhöhe des Spielfensters in Pixeln; sonst
    :var:`config.screen_height`.

.. var:: config.physical_width = None

    Falls gesetzt, die Standardbreite des Spielfensters in Pixeln; sonst
    :var:`config.screen_width`.

.. var:: config.screen_height = 600

    Die virtuelle Höhe des Spiels in Pixeln. Wird meist von
    :func:`gui.init` auf einen deutlich größeren Wert gesetzt.

.. var:: config.screen_width = 800

    Die virtuelle Breite des Spiels in Pixeln. Wird meist von
    :func:`gui.init` auf einen deutlich größeren Wert gesetzt.

.. var:: config.shader_part_filter = None

    Falls nicht ``None``, eine Funktion, die mit einem Tupel aus
    Shader-Teilnamen aufgerufen wird und ein neues Tupel zurückgeben soll.

    Ein Name kann mehrfach vorkommen (äußerste Verwendung zuerst). Bei
    :ref:`wiederholbaren Shader-Teilen <repeatable-shader-parts>` ist jede
    Kopie eine Instanz; die Funktion sollte alle oder keine Kopien eines
    Namens behalten. Bei ``_first`` oder ``_last`` ist die Reihenfolge
    für die Verschachtelung maßgeblich.


Datei-I/O
---------

.. var:: config.add_to_special_directories = True

    Bei ``True`` werden die Verzeichnisse in :var:`config.audio_directories`
    und :var:`config.image_directories` beim Laden nach Namen nach
    :var:`config.special_directory_map` durchsucht. Bei ``False`` nur
    letztere.

    Standardmäßig ``False`` für Spiele mit Kompatibilität zu Ren'Py 8.5
    oder älter.

.. var:: config.file_open_callback = None

    Falls nicht ``None``, eine Funktion, die beim Öffnen einer Datei mit
    dem Dateinamen aufgerufen wird und ein dateiähnliches Objekt (mit
    ``read``, ``seek``, ``tell`` und ``close``) oder ``None``
    zurückgeben soll.

    Sinnvollerweise ergänzt man dies um ein passendes
    :var:`config.loadable_callback`.

.. var:: config.open_file_encoding = False

    Falls nicht ``False``, die Kodierung, die :func:`renpy.open_file`
    bei ``encoding=None`` verwendet. Wird vor allem beim Portieren von
    Python-2-Spielen auf Python 3 genutzt.

    Bezieht seinen Standardwert aus der Umgebungsvariable
    ``RENPY_OPEN_FILE_ENCODING``.

.. var:: config.renamed_files = { ... }

    Zuordnung von alten zu neuen Dateinamen (Schlüssel in
    Kleinbuchstaben und mit Schrägstrichen ``/``).

    Ren'Py nutzt dies intern; eigene Einträge sollten hinzugefügt statt
    ersetzt werden.

.. var:: config.special_directory_map = { 'images' : [ 'images' ], 'audio' : [ 'audio' ], 'fonts' : [ 'fonts' ], ... }

    Ordnet besondere Verzeichnisnamen (``'images'``, ``'audio'``,
    ``'fonts'``) Verzeichnislisten zu, die beim Laden nach Namen vor
    :var:`config.image_directories` und :var:`config.audio_directories`
    durchsucht werden.

Verlauf (History)
-----------------

.. var:: config.history_callbacks = [ ... ]

    Liste von Callbacks, die aufgerufen werden, bevor Ren'Py ein neues
    ``HistoryEntry``-Objekt zu ``_history_list`` hinzufügt.

    Ren'Py nutzt dies intern; eigene Callbacks sollten angehängt werden.

.. var:: config.history_current_dialogue = True

    Bei ``True`` erscheint der aktuelle Dialog im History-Screen.

.. var:: config.history_length = None

    Anzahl der gespeicherten Dialoghistorie-Einträge (in der Standard-GUI
    auf 250 gesetzt).


Bilder (Images)
---------------

.. var:: config.image_directories = [ "images" ]

    Liste von Verzeichnissen, die Ren'Py nach Bildern durchsucht (siehe
    :ref:`images-directory`). Sollte bei Init-Priorität ``-1`` oder
    niedriger gesetzt werden::

        define -1 config.image_directories = [ "images", "dlc/images" ]

    oder in einem ``init -1 python``-Block.

.. var:: config.image_extensions =  [ ".jpg", ".jpeg", ".png", ".webp", ".avif", ".svg" ]

    Liste der Dateiendungen, die Ren'Py bei der Bildsuche verwendet.


Eingabe, Fokus und Events
-------------------------

.. var:: config.allow_screensaver = True

    Bei ``True`` darf der Bildschirmschoner aktiv werden; bei ``False``
    ist er deaktiviert.

.. var:: config.controller_blocklist = [ ... ]

    Liste von Präfix-Strings, die gegen die GUID eines Game-Controllers
    geprüft werden (in :file:`log.txt` zu finden), um dessen
    Initialisierung zu verhindern.

.. var:: config.focus_crossrange_penalty = 1024

    Strafwert für Bewegungen senkrecht zur gewählten Richtung bei der
    Tastatur-Fokusnavigation.

.. var:: config.input_caret_blink = 1.0

    Falls nicht ``False``, Blinkintervall des Standard-Carets in
    Sekunden.

.. var:: config.keymap = { ... }

    Keymap mit Zuordnungen von Tasten und Maustasten zu Aktionen (siehe
    :doc:`Keymaps <keymap>`).

.. var:: config.longpress_duration = 0.5

    Dauer in Sekunden für ein Longpress auf Touch-Geräten.

.. var:: config.longpress_radius = 15

    Maximaler Radius in Pixeln, innerhalb dessen eine Berührung als
    Longpress gilt.

.. var:: config.longpress_vibrate = .1

    Vibrationsdauer des Geräts nach einem Longpress in Sekunden.

.. var:: config.pad_bindings = { ... }

    Gegenstück zu :var:`config.keymap` für Gamepads (siehe
    :doc:`keymap`).

.. var:: config.pass_controller_events = False

    Bei ``True`` werden pygame-artige ``CONTROLLER``-Events an
    Event-Handler von Displayables weitergereicht.

.. var:: config.pass_joystick_events = False

    Bei ``True`` werden pygame-artige ``JOYSTICK``-Events an
    Event-Handler von Displayables weitergereicht.

.. var:: config.pygame_events = [ ]

    Liste von :doc:`pygame <pygame>`-Eventtypen, die Ren'Py zusätzlich zu
    den eigenen Events entgegennehmen soll (z. B. ``pygame.FINGERDOWN``
    für :doc:`entwicklerdefinierte Displayables <cdd>`).

    Verfügbarkeit und Felder hängen von der verwendeten SDL-Version ab.

.. var:: config.web_input = True

    Bei ``True`` nutzt die Web-Plattform das Eingabesystem des Browsers
    für :func:`renpy.input`. Kann zur Init-Zeit sowie in
    ``translate python``-Blöcken geändert werden.

    Nur für Touchscreen-Geräte im Web::

        define config.web_input = renpy.variant("touch")



Layered Images
--------------

.. var:: config.layeredimage_offer_screen = True

    Standardwert für die Eigenschaft ``offer_screen`` von Layered Images
    (siehe :ref:`layeredimage-statement`).


Layer
-----

.. var:: config.bottom_layers = [ "bottom", ... ]

    Liste von Layern unterhalb aller anderen Layer, die nicht an
    übergreifenden Übergängen teilnehmen. Darf nicht in
    :var:`config.layers` oder :var:`config.top_layers` stehen.

.. var:: config.choice_layer = None

    Layer für den Choice-Screen. Bei ``None`` gilt :scpref:`layer` des
    Screens (Standard ``"screens"``; für Kompatibilität zu Ren'Py 8.5 und
    älter ``"screens"``).

.. var:: config.clear_layers = [ ... ]

    Liste von Layern, die beim Betreten des Haupt- und Spielmenüs
    geleert werden.

.. var:: config.context_clear_layers = [ 'screens', 'top', 'bottom', ... ]

    Liste von Layern, die beim Betreten eines neuen Kontexts geleert
    werden.

.. var:: config.default_tag_layer = "master"

    Fallback-Layer für Bilder, deren Tag nicht in :var:`config.tag_layer`
    steht.

.. var:: config.detached_layers = [ ]

    Layer, die nicht automatisch zu Szenen hinzugefügt werden, stets als
    :var:`sticky <config.sticky_layers>` gelten und für das
    :class:`Layer`-Displayable gedacht sind.

.. var:: config.interface_layer = "screens"

    Layer für eingebaute Screens.

.. var:: config.layer_clipping = { ... }

    Steuert Layer-Clipping als Zuordnung von Layernamen zu
    ``(x, y, height, width)``-Tupeln.

.. var:: config.layer_transforms = { }

    Dict von Layernamen auf Transform-Listen, die zuletzt angewendet
    werden. Bei ``None`` auf die Kombination aller Layer in
    :var:`config.layers`.

.. var:: config.layers = [ 'master', 'transient', 'screens', 'overlay', ... ]

    Geordnete Liste aller bekannten Layer (unterster zuerst). Die
    Standard-Layer sollten stets enthalten bleiben; neue Layer lassen
    sich mit :func:`renpy.add_layer` hinzufügen.

.. var:: config.nvl_choice_layer = None

    Layer für den NVL-Choice-Screen (siehe :var:`config.choice_layer`).

.. var:: config.overlay_layers = [ 'overlay', ... ]

    Liste aller Overlay-Layer, die vor den Overlay-Funktionen geleert
    werden.

.. var:: config.say_layer = None

    Layer für den ``say``-Screen (sollte in
    :var:`config.context_clear_layers` liegen).

.. var:: config.sticky_layers = [ "master", ... ]

    Layer, auf denen gezeigte Tags für die Dauer der Anzeige Vorrang vor
    :var:`config.tag_layer` haben.

.. var:: config.tag_layer = { }

    Dict zur Zuordnung von Image-Tags zu Layernamen.

.. var:: config.top_layers = [ "top", ... ]

    Liste von Layern oberhalb aller anderen Layer ohne Teilnahme an
    übergreifenden Übergängen.

.. var:: config.transient_layers = [ 'transient', ... ]

    Liste aller transiente Layer, die nach jeder Interaktion geleert
    werden.


Medien (Musik, Sound und Video)
-------------------------------

.. var:: config.audio_directories = [ 'audio' ]

    Liste von Verzeichnissen, die nach Audiodateien durchsucht werden und
    den :ref:`audio-Namensraum <audio-namespace>` befüllen (nach
    :var:`config.special_directory_map`, sofern nicht durch ...
