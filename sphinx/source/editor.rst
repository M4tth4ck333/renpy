.. _text-editor-integration:

===========================
Texteditor-Integration
===========================

Ren'Py nutzt einen Texteditor, damit Nutzer Spielskripte über den
Launcher bearbeiten und Fehler anzeigen lassen können. Welcher Editor
verwendet wird, lässt sich bei Bedarf anpassen.

Die Anpassung erfolgt durch das Anlegen einer ``Editor``-Klasse in einer
``.edit.py``-Datei. Diese Klasse enthält Methoden, die zur Steuerung
der Textbearbeitung aufgerufen werden.

Beim direkten Start prüft Ren'Py zuerst die Umgebungsvariable
``RENPY_EDIT_PY``, um eine ``.edit.py``-Datei zu finden. Wird eine
gefunden, nutzt Ren'Py die darin definierte ``Editor``-Klasse;
andernfalls kommt eine eingebaute Editor-Klasse zum Einsatz, die den
Editor systemabhängig startet.

Wird der Ren'Py-Launcher gestartet, durchsucht er Unterverzeichnisse
des Projektverzeichnisses und des Ren'Py-Verzeichnisses nach Dateien
der Form ``<name>.edit.py`` (zum Beispiel ``launcher/jEdit.edit.py``
und ``myeditor/MyEditor.edit.py``). Der jeweils aktuellste Editor mit
einem bestimmten ``<name>`` wird dem Entwickler in den
Launcher-Optionen angeboten. Der Launcher setzt außerdem
``RENPY_EDIT_PY`` auf die ausgewählte Datei, sodass aus dem Launcher
gestartete Spiele diesen Editor verwenden.


Eine .edit.py-Datei schreiben
----------------------------

Eine ``.edit.py``-Datei ist eine Python-Datei (kein Ren'Py-Skript), die
eine einzige Klasse namens ``Editor`` definieren muss. Ren'Py ruft
Methoden dieser Klasse auf, um die Bearbeitung auszulösen.

Der Zugriff auf den Editor erfolgt im Rahmen einer Editor-Transaktion,
die zusammengehörige Operationen bündelt. Verlangt eine Transaktion
etwa ein neues Fenster, sollen alle Dateien dieser Transaktion im
selben neuen Fenster geöffnet werden. Eine Transaktion beginnt mit dem
Aufruf von ``begin``, kann einen oder mehrere Aufrufe von
Operationsmethoden enthalten und endet mit ``end``.

Die ``.edit.py``-Datei sollte ``renpy.editor`` importieren, und die
``Editor``-Klasse sollte von ``renpy.editor.Editor`` erben. Da in
Zukunft weitere Schlüsselwortargumente zu Methoden hinzukommen können,
sollte jede definierte Methode unbekannte Schlüsselwortargumente
ignorieren. Da eine eigene ``Editor``-Unterklasse erwartet wird, sind
die Methoden mit dem Parameter ``self`` dargestellt.

.. class:: Editor

  .. method:: begin(self, new_window=False, **kwargs)

    Startet eine Editor-Transaktion.

    Ist ``new_window`` wahr, soll der Editor versuchen, ein neues Fenster
    zu öffnen; andernfalls soll die Transaktion in einem bestehenden
    Editorfenster ausgeführt werden.

  .. method:: end(self, **kwargs)

    Beendet eine Transaktion.

  .. method:: open(self, filename, line=None, **kwargs)

    Öffnet ``filename`` im Editor.

    Ist ``line`` nicht ``None``, wird versucht, den Cursor auf die Zeile
    ``line`` zu setzen.
