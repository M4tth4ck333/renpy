.. _gui:

=======================================
Leitfaden zur GUI-Anpassung (GUI Guide)
=======================================


.. ifconfig:: not renpy_figures

    .. note::

        In dieser Version der Dokumentation wurden die Bilder aus
        Platzgründen weggelassen. Die vollständige Version findest du
        unter https://www.renpy.org/doc/html/gui.html

Ren'Py verfügt über ein GUI-System, das hoffentlich bereits
standardmäßig ansprechend aussieht, sich in gewissem Umfang anpassen
lässt und bei Bedarf komplett ersetzt werden kann. Diese Seite erklärt
einfache und mittlere Stufen der GUI-Anpassung.

Für fortgeschrittene Anpassungen siehe die Dokumentation zu
:doc:`Styles <style>` (einschließlich der Liste der
:doc:`Style-Eigenschaften <style_properties>`) sowie zu
:doc:`Screens <screens>` (einschließlich
:doc:`Screen-Aktionen <screen_actions>` und
:doc:`Spezial-Screens <screen_special>`).

Diese Anleitung setzt eine Ren'Py-GUI im neuen Stil voraus (enthalten
in der Datei :file:`gui.rpy`). Ältere GUIs (mit der Datei
:file:`screens.rpy`) gelten im Rahmen dieses Leitfadens als
fortgeschrittene GUI-Anpassung.


Einfache GUI-Anpassung
======================

Es gibt einige einfache GUI-Anpassungen, die für fast jede Visual
Novel sinnvoll sind. Gemeinsam ist ihnen, dass sie keine Bearbeitung
von :file:`gui.rpy` erfordern. Sie verändern die GUI etwas, ohne ihr
Erscheinungsbild grundlegend umzukrempeln.


Größe und Farben ändern
-----------------------

Am einfachsten lassen sich Größe und Farben der GUI ändern. Ren'Py
fragt diese Optionen beim Anlegen eines neuen Projekts ab; über
„Change/Update GUI“ im Launcher kannst du deine Wahl nachträglich
ändern.

Beim Ändern der GUI über den Launcher fragt Ren'Py, ob du nur den
Launcher ändern oder :file:`gui.rpy` aktualisieren möchtest. Beide
Optionen überschreiben die meisten Bilddateien, und das Überschreiben
von :file:`gui.rpy` verwirft Änderungen an dieser Datei.

Daher empfiehlt es sich, diesen Schritt vor allen anderen Anpassungen
durchzuführen.

Ren'Py fragt zunächst nach der Standardauflösung des Projekts und
anschließend nach dem gewünschten Farbschema und aktualisiert die GUI
entsprechend.


Options.rpy
-----------

Einige Variablen in :file:`options.rpy` werden von der GUI verwendet:

:var:`config.name`
    Ein String mit dem für Menschen lesbaren Namen des Spiels. Er wird
    als Fenstertitel und überall in der GUI verwendet, wo der Titel
    benötigt wird.

:var:`gui.show_name`
    Sollte auf ``False`` gesetzt werden, um Titel und Versionsnummer im
    Hauptmenü auszublenden (etwa weil der Titel bereits fest im
    Hauptmenübild integriert ist).

:var:`config.version`
    Ein String mit der Version des Spiels. Er wird dem Nutzer an
    verschiedenen Stellen in der Standard-GUI angezeigt und dient
    zusätzlich z. B. für Fehlermeldungen oder Tracebacks.

:var:`gui.about`
    Zusätzlicher Text für den About-Screen. Für mehrere Absätze in den
    Credits lässt sich ``\n\n`` verwenden.

Hier ein Beispiel für diese Definitionen::

    define config.name = _('Old School High School')

    define gui.show_name = True

    define config.version = "1.0"

    define gui.about = _("Created by PyTom.\n\nHigh school backgrounds by Mugenjohncel.")

Der Übersicht halber kann ``gui.about`` auch als String in dreifachen
Anführungszeichen definiert werden; in diesem Fall bleiben
Zeilenumbrüche erhalten::

    define gui.about = _("""\
    Created by PyTom.

    High school backgrounds by Mugenjohncel.""")


Hintergrundbilder für Spiel- und Hauptmenü
-------------------------------------------

Die von der GUI genutzten Bilder liegen im Verzeichnis ``game/gui``,
das sich über „Open Directory: gui“ im Launcher öffnen lässt. Die
relevanten Dateien sind:

gui/main_menu.png
    Bilddatei für den Hintergrund aller Screens des Hauptmenüs.

gui/game_menu.png
    Bilddatei für den Hintergrund aller Screens des Spielmenüs.

.. ifconfig:: renpy_figures

    .. figure:: gui/easy_main_menu.jpg
        :width: 100%

        Das Hauptmenü, bei dem nur :file:`gui/main_menu.png` ersetzt
        wurde.

    .. figure:: gui/easy_game_menu.jpg
        :width: 100%

        Der About-Screen kann Teil des Spielmenüs (mit
        :file:`gui/game_menu.png` als Hintergrund) oder des Hauptmenüs
        (mit :file:`gui/main_menu.png` als Hintergrund) sein. Beide
        können dasselbe Bild verwenden.


Fenster-Icon (Window Icon)
--------------------------

Das Fenster-Icon ist das Symbol, das eine laufende Anwendung unter
anderem in der Windows-Taskleiste oder im macOS-Dock anzeigt.

Es lässt sich durch Ersetzen von :file:`gui/window_icon.png` ändern.

Beachte, dass dies nur das Icon des laufenden Spiels ändert. Wie das
Icon von Windows-``.exe``-Dateien und macOS-Anwendungen geändert wird,
beschreibt die :ref:`Build-Dokumentation <special-files>`.



Mittlere GUI-Anpassung
======================

Als Nächstes zeigen wir die mittlere Stufe der GUI-Anpassung. Auf
dieser Stufe lassen sich Farben, Schriftarten und Bilder des Spiels
ändern. Im Allgemeinen bleiben die Screens weitgehend erhalten –
Schaltflächen und Balken an denselben Stellen –, auch wenn
Erweiterungen der Screens natürlich möglich sind.

Viele dieser Änderungen bestehen darin, Variablen in :file:`gui.rpy`
zu bearbeiten. Um etwa die Dialog-Schriftgröße anzupassen, suche nach::

    define gui.text_size = 22

und erhöhe oder verringere den Wert, zum Beispiel auf::

    define gui.text_size = 20

Beachte, dass die Standardwerte oft von denen in dieser Dokumentation
abweichen, da sie an die gewählte Auflösung und Farbpalette angepasst
werden; die Werte hier stammen aus einem Beispiel für umfangreichere
GUI-Anpassungen. Am besten suchst du in :file:`gui.rpy` nach
``define`` und dem jeweiligen Variablennamen – etwa
``define gui.text_size``.

