======================
Inkompatible Änderungen
======================

Dies ist eine Liste von Änderungen, die unter Umständen Anpassungen an
Skripten oder deiner Entwicklungsumgebung erfordern. Alle übrigen
Änderungen sollen bestehende Skripte nicht beeinträchtigen.

Beachte, dass das Setzen von :var:`config.script_version` viele dieser
Änderungen rückgängig macht – allerdings auf Kosten des Zugriffs auf
neuere Funktionen.

Inkompatible Änderungen an der GUI sind unter :ref:`gui-changes`
dokumentiert, da solche Änderungen erst beim Neugenerieren der GUI
greifen.

Bevorstehende Veraltungen (Upcoming Deprecations)
------------------------------------------------

Die Möglichkeit, ``zsync``-Updates zu erstellen, wird mit der
Veröffentlichung von Ren'Py 8.7 entfernt.

Die Module ``future``, ``six`` und ``renpy.six`` sind veraltet und
sollten in neuen Spielen nicht mehr verwendet werden. Teile dieser
Module können in zukünftigen Ren'Py-Versionen entfernt werden.

Das undokumentierte Modul ``renpy.tfd`` soll Mitte 2027 entfernt
werden.


.. _incompatible-8.6.3:

8.6.3
-----

**Update-Signaturen** Beim Erstellen von Updates schreibt Ren'Py
zusätzlich ``updates.mldsa``, signiert mit ``update_mldsa.pem`` –
einem neuen Schlüssel, den der Launcher beim ersten Erstellen von
Updates im Basisverzeichnis des Projekts anlegt. Ein Build über die
Kommandozeile, der Updates erstellt oder den öffentlichen Schlüssel
in das Spiel einbindet, schlägt fehl, wenn ``update_mldsa.pem`` fehlt.
Lade ``updates.mldsa`` zusammen mit ``updates.json`` hoch und sichere
``update_mldsa.pem`` zusammen mit ``update.pem``. Ein von 8.6.3 mit
gesetztem :var:`build.include_update` erstelltes Spiel enthält einen
ML-DSA-Public-Key (``update/key_mldsa.pem``) – außer bei
Mac-Apps –, ebenso wie ein Downloader-Spiel mit
``public_key_mldsa.pem``. Solche Spiele prüfen Updates ausschließlich
mit ML-DSA; ein Update ohne gültige ``updates.mldsa`` oder mit einem
anderen ``update_mldsa.pem`` wird abgelehnt. Spiele ohne
ML-DSA-Public-Key prüfen Updates weiterhin mit ECDSA. Der Updater
sucht zuerst im ``update``-Verzeichnis des installierten Spiels nach
Schlüsseln, dann nach ``public_key_mldsa.pem`` oder
``public_key.pem`` eines Downloaders und schließlich im
``update``-Verzeichnis des aktuell laufenden Spiels; der erste Fundort
eines Schlüssels entscheidet. Ein aktualisierter Downloader, dessen
installiertes Spiel noch nur ``update/key.pem`` besitzt, nutzt also
weiterhin ECDSA, bis dieses Spiel aktualisiert wird. Siehe
:doc:`updater`.

Ren'Py 8.6.2 und älter wissen nicht, dass ``update_mldsa.pem`` privat
ist; beim Erstellen eines Projekts mit dieser Datei wird sie von
diesen Versionen mitverpackt, sofern sie nicht ausgeschlossen wird.
Ältere Versionen nutzen das erste passende Muster, daher muss der
Ausschluss vor jedem passenden ``build.classify``-Aufruf stehen (wie
etwa ``build.classify("*.pem", "all")``)::

    init python:
        build.classify("update_mldsa.pem", None)

**Speichernamen** :func:`FileSaveName` entfernt Interpolationen in
eckigen Klammern aus dem zurückgegebenen Speichernamen, sodass
eingeklammerter Text nicht angezeigt wird. Spiele, die sich darauf
verlassen, dass ein Speichername wie ``"Chapter [chapter]"`` bei der
Anzeige interpoliert wird, sollten den Namen vor dem Speichern
interpolieren oder ``FileSaveName(slot, brackets=True)`` in einem
Text-Displayable ohne ``substitute False`` anzeigen.


