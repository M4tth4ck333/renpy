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

# Stellt sicher, dass die renpy-Pakete in der richtigen Reihenfolge importiert werden –
# inkl. Guardrails für IPython / interaktive Kernels.

import os
import platform
import sys
import types
from typing import Any, NamedTuple


def is_ipython() -> bool:
    """
    Erkennt, ob der Code innerhalb einer IPython-/Jupyter-Shell läuft.
    """
    return "IPython" in sys.modules and getattr(sys.modules["IPython"], "get_ipython", lambda: None)() is not None


def _fail_import(message: str) -> None:
    """
    In IPython ImportError statt sys.exit() werfen, damit der Kernel am Leben bleibt.
    """
    if is_ipython():
        raise ImportError(message)
    sys.exit(message)


def _install_system_python_hook():
    from pathlib import Path

    if sys.platform == "win32":
        import ctypes
        import sysconfig

        root = Path(__file__).resolve().parents[1]
        ext_suffix = sysconfig.get_config_var("EXT_SUFFIX") or ".pyd"
        if not (root / f"_renpy{ext_suffix}").exists():
            _fail_import("Ren'Py extension modules are not compiled. Run setup.py build first.")

        dll_dir = str(root / "lib" / "py3-windows-x86_64")
        if dll_dir not in sys.path:
            sys.path.insert(0, dll_dir)

        # 0x1000 = LOAD_LIBRARY_SEARCH_DEFAULT_DIRS
        ctypes.windll.kernel32.SetDefaultDllDirectories(0x1000)
        if os.path.isdir(dll_dir):
            os.add_dll_directory(dll_dir)
            dev_dir = os.path.join(dll_dir, "dev")
            if os.path.isdir(dev_dir):
                os.add_dll_directory(dev_dir)

    else:
        try:
            import _renpy
        except ImportError as exc:
            _fail_import("Ren'Py extension modules are not compiled. Run setup.py build first.") from exc

        import importlib.util

        libexec = Path(_renpy.__file__).parent

        class _LibExecFinder:
            def __init__(self):
                self.in_find_spec: bool = False

            def find_spec(self, fullname: str, path, target=None, /):
                if not fullname.startswith("renpy."):
                    return None

                if self.in_find_spec:
                    return None

                self.in_find_spec = True
                try:
                    spec = importlib.util.find_spec(fullname)
                finally:
                    self.in_find_spec = False

                if spec is None:
                    return None

                if spec.submodule_search_locations is not None:
                    name = fullname.split(".")
                    target_dir = libexec.joinpath(*name)
                    target_str = str(target_dir)
                    if target_str not in spec.submodule_search_locations:
                        spec.submodule_search_locations.append(target_str)

                return spec

        if not any(isinstance(f, _LibExecFinder) for f in sys.meta_path):
            sys.meta_path.insert(0, _LibExecFinder())

        try:
            spec = globals().get("__spec__")
            if spec is not None and spec.submodule_search_locations is not None:
                libexec_renpy = str(libexec / "renpy")
                if libexec_renpy not in spec.submodule_search_locations:
                    spec.submodule_search_locations.append(libexec_renpy)
                __path__[:] = list(spec.submodule_search_locations)
        except Exception:
            pass


if "_renpy" not in sys.builtin_module_names:
    _install_system_python_hook()

# Alle Imports sollen unterhalb von renpy.compat stehen.
import renpy.compat.pickle as pickle

# In IPython nicht blind __main__ überschreiben, falls schon vorhanden.
import __main__ as __main__

################################################################################
# Versionsinformationen
################################################################################
import renpy.versions

version_dict = renpy.versions.get_version()

official: bool = version_dict["official"]
nightly: bool = version_dict["nightly"]
version_name: str = version_dict["name"]
version_only: str = version_dict["version"]


class VersionTuple(NamedTuple):
    major: int
    minor: int
    patch: int
    commit: int


version_tuple = VersionTuple(*version_dict["semver"])
version: str = f"Ren'Py {version_only}"