Einige der unten genannten Anpassungen wirken sich teilweise oder
vollständig auf Bilddateien aus. Sie greifen daher erst, wenn die
Bilddateien selbst aktualisiert wurden – über „Change GUI“ im Launcher
mit Neuaufbau der Bilddateien (dabei werden bereits bearbeitete
Bilddateien allerdings überschrieben).

Es kann sinnvoll sein, mit solchen Anpassungen an :file:`gui.rpy` zu
warten, bis das Spiel nahezu fertiggestellt ist. Ältere
``gui.rpy``-Dateien funktionieren zwar in neueren Ren'Py-Versionen,
neuere enthalten jedoch Funktionen und Fehlerbehebungen, die älteren
fehlen. Eine sehr frühe Anpassung erschwert es unter Umständen, diese
Verbesserungen zu nutzen.



Dialog
------

Es gibt mehrere vergleichsweise einfache Anpassungen für die
Dialogdarstellung. Die erste ist das Ändern der Textbox:

gui/textbox.png
    Hintergrund des Textfensters im ``say``-Screen. Es sollte die volle
    Spielbreite einnehmen; der Text wird jedoch nur in den mittleren
    60 % des Bildschirms angezeigt, mit jeweils 20 % Rand auf beiden
    Seiten.

Zusätzlich steuern mehrere Variablen das Aussehen des Dialogs:

.. var:: gui.text_color = "#402000"

    Legt die Farbe des Dialogtexts fest.

.. var:: gui.text_font = "ArchitectsDaughter.ttf"

    Legt die Schriftart für Dialogtexte, Menüs, Eingaben und andere
    Texte im Spiel fest. Die Schriftdatei muss im Spielverzeichnis
    liegen.

.. var:: gui.text_size = 33

    Legt die Größe des Dialogtexts fest. Je nach gewählter Schriftart
    muss der Wert ggf. erhöht oder verringert werden, damit der Text in
    den vorgesehenen Platz passt.

.. var:: gui.name_text_size = 45

    Legt die Größe der Charakternamen fest.

Standardmäßig nutzt das Label des Charakternamens die Akzentfarbe. Die
Farbe lässt sich bei der Definition eines Charakters leicht ändern::

    define e = Character("Eileen", who_color="#104010")

.. ifconfig:: renpy_figures

    .. figure:: oshs/game/gui/textbox.png
        :width: 100%

        Ein Beispiel für ein Textbox-Bild.

    .. figure:: gui/easy_say_screen.jpg
        :width: 100%

        Dialog, angepasst mit dem Textbox-Bild und den oben genannten
        Variablen.

Auswahlmenüs (Choice Menus)
---------------------------

Der ``choice``-Screen wird von der ``menu``-Anweisung genutzt, um dem
Spieler Auswahlen anzuzeigen. Auch hier gibt es einfache Anpassungen –
zunächst über zwei Bilddateien:

gui/button/choice_idle_background.png
    Hintergrundbild für nicht fokussierte Auswahlschaltflächen.

gui/button/choice_hover_background.png
    Hintergrundbild für fokussierte Auswahlschaltflächen.

Standardmäßig liegt der Text in den mittleren 75 % dieser Bilder.
Außerdem steuern einige Variablen die Textfarbe der
Auswahlschaltflächen:

.. var:: gui.choice_button_text_idle_color = '#888888'

    Textfarbe für nicht fokussierte Auswahlschaltflächen.

.. var:: gui.choice_button_text_hover_color = '#0066cc'

    Textfarbe für fokussierte Auswahlschaltflächen.

Für einfache Anpassungen, bei denen die Bildgröße unverändert bleibt,
reicht das aus. Für komplexere Anpassungen siehe den Abschnitt zu
Schaltflächen (Buttons) weiter unten.

.. ifconfig:: renpy_figures

    .. figure:: oshs/game/gui/button/choice_idle_background.png
        :width: 100%

        Ein Beispiel für :file:`gui/button/idle_background.png`.

    .. figure:: oshs/game/gui/button/choice_hover_background.png
        :width: 100%

        Ein Beispiel für :file:`gui/button/hover_background.png`.

    .. figure:: gui/easy_choice_screen.jpg
        :width: 100%

        Beispiel für den Choice-Screen mit den oben genannten Bildern
        und Variablen.

Overlay-Bilder (Overlay Images)
-------------------------------

Es gibt außerdem ein Paar von Overlay-Bildern, die das
Hintergrundbild abdunkeln oder aufhellen, damit Schaltflächen und
andere UI-Komponenten besser lesbar sind. Sie liegen im Verzeichnis
``overlay``:

gui/overlay/main_menu.png
    Overlay für den Hauptmenü-Screen.

gui/overlay/game_menu.png
    Overlay für spielmenüartige Screens (Laden, Speichern,
    Einstellungen, About, Hilfe usw.). Es wird vom jeweiligen Screen
    gewählt und auch im Hauptmenü verwendet.

gui/overlay/confirm.png
    Overlay im ``confirm``-Screen zum Abdunkeln des Hintergrunds.

.. ifconfig:: renpy_figures

    Hier sind Beispiele für Overlay-Bilder und die Ansicht des Spiels
    mit diesen Overlays:

    .. figure:: oshs/game/gui/overlay/main_menu.png
        :width: 100%

        Ein Beispiel für :file:`gui/overlay/main_menu.png`.

    .. figure:: oshs/game/gui/overlay/game_menu.png
        :width: 100%

        Ein Beispiel für :file:`gui/overlay/game_menu.png`.

    .. figure:: gui/overlay_main_menu.jpg
        :width: 100%

        Das Hauptmenü nach dem Ändern der Overlays.

    .. figure:: gui/overlay_game_menu.jpg
        :width: 100%

        Das Spielmenü nach dem Ändern der Overlays.


Farben, Schriftarten und Schriftgrößen
--------------------------------------

Mehrere GUI-Variablen steuern Farbe, Schriftart und Größe von Text.

.. raw:: html

   <p>Diese Variablen sollten im Allgemeinen auf hexadezimale Farbcodes gesetzt werden –
   also Strings der Form „#rrggbb“ (oder „#rrggbbaa“ für einen Alphakanal),
   ähnlich wie in Webbrowsern. Zum Beispiel steht „#663399“ für einen Ton von
   <a href="http://www.economist.com/blogs/babbage/2014/06/digital-remembrance" style="text-decoration: none; color: rebeccapurple">Lila</a>.
   Online gibt es viele Werkzeuge zum Erstellen von HTML-Farbcodes, etwa
   <a href="http://htmlcolorcodes.com/color-picker/">dieses hier</a>.</p>

Zusätzlich zu :var:`gui.text_color`, :var:`gui.choice_idle_color` und
:var:`gui.choice_hover_color` (siehe oben) existieren folgende
Variablen:

