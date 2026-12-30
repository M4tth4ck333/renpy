:orphan:

Namensräume (Namespaces)
========================

Ren'Py verwendet Namensräume (Namespaces), um Variablen und Methoden zu
organisieren. Diese Datei enthält Beschreibungen einiger Namensräume, die
Ren'Py nutzt – in erster Linie, um Editoren bei Autovervollständigung und
Dokumentation zu unterstützen.

.. var:: achievement

    Ein Namensraum mit Funktionen zum Gewähren und Verwalten von
    :doc:`Achievements <achievement>`. Er enthält außerdem einen Großteil
    der Steamworks-Integration.

.. var:: bubble:

    Ein Namensraum mit Variablen zur Steuerung der Anzeige von
    :doc:`Dialogblasen (Dialogue Bubbles) <bubble>`.

.. var:: build:

    Ein Namensraum mit Variablen zur Steuerung des
    :doc:`Build-Prozesses <build>`.

.. var:: config:

    Ein Namensraum mit Variablen zur Steuerung der
    :doc:`Konfiguration <config>` von Ren'Py. Diese Variablen sollten zur
    Init-Zeit (in ``init python``-Blöcken oder mit ``define``) gesetzt und
    nach dem Start des Spiels nicht mehr geändert werden.

.. var:: define:

    Der Namensraum ``define`` enthält Funktionen zum Definieren neuer
    Variablen, etwa von Transition-Familien.

.. var:: director:

    Der Namensraum ``director`` enthält Funktionen zur Steuerung des
    :doc:`interaktiven Directors <director>`, mit dem sich Bilder und Musik
    interaktiv in das Spiel einfügen lassen.

.. var:: gui

    Der Namensraum ``gui`` enthält Funktionen zur Steuerung des
    :doc:`Standard-GUI-Systems <gui>`. Diese Variablen sind nur relevant,
    wenn das Standard-GUI-System verwendet wird, und werden unter Umständen
    nicht genutzt, wenn es ersetzt wurde. ``define``-Anweisungen, die den
    Namensraum ``gui`` betreffen, werden beim Wechsel der Übersetzung erneut
    ausgeführt.

.. var:: iap

    Der Namensraum ``iap`` enthält Funktionen zur Steuerung des
    :doc:`In-App-Kauf-Systems <iap>`.

.. var:: im

    **Hinweis: Die meisten Funktionen im Namensraum ``im`` sind veraltet
    (deprecated).**

    Der Namensraum ``im`` enthält Bildmanipulatoren (Image Manipulators),
    die Bilder auf der CPU laden oder bearbeiten. Die meisten Funktionen hier
    lassen sich auf der GPU mit :class:`Transform` umsetzen.

.. var:: layeredimage

    :doc:`Layered Images <layeredimage>` ermöglichen es, mehrere Bilder
    mithilfe von Attributen und Bedingungen, die steuern, welche Bilder
    angezeigt werden, zu einem einzigen Bild zu kombinieren. Der Namensraum
    ``layeredimage`` enthält Klassen, mit denen sich Layered Images aus
    Python heraus erstellen und manipulieren lassen – als Äquivalent zur
    ``layeredimage``-Anweisung.

.. var:: persistent

    Der Namensraum ``persistent`` enthält :doc:`persistente Daten <persistent>`.
    Felder auf diesem Objekt beginnen als ``None`` und behalten ihre Werte
    zwischen Spielstarts bei – selbst ohne Laden eines Spielstands.

    Die Werte der Felder auf dem ``persistent``-Objekt sollten von
    Python-Standardtypen sein, etwa Booleans, Zahlen, Zeichenketten, Listen,
    Tupeln, Dicts und Sets. Selbst definierte Klassen sollten dem
    ``persistent``-Objekt nicht zugewiesen werden.

.. var:: preferences

    Der Namensraum :doc:`preferences` enthält Variablen mit Einstellungen.
    Sie können zwar gelesen und gesetzt werden, am häufigsten werden sie
    jedoch mit der ``default``-Anweisung verwendet, etwa mit der Syntax::

        default preferences.fullscreen = True

.. var:: preferences.volume

    Der Namensraum :doc:`preferences` enthält Variablen, die die
    Standardlautstärke für jeden Mixer festlegen. Sie sollten mit der
    ``default``-Anweisung gesetzt werden, etwa so::

        default preferences.volume.music = 0.5

.. var:: renpy

    Der Namensraum ``renpy`` enthält Funktionen und Klassen, die Teil der
    Ren'Py-Engine selbst sind. Sie können das Äquivalent von
    Ren'Py-Sprachanweisungen sein oder Funktionen bereitstellen, für die
    keine eigene Anweisung sinnvoll ist.

.. var:: renpy.audio.filter

    Der Namensraum ``renpy.audio.filter`` enthält Klassen und Funktionen zum
    Erstellen von :doc:`Audiofiltern <audio_filters>`.

.. var:: renpy.music

    Der Namensraum ``renpy.audio.music`` enthält Funktionen zur Steuerung
    des :doc:`Audiosystems <audio>`. Standardmäßig arbeiten diese Funktionen
    mit dem ``music``-Kanal.

.. var:: renpy.sound

    Der Namensraum ``renpy.audio.sound`` enthält Funktionen zur Steuerung
    des :doc:`Audiosystems <audio>`. Standardmäßig arbeiten diese Funktionen
    mit dem ``sound``-Kanal. Die meisten Funktionen sind unter ihren
    ``renpy.music``-Äquivalenten dokumentiert.

.. var:: style

    Der Namensraum ``style`` enthält Styles und Funktionen zur Manipulation
    von Styles. Styles werden verwendet, um das Erscheinungsbild von Text,
    Bildern und anderen Elementen in Ren'Py zu steuern. Die Verwendung der
    ``style``-Anweisung wird der direkten Nutzung des ``style``-Namensraums
    vorgezogen.

.. var:: ui

    **Hinweis: Die meisten Funktionen im Namensraum ``ui`` sind veraltet
    (deprecated).**

    Der Namensraum ``ui`` enthält ältere Funktionen und Klassen zur Anzeige
    von Benutzeroberflächenelementen. Mit Ausnahme von ``ui.adjustment``,
    ``ui.interact``, ``ui.callsinnewcontext`` und
    ``ui.invokesinnewcontext`` sind diese Funktionen obsolet.

.. var:: updater

    Der Namensraum ``updater`` enthält Funktionen, Klassen und Variablen zur
    Steuerung von :doc:`HTTP/HTTPS-Updates <updater>`.
