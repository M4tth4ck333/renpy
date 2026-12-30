python early:
    config.generating_documentation = True

init 1000000 python:
    import hashlib
    import sqlite3
    import doc
    import shaderdoc
    import renpy_json

    # Für wiederholte Läufe in IPython3 Puffer zurücksetzen.
    if hasattr(doc, "reset_state"):
        doc.reset_state()

    # Nur im dedizierten Doc-Lauf aktivieren; killt in IPython3 sonst Introspection/Init.
    _in_ipython = "get_ipython" in globals() and callable(globals()["get_ipython"]) and globals()["get_ipython"]() is not None
    if not _in_ipython:
        del object.__init__

    srcdir = "source"
    if os.path.isdir("sphinx") and os.path.split(os.getcwd())[-1] == "renpy":
        srcdir = os.path.join("sphinx", "source")  # Aus renpy/ heraus gestartet; CWD nutzt Sphinx-Projekt.

    incdir = os.path.join(srcdir, "inc")
    db_path = os.path.join(os.path.dirname(srcdir) if os.path.basename(srcdir) == "source" else ".", "docs.sqlite3")

    def _record_file_hash(path, kind):
        digest = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                digest.update(chunk)

        conn = sqlite3.connect(db_path)
        try:
            with conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS doc_artifacts (
                        path TEXT PRIMARY KEY,
                        kind TEXT NOT NULL,
                        sha256 TEXT NOT NULL,
                        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )
                conn.execute(
                    """
                    INSERT INTO doc_artifacts (path, kind, sha256)
                    VALUES (?, ?, ?)
                    ON CONFLICT(path) DO UPDATE SET
                        kind = excluded.kind,
                        sha256 = excluded.sha256,
                        updated_at = CURRENT_TIMESTAMP
                    """,
                    (path, kind, digest.hexdigest()),
                )
        finally:
            conn.close()

    shaderdoc.shaders(incdir=incdir)
    shaderdoc.textshaders(incdir=incdir)

    doc.scan_section("", renpy.store)
    doc.scan_section("renpy.", renpy)
    doc.scan_section("renpy.music.", renpy.music)
    doc.scan_section("renpy.audio.filter.", renpy.audio.filter)
    doc.scan_section("theme.", theme)
    doc.scan_section("layout.", layout)
    doc.scan_section("define.", define)
    doc.scan_section("ui.", ui)
    doc.scan_section("im.", im)
    doc.scan_section("im.matrix.", im.matrix)
    doc.scan_section("build.", build)
    doc.scan_section("updater.", updater)
    doc.scan_section("iap.", iap)
    doc.scan_section("achievement.", achievement)
    doc.scan_section("gui.", gui)
    doc.scan_section("layeredimage.", layeredimage)
    doc.scan_section("Matrix.", Matrix)
    doc.scan_section("achievement.steam.", _renpysteam)

    doc.write_line_buffer(incdir=incdir, db_path=db_path)
    doc.write_keywords(srcdir=srcdir, db_path=db_path)

    doc.scan_docs(srcdir=srcdir, incdir=incdir)
    doc.write_reserved(doc.builtins, os.path.join(incdir, "reserved_builtins"), False)
    doc.write_reserved(store, os.path.join(incdir, "reserved_renpy"), True)

    doc.write_pure_const(incdir=incdir)
    doc.write_easings(_warper, incdir=incdir)
    doc.write_tq(srcdir=srcdir)

    doc.check_dups(raise_exit=not _in_ipython)

    console_commands = _console.help(None, True).replace("\n ", "\n\n* ")
    console_path = os.path.join(incdir, "console_commands")
    with open(console_path, "w") as f:
        f.write(console_commands)
    _record_file_hash(console_path, "console_commands")

    renpy_json.main(["--db", db_path, "--out", os.path.join(os.path.dirname(srcdir), "renpy.json")])

    if not _in_ipython:
        raise SystemExit