.. var:: gui.accent_color = '#000060'

    Die Akzentfarbe wird an vielen Stellen der GUI verwendet, unter
    anderem für Titel und Labels.

.. var:: gui.idle_color = '#606060'

    Farbe für die meisten Schaltflächen, wenn sie weder fokussiert noch
    ausgewählt sind.

.. var:: gui.idle_small_color = '#404040'

    Farbe für kleinen Text (etwa Datum und Name eines Speicherplatzes
    sowie Quick-Menu-Schaltflächen) ohne Hover. Sie muss oft etwas
    heller oder dunkler als ``idle_color`` sein, um die geringere
    Schriftgröße auszugleichen.

.. var:: gui.hover_color = '#3284d6'

    Farbe fokussierter Elemente in der GUI, einschließlich
    Schaltflächentext sowie den Griffen (Thumbs) von Slidern und
    Scrollbars.

.. var:: gui.selected_color = '#555555'

    Textfarbe ausgewählter Schaltflächen (hat Vorrang vor Hover- und
    Idle-Farben).

.. var:: gui.insensitive_color = '#8888887f'

    Textfarbe von Schaltflächen, die nicht auf Nutzereingaben reagieren
    (z. B. Rollback, wenn kein Rollback möglich ist).

.. var:: gui.interface_text_color = '#404040'

    Farbe statischer Texte in der Spieloberfläche, etwa auf den
    Hilfe- und About-Screens.

.. var:: gui.muted_color = '#6080d0'
.. var:: gui.hover_muted_color = '#8080f0'

    Gedämpfte Farben für die Abschnitte von Balken, Scrollbars und
    Slidern, die nicht den Wert oder sichtbaren Bereich darstellen.
    (Sie werden nur beim Generieren von Bildern verwendet und greifen
    erst, wenn die Bilder im Launcher neu erzeugt werden.)

Neben :var:`gui.text_font` wählen die folgenden Variablen die
Schriftarten für Texte aus. Auch diese Schriften sollten im
Spielverzeichnis liegen.

.. var:: gui.interface_text_font = "ArchitectsDaughter.ttf"

    Schriftart für UI-Elemente wie Haupt- und Spielmenü,
    Schaltflächen usw.

.. var:: gui.system_font = "DejaVuSans.ttf"

    Schriftart für Systemtexte wie Exception-Meldungen und das
    Barrierefreiheitsmenü (``Shift+A``). Sie sollte sowohl ASCII als
    auch die Übersetzungssprache des Spiels abdecken.

.. var:: gui.glyph_font = "DejaVuSans.ttf"

    Schriftart für bestimmte Glyphen, etwa die Pfeil-Glyphen der
    Skip-Anzeige. ``DejaVuSans`` ist dafür eine sinnvolle Voreinstellung
    und wird mit jedem Ren'Py-Spiel automatisch ausgeliefert.

Zusätzlich zu :var:`gui.text_size` und :var:`gui.name_text_size`
steuern folgende Variablen die Schriftgrößen:

.. var:: gui.interface_text_size = 36

    Größe statischer Texte in der Spieloberfläche sowie Standardgröße
    für Schaltflächentexte.

.. var:: gui.label_text_size = 45

    Größe von Abschnitts-Labels in der Spieloberfläche.

.. var:: gui.notify_text_size = 24

    Größe von Benachrichtigungstexten.

.. var:: gui.title_text_size = 75

    Größe des Spieltitels.

.. ifconfig:: renpy_figures

    .. figure:: gui/text.jpg
        :width: 100%

        Das Spielmenü nach dem Anpassen von Textfarben, Schriftarten und
        Größen.

Ränder (Borders)
----------------

Mehrere GUI-Komponenten – etwa Schaltflächen und Balken – nutzen
skalierbare Hintergründe, die über ``Borders``-Objekte konfiguriert
werden. Bevor wir auf Schaltflächen und Balken eingehen, erklären wir
das Prinzip.

Borders werden dem Displayable :func:`Frame` übergeben. Ein ``Frame``
teilt ein Bild in neun Teile: die vier Ecken, die vier Seiten und die
Mitte. Die Ecken bleiben stets gleich groß, die linke und rechte Seite
werden vertikal gestreckt, die obere und untere Seite horizontal und
die Mitte in beiden Richtungen.

Ein ``Borders``-Objekt gibt die Größe der einzelnen Ränder in der
Reihenfolge links, oben, rechts, unten an. Wird das folgende
Randbild verwendet:

.. image:: oshs/game/images/borders.png

zusammen mit diesen Borders::

    Borders(40, 40, 40, 40)

kann das Ergebnis so aussehen:

.. image:: gui/borders1.png

Ändert das Kind seine Größe, passt sich der Hintergrund entsprechend
an.

Ein ``Borders``-Objekt kann auch Padding erhalten – einschließlich
negativem Padding, wodurch das Kind die Ränder überlappt. Diese
Borders::

    Borders(40, 40, 40, 40, -20, -20, -20, -20)

erlauben es dem Kind, die Seiten zu überlappen. Durch diese
Überlappung fällt das Ergebnis kleiner aus, da die Ränder selbst nun
weniger Platz einnehmen.

.. image:: gui/borders2.png

Ränder können statt skaliert auch gekachelt (tiled) werden. Das wird
über Variablen gesteuert und führt zu diesem Ergebnis:

.. image:: gui/borders3.png

Diese Beispielbilder sind etwas unschön, weil sie den Mechanismus
verdeutlichen sollen. In der Praxis lassen sich damit sehr ansprechende
Ergebnisse erzielen – etwa wenn ein ``Frame`` als Hintergrund für ein
Rahmenfenster (Frame Window) mit UI-Komponenten dient.

Solche Rahmenfenster lassen sich auf zwei Arten anpassen. Erstens über
die Hintergrundbilddatei:

gui/frame.png
    Bild für den Hintergrund von Rahmenfenstern.

Und zweitens über Variablen:

.. var:: gui.frame_borders = Borders(15, 15, 15, 15)

    Ränder, die auf Rahmenfenster angewendet werden.

.. var:: gui.confirm_frame_borders = Borders(60, 60, 60, 60)

    Ränder, die auf den Rahmen im ``confirm``-Screen angewendet werden.

.. var:: gui.frame_tile = True

    Bei ``True`` werden Seiten und Mitte des ``confirm``-Screens
    gekachelt, bei ``False`` skaliert.

.. ifconfig:: renpy_figures

    .. figure:: oshs/game/gui/frame.png
        :width: 100%

        Ein Beispiel für :file:`gui/frame.png`.

    .. figure:: gui/frame_confirm.jpg
        :width: 100%

        Der ``confirm``-Screen nach Anwendung der oben genannten
        Anpassungen.

Schaltflächen (Buttons)
-----------------------

Die Ren'Py-Benutzeroberfläche enthält zahlreiche Schaltflächen in
unterschiedlichen Größen und für verschiedene Zwecke. Die einzelnen
Arten sind:

button
    Einfache Schaltfläche zur Navigation innerhalb der Oberfläche.

choice_button
    Schaltfläche für Auswahlen im Spielmenü.

quick_button
    Im Spiel angezeigte Schaltfläche für den schnellen Zugriff auf das
    Spielmenü.

navigation_button
    Schaltfläche im Haupt- und Spielmenü zum Wechseln zwischen Screens
    und zum Starten des Spiels.

page_button
    Schaltfläche zum Seitenwechsel auf den Lade- und Speicher-Screens.

slot_button
    Schaltflächen für Speicherplätze mit Thumbnail, Speicherzeitpunkt
    und optionalem Speichernamen (siehe unten).

radio_button
    Schaltfläche für Mehrfachauswahl-Einstellungen auf dem
    Einstellungs-Screen.

check_button
    Schaltfläche für umschaltbare Einstellungen auf dem
    Einstellungs-Screen.

test_button
    Schaltfläche zum Testen der Audiowiedergabe auf dem
    Einstellungs-Screen. Sollte dieselbe Höhe wie ein horizontaler
    Slider haben.

help_button
    Schaltfläche zur Auswahl der gewünschten Hilfe.

confirm_button
    Schaltfläche auf dem ``confirm``-Screen für Ja oder Nein.

nvl_button
    Schaltfläche für eine Menüauswahl im NVL-Modus.

Sofern vorhanden, werden folgende Bilddateien für die Hintergründe von
Schaltflächen verwendet:

gui/button/idle_background.png
    Hintergrundbild für nicht fokussierte Schaltflächen.

gui/button/hover_background.png
    Hintergrundbild für fokussierte Schaltflächen.

gui/button/selected_idle_background.png
    Hintergrundbild für ausgewählte, aber nicht fokussierte
    Schaltflächen. Optional; wird bei Vorhandensein gegenüber
    :file:`idle_background.png` bevorzugt.

gui/button/selected_hover_background.png
    Hintergrundbild für ausgewählte und fokussierte Schaltflächen.
    Optional; wird bei Vorhandensein gegenüber
    :file:`hover_background.png` bevorzugt.

Spezifischere Hintergründe für einzelne Schaltflächenarten lassen
sich durch Voranstellen der Art angeben, z. B.
:file:`gui/button/check_idle_background.png` für nicht fokussierte
Checkboxen.

Vier Bilddateien dienen als Vordergrund-Dekoration für Radio- und
Check-Buttons, um anzuzeigen, ob die Option gewählt ist:

gui/button/check_foreground.png, gui/button/radio_foreground.png
    Bilder für nicht ausgewählte Check- bzw. Radio-Buttons.

gui/button/check_selected_foreground.png, gui/button/radio_selected_foreground.png
    Bilder für ausgewählte Check- bzw. Radio-Buttons.


Die folgenden Variablen legen verschiedene Eigenschaften von
Schaltflächen fest:

.. var:: gui.button_width = None
.. var:: gui.button_height = 64

    Breite und Höhe einer Schaltfläche in Pixeln. Bei ``None`` wird
    die Größe automatisch aus dem Text im Inneren und den unten
    genannten Rändern ermittelt.

.. var:: gui.button_borders = Borders(10, 10, 10, 10)

    Ränder um eine Schaltfläche in der Reihenfolge links, oben, rechts,
    unten.

.. var:: gui.button_tile = True

    Bei ``True`` werden Seiten und Mitte des Schaltflächenhintergrunds
    gekachelt, um die Größe anzupassen; bei ``False`` skaliert.

.. var:: gui.button_text_font = gui.interface_font
.. var:: gui.button_text_size = gui.interface_text_size

    Schriftart und -größe des Schaltflächentexts.

.. var:: gui.button_text_idle_color = gui.idle_color
.. var:: gui.button_text_hover_color = gui.hover_color
.. var:: gui.button_text_selected_color = gui.accent_color
.. var:: gui.button_text_insensitive_color = gui.insensitive_color

    Textfarbe der Schaltfläche in verschiedenen Zuständen.

.. var:: gui.button_text_xalign = 0.0

    Horizontale Ausrichtung des Schaltflächentexts (``0.0`` =
    linksbündig, ``0.5`` = zentriert, ``1.0`` = rechtsbündig).

.. var:: gui.button_image_extension = ".png"

    Dateiendung für Schaltflächenbilder. Kann z. B. auf ``.webp``
    geändert werden, um WEBP- statt PNG-Bilder zu nutzen.

Diese Variablen lassen sich mit der Schaltflächenart als Präfix
versehen, um eine Eigenschaft nur für eine bestimmte Art festzulegen
(z. B. :var:`gui.choice_button_text_idle_color`).

Im Beispielspiel passen wir diese Variablen an:

.. var:: gui.navigation_button_width = 290

    Vergrößert die Breite von Navigationsschaltflächen.

.. var:: gui.radio_button_borders = Borders(40, 10, 10, 10)
.. var:: gui.check_button_borders = Borders(40, 10, 10, 10)

    Vergrößert die Ränder von Radio- und Check-Buttons, um links mehr
    Platz für das Häkchen zu schaffen.


.. ifconfig:: renpy_figures

    Hier ein Beispiel, wie der Spiel-Screen angepasst werden kann:

    .. figure:: oshs/game/gui/button/idle_background.png

        Ein Beispiel für :file:`gui/button/idle_background.png`.

    .. figure:: oshs/game/gui/button/hover_background.png

        Ein Beispiel für :file:`gui/button/hover_background.png`.

    .. figure:: oshs/game/gui/button/check_foreground.png

        Bild für :file:`gui/button/check_foreground.png` und
        :file:`gui/button/radio_foreground.png`.

    .. figure:: oshs/game/gui/button/check_selected_foreground.png

        Bild für :file:`gui/button/check_selected_foreground.png` und
        :file:`gui/button/radio_selected_foreground.png`.

    .. figure:: gui/button_preferences.jpg
        :width: 100%

        Der Einstellungs-Screen mit den in diesem Abschnitt
        beschriebenen Anpassungen.

Speicherplatz-Schaltflächen (Save Slot Buttons)
----------------------------------------------

Die Lade- und Speicher-Screens verwenden Slot-Buttons, die ein
Thumbnail sowie Informationen zum Speicherzeitpunkt anzeigen. Für die
Größe der Speicherplätze sind folgende Variablen besonders nützlich:

.. var:: gui.slot_button_width = 414
.. var:: gui.slot_button_height = 309

    Breite und Höhe der Speicherplatz-Schaltfläche.

.. var:: gui.slot_button_borders = Borders(15, 15, 15, 15)

    Ränder jedes Speicherplatzes.

:var:`config.thumbnail_width` = 384 und :var:`config.thumbnail_height` = 216
legen Breite und Höhe der Speicher-Thumbnails fest. Sie liegen im
``config``-Namensraum, nicht in ``gui``, und greifen erst beim
nächsten Speichern und Laden.