.. _incompatible-8.6.2:

8.6.2
-----

**Weichzeichnung (Blur) und Fenstergröße** Die Transform-Eigenschaft
:tpref:`blur` wird in virtuellen Pixeln gemessen, sodass ihre Stärke
bei Größenänderungen des Fensters relativ zum Spiel erhalten bleibt.
Zuvor wurde sie in drawable Pixeln gemessen, wodurch ein Blur in einem
kleineren Fenster stärker und in einem größeren schwächer wirkte.
Spiele mit Kompatibilität zu Ren'Py 8.5 oder älter behalten das alte
Verhalten. Zum expliziten Wiederherstellen::

    define config.blur_virtual_pixels = False

**Ignorieren von Init-Exceptions** Der Exception-Screen bietet bei
einer Exception während der Init-Phase keinen „Ignore“-Button mehr,
da das Ignorieren das Spiel teilinitialisiert zurücklässt und oft zu
Folgefehlern führt. Zum Wiederherstellen des Buttons::

    define config.init_exception_ignore = True

**Beenden nach Tests** Der Befehl ``test`` beendet das Spiel nach
Abschluss der Tests, statt es geöffnet zu lassen. Spiele, die darauf
angewiesen sind, dass das Spiel nach einem Testlauf offen bleibt (etwa
um aus dem erreichten Zustand weiterzuspielen), sollten die Tests mit
``--persist`` ausführen oder Folgendes nutzen::

    define config.persist_after_tests = True


.. _incompatible-8.6.0:

8.6.0
-----

**Ebenen von Dialog- und Choice-Screens** :var:`config.say_layer`,
:var:`config.choice_layer` und :var:`config.nvl_choice_layer` stehen
nun standardmäßig auf ``None``, sodass die ``layer``-Eigenschaft des
Screens Vorrang hat. Screens ohne deklarierte Ebene nutzen weiterhin
``"screens"``. Spiele mit Kompatibilität zu Ren'Py 8.5 oder älter
behalten die alten Standardwerte. Zum expliziten Wiederherstellen::

    define config.say_layer = "screens"
    define config.choice_layer = "screens"
    define config.nvl_choice_layer = "screens"

**Shader-GLSL-Version** Shader-Teile können nun in GLSL ES 3.00
geschrieben werden, und :var:`config.glsl_version` steht nun
standardmäßig auf ``300``. Spiele mit Kompatibilität zu Ren'Py 8.5
oder älter behalten den alten Standardwert ``100``. Ein Shader-Teil,
der bei :func:`renpy.register_shader` oder
:func:`renpy.register_textshader` kein ``glsl`` übergibt, aber Syntax
nutzt, die nur in GLSL ES 1.00 existiert (``attribute``, ``varying``,
``gl_FragColor``, ``gl_FragData``, ``texture2D`` und ähnliche
Funktionen), wird als GLSL ES 1.00 behandelt und in ``log.txt``
vermerkt. Teile, die nur in beiden Versionen gemeinsame Syntax nutzen
(etwa ein Vertex-Shader nur mit Uniforms), werden nun als GLSL ES 3.00
behandelt. Ist ein solcher Teil betroffen, übergib ``glsl=100`` beim
Registrieren oder stelle den alten Standardwert wieder her mit::

    define config.glsl_version = 100

Ist :var:`config.glsl_version` umgekehrt auf ``100`` gesetzt, löst
ein Teil ohne ``glsl`` mit GLSL-ES-3.00-Funktionen eine Exception aus.

**Version bei renpy.get_sdl_dll** Ren'Py nutzt nun SDL3, und
:func:`renpy.get_sdl_dll` akzeptiert jetzt ein ``version``-Argument,
das auf ``3`` gesetzt werden sollte, um die SDL3-Bibliothek zu
erhalten. Aufrufe ohne ``version`` geben ``None`` zurück, da SDL2
nicht vorhanden ist.

