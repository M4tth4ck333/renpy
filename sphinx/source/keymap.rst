.. _keymap:

Tastenbelegung anpassen (Customizing the Keymap)
================================================

Die Variable :var:`config.keymap` enthält eine Zuordnung von
Event-Namen zu Listen von Keysyms, die diese Events auslösen.

.. note::

    Viele Spieler haben sich an die Standard-Tastenbelegung von
    Ren'Py gewöhnt und erwarten, dass sie von Spiel zu Spiel gleich
    bleibt.

In Ren'Py sind Keysyms Strings, die Maustasten, Joystick-Tasten oder
Tastaturtasten repräsentieren.

Maustasten verwenden Keysyms der Form ``mouseup_#`` oder
``mousedown_#``, wobei ``#`` eine Tastennummer ist. Ren'Py geht von
einer Maus mit fünf Tasten aus: Die Tasten 1, 2 und 3 sind die linke,
mittlere und rechte Maustaste, während die Tasten 4 und 5 durch
Scrollen des Mausrads nach oben bzw. unten erzeugt werden. Zum
Beispiel steht ``"mousedown_1"`` im Allgemeinen für das Drücken der
linken Maustaste, ``"mouseup_1"`` für das Loslassen dieser Taste und
``"mousedown_4"`` für das Drehen des Scrollrads nach oben.

Es gibt zwei Arten von Tastatur-Keysyms. Die erste ist ein String mit
einem Zeichen, das beim Drücken einer Taste erzeugt wird. Das ist
nützlich für Buchstaben- und Zahlentasten. Beispiele sind ``"a"``,
``"A"`` und ``"7"``. Beachte, dass dabei Groß- und Kleinschreibung
beachtet wird: ``"a"`` passt nicht auf ``"A"``. Diese Art von Keysym
ist nur sinnvoll, wenn ein Event Text erzeugt – beim Loslassen der
A-Taste greift beispielsweise ``keyup_a`` nicht, da kein Text erzeugt
wird.

Tastatur-Keysyms können außerdem der symbolische Name der Taste sein.
Das kann jede der ``K_``-Konstanten aus ``pygame.constants`` sein.
Solche Keysyms sehen aus wie ``"K_BACKSPACE"``, ``"K_RETURN"`` und
``"K_TAB"``; eine vollständige Liste findet sich
`hier <http://www.pygame.org/docs/ref/key.html>`_.

Tastatur- und Maus-Keysyms können durch Unterstriche getrennte
Präfixe erhalten:

alt
    Passt, wenn die Alt-Taste gedrückt ist. Keysyms ohne dieses
    Präfix passen, wenn Alt nicht gedrückt ist.
meta
    Passt, wenn die Meta-, Command- oder Windows-Taste gedrückt ist.
    Keysyms ohne dieses Präfix passen, wenn Meta nicht gedrückt ist.
ctrl
    Passt, wenn die Strg-Taste (Ctrl) gedrückt ist. Keysyms ohne dieses
    Präfix passen, wenn Strg nicht gedrückt ist. (Strg ist meist wenig
    nützlich, da es gewöhnlich das Überspringen auslöst.)
osctrl
    Entspricht auf dem Macintosh Alt und sonst Strg.
anymod
    Passt unabhängig vom Zustand von Alt, Meta oder Strg.
shift
    Passt, wenn die Umschalttaste (Shift) gedrückt ist.
noshift
    Passt, wenn die Umschalttaste nicht gedrückt ist.
caps
    Passt, wenn Feststelltaste (Caps Lock) aktiv ist.
nocaps
    Passt, wenn Feststelltaste inaktiv ist.
num
    Passt, wenn Num Lock aktiv ist.
nonum
    Passt, wenn Num Lock inaktiv ist.
repeat
    Passt, wenn die Taste durch Gedrückthalten wiederholt wird. Keysyms
    ohne ``repeat`` oder andere Präfixe passen nicht auf Wiederholungen.
    (Funktioniert nicht mit Maustasten.)
anyrepeat
    Passt sowohl auf erstmalige Tastendrücke als auch auf
    Wiederholungen.
keydown
    Passt, wenn die Taste gerade gedrückt wird (Standard).
keyup
    Passt, wenn die Taste losgelassen wird.