.. var:: gui.file_slot_cols = 3
.. var:: gui.file_slot_rows = 2

    Anzahl der Spalten und Zeilen im Raster der Speicherplätze.

Als Hintergrundbilder für Speicherplätze dienen:

gui/button/slot_idle_background.png
    Hintergrundbild für nicht fokussierte Speicherplätze.

gui/button/slot_hover_background.png
    Hintergrundbild für fokussierte Speicherplätze.

.. ifconfig:: renpy_figures

    In der Anwendung ergibt das:

    .. figure:: oshs/game/gui/button/slot_idle_background.png

        Ein Beispiel für :file:`gui/button/slot_idle_background.png`.

    .. figure:: oshs/game/gui/button/slot_hover_background.png

        Ein Beispiel für :file:`gui/button/slot/slot_hover_background.png`.

    .. figure:: gui/slot_save.jpg

        Der Speicher-Screen nach Anwendung der in diesem Abschnitt
        beschriebenen Anpassungen.

Slider
------

Slider sind eine Balkenart auf dem Einstellungs-Screen, mit der der
Spieler Werte aus einem großen Bereich einstellen kann. Standardmäßig
nutzt die GUI nur horizontale Slider, Spiele können aber auch
vertikale verwenden.

Slider werden über folgende Bilder angepasst:

gui/slider/horizontal_idle_bar.png, gui/slider/horizontal_hover_bar.png, gui/slider/vertical_idle_bar.png, gui/slider/vertical_hover_bar.png
    Bilder für horizontale und vertikale Balkenhintergründe im Idle-
    und Hover-Zustand.

gui/slider/horizontal_idle_thumb.png, gui/slider/horizontal_hover_thumb.png, gui/slider/vertical_idle_thumb.png, gui/slider/vertical_hover_thumb.png
    Bilder für den Thumb – den beweglichen Teil des Balkens.

Außerdem werden folgende Variablen verwendet:

.. var:: gui.slider_size = 64

    Höhe horizontaler Slider und Breite vertikaler Slider.

.. var:: gui.slider_tile = True

    Bei ``True`` wird der ``Frame`` mit dem Balken eines Sliders
    gekachelt, bei ``False`` skaliert.

.. var:: gui.slider_borders = Borders(6, 6, 6, 6)
.. var:: gui.vslider_borders = Borders(6, 6, 6, 6)

    Ränder für den ``Frame``, der das Balkenbild enthält.

.. ifconfig:: renpy_figures

    Hier ein Beispiel für die Anpassung eines horizontalen Sliders:

    .. figure:: oshs/game/gui/slider/horizontal_idle_bar.png

        Ein Beispiel für :file:`gui/slider/horizontal_idle_bar.png`.

    .. figure:: oshs/game/gui/slider/horizontal_hover_bar.png

        Ein Beispiel für :file:`gui/slider/horizontal_hover_bar.png`.

    .. figure:: oshs/game/gui/slider/horizontal_idle_thumb.png

        Ein Beispiel für :file:`gui/slider/horizontal_idle_thumb.png`.

    .. figure:: oshs/game/gui/slider/horizontal_hover_thumb.png

        Ein Beispiel für :file:`gui/slider/horizontal_hover_thumb.png`.

    .. figure:: gui/slider_preferences.jpg
        :width: 100%

        Der Einstellungs-Screen nach Anwendung der in diesem Abschnitt
        beschriebenen Anpassungen.



Scrollbars
----------

Scrollbars sind Balken zum Scrollen von Viewports. In der GUI ist der
History-Screen der offensichtlichste Einsatzort, vertikale
Scrollbars lassen sich aber auch in anderen Screens nutzen.

Scrollbars werden über folgende Bilder angepasst:

gui/scrollbar/horizontal_idle_bar.png, gui/scrollbar/horizontal_hover_bar.png, gui/scrollbar/vertical_idle_bar.png, gui/scrollbar/vertical_hover_bar.png
    Bilder für horizontale und vertikale Balkenhintergründe im Idle-
    und Hover-Zustand.

gui/scrollbar/horizontal_idle_thumb.png, gui/scrollbar/horizontal_hover_thumb.png, gui/scrollbar/vertical_idle_thumb.png, gui/scrollbar/vertical_hover_thumb.png
    Bilder für den Thumb – den beweglichen Teil des Balkens.

Außerdem werden folgende Variablen verwendet:

.. var:: gui.scrollbar_size = 24

    Höhe horizontaler Scrollbars und Breite vertikaler Scrollbars.

.. var:: gui.scrollbar_tile = True

    Bei ``True`` wird der ``Frame`` mit dem Balken einer Scrollbar
    gekachelt, bei ``False`` skaliert.

.. var:: gui.scrollbar_borders = Borders(10, 6, 10, 6)
.. var:: gui.vscrollbar_borders = Borders(6, 10, 6, 10)

    Ränder für den ``Frame``, der das Balkenbild enthält.

.. var:: gui.unscrollable = "hide"

    Steuert das Verhalten, wenn der Balken nicht scrollen kann.
    ``"hide"`` blendet ihn aus, ``None`` lässt ihn sichtbar.

.. ifconfig:: renpy_figures

    Hier ein Beispiel für die Anpassung einer vertikalen Scrollbar:

    .. figure:: oshs/game/gui/scrollbar/vertical_idle_bar.png
        :height: 150

        Ein Beispiel für :file:`gui/scrollbar/vertical_idle_bar.png`.

    .. figure:: oshs/game/gui/scrollbar/vertical_hover_bar.png
        :height: 150

        Ein Beispiel für :file:`gui/scrollbar/vertical_hover_bar.png`.

    .. figure:: oshs/game/gui/scrollbar/vertical_idle_thumb.png
        :height: 150

        Ein Beispiel für :file:`gui/scrollbar/vertical_idle_thumb.png`.

    .. figure:: oshs/game/gui/scrollbar/vertical_hover_thumb.png
        :height: 150

        Ein Beispiel für :file:`gui/scrollbar/vertical_hover_thumb.png`.

    .. figure:: gui/scrollbar_history.jpg
        :width: 100%

        Der History-Screen nach Anwendung der in diesem Abschnitt
        beschriebenen Anpassungen.

Balken (Bars)
-------------

Einfache Balken zeigen dem Spieler einen Zahlenwert an. Sie werden in
der Standard-GUI nicht verwendet, können aber in eigenen Screens
eingesetzt werden.

Ein Balken lässt sich über folgende Bilder anpassen:

gui/bar/left.png, gui/bar/bottom.png
    Bilder für den gefüllten Bereich horizontaler bzw. vertikaler
    Balken.

gui/bar/right.png, gui/bar/top.png
    Bilder für den gefüllten Bereich (Gegenseite) horizontaler bzw.
    vertikaler Balken.

