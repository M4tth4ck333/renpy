====================
Einstellungsvariablen (Preference Variables)
====================

Einstellungsvariablen (Preference Variables) speichern die Werte der
Ren'Py-Einstellungen. Während der Wert einer Einstellung zur Laufzeit über
die Aktion :func:`Preference` gesetzt werden sollte, sollten
Einstellungsvariablen in Verbindung mit der ``default``-Anweisung
verwendet werden, um den Standardwert einer Einstellung festzulegen.

Beispielsweise setzt::

    default preferences.text_cps = 40

die Standard-Textgeschwindigkeit auf 40 Zeichen pro Sekunde. Die
``default``-Anweisung setzt den Wert der Einstellung nur dann, wenn sich
der Standardwert seit dem Setzen der Einstellung geändert hat. Ändert der
Spieler die Geschwindigkeit etwa auf 50, bleibt sie über zukünftige
Spielstarts hinweg bei 50. Wird in einem Update der Standardwert auf 42
gesetzt, wird die Einstellung des Spielers auf 42 geändert (und der
Spieler kann sie danach erneut ändern).

.. var:: preferences.afm_after_click = False

    Falls ``True``, wird der Auto-Forward-Modus nach einem Klick
    fortgesetzt. Falls ``False``, beendet ein Klick den Auto-Forward-Modus.
    Entspricht der Einstellung „auto-forward after click“.

.. var:: preferences.afm_enable = False

    Falls ``True``, ist der Auto-Forward-Modus aktiviert, sonst ``False``.
    Entspricht der Einstellung „auto-forward time“.

.. var:: preferences.afm_time = 15

    Die Wartezeit für den Auto-Forward-Modus. Größere Zahlen bedeuten ein
    langsameres Tempo, wobei die Umrechnung in Echtzeit komplex ist, da die
    Geschwindigkeit die Zeilenlänge berücksichtigt. Entspricht der
    Einstellung „auto-forward“.

.. var:: preferences.desktop_rollback_side = "disable"

    Auf Desktop-Plattformen löst ein Berühren oder Klicken auf diese Seite
    des Fensters ein Rollback aus. Einer der Werte ``"left"``, ``"right"``
    oder ``"disable"``. Entspricht auf Desktop-Plattformen der Einstellung
    „rollback side“.

.. var:: preferences.mobile_rollback_side = "disable"

    Auf Mobilplattformen löst ein Berühren oder Klicken auf diese Seite des
    Fensters ein Rollback aus. Einer der Werte ``"left"``, ``"right"`` oder
    ``"disable"``. Entspricht auf Mobilplattformen der Einstellung
    „rollback side“.

.. var:: preferences.language = None

    Die Sprache, die der Spieler beim Ausführen des Spiels ausgewählt hat.
    Dies ist ``None`` für die Standardsprache oder eine Zeichenkette mit
    einer Sprache, in die das Spiel übersetzt wurde.

    Kann verwendet werden, um die Standardsprache festzulegen, und kann
    gelesen werden, um die aktuelle Sprache zu bestimmen. Mit der Aktion
    :func:`Language` lässt sich die Sprache ändern.

    Weitere Informationen findest du unter :doc:`translation`.

.. var:: preferences.emphasize_audio = False

    Falls ``True``, hebt Ren'Py die Audiokanäle aus
    :var:`config.emphasize_audio_channels` hervor, indem die Lautstärke
    anderer Kanäle reduziert wird (z. B. Absenken der Musiklautstärke,
    während Sprachausgabe läuft). Falls ``False``, geschieht dies nicht.

.. var:: preferences.fullscreen = False

    Ist ``True``, wenn Ren'Py im Vollbildmodus läuft, und ``False``, wenn es
    in einem Fenster läuft. Entspricht der Einstellung „display“.

.. var:: preferences.gl_framerate = None

    Entweder eine Ganzzahl oder ``None``. Falls nicht ``None``, ist dies eine
    Zielframerate, die Ren'Py zu erreichen versucht. Ist dieser Wert niedrig
    gesetzt (z. B. auf 30), zeichnet Ren'Py auf einem Monitor mit hoher
    Framerate (etwa 60 FPS) nur jedes zweite Frame.

    Falls ``None``, versucht Ren'Py, mit der vollen Framerate des Monitors
    zu zeichnen.

.. var:: preferences.gl_powersave = True

    Legt fest, wie oft Ren'Py einen unveränderten Screen neu zeichnet. Falls
    ``True``, zeichnet Ren'Py den Screen nur 5-mal pro Sekunde. Falls
    ``False``, wird immer mit der maximal möglichen Framerate gezeichnet.

