.. _audio:

Audio
=====

Ren'Py unterstützt das Abspielen von Musik und Soundeffekten im Hintergrund
mit den folgenden Audioformaten:

- Opus
- Ogg Vorbis
- MP3
- MP2
- FLAC
- WAV (ausschließlich unkomprimiertes 16-bit signed PCM)

Im Webbrowser prüft Ren'Py eine Liste von Audioformaten und aktiviert einen
Modus, der schneller ist und weniger zu Aussetzern neigt, wenn der Webbrowser
alle Modi auf der Liste unterstützt. Falls dein Spiel nur MP3s verwendet und
in Safari stockt, solltest du :var:`config.webaudio_required_types` anpassen.

Ren'Py unterstützt eine beliebige Anzahl an Audiokanälen. Standardmäßig sind
zwei normale Kanäle definiert:

- ``music`` – Ein Kanal für die Musikwiedergabe.
- ``sound`` – Ein Kanal für Soundeffekte.

Normale Kanäle unterstützen das Abspielen und Einreihen (Queueing) von Audio,
geben aber immer nur eine Audiodatei gleichzeitig wieder. Neue normale Kanäle
können mit :func:`renpy.music.register_channel` registriert werden.

Die Einstellungen für Musiklautstärke, Soundlautstärke und Sprachlautstärke
im Einstellungsmenü des Spiels legen die individuellen Lautstärken für diese
Kanäle fest. Siehe :ref:`volume` für weitere Informationen.

Zusätzlich zu den normalen Kanälen gibt es zwei spezielle Kanäle:

- ``audio`` – Der Audio-Kanal unterstützt das gleichzeitige Abspielen mehrerer
   Audiodateien, unterstützt aber weder das Einreihen von Sounds noch das
   Stoppen der Wiedergabe.
- ``voice`` – Der Voice-Kanal wird vom Sprachsystem von Ren'Py verwendet.
  Ren'Py spielt und stoppt Sprachdateien automatisch, wenn Charaktere
  sprechen, und passt gegebenenfalls die Lautstärke des Voice-Kanals an.

Sounds können außerdem so festgelegt werden, dass sie abgespielt werden, wenn
Schaltflächen, Menüauswahlen oder Imagemaps in den Hover- oder
Aktiviert-Zustand wechseln. Siehe
:ref:`Button Style Properties <button-style-properties>`. Zwei
Konfigurationsvariablen, :var:`config.main_menu_music` und
:var:`config.game_menu_music`, erlauben es, die angegebenen Musikdateien
als Hauptmenü- bzw. Spielmenü-Musik abzuspielen.

Im Spiel erfolgt die Wiedergabe von Musik und Sound üblicherweise über die
drei Music-/Sound-Anweisungen. Audiodateien können entweder direkt als
Strings oder als definierte Namen im ``audio``-Namensraum angegeben werden.

.. _audio-namespace:

Audioverzeichnis und Namensraum
-------------------------------

Wenn Ren'Py nach einer Audiodatei sucht, die von Audio-Anweisungen oder
-Funktionen verwendet wird, beginnt es im Verzeichnis ``game``. Wird die
angegebene Datei dort nicht gefunden, sucht es zusätzlich im Verzeichnis
``game/audio``. Zum Beispiel sucht::

    play music "opening.ogg"

zuerst nach :file:`game/opening.ogg`. Falls nicht gefunden, sucht Ren'Py
nach :file:`game/audio/opening.ogg`. Das gilt konsistent auch für
Audiodateien in weiteren Unterverzeichnissen. Die folgende Anweisung::

    play music "my_music/opening.ogg"

sucht zuerst nach :file:`game/my_music/opening.ogg`, bevor sie – falls
diese nicht gefunden wird – nach :file:`game/audio/my_music/opening.ogg`
sucht.

Dateien im Verzeichnis ``game/audio`` **sowie in dessen Unterverzeichnissen**,
die auf eine unterstützte Endung enden (derzeit .wav, .mp2, .mp3, .ogg und
.opus), werden von Ren'Py außerdem automatisch in den ``audio``-Namensraum
übernommen. Das bedeutet, dass :file:`game/audio/Town_theme.ogg` mit::

    play music town_theme

abgespielt werden kann.

Die Verzeichnisse, die nach Dateien durchsucht und zum Befüllen des
``audio``-Namensraums verwendet werden, lassen sich durch Ändern von
:var:`config.audio_directories` anpassen. Eine Datei in einem
Unterverzeichnis wird relativ zu einem dieser Verzeichnisse angegeben; mit
``full/audio`` in der Liste findet ``"mini/opening.ogg"`` also
:file:`game/full/audio/mini/opening.ogg`.