Dazu kommen die üblichen Variablen:

.. var:: gui.bar_size = 64

    Höhe horizontaler Balken und Breite vertikaler Balken.

.. var:: gui.bar_tile = False

    Bei ``True`` werden die Balkenbilder gekachelt, bei ``False``
    linear skaliert.

.. var:: gui.bar_borders = Borders(10, 10, 10, 10)
.. var:: gui.vbar_borders = Borders(10, 10, 10, 10)

    Ränder für die ``Frame``-Objekte mit den Balkenbildern.


.. ifconfig:: renpy_figures

    Hier ein Beispiel für horizontale Balken:

    .. figure:: oshs/game/gui/bar/left.png
        :width: 100%

        Ein Beispiel für :file:`gui/bar/left.png`.

    .. figure:: oshs/game/gui/bar/right.png
        :width: 100%

        Ein Beispiel für :file:`gui/bar/right.png`.

    .. figure:: gui/bar.jpg
        :width: 100%

        Ein Beispiel-Screen zur Demonstration eines Balkens.


Skip und Notify
---------------

Die ``skip``- und ``notify``-Screens zeigen jeweils Frames mit
Meldungen an und nutzen eigene Hintergrundbilder:


gui/skip.png
    Hintergrund der Skip-Anzeige.

gui/notify.png
    Hintergrund des Notify-Screens.

Die steuernden Variablen sind:

.. var:: gui.skip_frame_borders = Borders(24, 8, 75, 8)

    Ränder des Frames im ``skip``-Screen.

.. var:: gui.notify_frame_borders = Borders(24, 8, 60, 8)

    Ränder des Frames im ``notify``-Screen.

.. var:: gui.skip_ypos = 15

    Vertikale Position der Skip-Anzeige in Pixeln vom oberen
    Fensterrand.

.. var:: gui.notify_ypos = 68

    Vertikale Position der Notify-Meldung in Pixeln vom oberen
    Fensterrand.

.. ifconfig:: renpy_figures

    Hier ein Beispiel für die Anpassung von Skip- und Notify-Screen:

    .. figure:: oshs/game/gui/skip.png
        :width: 100%

        Ein Beispiel für :file:`gui/skip.png`.

    .. figure:: oshs/game/gui/notify.png
        :width: 100%

        Ein Beispiel für :file:`gui/notify.png`.

    .. figure:: gui/skip_notify.jpg

        Skip- und Notify-Screen in Aktion.

Dialog, fortgesetzt
-------------------

Zusätzlich zu den obigen Anpassungen gibt es weitere Möglichkeiten,
die Dialogdarstellung zu steuern.

Textbox
^^^^^^^

Die Textbox (bzw. das Fenster) ist das Fenster, in dem der Dialog
angezeigt wird. Neben ``gui/textbox.png`` steuern folgende Variablen
die Darstellung:

.. var:: gui.textbox_height = 278

    Höhe des Textbox-Fensters – sollte auch der Höhe von
    ``gui/textbox.png`` entsprechen.

.. var:: gui.textbox_yalign = 1.0

    Vertikale Ausrichtung der Textbox auf dem Bildschirm. ``0.0`` ist
    oben, ``0.5`` ist zentriert und ``1.0`` ist unten.

Name und Namebox
^^^^^^^^^^^^^^^^

Der Name des Charakters liegt in einem Frame, das ``gui/namebox.png``
als Hintergrund verwendet. Zusätzlich steuern mehrere Variablen die
Darstellung des Namens. Die Namebox wird nur angezeigt, wenn der
sprechende Charakter einen Namen hat (ein leerer Name wie ``" "``
zählt ebenfalls).

.. var:: gui.name_xpos = 360
.. var:: gui.name_ypos = 0

    Horizontale und vertikale Position des Namens und der Namebox.
    Meist handelt es sich um eine Pixelanzahl ab der linken bzw. oberen
    Seite der Textbox. ``0.5`` zentriert den Namen in der Textbox
    (siehe unten). Die Werte können auch negativ sein – ``gui.name_ypos``
    auf ``-22`` platziert ihn etwa 22 Pixel über der Oberkante der
    Textbox.

.. var:: gui.name_xalign = 0.0

    Horizontale Ausrichtung des Charakternamens (``0.0`` =
    linksbündig, ``0.5`` = zentriert, ``1.0`` = rechtsbündig; fast
    immer ``0.0`` oder ``0.5``). Gilt sowohl für die Position der
    Namebox relativ zu ``gui.name_xpos`` als auch für die Seite der
    Namebox, die an ``xpos`` ausgerichtet wird.

.. var:: gui.namebox_width = None
.. var:: gui.namebox_height = None
.. var:: gui.namebox_borders = Borders(5, 5, 5, 5)
.. var:: gui.namebox_tile = False

    Steuern die Anzeige des Frames, der die Namebox enthält.

Dialog
^^^^^^

.. var:: gui.dialogue_xpos = 402
.. var:: gui.dialogue_ypos = 75

    Horizontale und vertikale Position des eigentlichen Dialogs. Meist
    eine Pixelanzahl ab der linken bzw. oberen Seite der Textbox.
    ``0.5`` zentriert den Dialog in der Textbox (siehe unten).

.. var:: gui.dialogue_width = 1116

    Maximale Breite einer Dialogzeile in Pixeln. Erreicht der Dialog
    diese Breite, wird er von Ren'Py umbrochen.

.. var:: gui.dialogue_text_xalign = 0.0

    Horizontale Ausrichtung des Dialogtexts (``0.0`` = linksbündig,
    ``0.5`` = zentriert, ``1.0`` = rechtsbündig).

Beispiele
^^^^^^^^^

Um den Namen des Charakters zu zentrieren, verwende::

    define gui.name_xpos = 0.5
    define gui.name_xalign = 0.5

Um den Dialogtext zu zentrieren, verwende::

    define gui.dialogue_xpos = 0.5
    define gui.dialogue_text_xalign = 0.5

Unser Beispielspiel nutzt diese Anweisungen zur Anpassung der
zentrierten Namebox::

    define gui.namebox_width = 300
    define gui.name_ypos = -22
    define gui.namebox_borders = Borders(15, 7, 15, 7)
    define gui.namebox_tile = True

.. ifconfig:: renpy_figures

    .. figure:: oshs/game/gui/namebox.png

        Ein Beispiel für :file:`gui/namebox.png`.

    .. figure:: gui/intermediate_dialogue.jpg
        :width: 100%

        Das Beispielspiel, angepasst mit den obigen Einstellungen.


Verlauf (History)
-----------------

Einige Variablen steuern, wie der History-Screen angezeigt wird.

Die Variable :var:`config.history_length` (Standardwert ``250``) legt
fest, wie viele Dialogblöcke Ren'Py im Verlauf behält.

