import argparse
import hashlib
import json
import os
import re
import sqlite3

import doc
import renpy

SPHINX = renpy.config.renpy_base + "/sphinx"
DB_PATH = os.path.join(SPHINX, "docs.sqlite3")

DEPRECATED = ["ui.im."]

NOT_DEPRECATED = [
    "ui.interact",
    "ui.adjustment",
    "im.Data",
]


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class JsonDocHashDB:
    """Schlanke SQLite-Ablage für Hashes der generierten renpy.json und Doku-Einträge."""

    def __init__(self, db_path=DB_PATH):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def init_schema(self):
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS doc_artifacts (
                    path TEXT PRIMARY KEY,
                    kind TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS doc_entries (
                    section TEXT NOT NULL,
                    name TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    PRIMARY KEY (section, name)
                )
                """
            )

    def record_artifact(self, path, kind, digest):
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO doc_artifacts (path, kind, sha256)
                VALUES (?, ?, ?)
                ON CONFLICT(path) DO UPDATE SET
                    kind = excluded.kind,
                    sha256 = excluded.sha256,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (path, kind, digest),
            )

    def sync_entries(self, renpy_json):
        with self.conn:
            for section, entries in renpy_json.items():
                for name, entry in entries.items():
                    digest = sha256_text(json.dumps(entry, sort_keys=True, ensure_ascii=False))
                    kind = entry[1] if len(entry) > 1 else ""
                    self.conn.execute(
                        """
                        INSERT INTO doc_entries (section, name, kind, sha256)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT(section, name) DO UPDATE SET
                            kind = excluded.kind,
                            sha256 = excluded.sha256
                        """,
                        (section, name, kind, digest),
                    )

    def close(self):
        self.conn.close()


class LineIterator:
    def __init__(self, filename):
        self.lines = []

        self.add_lines(0, filename)

        self.skip_next = False

    def add_lines(self, indent, filename):
        """
        Zerlegt eine Datei in (Einrückung, Zeile)-Paare. Behandelt Includes
        und Leerzeilen.
        """

        filename = SPHINX + "/source/" + filename

        last_indent = 0

        with open(filename, "r") as f:
            for l in f:
                l = l.rstrip()
                line = l.lstrip(" ")

                if not line:
                    self.lines.append((last_indent, ""))
                    continue

                new_indent = indent + len(l) - len(line)

                if line.startswith(".. include::"):
                    self.add_lines(new_indent, line.split(None, 2)[2])
                    continue

                self.lines.append((new_indent, line))

                last_indent = new_indent

    def next(self):
        """
        Aktualisiert den Zeilen-Iterator auf die nächste Zeile. Gibt True zurück,
        wenn eine weitere Zeile vorhanden ist, sonst False.
        """

        if self.skip_next:
            self.skip_next = False
            return True

        if self.lines:
            self.indent, self.line = self.lines.pop(0)
            return True
        else:
            return False

    def skip(self):
        """
        Überspringt den nächsten Aufruf von .next().
        """

        self.skip_next = True


def early_substitutions(s):
    """
    Ersetzungen, die auf eine Zeile angewendet werden, bevor geprüft wird,
    ob sie Code enthält.
    """

    s = s.replace(".. warning::", "**Warnung:**")
    s = s.replace(".. note::", "**Hinweis:**")
    s = s.replace(".. seealso::", "Siehe auch:")
    s = s.replace(".. attribute::", "Attribut")

    return s


def rst_to_markdown(s):
    """
    Wandelt eine reStructuredText-Zeichenkette in Markdown um.
    """

    # Ersetzt :kind:`code` durch `code`.
    s = re.sub(r":\w+:`(.*?)\s*(<.*?>)?`", r"\1", s)

    return s


class Documentation:
    def __init__(self):
        self.renpy = {}
        self.config = {}
        self.internal = {}

        for i in os.listdir(SPHINX + "/source"):
            if i.endswith(".rst"):
                basename = i[:-4]
                li = LineIterator(i)
                self.parse_file(basename, li)

        self.output("renpy", "image", "black", ' = Solid("#000")', "Eine rein schwarze Farbe.")

    def parse_file(self, basename, li):
        """
        Parst eine Datei und aktualisiert die Dokumentation mit ihrem Inhalt.

        `basename`
            Basisname der Datei ohne Erweiterung.

        `li`
            LineIterator-Instanz mit den Zeilen der Datei.
        """

        while li.next():
            m = re.match(r"..\s*(\w+)::\s*([\.\w]+)(.*)", li.line)

            if m and m.group(1) in {"function", "class", "var"}:
                self.parse_name(basename, m.group(1), m.group(2), m.group(3), li)

    def parse_name(self, basename, kind, name, rest, li):
        """
        Parst eine Namensdeklaration.

        `basename`
            Basisname der Datei ohne Erweiterung.

        `kind`
            Art der Deklaration: "function", "class" oder "var".

        `name`
            Name der Deklaration.

        `rest`
            Rest der Deklarationszeile.
        """

        indent = None

        body = ""

        while li.next():
            if indent is None:
                if not li.line:
                    continue
                indent = li.indent

            if li.indent < indent:
                li.skip()
                break

            # Auf :: am Ende für einen Codeblock prüfen.
            line = li.line

            line = early_substitutions(line)

            if line.endswith("::"):
                line = line[:-2]
                code = True
            else:
                code = False

            line = rst_to_markdown(line)
            body += line + "\n"

            # Codeblock verarbeiten.
            if code:
                body += "\n"
                body += "```\n"

                # Leerzeilen überspringen.
                while li.next():
                    if li.line:
                        li.skip()
                        break

                code_indent = li.indent

                while li.next():
                    if li.indent < code_indent:
                        li.skip()
                        break

                    body += " " * (li.indent - code_indent) + li.line + "\n"

                body += "```\n"
                body += "\n"

        self.output(basename, kind, name, rest, body)

    def output(self, basename, kind, name, rest, body):
        """
        Schreibt eine Deklaration in das passende Dictionary.

        `basename`
            Basisname der Datei ohne Erweiterung.

        `kind`
            Art der Deklaration: "function", "class" oder "var".

        `name`
            Name der Deklaration.

        `rest`
            Rest der Deklarationszeile.

        `body`
            Inhalt der Deklaration.
        """

        accessKind = kind

        origin = "renpy"

        for i in DEPRECATED:
            if name.startswith(i):
                origin = "deprecated"

        for i in NOT_DEPRECATED:
            if name == i:
                origin = "renpy"

        if name in doc.actions:
            accessKind = "Action"

        entry = [origin, kind, rest.strip(), "", accessKind, body]

        if basename == "config":
            self.config[name] = entry
        elif name.startswith("renpy."):
            self.renpy[name] = entry
        else:
            self.internal[name] = entry

    def check_namespaces(self):
        """
        Prüft, ob alle Namensräume mindestens einen Dokumentationseintrag haben.
        """

        namespaces = set()

        for name in list(self.renpy.keys()) + list(self.config.keys()):
            if "." not in name:
                continue

            namespace = name.rpartition(".")[0]
            namespaces.add(namespace)

        for i in sorted(namespaces):
            if i in {"_preferences", "emscripten", "renpy.audio"}:
                continue

            if i not in self.renpy and i not in self.config and i not in self.internal:
                print("Namespace", i, "is not documented.")


def build_parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_PATH, help="Pfad zur SQLite-Hash-Datenbank.")
    ap.add_argument("--out", default=SPHINX + "/renpy.json", help="Zieldatei für renpy.json.")
    return ap


def main(argv=None):
    ap = build_parser()

    if argv is not None:
        args = ap.parse_args(argv)
    elif "get_ipython" in globals() and callable(globals()["get_ipython"]) and globals()["get_ipython"]() is not None:
        args, _ = ap.parse_known_args([])
    else:
        args = ap.parse_args()

    d = Documentation()

    def sort(mapping):
        return {k: mapping[k] for k in sorted(mapping)}

    renpy_json = {
        "config": sort(d.config),
        "renpy": sort(d.renpy),
        "internal": sort(d.internal),
    }

    serialized = json.dumps(renpy_json, indent=2)
    digest = sha256_text(serialized)

    with open(args.out, "w") as f:
        f.write(serialized)

    db = JsonDocHashDB(args.db)
    db.init_schema()
    try:
        db.record_artifact(args.out, "renpy_json", digest)
        db.sync_entries(renpy_json)
    finally:
        db.close()

    d.check_namespaces()


if __name__ == "__main__":
    main()
