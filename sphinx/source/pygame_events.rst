=============
pygame-Events
=============

Diese Seite listet die Events auf, die :doc:`renpy.pygame <pygame>`
erzeugt, welche Attribute jedes Event trägt und wie sie sich von den
Events von `pygame-ce <https://pyga.me/docs/ref/event.html>`_
unterscheiden.

Events erreichen ein Spiel über die ``event``-Methode eines
:doc:`benutzerdefinierten Displayables (Creator-Defined Displayable) <cdd>`.
Ren'Py blockiert Event-Typen, die es nicht verwendet, sodass sie niemals
zugestellt werden; die Spalte „Standard“ (Default) unten gibt an, welche
Typen ohne weitere Konfiguration an Displayables gelangen. Um einen
weiteren Typ zu empfangen, füge ihn zu :var:`config.pygame_events` hinzu.

Jedes Event ist eine Instanz von ``pygame.Event`` (auch verfügbar als
``pygame.event.Event``) und kann mit den Konstanten in der Spalte
„Event“ verglichen werden, etwa ``ev.type == pygame.KEYDOWN``. Die
Attribute eines Events stehen auch als Dictionary ``ev.dict`` zur
Verfügung, und ``pygame.event.event_name(ev.type)`` liefert den ersten
Namen in der Spalte „Event“.

Jedes Event besitzt ein Attribut ``timestamp``: den Zeitpunkt, zu dem SDL
das Event in die Queue eingereiht hat, als Float-Wert in Sekunden seit dem
Start von SDL – oder ``0.0`` für ein Event, das das Spiel selbst erzeugt
hat. Es ist nicht Teil von ``ev.dict``.

Das Attribut ``window`` ist das Hauptfenster, wie es
``pygame.display.get_window()`` zurückgibt, sofern SDL das Event diesem
zuordnet – sonst ``None``.

Die Spalte „Event“ nennt zuerst den Ren'Py-Namen jedes Typs, dann weitere
Namen für denselben Typ (etwa die pygame-ce-Namen) und schließlich den von
SDL verwendeten Namen. Positionen und Größen liegen in den Einheiten vor,
in denen SDL sie meldet; Ren'Py liefert die Position des Events in
virtuellen Pixeln separat als ``x``- und ``y``-Argumente der
``event``-Methode.

Die verfügbaren Event-Typen und die Attribute jedes Events stammen aus der
von Ren'Py verwendeten SDL-Version und können sich in Hauptversionen von
Ren'Py ändern.


Anwendungs-Events (Application Events)
--------------------------------------

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``QUIT``
       | (``SDL_EVENT_QUIT``)
- Ja
- Keine
- Keine
- - | ``TERMINATING``
       | ``APP_TERMINATING``
       | (``SDL_EVENT_TERMINATING``)
- Ja
- Keine
- Keine
- - | ``LOWMEMORY``
       | ``APP_LOWMEMORY``
       | (``SDL_EVENT_LOW_MEMORY``)
- Ja
- Keine
- Keine
- - | ``WILLENTERBACKGROUND``
       | ``APP_WILLENTERBACKGROUND``
       | (``SDL_EVENT_WILL_ENTER_BACKGROUND``)
- Ja
- Keine
- Keine
- - | ``DIDENTERBACKGROUND``
       | ``APP_DIDENTERBACKGROUND``
       | (``SDL_EVENT_DID_ENTER_BACKGROUND``)
- Ja
- Keine
- Keine
- - | ``WILLENTERFOREGROUND``
       | ``APP_WILLENTERFOREGROUND``
       | (``SDL_EVENT_WILL_ENTER_FOREGROUND``)
- Ja
- Keine
- Keine
- - | ``DIDENTERFOREGROUND``
       | ``APP_DIDENTERFOREGROUND``
       | (``SDL_EVENT_DID_ENTER_FOREGROUND``)
- Ja
- Keine
- Keine
- - | ``LOCALECHANGED``
       | (``SDL_EVENT_LOCALE_CHANGED``)
- Nein
- Keine
- Keine
- - | ``SYSTEMTHEMECHANGED``
       | (``SDL_EVENT_SYSTEM_THEME_CHANGED``)
- Nein
- Keine
- Nicht in pygame-ce.
- - | ``CLIPBOARDUPDATE``
       | (``SDL_EVENT_CLIPBOARD_UPDATE``)
- Nein
- Keine
- Keine


Anzeige-Events (Display Events)
-------------------------------

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``DISPLAYORIENTATION``
       | (``SDL_EVENT_DISPLAY_ORIENTATION``)
- Nein
- | ``display_index: int``
       | ``data1: int``
       | ``data2: int``
- Nicht in pygame-ce.
- - | ``DISPLAYADDED``
       | (``SDL_EVENT_DISPLAY_ADDED``)
- Nein
- | ``display_index: int``
       | ``data1: int``
       | ``data2: int``