**Eingabemethoden-Kandidaten (IME)** Unter Windows zeichnet Ren'Py
die Kandidatenliste der Eingabemethode (IME) nun selbst, statt das
Kandidatenfenster des Betriebssystems zu nutzen. Da SDL
Kandidaten-Events derzeit nur unter Windows liefert, nutzen andere
Plattformen weiterhin ihre nativen Fenster. Spiele mit angepasster
Texteingabe sollten ggf. den neuen Screen ``_ime_candidates`` neu
stylen (siehe :ref:`input-methods`).

**Später Audio-Scan** Ren'Py definiert automatische Audiodateien nun
auf einem späten Init-Level statt bei ``init 0``. Um zum vorherigen
Verhalten zurückzukehren, füge hinzu::

    define -1 config.late_audio_scan = False

**Audio- und Bildverzeichnisse** Die Verzeichnisse in
:var:`config.audio_directories` und :var:`config.image_directories`
werden beim Laden einer Datei nach Namen nun nach den Verzeichnissen
in :var:`config.special_directory_map` durchsucht. Zuvor gefundene
Dateien werden weiterhin unter denselben Pfaden gefunden, sofern
:var:`_preferences.resource_path_translations` keines der
hinzugefügten Verzeichnisse umleitet. Spiele, die diese Variablen
setzen, finden unter Umständen auch vorher fehlende Dateien, was das
Ergebnis von :func:`renpy.loadable` oder der ``auto``-Eigenschaft
einer Imagemap verändern kann. Spiele mit Kompatibilität zu Ren'Py 8.5
oder älter behalten das alte Verhalten. Zum Zurücksetzen::

    define config.add_to_special_directories = False

**voice-Anweisung und Übersetzungs-IDs** Standardmäßig trägt die
``voice``-Anweisung nicht mehr zu Übersetzungs-IDs bei. Das
Hinzufügen oder Entfernen von ``voice``-Anweisungen ändert die
Translations-ID also nicht mehr. Hatte dein Spiel sowohl
``voice``-Anweisungen als auch Übersetzungen, können sich die IDs
geändert haben. Zum Zurücksetzen::

    define config.tlid_only_considers_say = False

**Live2D-Posen** Live2D-Modelle mit Pose-Datei nutzen diese nun und
zeigen aus jeder Gruppe alternativer Teile nur eines an. Modelle mit
Pose-Datei, die ohne ausblendende Motion gezeigt wurden, sehen anders
aus; Motions, die zwischen Alternativen wechseln, blenden weich
über. Spiele mit Kompatibilität zu Ren'Py 8.5 oder älter behalten
das alte Verhalten. Zum Zurücksetzen::

    define config.live2d_pose = False

**Live2D-Bézier-Kurven** Ren'Py nutzt bei Live2D nun die
Cardano-Interpretation von Bézier-Kurven im Einklang mit dem
Live2D-SDK, was das Verhalten einiger Motions verändern kann. Spiele
mit Kompatibilität zu Ren'Py 8.5 oder älter behalten das alte
Verhalten. Zum Zurücksetzen::

    define config.live2d_old_beziers = True

**Live2D-Physik** Live2D-Modelle mit Physik-Datei nutzen diese nun,
sodass Teile wie Haare oder Kleidung auf Motions reagieren. Da die
Parameter durch die Simulation berechnet werden, können Motions, die
diese Parameter selbst animieren (z. B. mit eingebackener Physik),
diese Animation verlieren. Spiele mit Kompatibilität zu Ren'Py 8.5
oder älter behalten das alte Verhalten. Zum standardmäßigen
Zurücksetzen::

    define config.live2d_physics = False

Das Argument ``physics`` von :func:`Live2D` hat für ein einzelnes
Modell Vorrang davor.

.. _incompatible-8.5.3:

8.5.3
-----