Der verwendbare Name ergibt sich durch Entfernen der Dateiendung und
Umwandeln des restlichen Dateinamens in Kleinbuchstaben. Das gilt nur für
Audiodateien, deren Namen als Python-Variablen ausgedrückt werden können –
zum Beispiel funktionieren :file:`my song.mp3`, :file:`8track.opus` oder
:file:`this-is-a-song.ogg` nicht. Falls zwei oder mehr Dateien unter
demselben Namen definiert würden, wird nur die erste Datei definiert
(alphabetisch bestimmt nach Pfad und Dateiname inklusive Endung).

Wenn eine Datei nicht automatisch in den ``audio``-Namensraum aufgenommen
wird – etwa wegen eines inkompatiblen Namens oder weil sie in einem anderen
Verzeichnis liegt –, kann sie dort trotzdem manuell mit der
``define``-Anweisung hinterlegt werden.

Beispielsweise kann man schreiben::

    define audio.sunflower = "my_music/sun-flower-slow-jam.ogg"

und anschließend verwenden::

    play music sunflower

Die Anweisungen ``play`` und ``queue`` werten ihre Argumente immer im
``audio``-Namensraum aus. Funktionen tun das nicht – sie funktionieren also
nicht mit ``sunflower``, wohl aber mit ``audio.sunflower``.

.. _play-statement:

Play-Anweisung
--------------

Die ``play``-Anweisung ist die gebräuchlichste Art, Sound und Musik
abzuspielen. Läuft auf einem normalen Kanal bereits eine Datei, wird sie
unterbrochen und durch die neue Datei ersetzt.

Nach dem Schlüsselwort ``play`` wird der Name eines Kanals erwartet
(üblicherweise „sound“, „music“, „voice“ oder „audio“). Darauf folgen die
Audiodatei(en), wobei dies eine einzelne Datei oder eine Liste von Dateien
sein kann. Bei einer Liste werden die Elemente der Reihe nach abgespielt.

Die Klauseln ``fadein`` und ``fadeout`` sind optional. ``fadeout`` gibt die
Ausblendzeit für aktuell laufende Musik in Sekunden an, während ``fadein``
die Zeit angibt, die das Einblenden der neuen Musik benötigt. Ist kein
``fadeout`` angegeben, wird :var:`config.fadeout_audio` verwendet.

Die Klauseln ``loop`` und ``noloop`` sind ebenfalls optional. ``loop`` lässt
die Musik in einer Schleife laufen, während ``noloop`` sie nur einmal
abspielt. Wird keine von beiden angegeben, gilt der Standard des Kanals. ::

        play music "mozart.ogg"
        play sound "woof.mp3"
        play myChannel "punch.wav" # 'myChannel' muss mit renpy.music.register_channel() definiert werden.

        "Wir können auch eine Liste von Sounds oder Musik abspielen."
        play music [ "a.ogg", "b.ogg" ] fadeout 1.0 fadein 1.0

Wird die Klausel ``if_changed`` angegeben und läuft der betreffende Track
bereits auf dem Kanal, unterbricht die ``play``-Anweisung ihn nicht. ::

        label market_side:
            play music market
            "Wir betreten den Markt."
            jump market_main

        label market_main:
            play music market if_changed
            "Vielleicht haben wir den Markt gerade betreten, vielleicht waren wir schon da."
            "Wenn wir schon da waren, hat die Musik nicht gestoppt und neu begonnen, sondern lief einfach weiter."
            jump market_main

Die Klausel ``volume`` ist ebenfalls optional und legt eine relative
Amplitude für den Track zwischen 0.0 und 1.0 fest. So lässt sich die
Amplitude bei jedem Abspielen anpassen. ::

        play sound "woof.mp3" volume 0.5

Auf dem ``audio``-Kanal spielen mehrere ``play``-Anweisungen mehrere Sounds
gleichzeitig ab::

        play audio "sfx1.opus"
        play audio "sfx2.opus"

Anstelle eines Strings kann hier eine Variable verwendet werden. Existiert
eine Variable im :ref:`audio-Namensraum <audio-namespace>`, wird sie dem
Standard-Namensraum vorgezogen::

        play music illurock

Dateien, die im ``audio``-Namensraum abgelegt werden, können automatisch
Variablen definieren, die so verwendet werden können.

.. _synchro-start:

Ren'Py unterstützt eine Funktion, die sicherstellen kann, dass Audiodateien
gleichzeitig starten. Diese Funktion ist auf loopenden Audiokanälen (wie
``music``) standardmäßig aktiv, kann aber auch über die Option
``synchro_start`` bei :func:`renpy.music.register_channel` oder
:func:`renpy.music.play` aktiviert werden.