- Nicht in pygame-ce.
- - | ``DISPLAYREMOVED``
       | (``SDL_EVENT_DISPLAY_REMOVED``)
- Nein
- | ``display_index: int``
       | ``data1: int``
       | ``data2: int``
- Nicht in pygame-ce.
- - | ``DISPLAYMOVED``
       | (``SDL_EVENT_DISPLAY_MOVED``)
- Nein
- | ``display_index: int``
       | ``data1: int``
       | ``data2: int``
- Nicht in pygame-ce.
- - | ``DISPLAYDESKTOPMODECHANGED``
       | (``SDL_EVENT_DISPLAY_DESKTOP_MODE_CHANGED``)
- Nein
- | ``display_index: int``
       | ``data1: int``
       | ``data2: int``
- Nicht in pygame-ce.
- - | ``DISPLAYCURRENTMODECHANGED``
       | (``SDL_EVENT_DISPLAY_CURRENT_MODE_CHANGED``)
- Nein
- | ``display_index: int``
       | ``data1: int``
       | ``data2: int``
- Nicht in pygame-ce.
- - | ``DISPLAYCONTENTSCALECHANGED``
       | (``SDL_EVENT_DISPLAY_CONTENT_SCALE_CHANGED``)
- Nein
- | ``display_index: int``
       | ``data1: int``
       | ``data2: int``
- Nicht in pygame-ce.
- - | ``DISPLAYUSABLEBOUNDSCHANGED``
       | (``SDL_EVENT_DISPLAY_USABLE_BOUNDS_CHANGED``)
- Nein
- | ``display_index: int``
       | ``data1: int``
       | ``data2: int``
- Nicht in pygame-ce.

``display_index`` ist die SDL-ID der Anzeige und nicht zwingend ihre
Position in der Liste der Anzeigen.


Fenster-Events (Window Events)
------------------------------

Jedes Fenster-Event besitzt die Felder ``data1: int``, ``data2: int`` und
``window: Window | None``. Die Bedeutung von ``data1`` und ``data2`` hängt
vom Event ab (wie von SDL beschrieben); die Spalte „Felder“ listet
zusätzliche Felder auf.

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``WINDOWSHOWN``
       | (``SDL_EVENT_WINDOW_SHOWN``)
- Ja
- Keine
- Keine
- - | ``WINDOWHIDDEN``
       | (``SDL_EVENT_WINDOW_HIDDEN``)
- Ja
- Keine
- Keine
- - | ``WINDOWEXPOSED``
       | (``SDL_EVENT_WINDOW_EXPOSED``)
- Ja
- Keine
- Keine
- - | ``WINDOWMOVED``
       | (``SDL_EVENT_WINDOW_MOVED``)
- Ja
- | ``x: int``
       | ``y: int``
       | (neue Position des Fensters)
- Keine
- - | ``WINDOWRESIZED``
       | ``WINDOWSIZECHANGED``
       | (``SDL_EVENT_WINDOW_RESIZED``)
- Ja
- | ``x: int``
       | ``y: int``
       | (neue Größe des Fensters)
- ``WINDOWSIZECHANGED`` ist ein pygame-ce-Name. pygame-ce hat zwei Events
       für eine Änderung der Fenstergröße; hier liefern beide Namen
       dasselbe Event.
- - | ``WINDOWPIXELSIZECHANGED``
       | (``SDL_EVENT_WINDOW_PIXEL_SIZE_CHANGED``)
- Ja
- | ``x: int``
       | ``y: int``
       | (neue Größe des Fensters in Pixeln)
- Nicht in pygame-ce. Die Größe in Pixeln kann auf High-DPI-Displays von
       der Größe abweichen, die ``WINDOWRESIZED`` liefert.
- - | ``WINDOWMETALVIEWRESIZED``
       | (``SDL_EVENT_WINDOW_METAL_VIEW_RESIZED``)
- Ja
- Keine
- Nicht in pygame-ce.
- - | ``WINDOWMINIMIZED``
       | (``SDL_EVENT_WINDOW_MINIMIZED``)
- Ja
- Keine
- Keine
- - | ``WINDOWMAXIMIZED``
       | (``SDL_EVENT_WINDOW_MAXIMIZED``)
- Ja
- Keine
- Keine
- - | ``WINDOWRESTORED``
       | (``SDL_EVENT_WINDOW_RESTORED``)
- Ja
- Keine
- Keine
- - | ``WINDOWMOUSEENTER``
       | ``WINDOWENTER``
       | (``SDL_EVENT_WINDOW_MOUSE_ENTER``)
- Ja
- Keine
- ``WINDOWENTER`` ist der pygame-ce-Name.
- - | ``WINDOWMOUSELEAVE``
       | ``WINDOWLEAVE``
       | (``SDL_EVENT_WINDOW_MOUSE_LEAVE``)
