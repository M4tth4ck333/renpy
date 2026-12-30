#!/usr/bin/env python

# Copyright 2004-2026 Tom Rothamel <pytom@bishoujo.us>
#
# Permission is hereby granted, free of charge, to any person
# obtaining a copy of this software and associated documentation files
# (the "Software"), to deal in the Software without restriction,
# including without limitation the rights to use, copy, modify, merge,
# publish, distribute, sublicense, and/or sell copies of the Software,
# and to permit persons to whom the Software is furnished to do so,
# subject to following conditions:
#
# The above copyright notice and this permission notice shall be
# included in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
# LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
# OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
# WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

from contextlib import contextmanager
import os
import sqlite3
import sys
import time
from pathlib import Path
from typing import Any, Callable, cast

from scripts import generate_styles, setuplib
from scripts.setuplib import cython, env, generate_all_cython, generate_setup_files

# Change to the directory containing this file.
BASE = Path(__file__).resolve().parent
DB_PATH = BASE / "releases.sqlite3"


@contextmanager
def pushd(path: Path):
    """Temporarily switches working directory and restores it on exit."""
    prev = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(prev)


def _is_ipython() -> bool:
    get_ip = cast("Callable[[], Any] | None", globals().get("get_ipython"))
    return callable(get_ip) and get_ip() is not None


class CythonBuildORM:
    """Minimal sqlite3 ORM layer for tracking native extension builds."""

    def __init__(self, db_path: Path = DB_PATH):
        self.conn = sqlite3.connect(str(db_path))
        self.conn.row_factory = sqlite3.Row

    def close(self) -> None:
        self.conn.close()

    def init_schema(self) -> None:
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS native_builds (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    package TEXT NOT NULL,
                    version TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    status TEXT NOT NULL,
                    duration_sec REAL NOT NULL DEFAULT 0.0,
                    error TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def record(self, package: str, version: str, mode: str, status: str, duration_sec: float, error: str = "") -> None:
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO native_builds (package, version, mode, status, duration_sec, error)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (package, version, mode, status, float(duration_sec), error),
            )


def main(argv: list[str] | None = None, generate_only: bool = False):
    start = time.time()
    in_ipython = _is_ipython()

    if argv is not None:
        effective_argv = [sys.argv[0], *argv]
    elif in_ipython:
        effective_argv = [sys.argv[0]]
    else:
        effective_argv = sys.argv

    mode = "generate" if (generate_only or (len(effective_argv) >= 2 and effective_argv[1] == "generate")) else "build"

    orm = CythonBuildORM(DB_PATH)
    orm.init_schema()

    old_argv = sys.argv
    try:
        sys.argv = effective_argv
        with pushd(BASE):
            setuplib.init()
            with setuplib._build_lock(Path("tmp/.cython.lock")):
                _build(generate_only=(mode == "generate"))
        orm.record("renpy", "8.99.99", mode, "ok", time.time() - start)
    except Exception as exc:
        orm.record("renpy", "8.99.99", mode, "failed", time.time() - start, str(exc))
        raise
    finally:
        sys.argv = old_argv
        orm.close()