**Live2D** Ren'Py unterstützt und erfordert nun Live2D 5.3. Du musst
Live2D ggf. aktualisieren, um es weiterhin zu nutzen.


.. _incompatible-8.5.0:

8.5.0
-----

**Maximum kann Größe erhöhen** Die Style-Eigenschaften
:propref:`xmaximum` und :propref:`ymaximum` können eine Größe
anfordern, die über das Angebot des Containers hinausgeht, sodass
Displayables größer als in früheren Versionen werden können. Zum
Zurücksetzen::

    define config.maximum_embiggens = False

**Spracherkennung** Ren'Py bevorzugt nun den Sprachnamen (``"en"``)
gegenüber dem Regionsnamen (``"us"``), falls beide gültige Sprachen
sind. Die Kombination (``"en_us"``) wird beiden vorgezogen.

**pygame_sdl2** Das Modul ``pygame_sdl2`` wird nicht mehr mit Ren'Py
ausgeliefert und wurde durch das kompatible Paket ``renpy.pygame``
ersetzt (zur Kompatibilität als ``pygame`` und ``pygame_sdl2``
aliast).

Vor dieser Version wurde ``pygame_sdl2`` in den ``store``-Namensraum
importiert. Dieser Import wurde entfernt; bei Bedarf lässt er sich
wiederherstellen mit::

    init python:
        import renpy.pygame as pygame_sdl2

**Bildverzeichnisse** Die Variable ``config.images_directory`` wurde
durch :var:`config.image_directories` (eine Liste von Verzeichnissen)
abgelöst. Skripte sollten migriert werden, zum Beispiel von::

    define config.images_directory = "myimages"

auf::

    define config.image_directories = [ "myimages" ]

**Zoom und Z-Achse** In Ren'Py 8.4 gilt die Transform-Eigenschaft
:tpref:`zoom` auch für die Z-Achse (zusätzlich zu X und Y). Das kann
in älteren Spielen zu veränderten Ergebnissen führen. Zum
Zurücksetzen::

    define config.zoom_zaxis = False


.. _incompatible-8.4.1:

8.4.1
-----

**Constant-Power-Audio-Panning** Die in 8.1.0 eingeführte Änderung
auf Constant-Power-Audio-Panning lässt sich nun rückgängig machen::

    define config.adjust_audio_amplitude = 1.0 / 0.7071067811865476


.. _incompatible-8.4.0:

8.4.0
-----


**Automatisches Oversampling** Ist Ren'Py stark genug skaliert, kann
es nach höher aufgelösten Bilddateien suchen und diese laden (siehe
:ref:`Dokumentation <automatic-oversampling>`). Deaktivieren lässt
es sich mit::

    define config.automatic_oversampling = None

Da dies für ältere Spiele nützlich sein kann und selten Probleme
verursacht, bleibt es bei älteren Spielen aktiviert.

**show expression** Die ``show expression``-Anweisung wurde so
geändert, dass::

    show expression "bg washington"

exakt äquivalent zu::

    show bg washington

ist. Zuvor diente der Ausdruck selbst als Tag; ist der Ausdruck kein
String, wird ein eindeutiger Tag erzeugt. Rückgängig machen lässt sich
das mit::

    define config.old_show_expression = True

**LayeredImage** Die Eigenschaften ``variant`` und ``prefix`` lesen
nicht in Anführungszeichen gesetzte Namen nun als unquoted String
statt als Variable zur Init-Zeit. Falls nötig, lässt sich dies mit::

    variant f"{old_expression}"

umgehen. Außerdem wird die Benennung einer Gruppe als ``"multiple"``
nicht mehr unterstützt.

**Creator-definierte Anweisungen und config.label_callbacks**
Creator-definierte Anweisungen rufen beim Definieren eines Labels nun
:var:`config.label_callbacks` auf. Zum Zurücksetzen::

    define config.cds_label_callbacks = False

**Mesh-Padding** Das Verhalten von :tpref:`mesh_pad` bei linkem oder
oberem Padding wurde geändert: Zuvor wurde das Kind um den
Padding-Wert verschoben; nun bleibt es an Ort und Stelle und das
Padding wird links und oben hinzugefügt.