script_version: int = 5003000
savegame_suffix: str = "-LT1.save"
bytecode_version: int = 1

################################################################################
# Plattforminformationen
################################################################################

windows: bool = False
macintosh: bool = False
linux: bool = False
android: bool = False
ios: bool = False
emscripten: bool = False

experimental = "RENPY_EXPERIMENTAL" in os.environ

if platform.win32_ver()[0]:
    windows = True
elif os.environ.get("RENPY_PLATFORM", "").startswith("ios"):
    ios = True
elif platform.mac_ver()[0]:
    macintosh = True
elif "ANDROID_PRIVATE" in os.environ:
    android = True
elif sys.platform == "emscripten" or "RENPY_EMSCRIPTEN" in os.environ:
    emscripten = True
else:
    linux = True

arch: str = os.environ.get("RENPY_PLATFORM", "unknown-unknown-unknown").rpartition("-")[2]
mobile: bool = android or ios or emscripten
macapp: bool = False
ipython_mode: bool = is_ipython()

################################################################################
# Backup-Daten für Reload
################################################################################

safe_mode_checked: bool = False
autoreload: bool = False
session: dict[str, Any] = {}

backup_blacklist = {
    "renpy",
    "renpy.compat",
    "renpy.compat.dictviews",
    "renpy.object",
    "renpy.log",
    "renpy.bootstrap",
    "renpy.debug",
    "renpy.display",
    "renpy.display.pgrender",
    "renpy.display.presplash",
    "renpy.display.scale",
    "renpy.display.swdraw",
    "renpy.display.test",
    "renpy.six",
    "renpy.text.ftfont",
    "renpy.text.hbfont",
    "renpy.text.bidi",
    "renpy.test",
    "renpy.test.testast",
    "renpy.test.testexecution",
    "renpy.test.testkey",
    "renpy.test.testmouse",
    "renpy.test.testparser",
    "renpy.test.testreporter",
    "renpy.test.testsettings",
    "renpy.tfd",
    "renpy.gl2",
    "renpycoverage",
}

type_blacklist = (types.ModuleType,)

name_blacklist = {
    "renpy.loadsave.autosave_not_running",
    "renpy.python.store_dicts",
    "renpy.python.store_modules",
    "renpy.python.compile_cache",
    "renpy.text.text.VERT_FORWARD",
    "renpy.text.text.VERT_REVERSE",
    "renpy.savelocation.scan_thread_condition",
    "renpy.savelocation.disk_lock",
    "renpy.savelocation.persistent_writes",
    "renpy.savetoken.keys_lock",
    "renpy.character.TAG_RE",
    "renpy.display.im.cache",
    "renpy.display.im.thread_local",
    "renpy.display.render.main_thread",
    "renpy.display.render.blit_lock",
    "renpy.display.render.IDENTITY",
    "renpy.loader.auto_lock",
    "renpy.display.screen.cprof",
    "renpy.audio.audio.lock",
    "renpy.audio.audio.periodic_condition",
    "renpy.webloader.queue_lock",
    "renpy.persistent.MP_instances",
    "renpy.exports.sdl_dll",
    "renpy.sl2.slast.serial",
    "renpy.gl2.assimp.loader",
    "renpy.gl2.assimp.loader_lock",
    "renpy.gl2.canvas.__pyx_unpickle_Enum",
    "renpy.gl2.gl2draw.default_position",
    "renpy.asynctask.default_runner",
    "renpy.asynctask._sync_state",
}


