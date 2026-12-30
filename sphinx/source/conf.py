# -*- coding: utf-8 -*-
#
# Konfigurationsdatei für den Dokumentations-Build der Ren'Py Visual Novel Engine,
# erstellt mit sphinx-quickstart am Di, 15. Jun 17:02:51 2010.
#
# Diese Datei wird mit execfile() ausgeführt, wobei das enthaltende Verzeichnis
# als aktuelles Arbeitsverzeichnis gesetzt ist.
#
# Hinweis: Es sind nicht alle möglichen Konfigurationswerte in dieser automatisch
# erzeugten Datei enthalten.
#
# Alle Konfigurationswerte haben einen Standardwert; auskommentierte Werte
# dienen zur Veranschaulichung des Standards.

import sys
import os

# import sphinx_rtd_theme
import datetime


# Versionsinformationen aus Ren'Py einlesen.
try:
    sys.path.insert(0, "../..")
    import renpy
    import renpy.versions

    version = ".".join(str(i) for i in renpy.version_tuple[:3])
    release = renpy.version_only
    public_release_version = renpy.versions.get_release_version()

except Exception as e:
    print(f"Ren'Py konnte nicht importiert werden ({e}). Versionsinformationen sind nicht verfügbar.")

    version = "0.0.0"
    release = "0.0.0"
    public_release_version = "0.0.0"


# Falls Erweiterungen (oder mit autodoc zu dokumentierende Module) in einem anderen
# Verzeichnis liegen, diese hier zu sys.path hinzufügen. Bei relativem Pfad zum
# Dokumentations-Stammverzeichnis os.path.abspath verwenden wie unten.
sys.path.append(os.path.abspath("."))

# -- Allgemeine Konfiguration ------------------------------------------------

# Falls eine Mindestversion von Sphinx erforderlich ist, hier angeben.
# needs_sphinx = '1.0'

# Sphinx-Erweiterungen als Strings angeben (sphinx.ext.* oder eigene).
extensions = [
    "sphinx.ext.todo",
    "sphinx.ext.extlinks",
    "sphinx.ext.ifconfig",
    "renpydoc",
    "sphinx.ext.intersphinx",
    "sphinx_rtd_theme",
    "sphinx_rtd_dark_mode",
    "sphinx_tabs.tabs",
]

# Pfade zu Vorlagen (Templates) relativ zu diesem Verzeichnis.
templates_path = ["_templates"]

# Dateiendung der Quelldateien.
source_suffix = ".rst"

# Kodierung der Quelldateien.
# source_encoding = 'utf-8-sig'

# Haupt-Dokument mit dem toctree.
master_doc = "index"

# Allgemeine Projektinformationen.
project = "Ren'Py Visual Novel Engine"
copyright = "2012-{}, Tom Rothamel".format(datetime.date.today().year)

# Versionsinformationen für das Projekt; dient als Ersatz für |version| und |release|
# sowie an diversen anderen Stellen in den erzeugten Dokumenten.
#
# Kurzversion X.Y.

version = ".".join(str(i) for i in renpy.version_tuple[:3])

# Vollständige Version inklusive Alpha-/Beta-/RC-Tags.
release = renpy.version_only

# Sprache für automatisch erzeugte Sphinx-Inhalte (siehe Doku für unterstützte Sprachen).
# language = None

# Zwei Optionen zum Ersetzen von |today|: entweder einen nicht-leeren Wert setzen
# oder today_fmt als Formatstring für strftime verwenden.
# today = ''
# Else, today_fmt is used as the format for a strftime call.
# today_fmt = '%B %d, %Y'

# Muster (relativ zum Quellverzeichnis) für Dateien und Verzeichnisse, die bei
# der Suche nach Quelldateien ignoriert werden sollen.
exclude_patterns = []

# Standard-Rolle für reST (`text`) in allen Dokumenten.
# default_role = None

# Bei True wird '()' an :func:-Querverweistexte angehängt.
# add_function_parentheses = True

# Bei True wird der aktuelle Modulname allen Beschreibungseinheiten vorangestellt (z. B. .. function::).
# add_module_names = True

# Bei True werden sectionauthor- und moduleauthor-Direktiven in der Ausgabe angezeigt.
# show_authors = False

# Name des Pygments-Stils für Syntax-Highlighting.
pygments_style = "default"

# Liste ignorierter Präfixe für die Modulindex-Sortierung.
# modindex_common_prefix = []

