.. _movie:

Movie (Videos)
==============

Ren'Py kann mithilfe von FFmpeg (enthalten) Videos mit den folgenden
Video-Codecs abspielen:

- AV1
- VP9
- VP8
- Theora
- MPEG-4 Part 2 (einschließlich Xvid und DivX)
- MPEG-2
- MPEG-1

sowie den folgenden Audio-Codecs:

- Opus
- Vorbis
- MP3
- MP2
- FLAC
- PCM

innerhalb der folgenden Container-Formate:

- WebM
- Matroska
- Ogg
- AVI
- Verschiedene Arten von MPEG-Streams.

(Beachte, dass die Verwendung einiger dieser Formate Patentlizenzen
erfordern kann. Im Zweifelsfall – und insbesondere bei kommerziellen
Spielen – empfehlen wir AV1, VP9, VP8 oder Theora, Opus oder Vorbis sowie
WebM, Matroska oder Ogg.)

Videos können im Vollbildmodus oder in einem Displayable angezeigt werden.
Vollbild-Videos sind effizienter. YUV444-Videos sind nicht
hardwarebeschleunigt; verwende stattdessen YUV420 oder YUV422.

Der Video-Decoder von Ren'Py unterstützt keine Videos mit Alphakanal, aber
der Parameter `side_mask` des Displayables :func:`Movie` kann für diesen
Zweck verwendet werden. Hier ist ein Beispiel, wie man mit ``ffmpeg`` aus
einer ``.mov``-Datei mit Alphakanal eine ``.webm``-Datei mit einer
nebeneinanderliegenden Maske (Side-by-Side-Mask) erstellt. ::

    ffmpeg -i original.mov -filter:v alphaextract mask.mov
    ffmpeg -i original.mov -i mask.mov -filter_complex "hstack" -codec:v vp8 -crf 10 output.webm

Videos werden auf der Web-Plattform unterstützt, aber die Liste der
unterstützten Codecs unterscheidet sich von Browser zu Browser. Für
browserübergreifende Kompatibilität (insbesondere für Safari) ist die
effizienteste Kombination H.264 mit MP3 (oder AAC) in einer MP4-Datei.
Ren'Py unterstützt jedoch keine H.264-Dekodierung (oder AAC), sodass diese
Kombination nur auf der Web-Plattform funktionieren kann.


Vollbild-Videos (Fullscreen Movies)
-----------------------------------

Der einfachste und effizienteste Weg, ein Video im Vollbildmodus
anzuzeigen, ist die Funktion :func:`renpy.movie_cutscene`. Diese Funktion
zeigt das Video im Vollbildmodus, bis es endet oder der Spieler durch
Klicken abbricht. ::

    $ renpy.movie_cutscene("On_Your_Mark.webm")

Movie-Displayables und Movie-Sprites
------------------------------------

Das ``Movie``-Displayable kann verwendet werden, um ein Video überall dort
anzuzeigen, wo Ren'Py ein Displayable darstellen kann – zum Beispiel als
Hintergrund eines Menü-Screens oder als Hintergrundbild.

Das ``Movie``-Displayable kann auch zur Definition eines Movie-Sprites
verwendet werden – also eines Sprites, das auf zwei Videos basiert. Das
primäre Video liefert die Farbe des Sprites. Ein zweites Video, die
Masken-Videodatei, liefert den Alphakanal, wobei Weiß volle Deckkraft und
Schwarz volle Transparenz bedeutet.

Videos, die über das ``Movie``-Displayable abgespielt werden, loopen
automatisch.

Hier ist ein Beispiel für die Definition eines Movie-Sprites::

    image eileen movie = Movie(play="eileen_movie.webm", side_mask=True)

Das Movie-Sprite kann mit der ``show``-Anweisung angezeigt werden, wodurch
das Video automatisch startet. Es wird automatisch gestoppt, wenn das
Displayable ausgeblendet wird. ::

    show eileen movie

    e "I'm feeling quite animated today."

    hide eileen

    e "But there's no point on wasting energy when I'm not around."

Ein ``Movie``-Displayable kann auch als Teil eines Screens verwendet werden,
sofern es während der ``init``-Phase erzeugt wird (zum Beispiel als Teil
einer ``image``-Anweisung). ::


    image main_menu = Movie(play="main_menu.ogv")

    screen main_menu:
        add "main_menu"
        textbutton "Start" action Start() xalign 0.5 yalign 0.5

Mehrere Movie-Displayables oder Sprites können gleichzeitig auf dem
Bildschirm angezeigt werden – abhängig von der Systemleistung und vorausgesetzt,
alle teilen sich dieselbe Framerate. Das Verhalten von Ren'Py bei der
Anzeige von Videos mit unterschiedlichen Framerates ist undefiniert, wird
aber wahrscheinlich erhebliche Frame-Drops verursachen.


Python-Funktionen
-----------------

.. include:: inc/movie_cutscene
.. include:: inc/movie