.. var:: gui.history_height = 210

    Höhe eines Historieneintrags in Pixeln. Kann ``None`` sein, damit
    die Höhe variabel bleibt (auf Kosten der Leistung;
    ``config.history_length`` muss dann oft deutlich gesenkt werden).

.. var:: gui.history_spacing = 0

    Abstand zwischen Historieneinträgen in Pixeln.

.. var:: gui.history_name_xpos = 0.5
.. var:: gui.history_text_xpos = 0.5

    Horizontale Positionen des Namens-Labels und des Dialogtexts – als
    Pixelwert ab der linken Seite des Eintrags oder ``0.5`` zum
    Zentrieren.

.. var:: gui.history_name_ypos = 0
.. var:: gui.history_text_ypos = 60

    Vertikale Positionen des Namens-Labels und des Dialogtexts relativ
    zur Oberkante eines Historieneintrags in Pixeln.


.. var:: gui.history_name_width = 225
.. var:: gui.history_text_width = 1110

    Breite des Namens-Labels und des Dialogtexts in Pixeln.

.. var:: gui.history_name_xalign = 0.5
.. var:: gui.history_text_xalign = 0.5

    Steuert die Textausrichtung und die Seite des Texts, die an
    ``xpos`` ausgerichtet wird (``0.0`` = linksbündig, ``0.5`` =
    zentriert, ``1.0`` = rechtsbündig).

.. ifconfig:: renpy_figures

    .. figure:: gui/history.png
        :width: 100%

        Der History-Screen, angepasst mit den oben genannten
        Einstellungen.


NVL
---

Der ``nvl``-Screen zeigt Dialoge im NVL-Modus an. Er lässt sich auf
mehrere Arten anpassen – zunächst über das Hintergrundbild:

gui/nvl.png
    Hintergrundbild im NVL-Modus. Sollte dieselbe Größe wie das
    Spielfenster haben.

Außerdem steuern mehrere Variablen die Darstellung des NVL-Textes:


.. var:: gui.nvl_borders = Borders(0, 15, 0, 30)

    Ränder um den Hintergrund im NVL-Modus. Da der Hintergrund kein
    ``Frame`` ist, dient dies nur als Innenabstand, damit der Inhalt
    nicht an den Bildschirmrändern klebt.

.. var:: gui.nvl_height = 173

    Höhe eines einzelnen NVL-Eintrags. Eine feste Höhe ermöglicht den
    NVL-Modus ohne Seitenumbruch mit einer festen Anzahl gleichzeitiger
    Einträge; ``None`` erlaubt variable Höhen.

.. var:: gui.nvl_spacing = 15

    Abstand zwischen Einträgen (wenn ``gui.nvl_height`` ``None`` ist)
    sowie Abstand zwischen Menüschaltflächen im NVL-Modus.

.. var:: gui.nvl_name_xpos = 0.5
.. var:: gui.nvl_text_xpos = 0.5
.. var:: gui.nvl_thought_xpos = 0.5

    Positionierung von Charakternamen, Dialogtext sowie Gedanken- bzw.
    Erzähltext relativ zur linken Seite des Eintrags (Pixelwert oder
    ``0.5`` für die Mitte).

.. var:: gui.nvl_name_xalign = 0.5
.. var:: gui.nvl_text_xalign = 0.5
.. var:: gui.nvl_thought_xalign = 0.5

    Ausrichtung des Texts – sowohl der Textausrichtung selbst als auch
    der Seite, die an ``xpos`` platziert wird (``0.0`` = links,
    ``0.5`` = mittig, ``1.0`` = rechts).

.. var:: gui.nvl_name_ypos = 0
.. var:: gui.nvl_text_ypos = 60
.. var:: gui.nvl_thought_ypos = 0

    Position von Charakternamen, Dialogtext sowie Gedanken- bzw.
    Erzähltext relativ zur Oberkante des Eintrags in Pixeln.

.. var:: gui.nvl_name_width = 740
.. var:: gui.nvl_text_width = 740
.. var:: gui.nvl_thought_width = 740

    Breite der jeweiligen Textart in Pixeln.

.. var:: gui.nvl_button_xpos = 0.5
.. var:: gui.nvl_button_xalign = 0.5

    Position und Ausrichtung von Menüschaltflächen im NVL-Modus.

Ren'Py nutzt den NVL-Modus nicht standardmäßig. Er muss über
NVL-Charaktere und einige Definitionen in :file:`script.rpy` aktiviert
werden::

    define e = Character("Eileen", kind=nvl)
    define narrator = nvl_narrator
    define menu = nvl_menu


.. ifconfig:: renpy_figures

    Hier ein Beispiel für den NVL-Screen mit den obigen Einstellungen:

    .. figure:: oshs/game/gui/nvl.png

        Ein Beispiel für :file:`gui/nvl.png`.

    .. figure:: gui/nvl.jpg
        :width: 100%

        Das Beispielspiel, angepasst mit den obigen Einstellungen.

Text
----

Die meisten Texte lassen sich über GUI-Variablen anpassen. Diese haben
die Form:

.. var:: gui.kind_text_font

    Falls vorhanden, die für den Text verwendete Schriftart.

.. var:: gui.kind_text_size

    Falls vorhanden, die Schriftgröße des Texts.

.. var:: gui.kind_text_color

    Falls vorhanden, die Farbe des Texts.

Weitere :ref:`Text-Style-Eigenschaften <text-style-properties>` lassen
sich auf dieselbe Weise setzen. So setzt
``gui.kind_text_outlines`` etwa die Eigenschaft :propref:`outlines`.


Das Präfix ``kind`` kann weggelassen werden; dann wird das
Standardaussehen von Text angepasst. Andernfalls kann es eine der oben
genannten Schaltflächenarten sein oder eine der folgenden:

interface
    Standardtext in der Oberfläche außerhalb des Spiels.

input
    Text in einem Texteingabe-Widget.

input_prompt
    Prompt-Teil einer Texteingabe.

label
    Dekorative Labels.

prompt
    Bestätigungsabfragen, die dem Spieler eine Frage stellen.

name
    Charakternamen.

dialogue
    Dialogtexte.

notify
    Benachrichtigungstexte.



Beispielsweise::

    define gui.dialogue_text_outlines = [ (0, "#00000080", 2, 2) ]

fügt dem Dialogtext rechts und unterhalb einen Schlagschatten hinzu.


Übersetzung und GUI-Variablen
-----------------------------

Der Namensraum ``gui`` ist insofern besonders, als er nach der
Init-Phase, aber vor der Ausführung von ``translate python``-Blöcken
gespeichert wird. Dadurch lässt sich jede GUI-Variable in einem
``translate python``-Block an eine zweite Sprache anpassen. Der
folgende Code ändert etwa Standardschriftart und -größe::

    translate japanese python:
        gui.text_font = "MTLc3m.ttf"
        gui.text_size = 24