Zum Beispiel passt das Keysym ``"shift_alt_K_F5"`` auf das Drücken
von F5 bei gleichzeitig gedrückter Shift- und Alt-Taste. Das Keysym
``"shift_mouse_1"`` passt auf das Drücken der linken Maustaste bei
gedrückter Shift-Taste.

Um eine Belegung zu ändern, aktualisiere die entsprechende Liste in
:var:`config.keymap`. Der folgende Code fügt die Taste ``t`` zur Liste
der Tasten hinzu, die eine ``say``-Anweisung beenden, und entfernt
die Leertaste aus dieser Liste::

    init python:
        config.keymap['dismiss'].append('K_t')
        config.keymap['dismiss'].remove('K_SPACE')

Die Standard-Keymap liegt in ``renpy/common/00keymap.rpy`` und sieht
ab Version 8.4.0 wie folgt aus::

    config.keymap = dict(

        # Bindings present almost everywhere, unless explicitly
        # disabled.
        rollback = [ 'anyrepeat_K_PAGEUP', 'anyrepeat_KP_PAGEUP', 'K_AC_BACK', 'mousedown_4' ],
        screenshot = [ 'alt_K_s', 'alt_shift_K_s', 'noshift_K_s' ],
        toggle_afm = [ ],
        toggle_fullscreen = [ 'alt_K_RETURN', 'alt_K_KP_ENTER', 'K_F11', 'noshift_K_f' ],
        game_menu = [ 'K_ESCAPE', 'K_MENU', 'K_PAUSE', 'mouseup_3' ],
        hide_windows = [ 'mouseup_2', 'noshift_K_h' ],
        launch_editor = [ 'shift_K_e' ],
        dump_styles = [ ],
        reload_game = [ 'alt_K_r', 'shift_K_r' ],
        inspector = [ 'alt_noshift_K_i', 'shift_K_i' ],
        full_inspector = [ 'alt_shift_K_i' ],
        developer = [ 'alt_K_d', 'shift_K_d', ],
        quit = [ ],
        iconify = [ ],
        help = [ 'K_F1', 'meta_shift_/' ],
        choose_renderer = ['alt_K_g', 'shift_K_g' ],
        progress_screen = [ 'alt_shift_K_p', 'meta_shift_K_p', 'K_F2' ],
        bubble_editor = [ 'alt_K_b', 'shift_K_b' ],

        # Accessibility.
        accessibility = [ 'shift_K_a' ],
        self_voicing = [ 'alt_K_v', 'K_v' ],
        clipboard_voicing = [ 'alt_shift_K_c', 'shift_K_c' ],
        debug_voicing = [ 'alt_shift_K_v', 'meta_shift_K_v' ],
        extra_voicing = [ '?' ],

        # Say.
        rollforward = [ 'anyrepeat_K_PAGEDOWN', 'anyrepeat_KP_PAGEDOWN', 'mousedown_5', ],
        dismiss = [ 'K_RETURN', 'K_SPACE', 'K_KP_ENTER', 'K_SELECT', 'mouseup_1' ],
        dismiss_unfocused = [ ],

        # Pause.
        dismiss_hard_pause = [ ],

        # Focus.
        focus_left = [ 'anyrepeat_K_LEFT', 'anyrepeat_KP_LEFT' ],
        focus_right = [ 'anyrepeat_K_RIGHT', 'anyrepeat_KP_RIGHT' ],
        focus_up = [ 'anyrepeat_K_UP', 'anyrepeat_KP_UP' ],
        focus_down = [ 'anyrepeat_K_DOWN', 'anyrepeat_KP_DOWN' ],

        # Button.
        button_ignore = [ 'mousedown_1' ],
        button_select = [ 'K_RETURN', 'K_KP_ENTER', 'K_SELECT', 'mouseup_1',  ],
        button_alternate = [ 'mouseup_3' ],
        button_alternate_ignore = [ 'mousedown_3' ],

        # Input.
        input_backspace = [ 'anyrepeat_K_BACKSPACE' ],
        input_enter = [ 'K_RETURN', 'K_KP_ENTER' ],
        input_next_line = [ 'shift_K_RETURN', 'shift_K_KP_ENTER' ],
        input_left = [ 'anyrepeat_K_LEFT', 'anyrepeat_KP_LEFT' ],
        input_right = [ 'anyrepeat_K_RIGHT', 'anyrepeat_KP_RIGHT' ],
        input_up = [ 'anyrepeat_K_UP', 'anyrepeat_KP_UP' ],
        input_down = [ 'anyrepeat_K_DOWN', 'anyrepeat_KP_DOWN' ],
        input_delete = [ 'K_DELETE', 'KP_DELETE' ],
        input_home = [ 'K_HOME', 'KP_HOME', 'meta_K_LEFT' ],
        input_end = [ 'K_END', 'KP_END', 'meta_K_RIGHT' ],
        input_copy = [ 'ctrl_noshift_K_INSERT', 'ctrl_noshift_K_c', 'meta_noshift_K_c' ],
        input_paste = [ 'shift_K_INSERT', 'ctrl_noshift_K_v', 'meta_noshift_K_v' ],
        input_jump_word_left = [ 'osctrl_K_LEFT', 'osctrl_KP_LEFT' ],
        input_jump_word_right = [ 'osctrl_K_RIGHT', 'osctrl_KP_RIGHT' ],
        input_delete_word = [ 'osctrl_K_BACKSPACE' ],
        input_delete_full = [ 'meta_K_BACKSPACE' ],

        # Viewport.
        viewport_leftarrow = [ 'anyrepeat_K_LEFT', 'anyrepeat_KP_LEFT' ],
        viewport_rightarrow = [ 'anyrepeat_K_RIGHT', 'anyrepeat_KP_RIGHT' ],
        viewport_uparrow = [ 'anyrepeat_K_UP', 'anyrepeat_KP_UP' ],
        viewport_downarrow = [ 'anyrepeat_K_DOWN', 'anyrepeat_KP_DOWN' ],
        viewport_wheelup = [ 'mousedown_4' ],
        viewport_wheeldown = [ 'mousedown_5' ],
        viewport_drag_start = [ 'mousedown_1' ],
        viewport_drag_end = [ 'mouseup_1' ],
        viewport_pageup = [ 'anyrepeat_K_PAGEUP', 'anyrepeat_KP_PAGEUP'],
        viewport_pagedown = [ 'anyrepeat_K_PAGEDOWN', 'anyrepeat_KP_PAGEDOWN' ],

        # These keys control skipping.
        skip = [ 'anymod_K_LCTRL', 'anymod_K_RCTRL' ],
        stop_skipping = [ ],
        toggle_skip = [ 'K_TAB' ],
        fast_skip = [ '>', 'shift_K_PERIOD' ],

        # Bar.
        bar_activate = [ 'mousedown_1', 'K_RETURN', 'K_KP_ENTER', 'K_SELECT' ],
        bar_deactivate = [ 'mouseup_1', 'K_RETURN', 'K_KP_ENTER', 'K_SELECT' ],
        bar_left = [ 'anyrepeat_K_LEFT', 'anyrepeat_KP_LEFT' ],
        bar_right = [ 'anyrepeat_K_RIGHT', 'anyrepeat_KP_RIGHT' ],
        bar_up = [ 'anyrepeat_K_UP', 'anyrepeat_KP_UP' ],
        bar_down = [ 'anyrepeat_K_DOWN', 'anyrepeat_KP_DOWN' ],

        # Delete a save.
        save_delete = [ 'K_DELETE', 'KP_DELETE' ],

        # Save/load screen pagination.
        save_page_prev = ['mousedown_4'],
        save_page_next = ['mousedown_5'],

        # Draggable.
        drag_activate = [ 'mousedown_1' ],
        drag_deactivate = [ 'mouseup_1' ],

        # Debug console.
        console = [ 'shift_K_o', 'alt_shift_K_o' ],
        console_exit = [ 'K_ESCAPE', 'K_MENU', 'K_PAUSE', 'mouseup_3' ],
        console_older = [ 'anyrepeat_K_UP', 'anyrepeat_KP_UP' ],
        console_newer = [ 'anyrepeat_K_DOWN', 'anyrepeat_KP_DOWN' ],

        # Director
        director = [ 'noshift_K_d' ],

        # Ignored (kept for backwards compatibility).
        toggle_music = [ ],
        viewport_up = [ ],
        viewport_down = [ ],

        # Profile commands.
        performance = [ 'K_F3' ],
        image_load_log = [ 'K_F4' ],
        profile_once = [ 'K_F8' ],
        memory_profile = [ 'K_F7' ],
    )