.. var:: preferences.gl_tearing = False

    Legt fest, ob Tearing (``True``) oder Frameskip (``False``) das
    bevorzugte Verhalten ist, wenn das Spiel seine vorgesehene Framerate
    nicht halten kann.

.. var:: preferences.mouse_move = True

    Falls ``True``, bewegt sich der Mauszeiger automatisch zu einer
    ausgewählten Schaltfläche. Falls ``False``, geschieht dies nicht.
    Entspricht der Einstellung „automatic move“.

.. var:: preferences.show_empty_window = True

    Falls ``True``, funktionieren die Anweisungen ``window show`` und
    ``window auto``. Falls ``False``, sind diese Anweisungen deaktiviert.
    Entspricht der Einstellung „show empty window“.

.. var:: preferences.skip_after_choices = False

    Falls ``True``, wird das Überspringen nach einer Auswahl fortgesetzt.
    Falls ``False``, verhindert eine Auswahl, dass Ren'Py weiter
    überspringt. Entspricht der Einstellung „after choices“.

.. var:: preferences.skip_unseen = False

    Falls ``True``, überspringt Ren'Py sämtlichen Text. Falls ``False``,
    überspringt Ren'Py nur Text, den der Spieler in irgendeiner Session
    bereits gelesen hat. Entspricht der Einstellung „skip“.

.. var:: preferences.text_cps = 0

    Die Geschwindigkeit der Textanzeige. ``0`` steht für unendlich, sonst
    ist dies die Anzahl der angezeigten Zeichen pro Sekunde. Entspricht der
    Einstellung „text speed“.

.. var:: preferences.transitions = 2

    Legt fest, welche Übergänge angezeigt werden sollen. ``2`` zeigt alle
    Übergänge, ``0`` zeigt keine Übergänge. (``1`` ist reserviert.)
    Entspricht der Einstellung „transitions“.

.. var:: preferences.video_image_fallback = False

    Falls ``True``, werden Bilder anstelle von Videosprites angezeigt. Falls
    ``False``, werden Videosprites normal angezeigt. Das (invertierte)
    Gegenstück zur Einstellung „video sprites“.

.. var:: preferences.voice_sustain = False

    Falls ``True``, spielt die Sprachausgabe weiter, bis sie beendet ist oder
    eine andere Sprachzeile sie ersetzt. Falls ``False``, endet die
    Sprachzeile, wenn zum nächsten Dialog gewechselt wird. Entspricht der
    Einstellung „voice sustain“.

.. var:: preferences.wait_voice = True

    Falls ``True``, wartet der Auto-Forward-Modus vor dem Weiterschalten,
    bis Sprachdateien und Self-Voicing beendet sind. Falls ``False``, tut
    er das nicht. Entspricht der Einstellung „wait for voice“.

.. var:: preferences.system_cursor = False

    Falls ``True``, wird die Verwendung des Systemcursors erzwungen und der
    Wert von :var:`config.mouse` sowie :var:`config.mouse_displayable`
    ignoriert. Falls ``False``, geschieht dies nicht. Entspricht der
    Einstellung „system cursor“.

.. var:: preferences.audio_when_minimized = True

    Falls ``False``, werden Audiokanäle gestoppt, wenn das Fenster
    minimiert wird, und fortgesetzt, wenn es wiederhergestellt wird. Falls
    ``True``, hat der Fensterzustand keinen Einfluss auf das Audio.
    Entspricht der Einstellung „audio when minimized“.

.. var:: preferences.audio_when_unfocused = True

    Falls ``False``, werden Audiokanäle gestoppt, wenn das Fenster den
    Tastaturfokus verliert, und fortgesetzt, wenn es ihn zurückerhält.
    Falls ``True``, hat der Tastaturfokus keinen Einfluss auf das Audio.
    Entspricht der Einstellung „audio when unfocused“.

.. var:: preferences.web_cache_preload = False

    Falls ``True``, werden die Spieldateien in den Cache des Webbrowsers
    geladen, sodass das Spiel offline gespielt werden kann. Falls
    ``False``, werden die Spieldateien nicht in den Browser-Cache geladen,
    und zum Spielen ist Internetzugang erforderlich. Entspricht der
    Einstellung „web cache preload“.

.. var:: preferences.voice_after_game_menu = False

    Falls ``True``, läuft die Sprachausgabe weiter, nachdem das Spielmenü
    angezeigt wurde. Falls ``False``, wird die Sprachausgabe beim Öffnen
    des Spielmenüs gestoppt. Entspricht der Einstellung „voice after menu“.