Übersetzer müssen dabei beachten, dass in :file:`gui.rpy` an einigen
Stellen einer Variable der Wert einer anderen zugewiesen wird. In der
Standard-:file:`gui.rpy` steht zum Beispiel::

    define gui.interface_text_font = "DejaVuSans.ttf"

und später::

    define gui.button_text_font = gui.interface_text_font

Da beide Anweisungen vor jedem ``translate``-Block ausgeführt werden,
müssen beide Variablen geändert werden::

    translate japanese python::

        define gui.interface_text_font = "MTLc3m.ttf"
        define gui.button_text_font = "MTLc3m.ttf"

Fehlte die zweite Anweisung, würde weiterhin ``DejaVuSans`` verwendet.

.. _more_advanced_gui:

Erweiterte Anpassung
====================

Noch weitergehende Anpassungen sind durch das Bearbeiten von
:file:`screens.rpy` möglich – bis hin zum vollständigen Löschen und
Ersetzen des Dateiinhaltes durch eigene Screens. Hier sind einige
Einstiegspunkte.

Styles
------

:doc:`Styles <style>` und :doc:`Style-Eigenschaften <style_properties>`
steuern, wie Displayables dargestellt werden. Um herauszufinden,
welchen Style ein Displayable nutzt, bewege die Maus darüber und
drücke ``Shift+I``. Das öffnet den Style-Inspektor mit den
Style-Namen. Ist der Name bekannt, lässt er sich über eine
``style``-Anweisung anpassen.

Angenommen, wir hätten beim Schreiben der GUI-Dokumentation den
Verstand verloren und wollten dem Dialogtext eine knallrote Kontur
verpassen: Wir fahren über den Text, drücken ``Shift+I``, erfahren,
dass der Style ``say_dialogue`` heißt, und fügen (am Ende von
:file:`screens.rpy` oder in :file:`options.rpy`) diese
``style``-Anweisung hinzu::

    style say_dialogue:
        outlines [ (1, "#f00", 0, 0 ) ]

Mit ``style``-Anweisungen sind zahllose Anpassungen möglich.


Screens – Navigation
--------------------

Die nächste Stufe besteht darin, Screens zu ändern. Die wichtigste
Dokumentation dazu findet sich unter :doc:`screens` und
:doc:`screen_actions`.


Einer der wichtigsten Screens ist der ``navigation``-Screen, der sowohl
als Hauptmenü dient als auch die Navigation für das Spielmenü
bereitstellt. Durch Bearbeiten lassen sich in einem oder beiden
Menüs zusätzliche Schaltflächen ergänzen, zum Beispiel::

    screen navigation():

        vbox:
            style_prefix "navigation"

            xpos gui.navigation_xpos
            yalign 0.5

            spacing gui.navigation_spacing

            if main_menu:

                textbutton _("Start") action Start()

                textbutton _("Prologue") action Start("prologue")

            else:

                textbutton _("Codex") action ShowMenu("codex")

                textbutton _("History") action ShowMenu("history")

                textbutton _("Save") action ShowMenu("save")

            textbutton _("Load") action ShowMenu("load")

            textbutton _("Preferences") action ShowMenu("preferences")

            if _in_replay:

                textbutton _("End Replay") action EndReplay(confirm=True)

            elif not main_menu:

                textbutton _("Main Menu") action MainMenu()

            textbutton _("About") action ShowMenu("about")

            textbutton _("Extras") action ShowMenu("extras")

            if renpy.variant("pc"):

                textbutton _("Help") action ShowMenu("help")

                textbutton _("Quit") action Quit(confirm=not main_menu)

So fügen wir im Hauptmenü einen Zugang zum Prolog, im Spielmenü zum
Kodex und in beiden Menüs zu den Extras hinzu.

Screens – Spielmenü
-------------------

Eigene Spielmenü-Screens können den ``game_menu``-Screen nutzen, um
Titel und scrollbaren Viewport bereitzustellen. Ein minimaler eigener
Spielmenü-Screen sieht so aus::

    screen codex():

        tag menu

        use game_menu(_("Codex"), scroll="viewport"):

            style_prefix "codex"

            has vbox:
                spacing 20

            text _("{b}Mechanical Engineering:{/b} Where we learn to build things like missiles and bombs.")

            text _("{b}Civil Engineering:{/b} Where we learn to build targets.")

Für einen funktionalen Kodex wäre das natürlich deutlich zu knapp.

Beachte die Zeile ``tag menu``. Sie ist wichtig, weil sie andere
Menü-Screens ausblendet, wenn der Kodex angezeigt wird; ohne sie wäre
der Wechsel zwischen Menü-Screens erschwert.

Screens – Click to Continue
---------------------------

Ein Screen, der häufig ergänzt wird, ist der Click-to-Continue-Screen,
der nach Abschluss der Textanzeige erscheint. Ein einfaches Beispiel::

    screen ctc(arg=None):

        frame:
            at ctc_appear
            xalign .99
            yalign .99

            text _("(click to continue)"):
                size 18

    transform ctc_appear:
        alpha 0.0
        pause 5.0
        linear 0.5 alpha 1.0

Dieser ``ctc``-Screen nutzt einen Transform, um den Frame nach 5
Sekunden einzublenden. Es ist sinnvoll, CTC-Animationen um einige
Sekunden zu verzögern, damit Ren'Py Zeit hat, Bilder vorherzusagen
und zu laden.


Vollständiger GUI-Ersatz
------------------------

Fortgeschrittene Entwickler können :file:`screens.rpy` teilweise oder
vollständig ersetzen. Dabei können Teile oder der gesamte Inhalt von
:file:`gui.rpy` überflüssig werden. Es empfiehlt sich, zum
Zurücksetzen der Styles :func:`gui.init` aufzurufen – danach ist
alles offen. Meist ist es sinnvoll, einige oder alle
:doc:`Spezial-Screens <screen_special>` einzubinden, damit Spieler
weiterhin Zugriff auf alle Ren'Py-Funktionen haben.


Siehe auch
==========

Weitere Informationen zur GUI findest du im Abschnitt
:doc:`Erweiterte GUI <gui_advanced>`.


.. _gui-changes:

Inkompatible GUI-Änderungen
===========================

Bei Weiterentwicklungen der GUI ändern sich gelegentlich Variablennamen.
Solche Änderungen greifen erst, wenn die GUI neu generiert wird – bis
dahin nutzt das Spiel im neuen Ren'Py weiterhin die alten Namen.

6.99.12.3
---------

* gui.default_font -> gui.text_font
* gui.name_font -> gui.name_text_font
* gui.interface_font -> gui.interface_text_font
* gui.text_xpos -> gui.dialogue_xpos
* gui.text_ypos -> gui.dialogue_ypos
* gui.text_width -> gui.dialogue_width
* gui.text_xalign -> gui.dialogue_text_xalign
