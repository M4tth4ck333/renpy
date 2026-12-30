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

# Verwaltet das Parsen von Kommandozeilenargumenten in zwei Phasen:
# 1. Bootstrap/Pre-Init: Nur die Argumente parsen, die zum Laden des Spiels
#    und für die Init-Phase nötig sind.
# 2. Post-Init: Befehle und subcommandspezifische Argumente parsen, die in
#    der Init-Phase registriert wurden, und entscheiden, ob das Spiel startet.

import argparse
import os
import sys

import renpy

try:
    import site

    site._renpy_argv_emulation()  # type: ignore
except Exception:
    pass

# Zuordnung von Befehlsname auf (Funktion, Flag). Das Flag zeigt an, ob die
# Funktion eigene Argumente parst.
commands = {}

# True, wenn der Befehl ein Display benötigt; False für Dummy-Treiber.
display = {}

# Befehle, die automatisch --compile erzwingen.
compile_commands = {"compile", "add_from", "merge_strings"}


class ArgumentParser(argparse.ArgumentParser):
    """
    ArgumentParser für Standard-Ren'Py-Optionen sowie subcommandspezifische
    Argumente.
    """

    def __init__(self, second_pass=True, description=None, require_command=True):
        """
        Erstellt einen ArgumentParser.

        `second_pass`
            True beim zweiten Parsing-Durchlauf (Subcommands).

        `description`
            Optionale Beschreibung des auszuführenden Subcommands.
        """

        self.group = self

        argparse.ArgumentParser.__init__(self, description="The Ren'Py visual novel engine.", add_help=False)

        command_names = ", ".join(sorted(commands))

        if require_command:
            self.add_argument(
                "basedir",
                help="Projekt-Basisverzeichnis (Standard: Verzeichnis der Ren'Py-Executable).",
            )

            self.add_argument(
                "command",
                help="Auszuführender Befehl. Verfügbar: " + command_names + ". Standard: 'run'.",
            )

        else:
            self.add_argument(
                "basedir",
                default="",
                nargs="?",
                help="Projekt-Basisverzeichnis (Standard: Verzeichnis der Ren'Py-Executable).",
            )

            self.add_argument(
                "command",
                help="Auszuführender Befehl. Verfügbar: " + command_names + ". Standard: 'run'.",
                nargs="?",
                default="run",
            )

        self.add_argument(
            "--savedir",
            dest="savedir",
            default=None,
            metavar="DIRECTORY",
            help="Verzeichnis für Spielstände und persistente Daten.",
        )

        self.add_argument(
            "--trace",
            dest="trace",
            action="store",
            default=0,
            type=int,
            metavar="LEVEL",
            help="Trace-Level für trace.txt (1=pro Aufruf, 2=pro Zeile).",
        )

        self.add_argument(
            "--version", action="version", version=renpy.version_only, help="Zeigt die verwendete Ren'Py-Version an."
        )

        self.add_argument(
            "--compile",
            action="store_true",
            dest="compile",
            help="Erzwingt das Neucompilieren aller .rpy-Skripte.",
        )

        self.add_argument(
            "--compile-python",
            action="store_true",
            dest="compile_python",
            help="Erzwingt das Neucompilieren von Python statt Lesen aus game/cache/bytecode-*.rpyb.",
        )

        self.add_argument(
            "--keep-orphan-rpyc",
            action="store_true",
            help="Verhindert, dass `compile` verwaiste .rpyc-Dateien löscht.",
        )

        self.add_argument("--lint", action="store_true", dest="lint", help=argparse.SUPPRESS)

        self.add_argument("--errors-in-editor", action="store_true", help="Öffnet Fehler im Texteditor.")

        self.add_argument(
            "--safe-mode",
            dest="safe_mode",
            action="store_true",
            default=False,
            help="Startet Ren'Py im Safe-Mode zur Grafikkonfiguration.",
        )

        self.add_argument(
            "--warp",
            dest="warp",
            default=None,
            help="filename:linenumber-Paar zum Anspringen des Statements davor (nur mit `run`).",
        )

        dump = self.add_argument_group(
            "JSON dump arguments",
            description="Optionen zum Exportieren von Spielinformationen als JSON-Datei.",
        )
        dump.add_argument("--json-dump", action="store", metavar="FILE", help="Zieldateiname für den JSON-Dump.")
        dump.add_argument(
            "--json-dump-private",
            action="store_true",
            default=False,
            help="Private Namen (mit führendem _) einschließen.",
        )
        dump.add_argument(
            "--json-dump-common",
            action="store_true",
            default=False,
            help="Namen aus dem common-Verzeichnis einschließen.",
        )

        if second_pass:
            self.add_argument("-h", "--help", action="help", help="Zeigt diese Hilfe an und beendet.")

            command = renpy.game.args.command  # type: ignore
            self.group = self.add_argument_group("{0} command arguments".format(command), description)

    def add_argument(self, *args, **kwargs):
        if self.group is self:
            argparse.ArgumentParser.add_argument(self, *args, **kwargs)
        else:
            self.group.add_argument(*args, **kwargs)

    def parse_known_args(self, *args, **kwargs):
        args, rest = argparse.ArgumentParser.parse_known_args(self, *args, **kwargs)

        if renpy.session.get("_reload", False):
            args.compile = False

        if args.command in compile_commands:
            args.compile = True

        if renpy.session.get("compile", False):
            args.compile = True

        return args, rest