- Ja
- Keine
- ``WINDOWLEAVE`` ist der pygame-ce-Name.
- - | ``WINDOWFOCUSGAINED``
       | (``SDL_EVENT_WINDOW_FOCUS_GAINED``)
- Ja
- Keine
- Keine
- - | ``WINDOWFOCUSLOST``
       | (``SDL_EVENT_WINDOW_FOCUS_LOST``)
- Ja
- Keine
- Keine
- - | ``WINDOWCLOSEREQUESTED``
       | ``WINDOWCLOSE``
       | (``SDL_EVENT_WINDOW_CLOSE_REQUESTED``)
- Ja
- Keine
- ``WINDOWCLOSE`` ist der pygame-ce-Name.
- - | ``WINDOWHITTEST``
       | (``SDL_EVENT_WINDOW_HIT_TEST``)
- Ja
- Keine
- Keine
- - | ``WINDOWICCPROFCHANGED``
       | (``SDL_EVENT_WINDOW_ICCPROF_CHANGED``)
- Ja
- Keine
- Keine
- - | ``WINDOWDISPLAYCHANGED``
       | (``SDL_EVENT_WINDOW_DISPLAY_CHANGED``)
- Ja
- ``display_index: int``
- ``display_index`` ist die SDL-ID der Anzeige statt ihrer Position in
       der Liste der Anzeigen. pygame-ce liefert außerdem ``x`` und ``y``.
- - | ``WINDOWDISPLAYSCALECHANGED``
       | (``SDL_EVENT_WINDOW_DISPLAY_SCALE_CHANGED``)
- Ja
- Keine
- Nicht in pygame-ce.
- - | ``WINDOWSAFEAREACHANGED``
       | (``SDL_EVENT_WINDOW_SAFE_AREA_CHANGED``)
- Ja
- Keine
- Nicht in pygame-ce.
- - | ``WINDOWOCCLUDED``
       | (``SDL_EVENT_WINDOW_OCCLUDED``)
- Ja
- Keine
- Nicht in pygame-ce.
- - | ``WINDOWENTERFULLSCREEN``
       | (``SDL_EVENT_WINDOW_ENTER_FULLSCREEN``)
- Ja
- Keine
- Nicht in pygame-ce.
- - | ``WINDOWLEAVEFULLSCREEN``
       | (``SDL_EVENT_WINDOW_LEAVE_FULLSCREEN``)
- Ja
- Keine
- Nicht in pygame-ce.
- - | ``WINDOWDESTROYED``
       | (``SDL_EVENT_WINDOW_DESTROYED``)
- Ja
- Keine
- Nicht in pygame-ce.
- - | ``WINDOWHDRSTATECHANGED``
       | (``SDL_EVENT_WINDOW_HDR_STATE_CHANGED``)
- Ja
- Keine
- Nicht in pygame-ce.

``WINDOWTAKEFOCUS`` aus pygame-ce hat keine Entsprechung in SDL 3 und ist
nicht verfügbar. Die Fenster-Events von pygame-ce besitzen nur die in der
pygame-ce-Dokumentation aufgeführten Felder, nicht ``data1`` und ``data2``.


Tastatur- und Text-Events (Keyboard and Text Events)
----------------------------------------------------

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``KEYDOWN``
       | (``SDL_EVENT_KEY_DOWN``)
- Ja
- | ``key: int``
       | ``mod: int``
       | ``scancode: int``
       | ``unicode: str``
       | ``repeat: bool``
       | ``window: Window | None``
- Solange die Texteingabe aktiv ist, ist ``unicode`` bei Tasten, die
       Text eingeben, leer (dieser kommt stattdessen als ``TEXTINPUT``-Event
       an) und enthält nur bei Steuertasten wie Return und Backspace das
       Zeichen. ``repeat`` gibt es in pygame-ce nicht.
- - | ``KEYUP``
       | (``SDL_EVENT_KEY_UP``)
- Ja
- | ``key: int``
       | ``mod: int``
       | ``scancode: int``
       | ``unicode: str``
       | ``repeat: bool``
       | ``window: Window | None``
- ``unicode`` ist immer leer. ``repeat`` gibt es in pygame-ce nicht.
- - | ``TEXTEDITING``
       | (``SDL_EVENT_TEXT_EDITING``)
- Ja
- | ``text: str``
       | ``start: int``
       | ``length: int``
       | ``window: Window | None``
- ``text`` ist leer, falls SDL keinen gültigen UTF-8-Text liefert.
- - | ``TEXTINPUT``
       | (``SDL_EVENT_TEXT_INPUT``)
- Ja
- | ``text: str``
       | ``window: Window | None``
- ``text`` ist leer, falls SDL keinen gültigen UTF-8-Text liefert.
- - | ``TEXTEDITINGCANDIDATES``
       | (``SDL_EVENT_TEXT_EDITING_CANDIDATES``)
