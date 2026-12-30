Audiofilter (Audio Filters)
===========================

Audiofilter ermöglichen es einem Spiel, den Klang auf einem Kanal gegenüber
dem Inhalt einer Audiodatei zu verändern. Damit lassen sich Effekte wie
Hall (Reverb), Verzögerung/Echo (Delay/Echo) sowie Hochpass-/Tiefpassfilter
hinzufügen.

Audiofilter liegen im Modul ``renpy.audio.filter``. Das ist zwar nicht zwingend
erforderlich, es wird aber empfohlen, das Modul über einen kürzeren Alias
wie ``af`` anzusprechen::

    define af = renpy.audio.filter

Die Filter können anschließend mit der Funktion
:func:`renpy.music.set_audio_filter` aufgerufen werden, etwa so::

    $ renpy.music.set_audio_filter("music", af.Reverb(0.5))

Standardmäßig greift der Filter erst zu Beginn der nächsten eingereihten
oder abgespielten Audiodatei. Wenn du den Filter auf das aktuell laufende
und eingereihte Audio anwenden möchtest, kannst du das Argument
``replace`` nutzen::

    $ renpy.music.set_audio_filter("music", af.Lowpass(440), replace=True)

Dadurch wird der Filter so schnell wie möglich auf das Audio angewendet.

Schließlich kannst du einen Filter von einem Kanal entfernen, indem du
``None`` als Filter übergibst::

    $ renpy.music.set_audio_filter("music", None)

(Es ist auch möglich, ``None`` mit ``replace=True`` zu übergeben.)


Wiederverwendung von Filtern (Filter Reuse)
------------------------------------------

Ist ein Filter auf einem Kanal gesetzt, filtert er sämtliches Audio, das auf
diesem Kanal abgespielt wird. Insbesondere die Filter ``Comb``, ``Delay``
und ``Reverb`` geben noch eine Zeit lang Informationen aus alten Audiodateien
aus, nachdem bereits eine neue Audiodatei gestartet ist – sofern der Filter
nicht geändert wird.

Das bedeutet, dass Ren'Py Audioinformationen im Filterobjekt speichert.
Deshalb ist es in der Regel keine gute Idee, Filterobjekte zwischen
Kanälen zu teilen oder ein Filterobjekt mehrfach auf demselben Kanal zu
verwenden.


Stille-Auffüllung (Silence Padding)
-----------------------------------

Ist ein Audiofilter aktiv und der letzte eingereihte Sound auf einem Kanal
beendet, fügt Ren'Py 2 Sekunden Stille an den Kanal an, damit Delay- und
Reverb-Filter Zeit haben, vollständig auszuklingen.

Falls du mehr Stille benötigst, kannst du sie so einreihen::

    queue sound "<silence 10">


Audiofilter (Audio Filters)
---------------------------

Überall dort, wo ein Filter akzeptiert wird, kann stattdessen auch eine
Liste übergeben werden, um eine :class:`renpy.audio.filter.Sequence` dieser
Filter darzustellen. Folgender Aufruf::

    renpy.music.set_audio_filter("music", [af.Reverb(0.5), af.Lowpass(440)])

ist also äquivalent zu::

    renpy.music.set_audio_filter("music",
        af.Sequence([
            af.Reverb(0.5),
            af.Lowpass(440),
            ]))

Abgesehen davon bestehen die Audiofilter aus den folgenden Klassen. Aus
Performancegründen ist es nicht möglich, eigene Filter zu definieren.

.. include:: inc/audio_filter