Gamepad-Belegungen funktionieren etwas anders: Sie ordnen ein
Gamepad-Event einem oder mehreren Ren'Py-Event-Namen zu. Die
Standardbelegung lautet::

    config.pad_bindings = {
        "pad_leftshoulder_press" : [ "rollback", ],
        "pad_lefttrigger_pos" : [ "rollback", ],
        "pad_back_press" : [ "rollback", ],

        "repeat_pad_leftshoulder_press" : [ "rollback", ],
        "repeat_pad_lefttrigger_pos" : [ "rollback", ],
        "repeat_pad_back_press" : [ "rollback", ],

        "pad_guide_press" : [ "game_menu", ],
        "pad_start_press" : [ "game_menu", ],

        "pad_y_press" : [ "hide_windows", ],
        "pad_x_press" : [ "button_alternate" ],

        "pad_rightshoulder_press" : [ "rollforward", ],
        "repeat_pad_rightshoulder_press" : [ "rollforward", ],

        "pad_righttrigger_pos" : [ "dismiss", "button_select", "bar_activate", "bar_deactivate" ],
        "pad_a_press" : [ "dismiss", "button_select", "bar_activate", "bar_deactivate"],
        "pad_b_press" : [ "game_menu" ],

        "pad_dpleft_press" : [ "focus_left", "bar_left", "viewport_leftarrow" ],
        "pad_leftx_neg" : [ "focus_left", "bar_left", "viewport_leftarrow" ],
        "pad_rightx_neg" : [ "focus_left", "bar_left", "viewport_leftarrow" ],

        "pad_dpright_press" : [ "focus_right", "bar_right", "viewport_rightarrow" ],
        "pad_leftx_pos" : [ "focus_right", "bar_right", "viewport_rightarrow" ],
        "pad_rightx_pos" : [ "focus_right", "bar_right", "viewport_rightarrow" ],

        "pad_dpup_press" : [ "focus_up", "bar_up", "viewport_uparrow" ],
        "pad_lefty_neg" : [ "focus_up", "bar_up", "viewport_uparrow" ],
        "pad_righty_neg" : [ "focus_up", "bar_up", "viewport_uparrow" ],

        "pad_dpdown_press" : [ "focus_down", "bar_down", "viewport_downarrow" ],
        "pad_lefty_pos" : [ "focus_down", "bar_down", "viewport_downarrow" ],
        "pad_righty_pos" : [ "focus_down", "bar_down", "viewport_downarrow" ],

        "repeat_pad_dpleft_press" : [ "focus_left", "bar_left", "viewport_leftarrow" ],
        "repeat_pad_leftx_neg" : [ "focus_left", "bar_left", "viewport_leftarrow" ],
        "repeat_pad_rightx_neg" : [ "focus_left", "bar_left", "viewport_leftarrow" ],

        "repeat_pad_dpright_press" : [ "focus_right", "bar_right", "viewport_rightarrow" ],
        "repeat_pad_leftx_pos" : [ "focus_right", "bar_right", "viewport_rightarrow" ],
        "repeat_pad_rightx_pos" : [ "focus_right", "bar_right", "viewport_rightarrow" ],

        "repeat_pad_dpup_press" : [ "focus_up", "bar_up", "viewport_uparrow" ],
        "repeat_pad_lefty_neg" : [ "focus_up", "bar_up", "viewport_uparrow" ],
        "repeat_pad_righty_neg" : [ "focus_up", "bar_up", "viewport_uparrow" ],

        "repeat_pad_dpdown_press" : [ "focus_down", "bar_down", "viewport_downarrow" ],
        "repeat_pad_lefty_pos" : [ "focus_down", "bar_down", "viewport_downarrow" ],
        "repeat_pad_righty_pos" : [ "focus_down", "bar_down", "viewport_downarrow" ],
    }

Gamepad-Tasten haben Event-Namen der Form ``pad_*button*_press``
oder ``pad_*button*_release``. Analoge Achsen-Events haben die Form
``pad_*axis*_pos``, ``pad_*axis*_neg`` oder ``pad_*axis*_zero``. Wird
eine Eingabe gehalten, entsteht eine zweite Belegung mit dem Präfix
``repeat_``.

Gamepads, die ohne besondere Initialisierung nicht funktionieren, sind
standardmäßig deaktiviert – darunter der Nintendo Switch Pro
Controller, der unter dem PC eine spezielle Initialisierung benötigt.
Diese Blockliste wird über :var:`config.controller_blocklist`
gesteuert.

.. include:: inc/keymap