**Kleine GUI-Viewport-Größe**
Zwar nicht strikt inkompatibel, aber für Spiele mit Standard-GUI
empfehlen wir::

    style game_menu_viewport:
        variant "small"
        xsize 1305

So erhalten Menüs auf Smartphones und Fernsehern eine Scrollbar.
``1305`` passt für ein 1920 Pixel breites Spiel (bei 1280 px:
``870``, bei 3840 px: ``2010``; allgemein ``0.68 * Breite``,
abgerundet).

**Shader-Reihenfolge**
In früheren Ren'Py-Versionen war die Reihenfolge von Shader-Teilen
mit gleicher Priorität undefiniert. Nun wird nach Shader-Namen
sortiert – verlässlich, aber ggf. anders als auf einzelnen Systemen
beobachtet.

**Python-Modulpfade**
Beim Laden eines Python-Moduls aus ``game/`` steht ``__file__`` nun
auf dem relativen Pfad des Moduls (passend für
:func:`renpy.open_file`). Zuvor war es teils der absolute und teils
der relative Pfad.

.. _incompatible-8.3.4:
.. _incompatible-7.8.4:

8.3.4 / 7.8.4
-------------

**Überblenden unterschiedlich großer Displayables (Teil 2)** Bei
``ImageDissolve`` oder ``AlphaDissolve`` zwischen unterschiedlich
großen Displayables erhält das Ergebnis auf jeder Achse die Größe des
größten Displayables. Zum Zurücksetzen auf das Verhalten vor 8.1.2
(kleinste Größe je Achse)::

    define config.dissolve_shrinks = True

**Entfernung des ATL-Events „update“** Frühere Ren'Py-Versionen
konnten bei größeren Screen-Änderungen (etwa beim Sprachwechsel) ein
``update``-Event an ATL in Screens senden. Da es unzuverlässig war,
wurde es entfernt.


.. _incompatible-8.3.0:
.. _incompatible-7.8.0:

8.3.0 / 7.8.0
-------------

**box_reverse und box_align** Die Eigenschaft :propref:`box_reverse`
passt die Box-Ausrichtung nicht mehr an. Setze
:propref:`box_align` auf ``1.0`` oder nutze::

    define config.box_reverse_align = True

um das Verhalten aus 8.2 zu erhalten.

**Beibehaltene Sprechblasen** werden nun automatisch geleert, wenn
andere ``say``-, ``menu``- oder ``call screen``-Anweisungen
aufgerufen werden (gesteuert über
:var:`bubble.clear_retain_statements`). Zum Deaktivieren::

    define bubble.clear_retain_statements = [ ]

**Wie ATL das Kind aus Parametern setzt** Die Regeln, wie und wann
ATL-Transforms ihr Kind anhand von Parametern und Argumenten setzen,
wurden leicht geändert:

- Der Parameter ``old_widget`` über ein Positionsargument setzt das
  Kind nicht mehr (das war eine undokumentierte Fehlverwendung von
  :ref:`atl-transitions`). ::

    transform t(old_widget):
        ...

    t("eileen") # hat das Kind "eileen" nicht mehr gesetzt

- Ein Schlüsselwortargument ``child`` an einen Transform mit
  ``child``-Parameter setzt nun das Kind – genau wie bei Transforms
  ohne ``child``-Parameter oder per Positionsargument. ::

    transform t1(child):
        ...

    transform t2(delay=1.0):
        ...

    t1(child="eileen happy") # setzt nun das Kind, zuvor nicht
    t2(child="eileen happy") # setzt das Kind wie zuvor
    t1("eileen happy")       # setzt das Kind wie zuvor

**Character-Callbacks** akzeptieren nun viele zusätzliche Argumente
(siehe :doc:`character_callbacks`). Callbacks, die unbekannte
Schlüsselwortargumente ignorieren, benötigen keine Anpassung.