- Ja
- | ``candidates: list[str]``
       | ``selected: int``
       | ``horizontal: bool``
       | ``window_id: int``
       | ``window: Window | None``
- Nicht in pygame-ce.
- - | ``KEYMAPCHANGED``
       | (``SDL_EVENT_KEYMAP_CHANGED``)
- Ja
- Keine
- Keine
- - | ``KEYBOARDADDED``
       | (``SDL_EVENT_KEYBOARD_ADDED``)
- Nein
- ``which: int``
- Nicht in pygame-ce.
- - | ``KEYBOARDREMOVED``
       | (``SDL_EVENT_KEYBOARD_REMOVED``)
- Nein
- ``which: int``
- Nicht in pygame-ce.
- - | ``SCREENKEYBOARDSHOWN``
       | (``SDL_EVENT_SCREEN_KEYBOARD_SHOWN``)
- Nein
- Keine
- Nicht in pygame-ce.
- - | ``SCREENKEYBOARDHIDDEN``
       | (``SDL_EVENT_SCREEN_KEYBOARD_HIDDEN``)
- Nein
- Keine
- Nicht in pygame-ce.


Maus-Events (Mouse Events)
--------------------------

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``MOUSEMOTION``
       | (``SDL_EVENT_MOUSE_MOTION``)
- Ja
- | ``pos: (float, float)``
       | ``rel: (float, float)``
       | ``buttons: (int, int, int)``
       | ``which: int``
       | ``touch: bool``
       | ``window: Window | None``
- ``pos`` und ``rel`` sind Floats. ``which`` gibt es in pygame-ce nicht.
- - | ``MOUSEBUTTONDOWN``
       | (``SDL_EVENT_MOUSE_BUTTON_DOWN``)
- Ja
- | ``button: int``
       | ``pos: (float, float)``
       | ``which: int``
       | ``touch: bool``
       | ``clicks: int``
       | ``window: Window | None``
- ``pos`` besteht aus Floats. ``which`` gibt es in pygame-ce nicht.
       Standardmäßig erzeugt ein Mausrad-Event, das mindestens einen
       vertikalen Scrollschritt abschließt, ein Drücken und Loslassen von
       Taste 4 (hoch) oder 5 (runter) mit ``clicks`` = ``1`` – unabhängig
       von der Anzahl der gescrollten Schritte –, und Maustasten ab Nummer 4
       in SDL werden ab ``6`` nummeriert.
- - | ``MOUSEBUTTONUP``
       | (``SDL_EVENT_MOUSE_BUTTON_UP``)
- Ja
- | ``button: int``
       | ``pos: (float, float)``
       | ``which: int``
       | ``touch: bool``
       | ``clicks: int``
       | ``window: Window | None``
- Wie bei ``MOUSEBUTTONDOWN``.
- - | ``MOUSEWHEEL``
       | (``SDL_EVENT_MOUSE_WHEEL``)