.. var:: preferences.restore_window_position = True

    Falls ``True``, versucht Ren'Py beim Neustart des Spiels, die
    Fensterposition wiederherzustellen. Falls ``False``, wird dies nicht
    versucht. Entspricht der Einstellung „restore window position“.

.. var:: preferences.force_mono = False

    Falls ``True``, mischt Ren'Py Stereo-Audio vor dem Abspielen in Mono
    um. Falls ``False``, wird Stereo-Audio normal abgespielt.

.. var:: preferences.tts_voice = None

    Der Name der Stimme für das Self-Voicing. Falls ``None``, wird die
    Standardstimme verwendet. Entspricht der Einstellung „self voicing
    voice“. Die genau verfügbaren Stimmen variieren je nach Plattform und
    Rechner innerhalb der Plattform. Für einen gegebenen Rechner liefert
    :func:`renpy.get_tts_voices` mögliche Werte.

.. var:: preferences.tts_speed = 1.0

    Die Geschwindigkeit des Self-Voicing. Eine Zahl zwischen ``1.0`` und
    ``3.0``, wobei ``1.0`` am langsamsten und ``3.0`` am schnellsten ist.
    Entspricht der Einstellung „self voicing speed“.


.. _mixer-defaults:

Mixer-Standardwerte (Mixer Defaults)
------------------------------------

Diese Variablen dürfen nur mit der ``default``-Anweisung gesetzt werden.

.. var:: preferences.volume.main = 1.0

    Die Standardlautstärke des Haupt-Mixers (Main Mixer), die zusätzlich zum
    kanalbezogenen Mixer auf alle Kanäle angewendet wird. Sollte eine Zahl
    zwischen ``0.0`` und ``1.0`` sein, wobei ``1.0`` volle Lautstärke ist.

.. var:: preferences.volume.music = 1.0

    Die Standardlautstärke des Musik-Mixers, der für die Kanäle ``music``
    und ``movie`` verwendet wird. Sollte eine Zahl zwischen ``0.0`` und
    ``1.0`` sein, wobei ``1.0`` volle Lautstärke ist.

.. var:: preferences.volume.sfx = 1.0

    Die Standardlautstärke des SFX-Mixers, der für die Kanäle ``sound`` und
    ``audio`` verwendet wird. Sollte eine Zahl zwischen ``0.0`` und ``1.0``
    sein, wobei ``1.0`` volle Lautstärke ist.

.. var:: preferences.volume.voice = 1.0

    Die Standardlautstärke des Voice-Mixers, der für den ``voice``-Kanal
    (und damit für die ``voice``-Anweisung, Auto-Voice usw.) verwendet
    wird. Sollte eine Zahl zwischen ``0.0`` und ``1.0`` sein, wobei
    ``1.0`` volle Lautstärke ist.

Werden Kanäle verwendet, die über :func:`renpy.music.register_channel`
definiert wurden, lässt sich deren Standardlautstärke über die Syntax
``preferences.volume.mixer`` festlegen, wobei ``mixer`` der Name des
Mixers ist.

Dieses Beispiel setzt den Musik-Mixer auf 75 % und den SFX-Mixer auf
50 %::

    default preferences.volume.music = 0.75
    default preferences.volume.sfx = 0.5


Mixer-Funktionen (Mixer Functions)
----------------------------------

Weitere Details zu Mixern findest du unter :ref:`volume`.

.. function:: preferences.set_mixer(mixer, volume)

    Setzt `mixer` auf `volume`.

    `mixer`
        Eine Zeichenkette mit dem Namen des Mixers. Standardmäßig sind die
        Mixer ``"main"``, ``"music"``, ``"sfx"`` und ``"voice"`` (wobei
        ``"main"`` ein spezieller Mixer ist).

    `volume`
        Eine Zahl zwischen ``0.0`` und ``1.0``, wobei ``0.0`` für -40 dB
        (Leistung) und ``1.0`` für 0 dB (Leistung) steht.

.. function:: preferences.get_mixer(mixer)

    Liest die Lautstärke für `mixer` aus. Ist der Mixer stummgeschaltet,
    wird ``0.0`` zurückgegeben. Zurückgegeben wird eine Zahl zwischen
    ``0.0`` und ``1.0``, wobei ``0.0`` für -40 dB (Leistung) und ``1.0``
    für 0 dB (Leistung) steht.

.. function:: preferences.set_mute(mixer, mute)

    Setzt die Stummschaltung für `mixer`. Ist `mute` wahr, wird der Mixer
    stummgeschaltet. Ist `mute` falsch, wird die Lautstärke des Mixers auf
    den Wert vor der Stummschaltung zurückgesetzt.

.. function:: preferences.get_mute(mixer)

    Liest die Stummschaltung für `mixer` aus.
