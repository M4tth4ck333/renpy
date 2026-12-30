Umgang mit Anzeigeproblemen (Dealing With Display Problems)
---------------------------------------------------------

Beim Start (On Startup)
^^^^^^^^^^^^^^^^^^^^^^^

Ren'Py setzt voraus, dass dein Computer über funktionierende
Hardware-Grafikbeschleunigung verfügt – etwa eine GPU oder eine CPU mit
integrierter Grafik. Ren'Py wählt automatisch und der Reihe nach aus
den folgenden Renderern.

Dies sind die klassischen Renderer, die von Ren'Py 6.13 bis Ren'Py 7.4
verwendet wurden. Sie sind in Spielen ab 7.4, die modellbasiertes
Rendering erfordern, unter Umständen nicht verfügbar und wurden in
Ren'Py 8.4 vollständig entfernt.

1. ``gl``: OpenGL 2.0 oder höher.
2. ``angle``: Windows, DirectX 9 oder DirectX 11.
3. ``gles``: OpenGL ES 3.0.

Dies sind die modellbasierten Renderer ab Ren'Py 7.4.

4. ``gl2``: OpenGL 3.3 mit Fallback auf OpenGL 2.0.
5. ``angle2``: Windows, DirectX 11 ab Feature-Level 10_0 oder höher.
6. ``gles2``: OpenGL ES 3.0.

Ältere Ren'Py-Versionen unterstützten einen Software-Renderer; dieser
wurde jedoch entfernt.

Ein kleiner Teil der Systeme kann beim Ausführen hardwarebeschleunigter
Ren'Py-Spiele Probleme aufweisen. Diese Probleme sind oft auf fehlerhafte
Grafiktreiber zurückzuführen – dein erster Schritt zur Behebung sollte
daher die Suche nach einem Update für deine Grafikkartentreiber sein.

Behebt ein Treiber-Update das Problem nicht, solltest du den
Video-Renderer wie folgt wechseln:

1. Halte beim Starten von Ren'Py die Umschalttaste (Shift) gedrückt oder
   drücke nach dem Start ``Shift+G``.
2. Wähle im angezeigten Menü „Graphics Acceleration“ den gewünschten
   Renderer aus.
3. Wähle „Quit“ und starte Ren'Py neu.

Wir empfehlen, die GL- und ANGLE-Renderer zu testen. Die GLES-Renderer
funktionieren auf Desktop-Hardware unter Umständen nicht.

Nach Standby / Ruhezustand (On Suspend/Resume)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Es gab Berichte über Systeme, die nach dem Versetzen in den Standby- oder
Ruhezustand und dem Aufwecken Texturen verlieren. Das liegt vermutlich am
Computer oder dessen Gerätetreibern; du kannst Ren'Py jedoch zwingen,
Texturen neu zu laden, indem du die Fenstergröße änderst oder mit der
Taste ``F`` zwischen Vollbild- und Fenstermodus wechselst.

Flimmern auf Displays mit variabler Bildwiederholrate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Auf einigen Systemen mit Displays mit variabler Bildwiederholrate (wie
G-Sync oder FreeSync) kann beim Wechsel der Bildwiederholrate sichtbares
Flimmern auftreten. Das ist eine Eigenschaft des Displays. Standardmäßig
drosselt Ren'Py bei statischem Bild die Framerate auf 5 FPS, um den
Stromverbrauch zu senken.

Um diese Stromsparfunktion zu deaktivieren, drücke im laufenden Spiel
``Shift+G``, gehe zum Bereich „Powersave“ und wähle „Disable“.
Anschließend kannst du „Return“ wählen und das Spiel fortsetzen –
trotz des Hinweises, dass Änderungen erst beim nächsten Programmstart
wirksam werden, greift diese Änderung sofort.
