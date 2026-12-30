Raspberry Pi und andere SBCs (Raspberry Pi and Other SBCs)
==========================================================

Ren'Py bietet eingeschränkte Unterstützung für die Ausführung auf dem
Raspberry Pi sowie auf anderen Single-Board-Computern (SBCs). Der Betrieb
wurde unter anderem auf dem Raspberry Pi 3B gezeigt, kann aber auch auf
anderen Modellen – etwa neueren Raspberry-Pi-Generationen oder vergleichbaren
ARM-/RISC-V-SBCs – funktionieren.

Wichtig ist, dass der Raspberry Pi und viele andere SBCs selbst im Vergleich
zu iOS- und Android-Smartphones stark ressourcenbeschränkt sind. Daher läuft
nicht jedes Ren'Py-Spiel gut – oder überhaupt – auf einem SBC. Zudem kann
Ren'Py abstürzen, wenn ein Spiel mehr RAM anfordert, als dem System zur
Verfügung steht.

Ist der SBC korrekt konfiguriert, sollte Ren'Py über die hardwareseitige
OpenGL-ES-Unterstützung des Geräts laufen. Dadurch gelten dieselben
Einschränkungen wie auf Android und iOS, insbesondere dass
:propref:`focus_mask` nicht funktioniert.


Konfiguration von Raspberry Pi und SBCs
---------------------------------------

Vor dem Start von Ren'Py sollte der Raspberry Pi über ``raspi-config``
angepasst werden (die genannten Optionen liegen je nach Firmware-Stand unter
den erweiterten bzw. Anzeige-Optionen):

- Memory Split: ``256 MB``
- Auflösung (Resolution): ``1280x720`` oder kleiner
- GL Driver: ``GL (Fake KMS)`` (auf aktuellen Kerneln/Images ggf. KMS bzw.
  der Standard-Mesa-Treiber des jeweiligen Boards)

Nach dem Ändern der Einstellungen den SBC neu starten.

Auf SBCs ohne ``raspi-config`` (etwa anderen ARM- oder RISC-V-Boards unter
Linux) gelten dieselben Zielwerte sinngemäß:

- Ausreichend Grafikspeicher bzw. CMA/DRM-Buffer bereitstellen (z. B. über
  Device-Tree-/Kernel-Parameter),
- Ausgabeauflösung auf ``1280x720`` oder darunter begrenzen,
- funktionierende Mesa-/OpenGL-ES-Treiber (z. B. Panfrost, Lima, Freedreno
  oder VC4/V3D) sicherstellen.


Ren'Py konfigurieren
--------------------

Für den Betrieb auf einem Raspberry Pi wird das ARM-Linux-SDK benötigt.
Diese Ren'Py-Variante enthält Unterstützung für alle übrigen Plattformen und
kann ab Ren'Py 7.5 über die Download-Seiten bezogen werden.

Nach dem Herunterladen das ARM-Linux-SDK entpacken und in das neu
erstellte Verzeichnis wechseln.

Auf anderen SBCs hängt die Lauffähigkeit von Architektur und
C-Bibliothek ab:

- **ARM64 / AArch64-SBCs:** Das ARM-Linux-SDK nutzen, sofern die
  Laufzeitumgebung 32-Bit-/64-Bit-Kompatibilität bereitstellt; auf
  abweichenden Distributionen können fehlende Shared Libraries oder
  SDL-/EGL-Abhängigkeiten auftreten.
- **32-Bit-ARMv7-SBCs:** Nur einsetzen, wenn das jeweilige SDK-Build für
  ``armhf``/ARMv7 ausgelegt ist.
- **RISC-V- oder Nicht-Linux-SBCs:** Offizielle Ren'Py-Binaries decken
  diese Zielarchitekturen in der Regel nicht nativ ab; dort sind eigene
  Builds oder alternative Laufzeitpfade erforderlich.


Ein Spiel starten
-----------------

Da der Raspberry Pi – und vergleichbare SBCs – nur begrenzte Ressourcen
besitzt, empfiehlt es sich, auf den Ren'Py-Launcher zu verzichten. Starte
das Projekt stattdessen direkt über ``renpy.sh``::

    ./renpy.sh /path/to/project

Derselbe Ansatz lässt sich verwenden, um Ren'Py-Spiele auszuführen, die den
Raspberry Pi oder den jeweiligen SBC nicht direkt unterstützen.