**window-Anweisung** ``window show`` und ``window hide`` deaktivieren
das Flag ``window auto`` nicht mehr. Nutze stattdessen
``window auto False`` oder::

    define config.window_functions_set_auto = True

Folgt ``window show`` auf ``window hide``, sucht Ren'Py vorwärts
nach der nächsten ``say``-Anweisung für den Fenstertyp (zuvor
rückwärts). Zum Zurücksetzen::

    define config.window_next = False

.. _munge-8.3.0:

**String-Munging** Das Munging von Namen, die mit ``__`` beginnen
(ohne zweites ``__``), findet nun auch in Strings statt::

    $ __foo = 1
    "Add one and __foo and you get [1 + __foo]."

wird zu::

    $ _m1_script__foo = 1
    "Add one and _m1_script__foo and you get [1 + _m1_script__foo]."

Zum Deaktivieren in ``01nomunge.rpy`` im Spielverzeichnis::

    define config.munge_in_strings = False

**Zuschneiden außerhalb der Grenzen eines Displayables** Werte für
:func:`Crop`, :tpref:`crop`, :tpref:`corner1` und :tpref:`corner2`
sind nicht mehr durch die ursprünglichen Grenzen des Displayables
begrenzt.

In 8.2.x und 7.7.x wurde rechts/unten beschnitten, links/oben aber
nicht begrenzt. Wiederherstellen mit::

    define config.limit_transform_crop = True

Vor 8.2 und 7.7 galt das nur für ``float``-Werte. Wiederherstellen
mit::

    define config.limit_transform_crop = "only_float"



.. _incompatible-8.2.2:
.. _incompatible-7.7.2:

8.2.2 / 7.7.2
-------------

**Fill und Frames** In bestimmten Fällen von 8.2.1 und früher
konnten :propref:`xfill` und :propref:`yfill` Frames, Windows und
Buttons verkleinern; nun ist nur noch Vergrößern erlaubt. Zum
Zurücksetzen::


    define config.fill_shrinks_frame = True


.. _incompatible-8.2.1:
.. _incompatible-7.7.1:

8.2.1 / 7.7.1
--------------

**Vertikaler Text** Vertikaler Text wurde im HarfBuzz-Shaper
verbessert und an die richtige Position gerendert. Da die vorherige
Version stark fehlerhaft war, gibt es keine Kompatibilitätsvariable.




.. _incompatible-8.2.0:
.. _incompatible-7.7.0:

8.2.0 / 7.7.0
-------------

**Stringifizierte Annotationen und PEP 563** Seit Ren'Py 8.0.2 wurde
Python-Code in Ren'Py 8 stets mit ``from __future__ import
annotations`` kompiliert. Diese Änderung wurde zurückgenommen.

Um ``annotations`` weiterhin zu nutzen, füge am Dateianfang hinzu::

    rpy python annotations

**Textänderungen** Ren'Py nutzt HarfBuzz für das Shaping, was zu
anderen Glyphen, Abständen und Positionen bei vertikalem Text führen
kann. Zum Zurücksetzen::

    style default:
        shaper "freetype"

Bei Bedarf nutzt Ren'Py automatisch eine Emoji-Schrift. Zum
Deaktivieren::

    style default:
        emoji_font None

**Interpolationsänderungen** String-Interpolationen werden nun als
Python-Ausdrücke behandelt (Auswirkung vor allem bei Item-Gettern)::

    # Zuvor
    e "[player[money]]" #=> player['money']
    # Jetzt
    e "[player[money]]" #=> player[money]

Zum Zurücksetzen::

    define config.interpolate_exprs = False

Für die Migration gibt es einen Fallback-Modus::

    define config.interpolate_exprs = "fallback"

**Änderungen bei Polarkoordinaten** Winkel für :tpref:`angle` und
:tpref:`anchorangle` werden nun auf ``[0, 360)`` Grad begrenzt; eine
Änderung um 360 Grad bewirkt keine Bewegung mehr. Bei ATL ohne
Richtung wird der kürzeste Bogen gewählt (auch über 0 hinweg). Es
gibt keine Kompatibilitätsvariable.