def run():
    """
    Standardbefehl für den normalen Spielstart.
    """

    ap = ArgumentParser(description="Runs the current project normally.", require_command=False)

    ap.add_argument(
        "--profile-display",
        dest="profile_display",
        action="store_true",
        default=False,
        help="Protokolliert die Zeichenzeit des Bildschirms.",
    )

    ap.add_argument(
        "--debug-image-cache",
        dest="debug_image_cache",
        action="store_true",
        default=False,
        help="Protokolliert Informationen zum Inhalt des Bild-Caches.",
    )

    args = renpy.game.args = ap.parse_args()

    if args.warp and not renpy.session.get("_warped", False):
        renpy.session["_warped"] = True
        renpy.warp.warp_spec = args.warp

    if args.profile_display:
        renpy.config.profile = True

    if args.debug_image_cache:
        renpy.config.debug_image_cache = True

    return True


def compile():
    """
    Erzwingt das Neucompilieren der Spielskripte.
    """

    takes_no_arguments("Recompiles the game script.")

    return False


def quit():
    """
    Beendet ohne weitere Aktion.
    """

    takes_no_arguments("Recompiles the game script.")

    return False


def rmpersistent():
    """
    Löscht die persistenten Daten.
    """

    takes_no_arguments("Deletes the persistent data.")

    renpy.loadsave.location.unlink_persistent()  # type: ignore
    renpy.persistent.should_save_persistent = False

    return False


def register_command(name, function, uses_display=False):
    """
    Registriert einen CLI-Befehl für Ren'Py. Beim Ausführen wird `function()`
    ohne Argumente aufgerufen.

    Eigene Argumente sollten über `renpy.arguments.ArgumentParser().parse_args()`
    oder `takes_no_arguments()` geparst werden.

    Gibt `function()` True zurück, läuft der Start normal weiter; sonst wird
    beendet.

    `uses_display`
        True initialisiert das Display; False nutzt Dummy-Video/Audio-Treiber.
    """

    commands[name] = function
    display[name] = uses_display


def bootstrap():
    """
    Initiales Argument-Parsing beim Bootstrap (ignoriert unbekannte Optionen).
    """

    clean_epic_arguments()
    clean_macos_arguments()

    ap = ArgumentParser(False, require_command=False)
    args, _rest = ap.parse_known_args()

    if args.command == "lint":
        args.lint = True
    elif args.command == "compile":
        args.compile = True

    return args


def pre_init():
    """
    Registriert die Standardbefehle vor der Init-Phase.
    """

    register_command("run", run, True)
    register_command("lint", renpy.lint.lint)
    register_command("compile", compile)
    register_command("rmpersistent", rmpersistent)
    register_command("quit", quit)


def post_init():
    """
    Parst den Befehl nach der Init-Phase, führt ihn aus und gibt zurück, ob
    die Ausführung fortgesetzt werden soll.
    """

    command = renpy.game.args.command  # type: ignore

    if command == "run" and renpy.game.args.lint:  # type: ignore
        command = "lint"

    if command not in commands:
        ArgumentParser().error("Command {0} is unknown.".format(command))

    if not display[command]:
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

    return commands[command]()


def takes_no_arguments(description=None):
    """
    Stellt sicher, dass ein Befehl keine zusätzlichen Argumente erhält.
    """

    ArgumentParser(description=description).parse_args()


# Epic-Games-Store-Argumente bereinigen, da sie mit Ren'Py kollidieren.

epic_arguments = None


def clean_epic_arguments():
    for i in sys.argv[1:]:
        if i.lower().startswith("-epicapp="):
            break
    else:
        return

    global epic_arguments
    epic_arguments = sys.argv[1:]

    sys.argv = [sys.argv[0]]


# Unter macOS kann das Quarantäne-Flag ein -psn_0_... Argument einschleusen.


def clean_macos_arguments():
    for i in sys.argv[1:]:
        if i.lower().startswith("-psn"):
            break
    else:
        return

    sys.argv = [sys.argv[0]]