- Ja [#wheel]_
- | ``which: int``
       | ``x: float``
       | ``y: float``
       | ``precise_x: float``
       | ``precise_y: float``
       | ``flipped: bool``
       | ``pos: (float, float)``
       | ``touch: bool``
       | ``window: Window | None``
- ``x`` und ``y`` sind Floats, identisch zu ``precise_x`` und
       ``precise_y``. ``pos`` besteht aus Floats.
- - | ``MOUSEADDED``
       | (``SDL_EVENT_MOUSE_ADDED``)
- Nein
- ``which: int``
- Nicht in pygame-ce.
- - | ``MOUSEREMOVED``
       | (``SDL_EVENT_MOUSE_REMOVED``)
- Nein
- ``which: int``
- Nicht in pygame-ce.

``touch`` ist ``True``, wenn SDL ein Maus-Event aus einer Berührung
synthetisiert hat – wie in pygame-ce.

.. [#wheel] Ren'Py meldet das Mausrad als Drücken und Loslassen der Tasten
   4 und 5; ``MOUSEWHEEL``-Events werden daher erst nach einem Aufruf von
   ``pygame.event.set_mousewheel_buttons(False)`` erzeugt.


Joystick-Events (Joystick Events)
---------------------------------

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``JOYSTICKAXISMOTION``
       | ``JOYAXISMOTION``
       | (``SDL_EVENT_JOYSTICK_AXIS_MOTION``)
- Ja [#joystick]_
- | ``joy: int``
       | ``instance_id: int``
       | ``axis: int``
       | ``value: float``
- ``joy`` entspricht ``instance_id``.
- - | ``JOYSTICKBALLMOTION``
       | ``JOYBALLMOTION``
       | (``SDL_EVENT_JOYSTICK_BALL_MOTION``)
- Ja [#joystick]_
- | ``joy: int``
       | ``instance_id: int``
       | ``ball: int``
       | ``rel: (int, int)``
- ``joy`` entspricht ``instance_id``.
- - | ``JOYSTICKHATMOTION``
       | ``JOYHATMOTION``
       | (``SDL_EVENT_JOYSTICK_HAT_MOTION``)
- Ja [#joystick]_
- | ``joy: int``
       | ``instance_id: int``
       | ``hat: int``
       | ``value: (int, int)``
- ``joy`` entspricht ``instance_id``.
- - | ``JOYSTICKBUTTONDOWN``
       | ``JOYBUTTONDOWN``
       | (``SDL_EVENT_JOYSTICK_BUTTON_DOWN``)
- Ja [#joystick]_
- | ``joy: int``
       | ``instance_id: int``
       | ``button: int``
- ``joy`` entspricht ``instance_id``.
- - | ``JOYSTICKBUTTONUP``
       | ``JOYBUTTONUP``
       | (``SDL_EVENT_JOYSTICK_BUTTON_UP``)
- Ja [#joystick]_
- | ``joy: int``
       | ``instance_id: int``
       | ``button: int``
- ``joy`` entspricht ``instance_id``.
- - | ``JOYSTICKADDED``
       | ``JOYDEVICEADDED``
       | (``SDL_EVENT_JOYSTICK_ADDED``)
- Ja [#joystick]_
- | ``which: int``
       | ``device_index: int``
       | ``instance_id: int``
       | ``guid: str``
- ``device_index`` entspricht ``instance_id`` (was
       ``pygame.joystick.Joystick`` erwartet). ``which`` und
       ``instance_id`` gibt es in pygame-ce nicht.
- - | ``JOYSTICKREMOVED``
       | ``JOYDEVICEREMOVED``
       | (``SDL_EVENT_JOYSTICK_REMOVED``)
- Ja [#joystick]_
- | ``which: int``
       | ``instance_id: int``
- ``which`` gibt es in pygame-ce nicht.
- - | ``JOYSTICKBATTERYUPDATED``
       | (``SDL_EVENT_JOYSTICK_BATTERY_UPDATED``)
- Nein
- | ``which: int``
       | ``instance_id: int``
       | ``state: int``
       | ``percent: int``
- Nicht in pygame-ce.
- - | ``JOYSTICKUPDATECOMPLETE``
       | (``SDL_EVENT_JOYSTICK_UPDATE_COMPLETE``)
- Nein
- Keine
- Nicht in pygame-ce.

Der ``value`` eines Hat-Events ist ein Tupel ``(x, y)``, wobei ``x`` bei
Links-Druck ``-1`` und bei Rechts-Druck ``1`` ist, und ``y`` bei
Oben-Druck ``1`` und bei Unten-Druck ``-1``. In der jeweiligen Mittelstellung
ist der Wert ``0``.

.. [#joystick] Ren'Py konsumiert diese Events selbst, sofern
   :var:`config.pass_joystick_events` nicht ``True`` ist.


Gamepad-Events (Gamepad Events)
-------------------------------

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``GAMEPADAXISMOTION``
       | ``CONTROLLERAXISMOTION``
       | (``SDL_EVENT_GAMEPAD_AXIS_MOTION``)
- Ja [#gamepad]_
- | ``which: int``
       | ``instance_id: int``
       | ``axis: int``
       | ``value: int``
- ``value`` ist der Roh-Integer von ``-32768`` bis ``32767`` wie in
       pygame-ce. ``which`` gibt es in pygame-ce nicht.
- - | ``GAMEPADBUTTONDOWN``
       | ``CONTROLLERBUTTONDOWN``
       | (``SDL_EVENT_GAMEPAD_BUTTON_DOWN``)
- Ja [#gamepad]_
- | ``which: int``
       | ``instance_id: int``
       | ``button: int``
       | ``state: bool``
- ``which`` und ``state`` gibt es in pygame-ce nicht.
- - | ``GAMEPADBUTTONUP``
       | ``CONTROLLERBUTTONUP``
       | (``SDL_EVENT_GAMEPAD_BUTTON_UP``)
- Ja [#gamepad]_
- | ``which: int``
       | ``instance_id: int``
       | ``button: int``
       | ``state: bool``
- ``which`` und ``state`` gibt es in pygame-ce nicht.
- - | ``GAMEPADADDED``
       | ``CONTROLLERDEVICEADDED``
       | (``SDL_EVENT_GAMEPAD_ADDED``)
- Ja [#gamepad]_
- | ``which: int``
       | ``device_index: int``
       | ``instance_id: int``
       | ``guid: str``
- ``device_index`` entspricht ``instance_id`` (was
       ``pygame.controller.Controller`` erwartet). ``which`` und
       ``instance_id`` gibt es in pygame-ce nicht.
- - | ``GAMEPADREMOVED``
       | ``CONTROLLERDEVICEREMOVED``
       | (``SDL_EVENT_GAMEPAD_REMOVED``)
- Ja [#gamepad]_
- | ``which: int``
       | ``instance_id: int``
- ``which`` gibt es in pygame-ce nicht.
- - | ``GAMEPADREMAPPED``
       | ``CONTROLLERDEVICEREMAPPED``
       | (``SDL_EVENT_GAMEPAD_REMAPPED``)
- Nein
- | ``which: int``
       | ``instance_id: int``
- ``which`` gibt es in pygame-ce nicht.
- - | ``GAMEPADTOUCHPADDOWN``
       | (``SDL_EVENT_GAMEPAD_TOUCHPAD_DOWN``)
- Nein
- | ``which: int``
       | ``instance_id: int``
       | ``touch_id: int``
       | ``finger_id: int``
       | ``x: float``
       | ``y: float``
       | ``pressure: float``
- Heißt in pygame-ce ``CONTROLLERTOUCHPADDOWN``. ``which`` gibt es in
       pygame-ce nicht.
- - | ``GAMEPADTOUCHPADMOTION``
       | (``SDL_EVENT_GAMEPAD_TOUCHPAD_MOTION``)
- Nein
- | ``which: int``
       | ``instance_id: int``
       | ``touch_id: int``
       | ``finger_id: int``
       | ``x: float``
       | ``y: float``
       | ``pressure: float``
- Heißt in pygame-ce ``CONTROLLERTOUCHPADMOTION``. ``which`` gibt es in
       pygame-ce nicht.
- - | ``GAMEPADTOUCHPADUP``
       | (``SDL_EVENT_GAMEPAD_TOUCHPAD_UP``)
- Nein
- | ``which: int``
       | ``instance_id: int``
       | ``touch_id: int``
       | ``finger_id: int``
       | ``x: float``
       | ``y: float``
       | ``pressure: float``
- Heißt in pygame-ce ``CONTROLLERTOUCHPADUP``. ``which`` gibt es in
       pygame-ce nicht.
- - | ``GAMEPADSENSORUPDATE``
       | (``SDL_EVENT_GAMEPAD_SENSOR_UPDATE``)
- Nein
- | ``which: int``
       | ``instance_id: int``
       | ``sensor: int``
       | ``data: (float, float, float)``
- Heißt in pygame-ce ``CONTROLLERSENSORUPDATE``, wo es keine Felder hat.
- - | ``GAMEPADUPDATECOMPLETE``
       | (``SDL_EVENT_GAMEPAD_UPDATE_COMPLETE``)
- Nein
- Keine
- Nicht in pygame-ce.
- - | ``GAMEPADSTEAMHANDLEUPDATED``
       | (``SDL_EVENT_GAMEPAD_STEAM_HANDLE_UPDATED``)
- Nein
- Keine
- Nicht in pygame-ce.

.. [#gamepad] Ren'Py konsumiert diese Events selbst, um seine eigene
   Gamepad-Unterstützung zu steuern, sofern
   :var:`config.pass_controller_events` nicht ``True`` ist.


Touch-Events (Touch Events)
---------------------------

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``FINGERDOWN``
       | (``SDL_EVENT_FINGER_DOWN``)
- Nein
- | ``touch_id: int``
       | ``finger_id: int``
       | ``x: float``
       | ``y: float``
       | ``dx: float``
       | ``dy: float``
       | ``pressure: float``
       | ``window: Window | None``
- ``touchId`` und ``fingerId`` sind ebenfalls als ältere Namen für
       ``touch_id`` und ``finger_id`` verfügbar.
- - | ``FINGERUP``
       | (``SDL_EVENT_FINGER_UP``)
- Nein
- Wie bei ``FINGERDOWN``.
- Wie bei ``FINGERDOWN``.
- - | ``FINGERMOTION``
       | (``SDL_EVENT_FINGER_MOTION``)
- Nein
- Wie bei ``FINGERDOWN``.
- Wie bei ``FINGERDOWN``.
- - | ``FINGERCANCELED``
       | (``SDL_EVENT_FINGER_CANCELED``)
- Ja
- Wie bei ``FINGERDOWN``.
- Nicht in pygame-ce.
- - | ``PINCHBEGIN``
       | (``SDL_EVENT_PINCH_BEGIN``)
- Nein
- | ``scale: float``
       | ``window: Window | None``
- Nicht in pygame-ce.
- - | ``PINCHUPDATE``
       | (``SDL_EVENT_PINCH_UPDATE``)
- Nein
- | ``scale: float``
       | ``window: Window | None``
- Nicht in pygame-ce.
- - | ``PINCHEND``
       | (``SDL_EVENT_PINCH_END``)
- Nein
- | ``scale: float``
       | ``window: Window | None``
- Nicht in pygame-ce.

Touch-Positionen sind über das Fenster hinweg von ``0.0`` bis ``1.0``
normalisiert.


Drop-Events (Drop Events)
-------------------------

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``DROPFILE``
       | (``SDL_EVENT_DROP_FILE``)
- Nein
- | ``file: str | None``
       | ``x: float``
       | ``y: float``
       | ``window_id: int``
       | ``window: Window | None``
- ``x``, ``y`` und ``window_id`` gibt es in pygame-ce nicht.
- - | ``DROPTEXT``
       | (``SDL_EVENT_DROP_TEXT``)
- Nein
- | ``text: str | None``
       | ``file: str | None``
       | ``x: float``
       | ``y: float``
       | ``window_id: int``
       | ``window: Window | None``
- ``file`` (identisch zu ``text``), ``x``, ``y`` und ``window_id`` gibt
       es in pygame-ce nicht.
- - | ``DROPBEGIN``
       | (``SDL_EVENT_DROP_BEGIN``)
- Nein
- | ``file: str | None``
       | ``x: float``
       | ``y: float``
       | ``window_id: int``
       | ``window: Window | None``
- pygame-ce liefert nur ``window``.
- - | ``DROPCOMPLETE``
       | (``SDL_EVENT_DROP_COMPLETE``)
- Nein
- | ``file: str | None``
       | ``x: float``
       | ``y: float``
       | ``window_id: int``
       | ``window: Window | None``
- pygame-ce liefert nur ``window``.
- - | ``DROPPOSITION``
       | (``SDL_EVENT_DROP_POSITION``)
- Nein
- | ``file: str | None``
       | ``x: float``
       | ``y: float``
       | ``window_id: int``
       | ``window: Window | None``
- Nicht in pygame-ce.

``file`` ist ``None``, wenn SDL keinen Dateinamen oder Text für das Event
liefert.


Geräte-, Stift-, Kamera- und Sensor-Events (Device, Pen, Camera, and Sensor Events)
-----------------------------------------------------------------------------------

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``AUDIODEVICEADDED``
       | (``SDL_EVENT_AUDIO_DEVICE_ADDED``)
- Nein
- | ``which: int``
       | ``iscapture: bool``
- Keine
- - | ``AUDIODEVICEREMOVED``
       | (``SDL_EVENT_AUDIO_DEVICE_REMOVED``)
- Nein
- | ``which: int``
       | ``iscapture: bool``
- Keine
- - | ``AUDIODEVICEFORMATCHANGED``
       | (``SDL_EVENT_AUDIO_DEVICE_FORMAT_CHANGED``)
- Nein
- | ``which: int``
       | ``iscapture: bool``
- Nicht in pygame-ce.
- - | ``SENSORUPDATE``
       | (``SDL_EVENT_SENSOR_UPDATE``)
- Nein
- | ``which: int``
       | ``instance_id: int``
       | ``data: (float, float, float, float, float, float)``
- Nicht in pygame-ce.
- - | ``PENPROXIMITYIN``
       | (``SDL_EVENT_PEN_PROXIMITY_IN``)
- Nein
- | ``which: int``
       | ``window: Window | None``
- Nicht in pygame-ce.
- - | ``PENPROXIMITYOUT``
       | (``SDL_EVENT_PEN_PROXIMITY_OUT``)
- Nein
- | ``which: int``
       | ``window: Window | None``
- Nicht in pygame-ce.
- - | ``PENDOWN``
       | (``SDL_EVENT_PEN_DOWN``)
- Nein
- | ``which: int``
       | ``window: Window | None``
       | ``pen_state: int``
       | ``x: float``
       | ``y: float``
       | ``eraser: bool``
       | ``down: bool``
- Nicht in pygame-ce.
- - | ``PENUP``
       | (``SDL_EVENT_PEN_UP``)
- Nein
- | ``which: int``
       | ``window: Window | None``
       | ``pen_state: int``
       | ``x: float``
       | ``y: float``
       | ``eraser: bool``
       | ``down: bool``
- Nicht in pygame-ce.
- - | ``PENBUTTONDOWN``
       | (``SDL_EVENT_PEN_BUTTON_DOWN``)
- Nein
- | ``which: int``
       | ``window: Window | None``
       | ``pen_state: int``
       | ``x: float``
       | ``y: float``
       | ``button: int``
       | ``down: bool``
- Nicht in pygame-ce.
- - | ``PENBUTTONUP``
       | (``SDL_EVENT_PEN_BUTTON_UP``)
- Nein
- | ``which: int``
       | ``window: Window | None``
       | ``pen_state: int``
       | ``x: float``
       | ``y: float``
       | ``button: int``
       | ``down: bool``
- Nicht in pygame-ce.
- - | ``PENMOTION``
       | (``SDL_EVENT_PEN_MOTION``)
- Nein
- | ``which: int``
       | ``window: Window | None``
       | ``pen_state: int``
       | ``x: float``
       | ``y: float``
- Nicht in pygame-ce.
- - | ``PENAXIS``
       | (``SDL_EVENT_PEN_AXIS``)
- Nein
- | ``which: int``
       | ``window: Window | None``
       | ``pen_state: int``
       | ``x: float``
       | ``y: float``
       | ``axis: int``
       | ``value: float``
- Nicht in pygame-ce.
- - | ``CAMERADEVICEADDED``
       | (``SDL_EVENT_CAMERA_DEVICE_ADDED``)
- Nein
- ``which: int``
- Nicht in pygame-ce.
- - | ``CAMERADEVICEREMOVED``
       | (``SDL_EVENT_CAMERA_DEVICE_REMOVED``)
- Nein
- ``which: int``
- Nicht in pygame-ce.
- - | ``CAMERADEVICEAPPROVED``
       | (``SDL_EVENT_CAMERA_DEVICE_APPROVED``)
- Nein
- ``which: int``
- Nicht in pygame-ce.
- - | ``CAMERADEVICEDENIED``
       | (``SDL_EVENT_CAMERA_DEVICE_DENIED``)
- Nein
- ``which: int``
- Nicht in pygame-ce.


Render-Events (Render Events)
-----------------------------

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``RENDERTARGETSRESET``
       | ``RENDER_TARGETS_RESET``
       | (``SDL_EVENT_RENDER_TARGETS_RESET``)
- Ja
- Keine
- Keine
- - | ``RENDERDEVICERESET``
       | ``RENDER_DEVICE_RESET``
       | (``SDL_EVENT_RENDER_DEVICE_RESET``)
- Ja
- Keine
- Keine
- - | ``RENDERDEVICELOST``
       | ``RENDER_DEVICE_LOST``
       | (``SDL_EVENT_RENDER_DEVICE_LOST``)
- Nein
- Keine
- Nicht in pygame-ce.


Benutzer- und Ren'Py-Events (User and Ren'Py Events)
----------------------------------------------------

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``USEREVENT``
       | ``USER``
       | (``SDL_EVENT_USER``)
- Ja
- | ``code: int``
       | oder die Attribute eines geposteten Events
- Keine
- - ``TIMEEVENT``
  - Ja
  - Intern in Ren'Py.
  - Nicht in pygame-ce.
- - ``PERIODIC``
  - Ja
  - Intern in Ren'Py.
  - Nicht in pygame-ce.
- - ``REDRAW``
  - Ja
  - Intern in Ren'Py.
  - Nicht in pygame-ce.
- - ``EVENTNAME``
  - Ja
  - Intern in Ren'Py.
  - Nicht in pygame-ce.

Typen ab ``USEREVENT`` aufwärts werden niemals blockiert. Ein mit
``pygame.event.post`` gepostetes Event wird als dasselbe Objekt mit den
Attributen zugestellt, mit denen es erzeugt wurde. ``pygame.event.register``
gibt einen neuen Typ zurück und vergibt den Namen, den ``event_name()``
zurückgibt. Ren'Py registriert ``TIMEEVENT``, ``PERIODIC``, ``REDRAW`` und
``EVENTNAME`` für eigene Zwecke; auf Events, die es mit diesen Typen
postet, sollte man sich daher nicht verlassen.


Markierungen und veraltete Namen (Markers and Obsolete Names)
-------------------------------------------------------------

Diese Namen kennzeichnen niemals ein Event, das ein Spiel empfängt.

.. list-table::
   :class: pygame-events
   :header-rows: 1
   :widths: 30 10 25 35

- - Event
  - Standard
  - Felder
  - Unterschiede zu pygame(-ce)
- - | ``NOEVENT``
       | (``SDL_EVENT_FIRST``)
- k. A.
- Keine
- Der Event-Typ, den ``pygame.event.poll()`` zurückgibt, wenn die Queue
       leer ist.
- - | ``DISPLAYFIRST``
       | ``DISPLAYLAST``
       | ``WINDOWFIRST``
       | ``WINDOWLAST``
- k. A.
- Keine
- Der erste und letzte Display- bzw. Window-Event-Typ. Nicht in pygame-ce.
- - | ``PRIVATE0``
       | ``PRIVATE1``
       | ``PRIVATE2``
       | ``PRIVATE3``
       | ``POLLSENTINEL``
       | ``LAST``
       | ``ENUMPADDING``
- k. A.
- Keine
- Von SDL reserviert. Nicht in pygame-ce. ``pygame.event.set_blocked``
       blockiert ``POLLSENTINEL`` niemals, da SDL es zum Beenden jedes
       Polls benötigt.
- - | ``DISPLAYEVENT``
       | ``WINDOWEVENT``
       | ``SYSWMEVENT``
       | ``DOLLARGESTURE``
       | ``DOLLARRECORD``
       | ``MULTIGESTURE``
- k. A.
- Keine
- SDL-2-Event-Typen, die SDL 3 entfernt hat. Diese Namen existieren,
       damit Code, der sie verwendet, weiterhin lädt, aber kein Event hat
       sie als Typ.
