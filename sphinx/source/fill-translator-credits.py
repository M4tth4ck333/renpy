#!/usr/bin/env python
# @PydevCodeAnalysisIgnore

# Diese Datei ist Teil von Ren'Py. Die untenstehende Lizenz gilt ausschließlich für Ren'Py.
# Spiele und andere Projekte, die Ren'Py verwenden, können eine andere Lizenz nutzen.

# Copyright 2013 Koichi Akabe <vbkaisetsu@gmail.com>
#
# Hiermit wird unentgeltlich jeder Person, die eine Kopie dieser Software und
# der zugehörigen Dokumentationsdateien (die „Software“) erhält, die Erlaubnis
# erteilt, sie uneingeschränkt zu behandeln, einschließlich und ohne Einschränkung
# der Rechte zur Verwendung, zum Kopieren, Ändern, Zusammenführen, Veröffentlichen,
# Verbreiten, Unterlizenzieren und/oder zum Verkauf von Kopien der Software sowie
# den Personen, denen die Software überlassen wird, dies unter den folgenden
# Bedingungen zu gestatten:
#
# Der obige Urheberrechtsvermerk und diese Erlaubnis müssen in allen Kopien oder
# wesentlichen Teilen der Software enthalten sein.
#
# DIE SOFTWARE WIRD „OHNE MÄNGELGEWÄHR“ ZUR VERFÜGUNG GESTELLT, OHNE JEGLICHE
# AUSDRÜCKLICHE ODER STILLSCHWEIGENDE GEWÄHRLEISTUNG, EINSCHLIESSLICH ABER NICHT
# BESCHRÄNKT AUF DIE GEWÄHRLEISTUNG DER MARKTGÄNGIGKEIT, DER EIGNUNG FÜR EINEN
# BESTIMMTEN ZWECK UND DER NICHTVERLETZUNG VON RECHTEN DRITTER. IN KEINEM FALL
# SIND DIE AUTOREN ODER COPYRIGHT-INHABER FÜR JEGLICHE ANSPRÜCHE, SCHÄDEN ODER
# SONSTIGE HAFTUNG VERANTWORTLICH, SEI ES AUS VERTRAG, UNERLAUBTER HANDLUNG ODER
# ANDERWEITIG, DIE SICH AUS, AUS DER VERWENDUNG VON ODER IM ZUSAMMENHANG MIT DER
# SOFTWARE ERGEBEN.

import polib, os

po = polib.pofile("locale/credits/" + os.environ["LANGUAGE"] + ".po")

tc = ""

for podata in po:
    if podata.msgid == "translator-credits":
        tc = podata.msgstr
        break

if tc == "":
    tc = "???"

tc_lines = []
for line in tc.split("\n"):
    line_s = line.lstrip()
    tc_lines.append(" " * (len(line) - len(line_s)) + "* " + line_s)

tc = "\n\n".join(tc_lines)

creditsfile = open("source/credits.rst", "r")

reslines = []
for line in creditsfile:
    reslines.append(line.replace("@TRANSLATOR_CREDITS@", tc))

creditsfile.close()

creditsfile = open("source/credits.rst", "w")

for line in reslines:
    creditsfile.write(line)

creditsfile.close()