class Backup:
    def __init__(self):
        self.variables = {}
        self.objects = {}
        self.names = {}
        self.objects_pickle = b""

    def backup(self):
        self.variables.clear()
        self.objects.clear()
        self.names.clear()

        for m in list(sys.modules.values()):
            if m is None:
                continue
            self.backup_module(m)

        self.objects_pickle = pickle.dumps(self.objects, highest=True)
        self.objects.clear()

    def backup_module(self, mod):
        try:
            name = mod.__name__
        except Exception:
            return

        if not name.startswith("renpy"):
            return
        if name.startswith("renpy.pygame"):
            return
        if name in backup_blacklist:
            return
        if name.startswith("renpy.styledata"):
            return

        self.names[mod] = set(vars(mod).keys())

        for k, v in vars(mod).items():
            if k.startswith("__") and k.endswith("__"):
                continue
            if isinstance(v, type_blacklist):
                continue
            if name + "." + k in name_blacklist:
                continue

            idv = id(v)
            self.variables[mod, k] = idv
            self.objects[idv] = v

    def restore(self):
        if not self.names:
            return

        for mod, names in self.names.items():
            modvars = mod.__dict__
            for name in set(modvars.keys()) - names:
                del modvars[name]

        objects = pickle.loads(self.objects_pickle)

        for k, v in self.variables.items():
            mod, field = k
            setattr(mod, field, objects[v])


backup = Backup()

################################################################################
# Import
################################################################################


def plog(depth, event, *args):
    return


def import_all():
    import renpy
    import renpy.types
    import renpy.error
    import renpy.config
    import renpy.log
    import renpy.arguments
    import renpy.compat.fixes
    import renpy.compat.ca
    import renpy.display
    import renpy.debug
    import renpy.object
    import renpy.game
    import renpy.preferences
    import renpy.loader
    import renpy.importer
    import renpy.pyanalysis

    sys.modules["renpy.py3analysis"] = renpy.pyanalysis

    import renpy.astsupport
    import renpy.asynctask
    import renpy.parameter
    import renpy.ast
    import renpy.atl
    import renpy.curry
    import renpy.color
    import renpy.easy
    import renpy.ecsign
    import renpy.encryption
    import renpy.mldsa
    import renpy.mldsakey
    import renpy.execution
    import renpy.lexer
    import renpy.loadsave
    import renpy.savelocation
    import renpy.savetoken
    import renpy.persistent
    import renpy.scriptedit
    import renpy.parser
    import renpy.performance
    import renpy.pydict
    import renpy.revertable
    import renpy.rollback
    import renpy.python
    import renpy.script
    import renpy.statements
    import renpy.util
    import renpy.versions

    global plog
    plog = renpy.performance.log

    import renpy.styledata
    import renpy.style

    renpy.styledata.import_style_functions()
    sys.modules["renpy.styleclass"] = renpy.style

    import renpy.substitutions
    import renpy.translation
    import renpy.translation.scanstrings
    import renpy.translation.generation
    import renpy.translation.dialogue
    import renpy.translation.extract
    import renpy.translation.merge

    import renpy.display.position
    import renpy.display.presplash
    import renpy.display.pgrender
    import renpy.display.scale
    import renpy.display.module
    import renpy.display.render
    import renpy.display.displayable
    import renpy.display.core
    import renpy.display.scenelists
    import renpy.display.swdraw

    import renpy.text
    import renpy.text.ftfont
    import renpy.text.font
    import renpy.text.textsupport
    import renpy.text.texwrap
    import renpy.text.text
    import renpy.text.extras
    import renpy.text.shader

    sys.modules["renpy.display.text"] = renpy.text.text

    import renpy.gl2
    import renpy.display.layout
    import renpy.display.viewport
    import renpy.display.transform
    import renpy.display.motion
    import renpy.display.behavior
    import renpy.display.ime
    import renpy.display.transition
    import renpy.display.movetransition
    import renpy.display.im
    import renpy.display.imagelike
    import renpy.display.image
    import renpy.display.video
    import renpy.display.focus
    import renpy.display.anim
    import renpy.display.particle
    import renpy.display.joystick
    import renpy.display.controller
    import renpy.display.minigame
    import renpy.display.screen
    import renpy.display.dragdrop
    import renpy.display.imagemap
    import renpy.display.predict
    import renpy.display.emulator
    import renpy.display.tts
    import renpy.display.gesture
    import renpy.display.model
    import renpy.display.quaternion
    import renpy.display.error

    renpy.atl.late_imports()

    import renpy.audio
    import renpy.audio.audio
    import renpy.audio.music
    import renpy.audio.sound
    import renpy.audio.filter

    import renpy.ui
    import renpy.screenlang

    import renpy.sl2
    import renpy.sl2.slast
    import renpy.sl2.slparser
    import renpy.sl2.slproperties
    import renpy.sl2.sldisplayables

    import renpy.lint
    import renpy.warp
    import renpy.editor
    import renpy.memory
    import renpy.exports
    import renpy.character
    import renpy.add_from
    import renpy.dump

    import renpy.gl2.gl2draw
    import renpy.gl2.gl2mesh
    import renpy.gl2.gl2model
    import renpy.gl2.gl2polygon
    import renpy.gl2.gl2shader
    import renpy.gl2.gl2texture
    import renpy.gl2.live2d
    import renpy.gl2.assimp
    import renpy.gl2.canvas

    import renpy.minstore
    import renpy.defaultstore

    import renpy.test
    import renpy.test.testsettings
    import renpy.test.testmouse
    import renpy.test.testfocus
    import renpy.test.testkey
    import renpy.test.testast
    import renpy.test.testparser
    import renpy.test.testfilter
    import renpy.test.testreporter
    import renpy.test.testexecution
    import renpy.test.testcli

    import renpy.update
    import renpy.update.deferred
    import renpy.update.signature

    try:
        import renpy.tfd
        sys.modules["_renpytfd"] = renpy.tfd
    except ImportError:
        pass

    import renpy.main

    global six
    import six
    sys.modules["renpy.six"] = six

    backup.backup()
    post_import()