**Leere ATL-Blöcke verboten** Leere ATL-Blöcke werden nun
abgelehnt. Ändere::

    show eileen happy:
    "..."

zu::

    show eileen happy
    "..."

**Box Reverse** :propref:`box_reverse` ändert sein Verhalten in zwei
Punkten:

- Platz wird in der Reihenfolge der Screen-Definition vergeben (nicht
  umgekehrt).
- Eine ``hbox`` mit :propref:`box_wrap` bricht von oben nach unten
  um, eine ``vbox`` von links nach rechts (besser für
  Rechts-nach-links-Sprachen).

Zum Zurücksetzen::

    define config.simple_box_reverse = True

**build.itch_channels** Ist nun tatsächlich ein ``dict`` statt einer
Liste von Tupeln::

    # früher
    $ build.itch_channels.append(("pattern", "channel"))
    $ build.itch_channels.extend([("pattern", "channel")])
    define build.itch_channels += [("pattern", "channel")]

    # jetzt
    $ build.itch_channels["pattern"] = "channel"
    $ build.itch_channels.update({"pattern": "channel"})
    define build.itch_channels["pattern"] = "channel"
    define build.itch_channels |= {"pattern": "channel"}

**Neuer Positionstyp** Der neue Typ :func:`position` kann nun von
:func:`renpy.get_placement` zurückgegeben werden. Zum Verhindern::

    define config.mixed_position = False

**Änderungen beim Hinzufügen zu DragGroup** Neue Displayables in
einer :class:`DragGroup` werden nun oben (über den anderen) statt
unten eingefügt. Zum Ändern::

    define config.drag_group_add_top = False

**translate-Anweisungen und config.statement_callbacks**
``translate``-Anweisungen (einschließlich interner) rufen
:var:`config.statement_callbacks` nicht mehr auf.

**Transitions nutzen Kind-Platzierungen** Liefert das Kind einer
Transition Platzierungsdaten, nutzt die Transition diese (relevant
bei ATL-Transitions). Zum Deaktivieren::

    define config.transitions_use_child_placement = False

**Container geben Transform-Events weiter** Container (``fixed``,
``hbox``, ``vbox``, ``side``, ``grid``, ``viewport``, ``vpgrid``)
reichen Transform-Events (``hover``, ``idle``, ``insensitive``,
``selected_hover``, ``selected_idle``) an ihre Kinder weiter. Zum
Deaktivieren::

    define config.containers_pass_transform_events = set()

**Say-Screens erhalten das replace-Event** Ab der zweiten und
folgenden Pausen erhalten ``say``-Screens das Event ``"replace"``
statt ``"show"``. Zum Deaktivieren::

    define config.say_replace_event = False

**Erneutes Anzeigen eines Screens bricht Hide-Event nicht mehr ab**
Ein laufendes ``hide``- oder ``replace``-Transform-Event läuft nun
zu Ende, wenn der Screen erneut angezeigt wird. Zum Deaktivieren::

    define config.screens_never_cancel_hide = False


.. _incompatible-8.1.2:
.. _incompatible-7.6.2:

8.1.2 / 7.6.2
-------------

**Überblenden unterschiedlich großer Displayables** Bei Übergängen
zwischen unterschiedlich großen Displayables erhält das Ergebnis auf
jeder Achse die Größe des größten Displayables. Zum Zurücksetzen::

    define config.dissolve_shrinks = True




.. _incompatible-8.1.1:
.. _incompatible-7.6.1:

8.1.1 / 7.6.1
-------------

.. _android-key-migration:

**Android-Schlüssel-Migration** Bei als Bundles bei Google Play
hochgeladenen Spielen wurden APKs teils wegen unterschiedlicher
Schlüssel abgelehnt (da eine ältere Ren'Py-Version den APK-Schlüssel
für Bundles nutzte). Mögliche Lösung:

