================
HTTPS/HTTP-Abruf
================

Ren'Py unterstützt das Abrufen von Informationen über HTTP und HTTPS
mithilfe der Funktion ``renpy.fetch``. Diese Funktion:

- unterstützt ``GET``-, ``POST``- und ``PUT``-Anfragen,
- unterstützt das Senden von Daten oder JSON an den Server per
  ``POST`` oder ``PUT``,
- kann das Ergebnis als Bytes, String oder JSON-Objekt zurückgeben.

Die ``fetch``-Funktion ist für die Verwendung im Haupt-Thread von
Ren'Py nach dem Spielstart gedacht. Sie funktioniert auf Desktop,
Mobilgeräten sowie auf der Web-Plattform. Auf der Web-Plattform muss
der Server bei Anfragen an einen anderen Server als den, von dem das
Spiel ursprünglich ausgeliefert wurde, `CORS
<https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS>`__
unterstützen.

Als ganz einfaches Beispiel ruft dies Neuigkeiten von einem Server ab::

    $ news = renpy.fetch("https://example.com/news.txt", result="text")
    "Here's the news: [news]"

Und dies sendet JSON an einen Server und empfängt JSON zurück::

    $ result = renpy.fetch("https://example.com/api", json={"name": "Ren'Py"}, result="json")

Wie bei jeder Anwendung, die über das Netzwerk kommuniziert, muss bei
der Verwendung von ``renpy.fetch`` die Sicherheit bedacht werden –
insbesondere beim Anzeigen von auf diesem Weg erhaltenen Medien.
(Ren'Py ist im Allgemeinen nicht gegen bösartige Bild-, Video- und
Audiodateien gehärtet.)

Der Fortschritt laufender Fetch-Anfragen lässt sich über den Balkenwert
:class:`FetchProgressValue` anzeigen.

.. include:: inc/fetch

Requests
--------

Auf Desktop und Mobilgeräten bringt Ren'Py die Bibliothek `Requests
<https://requests.readthedocs.io/>`__ mit. Sie ist leistungsfähiger,
integriert sich aber nicht so gut wie ``renpy.fetch``. (Beispielsweise
ruft Ren'Py beim Warten auf Daten :func:`renpy.pause` auf, während
``requests`` blockiert, was zu Problemen wie stockendem Audio führen
kann.)