def post_import():
    import renpy

    renpy.python.create_store("store")

    renpy.store = sys.modules["store"]  # type: ignore
    renpy.exports.store = renpy.store  # type: ignore
    sys.modules["renpy.store"] = sys.modules["store"]

    import subprocess
    sys.modules["renpy.subprocess"] = subprocess

    for k, v in renpy.defaultstore.__dict__.items():
        if k in ("__all__", "__name__", "__doc__", "__package__", "__loader__", "__spec__", "__file__", "__cached__"):
            continue
        renpy.store.__dict__.setdefault(k, v)  # type: ignore

    renpy.store.eval = renpy.defaultstore.eval  # type: ignore

    for k, v in globals().items():
        renpy.exports.__dict__.setdefault(k, v)


def issubmodule(sub, module):
    return sub == module or sub.startswith(module + ".")


def reload_all():
    import renpy

    for fn in (
        lambda: renpy.audio.audio.quit(),
        lambda: renpy.display.tts.quit(),
        lambda: renpy.style.reset(),  # type: ignore
        lambda: renpy.display.im.cache.quit(),
        lambda: renpy.importer.quit_importer(),
        lambda: renpy.exports.free_memory(),
        lambda: renpy.asynctask.reset(),
        lambda: renpy.savelocation.quit(),
    ):
        try:
            fn()
        except Exception:
            if not is_ipython():
                raise

    renpy.display.render.screen_render = None
    renpy.display.render.mark_sweep()
    renpy.display.interface = None

    if not renpy.session.get("_keep_renderer", False) and renpy.display.draw is not None:
        try:
            renpy.display.draw.quit()  # type: ignore
        except Exception:
            if not is_ipython():
                raise
        renpy.display.draw = None

    renpy.python.compile_cache.reload()
    reload_modules = renpy.config.reload_modules

    for i in list(sys.modules.keys()):
        if issubmodule(i, "store") or i == "renpy.store":
            m = sys.modules[i]
            if m is not None and hasattr(m.__dict__, "reset"):
                m.__dict__.reset()  # type: ignore
            del sys.modules[i]
        elif any(issubmodule(i, m) for m in reload_modules):
            del sys.modules[i]

    backup.restore()
    renpy.display.im.reset_module()
    post_import()
    renpy.importer.init_importer()
    renpy.test.testexecution.on_reload()
    renpy.main.reset_clock()


store: Any = None