Ist Synchro-Start aktiviert und werden mehrere ``play``-Anweisungen
gleichzeitig ausgeführt, startet das Audio in jedem Kanal synchronisiert.
Genauer gesagt startet das Audio:

- Wenn die Audiodateien auf jedem Kanal geladen wurden und Audiosamples
  verfügbar sind.
- Wenn alle Kanäle ausgeblendet (faded out) wurden.

Neues Audio beginnt zu spielen, sobald beide Bedingungen erfüllt sind.

Synchro-Start greift, wenn ein Kanal die Wiedergabe beginnt. Dateien, die
hinter einem laufenden Track eingereiht sind, starten sofort, sobald dieser
Track endet, ohne auf die Synchronisation mit anderen Kanälen zu warten.


Stop-Anweisung
--------------

Die ``stop``-Anweisung beginnt mit dem Schlüsselwort ``stop``, gefolgt vom
Namen des Kanals, auf dem der Sound gestoppt werden soll. Optional kann sie
eine ``fadeout``-Klausel enthalten. Fehlt diese, wird
:var:`config.fadeout_audio` verwendet. ::

        stop sound
        stop music fadeout 1.0


Queue-Anweisung
---------------

Die ``queue``-Anweisung dient dazu, Audiodateien in die Warteschlange
einzureihen. Sie werden abgespielt, sobald der Kanal die aktuell laufende
Datei beendet hat.

Die ``queue``-Anweisung beginnt mit dem Schlüsselwort ``queue``, gefolgt vom
Namen des Kanals. Optional akzeptiert sie die Klauseln ``fadein``, ``loop``
und ``noloop``. ::

        queue sound "woof.mp3"
        queue music [ "a.ogg", "b.ogg" ]

``queue`` akzeptiert außerdem die Klausel ``volume``. ::

        play sound "woof.mp3" volume 0.25
        queue sound "woof.mp3" volume 0.5
        queue sound "woof.mp3" volume 0.75
        queue sound "woof.mp3" volume 1.0

Werden mehrere ``queue``-Anweisungen ohne Interaktion dazwischen
ausgeführt, werden alle Sounddateien zur Warteschlange hinzugefügt. Nach
einer Interaktion leert die erste ``queue``-Anweisung die Warteschlange,
sofern diese nicht bereits durch eine ``play``- oder ``stop``-Anweisung
geleert wurde.

Anstelle eines Strings kann hier eine Variable verwendet werden. Existiert
eine Variable im :ref:`audio-Namensraum <audio-namespace>`, wird sie dem
Standard-Namensraum vorgezogen::

    define audio.woof = "woof.mp3"

    # ...

    play sound woof

Der Vorteil dieser Anweisungen besteht darin, dass dein Programm beim
Ausführen von ``lint`` auf fehlende Sound- und Musikdateien geprüft wird.
Die untenstehenden Funktionen ermöglichen den Zugriff zur Steuerung von
Musik und Sound aus Python heraus und legen fortgeschrittene (selten
genutzte) Funktionen offen.


.. _partial-playback:

Teilweise Wiedergabe (Partial Playback)
---------------------------------------

Ren'Py unterstützt die teilweise Wiedergabe von Audiodateien. Dazu wird
am Anfang des Dateinamens eine Wiedergabespezifikation in spitzen Klammern
platziert. Sie soll aus abwechselnden Paaren von Eigenschaftsname und Wert
bestehen, jeweils durch Leerzeichen getrennt.

Die Werte werden stets als Sekunden ab Dateianfang interpretiert.
Audiopositionen werden auf das nächste Sample bei der Wiedergabe-Abtastrate
gerundet. Die drei Eigenschaften sind:

``from``
    Legt die Position in der Datei fest, an der der erste Durchlauf
    beginnt (Standard: 0.0 Sekunden).

``to``
    Legt die Position in der Datei fest, an der die Wiedergabe endet
    (Standard: Gesamtdauer der Datei).

``loop``
    Legt die Position in der Datei fest, an der der zweite und alle
    weiteren Durchläufe beginnen (Standard: Startzeit aus ``from``, falls
    gesetzt, sonst Dateianfang).

Zum Beispiel spielt::

        play music "<from 5 to 15.5>waves.opus"

10,5 Sekunden von ``waves.opus`` ab, beginnend bei Sekunde 5. Die
Anweisung::

        play music "<loop 6.333>song.opus"

spielt ``song.opus`` einmal komplett ab und springt dann für alle weiteren
Durchläufe zurück zur Marke 6,333 Sekunden.


.. _sync-start:

Synchronisierte Startposition (Sync Start Position)
--------------------------------------------------