# -- Optionen für die HTML-Ausgabe --------------------------------------------

# Theme für HTML- und HTML-Help-Seiten (siehe Doku für eingebaute Themes).
# html_theme = 'sphinxdoc'
html_theme = "sphinx_rtd_theme"

# Theme-spezifische Optionen zur weiteren Anpassung des Erscheinungsbilds.
html_theme_options = {"sticky_navigation": False}

# Pfade zu benutzerdefinierten Themes relativ zu diesem Verzeichnis.
# html_theme_path = sphinx_bootstrap_theme.get_html_theme_path() + [ '.' ]

# Name für diese Sphinx-Dokumentation; bei None "<project> v<release> documentation".
html_title = "Ren'Py Documentation"

# Kürzerer Titel für die Navigationsleiste; Standard ist html_title.
# html_short_title = None

# Bilddatei (relativ zu diesem Verzeichnis) oben in der Seitenleiste.
html_logo = "navbar-logo.png"

# Favicon im ICO-Format (16x16 oder 32x32 Pixel) aus dem statischen Pfad.
# html_favicon = None

html_baseurl = "https://www.renpy.org/doc/html/"

# Pfade zu statischen Dateien (z. B. Stylesheets); werden nach eingebauten
# Dateien kopiert, sodass z. B. default.css diese überschreibt.
html_static_path = ["_static"]

# Falls nicht leer, wird am Seitenende ein „Last updated on:“-Zeitstempel eingefügt.
# html_last_updated_fmt = '%b %d, %Y'

# Bei True wandelt SmartyPants Anführungszeichen und Bindestriche typografisch um.
html_use_smartypants = False

# Benutzerdefinierte Sidebar-Zuordnungen.
# html_sidebars = {}
# html_sidebars = { '**': ['localtoc.html' ] }

html_css_files = [
    "custom.css",
]

# Zusätzliche Templates für HTML-Seiten.
# html_additional_pages = {}

# Bei False werden keine Modulindizes erzeugt.
# html_domain_indices = True

# Bei False wird kein Index erzeugt.
# html_use_index = True

# Bei True wird der Index in Einzeldateien pro Buchstabe aufgeteilt.
# html_split_index = False

html_context = {
    "display_github": True,
    "github_user": "renpy",
    "github_repo": "renpy",
    "github_version": "master/sphinx/source/",
}

# Bei True werden Links zu den reST-Quellen auf den Seiten hinzugefügt.
html_show_sourcelink = False

# Bei True wird „Created using Sphinx“ im HTML-Footer angezeigt (Standard: True).
# html_show_sphinx = True

# Bei True wird „(C) Copyright ...“ im HTML-Footer angezeigt (Standard: True).
html_show_copyright = False

# Falls gesetzt, wird eine OpenSearch-Beschreibungsdatei erzeugt und verlinkt.
# html_use_opensearch = ''

# Falls nicht leer, Dateinamenserweiterung für HTML-Dateien (z. B. ".xhtml").
# html_file_suffix = ''

html_permalinks = True
html_permalinks_icon = " link"

locale_dirs = ["locale/"]


latex_documents = [
    ("index", "all.tex", "Ren'Py Visual Novel Engine Reference Manual", "", "manual"),
]

# Bilddatei (relativ zu diesem Verzeichnis) oben auf der Titelseite.
latex_logo = "logo.png"


# -- Optionen für die EPUB-Ausgabe --------------------------------------------

# Bibliografische Dublin-Core-Informationen.
epub_title = "The Ren'Py Visual Novel Engine"
epub_author = ""
epub_publisher = ""
epub_copyright = copyright


# -- Weitere Optionen ---------------------------------------------------------

highlight_language = "renpy"

extlinks = {
    "lpbug": ("https://bugs.launchpad.net/renpy/+bug/%s", "launchpad bug %s"),
    "ghbug": ("https://github.com/renpy/renpy/issues/%s", "github bug %s"),
}

rst_prolog = f"""\
.. |PGS4A| replace:: RAPT
.. |PGS4A_URL| replace:: http://www.renpy.org/dl/android/
.. |RELEASE_VERSION| replace:: {renpy.versions.get_release_version()}
"""


def setup(app):
    app.add_config_value("is_renpy", "", True)
    app.add_config_value("renpy_figures", "", True)


is_renpy = "renpy"
renpy_figures = "figures" if ("RENPY_NO_FIGURES" not in os.environ) else ""


default_dark_mode = False
