from __future__ import absolute_import, division, print_function, unicode_literals

import hashlib
import os
import re
import sqlite3
import textwrap

import renpy

DB_PATH = "docs.sqlite3"


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _record_artifact(db_path, path, kind, content):
    digest = sha256_text(content)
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
                (path, kind, digest),
            )
    finally:
        conn.close()


def _write_and_hash(path, kind, content, db_path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as outf:
        outf.write(content)
    _record_artifact(db_path, path, kind, content)


def shaders(incdir="source/inc", db_path=DB_PATH):
    parts = list(renpy.gl2.gl2shadercache.shader_part.values())
    parts.sort(key=lambda x: x.name)

    vertex_priorities = []
    fragment_priorities = []

    for sp in parts:
        if sp.name == "renpy.ftl":
            continue

        for prio, _, _ in sp.vertex_parts:
            vertex_priorities.append((prio, sp.name))

        for prio, _, _ in sp.fragment_parts:
            fragment_priorities.append((prio, sp.name))

    fragment_priorities.sort()
    vertex_priorities.sort()

    vertex_lines = [f"| {prio}. :ref:`{name} <shader-{name}>`" for prio, name in vertex_priorities]
    _write_and_hash(
        os.path.join(incdir, "shadervertexpriorities"),
        "shader_vertex_priorities",
        "\n".join(vertex_lines) + ("\n" if vertex_lines else ""),
        db_path,
    )

    fragment_lines = [f"| {prio}. :ref:`{name} <shader-{name}>`" for prio, name in fragment_priorities]
    _write_and_hash(
        os.path.join(incdir, "shaderfragmentpriorities"),
        "shader_fragment_priorities",
        "\n".join(fragment_lines) + ("\n" if fragment_lines else ""),
        db_path,
    )

    source_lines = []

    def p(s=""):
        source_lines.append(s)

    def indented(s):
        dedented = textwrap.dedent(s)
        for line in dedented.split("\n"):
            source_lines.append("    " + line)

    for sp in parts:
        if sp.name == "renpy.ftl":
            continue

        header = f"{sp.name}"

        p(f".. _shader-{sp.name}:")
        p("")

        p(header)
        p("-" * len(header))

        if sp.raw_variables:
            p("Variables::")
            indented(sp.raw_variables)

        if sp.uniform_defaults:
            p("Defaults::")
            p("")

            for k, v in sorted(sp.uniform_defaults.items()):
                if callable(v):
                    p(f"    {k} = {getattr(v, '__name__', repr(v))}()")
                else:
                    p(f"    {k} = {v!r}")

            p("")

        if sp.vertex_functions:
            p("Vertex functions::")
            indented(sp.vertex_functions)

        for prio, _, s in sorted(sp.vertex_parts):
            p(f"Vertex shader (priority {prio})::")
            indented(s)

        if sp.fragment_functions:
            p("Fragment functions::")
            indented(sp.fragment_functions)

        for prio, _, s in sorted(sp.fragment_parts):
            p(f"Fragment shader (priority {prio})::")
            indented(s)

    _write_and_hash(
        os.path.join(incdir, "shadersource"),
        "shader_source",
        "\n".join(source_lines) + ("\n" if source_lines else ""),
        db_path,
    )


def textshaders(incdir="source/inc", db_path=DB_PATH):
    lines = []

    for name, shader in sorted(renpy.config.textshaders.items()):
        if not shader.doc:
            continue

        doc = textwrap.dedent(shader.doc)
        uniforms = {u: v for u, v in shader.uniforms}

        def replace_uniform(m):
            u = m.group(1)[1:-1]
            value = uniforms[u]
            u = u.replace("u_textshader_" + name + "_", "u__")

            if isinstance(value, renpy.display.displayable.Displayable):
                value = "..."
            else:
                value = repr(value)

            return f"`{u}` = {value}"

        doc = re.sub(r"(`u_.*?`)", replace_uniform, doc)

        lines.append(f".. textshader:: {name}")
        lines.append("")

        for i in doc.split("\n"):
            lines.append(f"    {i}")

        if not shader.include_default:
            lines.append("")
            lines.append("    Using this shader will prevent the default text shader from being used.")

        lines.append("")

    out_path = os.path.join(incdir, "builtintextshaders")
    _write_and_hash(out_path, "builtin_text_shaders", "\n".join(lines), db_path)