Die Position in der Datei, an der der Clip beginnt, lässt sich ebenfalls
mit einem anderen Kanal synchronisieren, auf dem gerade ein Track läuft –
über einen Dateinamen wie ``"<sync channelname>track.opus"``, wobei
``channelname`` für ``"music"``, ``"sound"`` oder einen anderen
registrierten Kanal steht.

Das lässt sich nutzen, um mehrschichtige Loop-Tracks miteinander zu
synchronisieren. Zum Beispiel::

        play music_2 [ "<sync music_1>layer_2.opus", "layer_2.opus" ]

spielt :file:`layer_2.opus` im ersten Durchlauf mit einer Startzeit ab, die
mit dem aktuellen Track in Kanal ``music_1`` synchronisiert ist, und spielt
in den nachfolgenden Durchläufen den gesamten Track. (Standardmäßig bleibt
die angepasste Startzeit von :file:`layer_2.opus` auch in späteren
Durchläufen des Loops erhalten.)


.. _volume:

Lautstärke (Volume)
-------------------

Die Lautstärke, mit der ein Track abgespielt wird, hängt von mehreren
Variablen ab:

- der Lautstärke des „main“-Mixers
- der Lautstärke des Mixers, dem der Kanal zugeordnet ist
- der Lautstärke des Kanals
- der relativen Amplitude des Tracks selbst
- der relativen Amplitude, die dem Dateinamen zugeordnet ist

Diese Lautstärkewerte liegen zwischen 0 und 1; ihr Produkt ergibt die
tatsächliche Wiedergabelautstärke des Tracks.

Wenn beispielsweise die Hauptlautstärke 80 % (0,8), die Mixer-Lautstärke
100 %, die Kanallautstärke 50 % (0,5), die relative Track-Lautstärke 25 %
(0,25) und die relative Dateinamen-Lautstärke 50 % (0,5) beträgt, ergibt
sich 0,8 × 1 × 0,5 × 0,25 × 0,5 = 0,05, also 5 %.

Beachte, dass zwar alle diese Werte Amplituden sind, die Mixer im
Einstellungsmenü aber in Dezibel dargestellt werden.

Die Mixer-Lautstärken lassen sich über :func:`preferences.set_mixer`, die
Aktion :func:`SetMixer` oder die Aktion :func:`Preference` mit dem
Schlüssel ``"mixer <mixer> volume"`` setzen. Die Kanäle ``"audio"`` und
``"sound"`` gehören zum Mixer ``"sfx"``, ``"music"`` zu ``"music"`` und
``"voice"`` zu ``"voice"``. Zusätzlich hängt jeder Kanal wie oben gezeigt
am Mixer ``"main"``.

Die Lautstärke eines Kanals lässt sich mit :func:`renpy.music.set_volume`
festlegen. Das ist nur sinnvoll, wenn mehrere Kanäle denselben Mixer nutzen.
Der Parameter ``mixer`` von :func:`renpy.music.register_channel` legt fest,
zu welchem Mixer der registrierte Kanal gehört (und erstellt ihn bei Bedarf).

Die relative Lautstärke eines Tracks wird über die ``volume``-Klausel der
:ref:`play-statement` gesetzt.

Die relative Lautstärke eines Dateinamens wird über eine ``volume``-Klausel
in spitzen Klammern gesetzt, etwa ``"<volume 0.5>track.opus"``.

Zusätzlich zu diesen Lautstärkewerten gibt es das Mute-Flag des zugehörigen
Mixers. Ist es aktiv, reduziert es die Wiedergabelautstärke auf 0. Es lässt
sich über die Aktionen :func:`SetMute` oder :func:`ToggleMute`, über
:func:`Preference` mit dem Schlüssel ``"mixer <mixer> mute"`` oder über
:func:`preferences.set_mute` setzen.


.. _silence:

Stille abspielen (Playing Silence)
----------------------------------

Eine bestimmte Dauer an Stille lässt sich über einen Dateinamen wie
``"<silence 3.0>"`` abspielen, wobei ``3.0`` die gewünschte Dauer in
Sekunden ist. Damit lässt sich der Start einer Sounddatei verzögern. Zum
Beispiel::

        play audio [ "<silence .5>", "boom.opus" ]

spielt eine halbe Sekunde Stille und danach ein Explosionsgeräusch ab.


Aktionen (Actions)
------------------

Siehe :ref:`audio-actions`.


Funktionen (Functions)
----------------------

.. include:: inc/audio


Sound-Funktionen (Sound Functions)
----------------------------------

Die meisten ``renpy.music``-Funktionen haben Aliase in ``renpy.sound``. Sie
funktionieren ähnlich, nutzen aber standardmäßig den ``sound``-Kanal statt
des ``music``-Kanals und loopen standardmäßig nicht.