1. Im Basisverzeichnis des Projekts ``bundle.keystore`` in
   ``bundle.keystore.bak`` umbenennen.
2. Im Basisverzeichnis des Projekts ``android.keystore`` nach
   ``bundle.keystore`` kopieren.

Anschließend neu bauen und das Bundle erneut hochladen.


.. _incompatible-8.1.0:
.. _incompatible-7.6.0:

8.1.0 / 7.6.0
-------------

**Kollidierende Eigenschaften** Der frühere Standard-``input``-Screen
enthielt teils kollidierende Style-Eigenschaften. Korrektur:

.. code-block:: diff

    +define config.check_conflicting_properties = True

     screen input(prompt):
         style_prefix "input"
         window:

             vbox:
-            xalign gui.dialogue_text_xalign
    +            xanchor gui.dialogue_text_xalign
                 xpos gui.dialogue_xpos
                 xsize gui.dialogue_width
                 ypos gui.dialogue_ypos
                 text prompt style "input_prompt"
                 input id "input"


**Sprechblasen (Speech Bubbles)** Das Hinzufügen von
Sprechblasen-Unterstützung zu einem bestehenden Spiel erfordert
zusätzliche Dateien und Skripte (siehe :doc:`bubble`).


**Live2D** Ren'Py erfordert nun Live2D Cubism 4 SDK for Native R6_2
oder neuer.


**Texturspeicher** Ren'Py erfasst Texturspeicher präziser; im
Allgemeinen lässt sich :var:`config.image_cache_size_mb` um 33 %
erhöhen, ohne mehr Speicher zu verbrauchen.


**Audio-Ausblenden (Audio Fadeout)** Beim Stoppen oder Wechseln von
Audio über ``play`` gibt es nun standardmäßig ein Fadeout von
0,016 Sekunden (:var:`config.fadeout_audio`). Zum Deaktivieren::

    define config.fadeout_audio = 0.0

Das Ausblenden ist nun logarithmisch. Zum Zurücksetzen auf lineare
Fades::

    define config.linear_fades = True


**translate None** Explizite ``translate None``-Anweisungen, die
keine Strings, Styles oder Python übersetzen, erzeugen nun einen
Fehler. Ersetze::

    translate None start_abcd1234:
        e "This is a test"

durch::

    e "This is a test" id start_abcd1234

Rückgängig machen mit::

    define config.check_translate_none = False


**Keymap** Die :doc:`Keymap <keymap>` wurde stark geändert; eigene
Anpassungen müssen ggf. aktualisiert werden.


**Dateisuche** Ren'Py sucht nach Bilddateien nur noch in
``game/images`` statt nach allen Dateien. Für alle Dateien in
``game/images``::

    define config.search_prefixes += [ "images/" ]

Die Suchpfade richten sich nach dem Zweck der Datei, nicht nach Typ
oder Endung (z. B. ``renpy.loadable("images/dlc.jpg")`` oder
``renpy.loadable("dlc.jpg", "images")``).


**Android** ``android.keystore`` und ``bundle.keystore`` werden nun
im Basisverzeichnis des Projekts erwartet (nicht in ``rapt``). Für
eigene Schlüssel: in ``android.json`` ``update_keystores`` auf
``false`` setzen und ``local.properties`` sowie
``bundle.properties`` in ``rapt/project`` anpassen.

Die Konfigurationsdatei heißt nun ``android.json`` statt
``.android.json`` (Ren'Py legt sie bei Bedarf automatisch an).


**Dialoghistorie** Dialoge erscheinen bereits während der
Anzeige-Anweisung mit ``kind == "current"`` in der Historie. Zum
Deaktivieren::

    define config.history_current_dialogue = False


**Steam-App-ID** Ist :var:`config.steam_appid` nicht gesetzt, löscht
Ren'Py eine vorhandene ``steam_appid.txt`` im Spielverzeichnis.


**Sticky Layers** Diese Version führt Sticky Layers ein, um Tags
auf abweichenden Ebenen automatisch zu verwalten.