def _build(generate_only: bool = False):
    setuplib.check_imports(BASE / "scripts", "setuplib.py", "generate_styles.py")

    generate_styles.generate()

    # These control the level of optimization versus debugging.
    setuplib.extra_compile_args = ["-Wno-unused-function"]
    setuplib.extra_link_args = []

    # src/ directory.
    cython("_renpy", ["src/core.c"], packages="sdl3 libpng")

    # renpy.pygame
    cython("renpy.pygame.iostream", packages="sdl3")
    cython("renpy.pygame.locals", packages="sdl3")
    cython(
        "renpy.pygame.image",
        ["src/pygame/write_png.c"],
        packages="sdl3-image libpng sdl3",
    )
    cython("renpy.pygame.controller", packages="sdl3")
    cython("renpy.pygame.joystick", packages="sdl3")
    cython("renpy.pygame.time", packages="sdl3")
    cython("renpy.pygame.power", packages="sdl3")
    cython("renpy.pygame.transform", source=["src/pygame/SDL3_rotozoom.c"], packages="sdl3")
    cython("renpy.pygame.scrap", packages="sdl3")
    cython("renpy.pygame.key", packages="sdl3")
    cython("renpy.pygame.mouse", packages="sdl3")
    cython("renpy.pygame.event", packages="sdl3")
    cython("renpy.pygame.display", packages="sdl3", define_macros=[("SDL_MAIN_HANDLED", None)])
    cython("renpy.pygame.color", packages="sdl3")
    cython("renpy.pygame.rect", packages="sdl3")
    cython("renpy.pygame.error", packages="sdl3")
    cython("renpy.pygame.surface", ["src/pygame/surface_deallocation.c"], packages="sdl3")
    cython("renpy.pygame.draw", packages="sdl3")
    cython(
        "renpy.pygame.gfxdraw",
        source=["src/pygame/SDL3_gfxPrimitives.c", "src/pygame/SDL3_rotozoom.c"],
        packages="sdl3",
    )

    # renpy
    cython("renpy.astsupport")
    cython("renpy.cslots")
    cython("renpy.lexersupport")
    cython("renpy.pydict")
    cython("renpy.style")
    cython("renpy.encryption")
    cython("renpy.mldsa")
    cython(
        "renpy.tfd",
        ["src/tinyfiledialogs/tinyfiledialogs.c"],
        windows_libraries=["ole32", "comdlg32"],
        setup_filename="Setup.tfd",
    )

    # renpy.audio
    cython(
        "renpy.audio.renpysound",
        ["src/renpysound_core.c", "src/ffmedia.c"],
        compile_args=[] if "RENPY_FFMPEG_DEPRECATED_DECLARATIONS" in os.environ else ["-Wno-deprecated-declarations"],
        packages="libavformat libavcodec libavutil libswresample libswscale sdl3",
    )

    cython("renpy.audio.filter")

    # renpy.styledata
    cython("renpy.styledata.styleclass")

    for p in generate_styles.prefixes:
        cython(f"renpy.styledata.style_{p}functions")

    # renpy.display
    cython("renpy.display.matrix")
    cython("renpy.display.render")
    cython("renpy.display.accelerator", packages="sdl3")
    cython("renpy.display.quaternion")

    # renpy.uguu
    cython("renpy.uguu.gl", packages="sdl3")
    cython("renpy.uguu.uguu", packages="sdl3")

    # renpy.gl2
    cython("renpy.gl2.gl2mesh", packages="sdl3")
    cython("renpy.gl2.gl2mesh2", packages="sdl3")
    cython("renpy.gl2.gl2mesh3", packages="sdl3")
    cython("renpy.gl2.canvas", packages="sdl3")
    cython("renpy.gl2.gl2polygon", packages="sdl3")
    cython("renpy.gl2.gl2model", packages="sdl3")
    cython("renpy.gl2.gl2draw", packages="sdl3")
    cython("renpy.gl2.gl2texture", packages="sdl3")
    cython("renpy.gl2.gl2uniform", packages="sdl3")
    cython("renpy.gl2.gl2physics", packages="sdl3")
    cython("renpy.gl2.gl2shader", packages="sdl3")
    cython("renpy.gl2.gl2statecache", packages="sdl3")

    if cubism := os.environ.get("CUBISM", None):
        cython(
            "renpy.gl2.live2dmodel",
            ["src/live2dcsm.c"],
            include_dirs=[f"{cubism}/Core/include"],
            packages="sdl3",
        )

    cython(
        "renpy.gl2.assimp",
        ["src/assimpio.c"],
        packages="assimp sdl3",
    )

    # renpy.text
    cython("renpy.text.textsupport")
    cython("renpy.text.texwrap")
    cython("renpy.text.ftfont", ["src/ftsupport.c", "src/ttgsubtable.c"], packages="freetype2 harfbuzz sdl3")
    cython("renpy.text.hbfont", ["src/ftsupport.c"], packages="freetype2 harfbuzz sdl3")
    cython("renpy.text.bidi", ["src/renpybidicore.c"], packages="fribidi")

    generate_all_cython()
    generate_setup_files()

    if generate_only:
        return

    env("CC")
    env("LD")
    env("CXX")
    env("CFLAGS")
    env("LDFLAGS")

    setuplib.setup("renpy", "8.99.99")


if __name__ == "__main__":
    main()
