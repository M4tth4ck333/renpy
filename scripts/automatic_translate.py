#!/usr/bin/env python3

import os
import deepl
import argparse
import ast
import re

# Zeichenketten, die nicht über DeepL übersetzt werden sollen.
BLOCKLIST = """
Opendyslexic
game
base
images
audio
gui
(transform)
(transition)
gl tearing
Tearing
labels
Play Bundle
Universal APK
Visual Studio Code
Atom
jEdit
Tab
Android
iOS
iPhone
iPad
## Windows: %APPDATA\RenPy\<config.save_directory>
"""

BLOCKLIST = set(i.strip() for i in BLOCKLIST.split("\n") if i.strip())

if "DEEPL_TOKEN" not in os.environ:
    raise Exception("Bitte die Umgebungsvariable DEEPL_TOKEN auf deinen DeepL-API-Schlüssel setzen.")

tl = deepl.Translator(os.environ["DEEPL_TOKEN"])


def add_tags(s):
    """Schützt Ren'Py-Platzhalter (`{...}` und `[...]`) mit HTML-Spans vor DeepL."""
    pos = 0

    rv = ""

    def consume():
        nonlocal pos
        pos += 1
        return s[pos - 1]

    def peek():
        return s[pos]

    while pos < len(s):
        c = consume()

        if c == "{":
            # Escapete Doppelklammern unverändert lassen.
            if peek() == "{":
                consume()
                rv += "{{"

                continue

            rv += '<span translate="no">{'

            while True:
                c = consume()
                rv += c

                if c == "}":
                    break

            rv += "</span>"
            continue

        if c == "[":
            # Escapete Doppelklammern unverändert lassen.
            if peek() == "[":
                consume()
                rv += "[["

                continue

            rv += '<span translate="no">['

            count = 1

            while count:
                c = consume()
                rv += c

                if c == "[":
                    count += 1

                if c == "]":
                    count -= 1

            rv += "</span>"

            continue

        rv += c

    # rv = rv.replace("Ren'Py", "<span translate=\"no\">Ren'Py</span>")
    rv = rv.replace('</span><span translate="no">', "")

    return rv


def translate(s, lang, source_fn):
    """Übersetzt eine einzelne Zeichenkette mit DeepL unter Erhalt von Tags/Präfixen."""
    if not s:
        return s

    if "APPDATA" in s:
        return s

    if "$HOME" in s:
        return s

    if s.startswith("## http"):
        return s

    if s in BLOCKLIST:
        return s

    # Bei Konsolen- oder Kommentarzeilen das Präfix vor der Übersetzung abtrennen.
    if "00console" in source_fn:
        prefix, delim, s = s.rpartition(": ")
    elif s.startswith("## "):
        prefix, delim, s = s.partition(" ")
    else:
        prefix = ""
        delim = ""

    # XML-/HTML-Sonderzeichen escapen, bevor `translate="no"`-Tags eingefügt werden.
    s = s.replace("&", "&amp;")
    s = s.replace("<", "&lt;")
    s = s.replace(">", "&gt;")

    s = add_tags(s)

    s = tl.translate_text(s, source_lang="EN", target_lang=lang, tag_handling="html").text
    s = s.replace('<span translate="no">', "")
    s = s.replace("</span>", "")

    s = s.replace("&lt;", "<")
    s = s.replace("&gt;", ">")
    s = s.replace("&amp;", "&")

    s = prefix + delim + s

    return s


def translate_lines(s, lang, source_fn):
    """Übersetzt einen mehrzeiligen String zeilenweise."""
    rv = []

    for l in s.split("\n"):
        rv.append(translate(l, lang, source_fn))

    return "\n".join(rv)


def quote_unicode(s):
    """Escapet Steuerzeichen und gibt die Zeichenkette in doppelten Anführungszeichen zurück."""
    s = s.replace("\\", "\\\\")
    s = s.replace('"', '\\"')
    s = s.replace("\a", "\\a")
    s = s.replace("\b", "\\b")
    s = s.replace("\f", "\\f")
    s = s.replace("\n", "\\n")
    s = s.replace("\r", "\\r")
    s = s.replace("\t", "\\t")
    s = s.replace("\v", "\\v")

    return f'"{s}"'


def process_file(fn, language, only_strings=[]):
    """Verarbeitet eine Ren'Py-Übersetzungsdatei (`old`/`new`-Paare) und ergänzt Übersetzungen."""
    def should_translate(s):
        if "{#" in s:
            return False

        if only_strings and s not in only_strings:
            return False

        return True

    print("Übersetze", fn, "nach", language)

    result = []

    source_fn = ""
    old = ""

    with open(fn) as f:
        lines = f.readlines()

    for l in lines:
        if l.startswith("    old"):
            result.append(l)
            old = ast.literal_eval(l.strip().partition(" ")[2])

        elif l.startswith("    new"):
            new = ast.literal_eval(l.strip().partition(" ")[2])
            orig_new = new

            if ((not new) or (new == old)) and should_translate(old):
                new = translate_lines(old, language, source_fn)

                if new != old or new != orig_new:
                    if new != old:
                        result.append("    # Automatische Übersetzung.\n")

                    new = quote_unicode(new)
                    l = f"    new {new}\n"

            result.append(l)

        else:
            if m := re.match(r"    (.*):\d+$", l):
                source_fn = m.group(1)

            result.append(l)

    with open(fn, "w") as f:
        f.write("".join(result))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("language")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--string", help="Übersetzt eine einzelne Zeichenkette.", dest="string", action="append")

    args = ap.parse_args()

    for fn in args.files:
        process_file(fn, args.language, args.string)


if __name__ == "__main__":
    main()
