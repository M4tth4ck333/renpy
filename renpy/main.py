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

import gc
import json
import linecache
import os
import sys
import time
import zipfile

import renpy
import renpy.game as game

last_clock = time.time()


def log_clock(s):
    global last_clock
    now = time.time()
    s = "{} took {:.0f} ms".format(s, 1000 * (now - last_clock))

    renpy.display.log.write(s)
    if renpy.android and not renpy.config.log_to_stdout:
        print(s)

    # Presplash-Fenster anstoßen, damit das OS den Prozess nicht als
    # nicht reagierend markiert.
    renpy.display.presplash.pump_window()

    last_clock = now


def reset_clock():
    global last_clock
    last_clock = time.time()


def run(restart):
    """
    Wird während eines einzelnen Durchlaufs des Skripts aufgerufen. Ein Neustart
    des Skripts führt dazu, dass sich dies ändert.
    """

    reset_clock()

    # Den Store auf eine saubere Version zurücksetzen.
    renpy.python.clean_stores()
    log_clock("Cleaning stores")

    renpy.sl2.slast.load_cache()
    log_clock("Load screen analysis")

    # Screens analysieren.
    renpy.display.screen.analyze_screens()
    log_clock("Analyze screens")

    if not restart:
        renpy.sl2.slast.save_cache()
        log_clock("Save screen analysis")

        renpy.pyanalysis.save_cache()
        log_clock("Save pyanalysis")

        renpy.python.compile_cache.save()
        log_clock("Save bytecode")

    # Argumente und Befehle verarbeiten.
    if not renpy.arguments.post_init():
        # Wir verwenden 'exception' statt exports.quit,
        # um das quit-Label nicht aufzurufen, da es nicht nötig ist.
        raise renpy.game.QuitException()

    # Veraltete Image-Manipulatoren löschen.
    renpy.display.im.ImageBase.obsolete_list = []

    # Fehlende from-Klauseln löschen.
    renpy.add_from.clear()

    if renpy.config.clear_lines:
        renpy.scriptedit.lines.clear()

    # Warten, bis der Presplash abgeschlossen ist.
    renpy.display.presplash.sleep()

    # Log neu initialisieren.
    game.log = renpy.python.RollbackLog()

    # Kontexte wechseln und Logging beginnen.
    game.contexts = [renpy.execution.Context(True)]

    # Zu einem passenden Start-Label springen.
    if game.script.has_label("_start"):
        start_label = "_start"
    else:
        start_label = "start"

    game.context().goto_label(start_label)

    try:
        renpy.exports.log("--- " + time.ctime())
        renpy.exports.log("")
    except Exception:
        pass

    # Vermerken, ob dies ein Neustart ist.
    renpy.store._restart = restart

    # Läuft, bis eine Exception auftritt.
    renpy.display.interface.enter_context()

    log_clock("Running {}".format(start_label))

    renpy.execution.run_context(True)


def load_rpe(fn):
    with zipfile.ZipFile(fn) as zfn:
        autorun = zfn.read("autorun.py")

    if fn in sys.path:
        sys.path.remove(fn)
    sys.path.insert(0, fn)
    exec(autorun, {"__file__": os.path.join(fn, "autorun.py")})


def load_rpe_py(fn):
    with open(fn) as f:
        autorun = f.read()

    exec(autorun, {"__file__": fn})


def choose_variants():
    if "RENPY_VARIANT" in os.environ:
        renpy.config.variants = list(os.environ["RENPY_VARIANT"].split()) + [None]  # type: ignore
        renpy.display.emulator.early_init_emulator()
        return

    renpy.config.variants = [None]

    if renpy.android:
        renpy.config.variants.insert(0, "mobile")  # type: ignore
        renpy.config.variants.insert(0, "android")  # type: ignore

        import math

        import android  # type: ignore
        from jnius import autoclass  # type: ignore

        import renpy.pygame as pygame

        # Hersteller-/Modellspezifische Varianten.
        try:
            Build = autoclass("android.os.Build")

            manufacturer = Build.MANUFACTURER
            model = Build.MODEL

            print("Manufacturer", manufacturer, "model", model)

            if manufacturer == "Amazon" and model.startswith("AFT"):
                print("Running on a Fire TV.")
                renpy.config.variants.insert(0, "firetv")  # type: ignore
        except Exception:
            pass

        # Läuft es auf OUYA, Google TV oder etwas Ähnlichem?
        package_manager = android.activity.getPackageManager()

        if package_manager.hasSystemFeature("android.hardware.type.television"):
            print("Running on a television.")
            renpy.config.variants.insert(0, "tv")  # type: ignore
            renpy.config.variants.insert(0, "small")  # type: ignore
            return

        # Läuft auf einem Chromebook.
        try:
            PythonSDLActivity = autoclass("org.renpy.android.PythonSDLActivity")
            if PythonSDLActivity.isChromebook():
                print("Running on ChromeOS.")
                renpy.config.variants.insert(0, "chromeos")  # type: ignore
        except Exception:
            pass

        # Ansonsten ein Phone oder Tablet.
        renpy.config.variants.insert(0, "touch")  # type: ignore

        pygame.display.init()

        info = renpy.display.get_info()
        diag = math.hypot(info.current_w, info.current_h) / android.get_dpi()  # type: ignore
        print("Screen diagonal is", diag, "inches.")

        if diag >= 6.95:
            renpy.config.variants.insert(0, "tablet")  # type: ignore
            renpy.config.variants.insert(0, "medium")  # type: ignore
        else:
            renpy.config.variants.insert(0, "phone")  # type: ignore
            renpy.config.variants.insert(0, "small")  # type: ignore

    elif renpy.ios:
        renpy.config.variants.insert(0, "mobile")  # type: ignore
        renpy.config.variants.insert(0, "ios")  # type: ignore
        renpy.config.variants.insert(0, "touch")  # type: ignore

        from pyobjus import autoclass  # type: ignore

        UIDevice = autoclass("UIDevice")

        idiom = UIDevice.currentDevice().userInterfaceIdiom

        print("iOS device idiom", idiom)

        # Idiom 0 ist iPhone, 1 ist iPad. Wir nehmen an, dass jedes größere Idiom
        # tabletähnlich ist.
        if idiom >= 1:
            renpy.config.variants.insert(0, "tablet")  # type: ignore
            renpy.config.variants.insert(0, "medium")  # type: ignore
        else:
            renpy.config.variants.insert(0, "phone")  # type: ignore
            renpy.config.variants.insert(0, "small")  # type: ignore

    elif renpy.emscripten:
        import emscripten  # type: ignore

        # web
        renpy.config.variants.insert(0, "web")  # type: ignore

        # mobile
        mobile = emscripten.run_script_int(
            r"""/Mobile|Android|iPad|iPhone/.test(navigator.userAgent)
            || (navigator.userAgent.indexOf("Mac") != -1 && navigator.maxTouchPoints > 1)"""
        )
        if mobile:
            renpy.config.variants.insert(0, "mobile")  # type: ignore
        # android/ios reservieren, sobald die OS-API offengelegt ist
        # if re.search('Android', userAgent):
        #    renpy.config.variants.insert(0, 'android')
        # if re.search('iPad|iPhone', userAgent):
        #    renpy.config.variants.insert(0, 'ios')

        # touch
        touch = emscripten.run_script_int(r"""
          ('ontouchstart' in window) ||
            (navigator.maxTouchPoints > 0) ||
            (navigator.msMaxTouchPoints > 0)""")
        if touch == 1:
            # Hybridgeräte (z. B. MS Surface) abmildern, indem Touch auf Mobile beschränkt wird
            if mobile:
                renpy.config.variants.insert(0, "touch")  # type: ignore

        # large/medium/small
        # tablet/phone
        # screen.width/height wird automatisch vom Browser angepasst,
        # kann also als physische Größenreferenz genutzt werden
        # (siehe auch window.devicePixelRatio)
        # z. B. Galaxy S5:
        # - physisch / OpenGL: 1080x1920
        # - Web-Screen: 360x640 bei devicePixelRatio=3
        ref_width = emscripten.run_script_int(r"""screen.width""")
        ref_height = emscripten.run_script_int(r"""screen.height""")
        # Referenzpunkt für medium: iPad 1024x768, iPad Pro 1336x1024 (Browser-"Pixel")
        if mobile:
            if ref_width < 768 or ref_height < 768:
                renpy.config.variants.insert(0, "small")  # type: ignore
                renpy.config.variants.insert(0, "phone")  # type: ignore
            else:
                renpy.config.variants.insert(0, "medium")  # type: ignore
                renpy.config.variants.insert(0, "tablet")  # type: ignore
        else:
            renpy.config.variants.insert(0, "large")  # type: ignore

    else:
        renpy.config.variants.insert(0, "pc")  # type: ignore

        renpy.config.variants.insert(0, "large")  # type: ignore


def load_build_info():
    """
    Lädt cache/build_info.json und nutzt es, um das Dictionary
    renpy.game.build_info zu initialisieren.
    """

    try:
        f = renpy.exports.open_file("cache/build_info.json", "utf-8")
        renpy.game.build_info = json.load(f)
    except Exception:
        renpy.game.build_info = {"info": {}}


def main():

    gc.set_threshold(*renpy.config.gc_thresholds)

    renpy.game.exception_info = "Before loading the script."

    # Line-Cache leeren, da sich das Skript geändert haben könnte.
    linecache.clearcache()

    # Für die Annahme neuer Argumente vorbereiten.
    renpy.arguments.pre_init()

    # Screen-Language-Parser initialisieren.
    renpy.sl2.slparser.init()

    # Config nach dem Laden initialisieren.
    renpy.config.init()

    # Live2D zurücksetzen, falls vorhanden.
    try:
        renpy.gl2.live2d.reset()
    except Exception:
        pass

    # Varianten einrichten.
    choose_variants()
    renpy.display.touch = "touch" in renpy.config.variants

    if (renpy.android or renpy.ios) and not renpy.config.log_to_stdout:
        print("Version:", renpy.version)

    # Spielverzeichnis merken.
    game.basepath = renpy.config.gamedir
    renpy.config.commondir = renpy.__main__.path_to_common(renpy.config.renpy_base)  # E1101 @UndefinedVariable
    renpy.config.searchpath = renpy.__main__.predefined_searchpath(renpy.config.commondir)  # E1101 @UndefinedVariable

    # Ren'Py-Erweiterungen laden.
    search = (renpy.config.renpy_base, *renpy.config.searchpath, os.path.join(renpy.config.gamedir, "libs"))

    for path in search:
        if not os.path.isdir(path):
            continue

        for fn in sorted(os.listdir(path)):
            if fn.lower().endswith(".rpe"):
                load_rpe(path + "/" + fn)

            elif fn.lower().endswith(".rpe.py"):
                load_rpe_py(path + "/" + fn)

    # Dateiindizes initialisieren.
    renpy.loader.index_files()

    # Automatisches Laden starten.
    renpy.loader.auto_init()

    load_build_info()

    renpy.compat.ca.log_certificate_fallback()

    log_clock("Early init")

    # Log initialisieren.
    game.log = renpy.python.RollbackLog()

    # Store initialisieren.
    renpy.store.store = sys.modules["store"]  # type: ignore

    # Styles einrichten.
    game.style = renpy.style.StyleManager()
    renpy.store.style = game.style

    # Init-Code in einem eigenen Kontext ausführen. (Nicht loggen.)
    game.contexts = [renpy.execution.Context(False)]
    game.contexts[0].init_phase = True

    renpy.execution.not_infinite_loop(60)

    # Bytecode aus Datei laden.
    renpy.python.compile_cache.load()

    # Skript laden.
    renpy.game.exception_info = "While loading the script."
    renpy.game.script = renpy.script.Script()

    if renpy.session.get("compile", False):
        renpy.game.args.compile = True  # type: ignore

    # Fehlerbehandlung einrichten.
    renpy.exports.load_module("_errorhandling")

    if renpy.exports.loadable("tl/None/common.rpym") or renpy.exports.loadable("tl/None/common.rpymc"):
        renpy.exports.load_module("tl/None/common")

    renpy.config.init_system_styles()
    renpy.style.build_styles()

    log_clock("Loading error handling")

    # Alle .rpy-Dateien laden.
    renpy.game.script.load_script()  # setzt renpy.game.script.
    log_clock("Loading script")

    if renpy.game.args.command == "load-test":  # type: ignore
        start = time.time()

        for i in range(5):
            print(i)
            renpy.game.script = renpy.script.Script()
            renpy.game.script.load_script()

        print(time.time() - start)
        sys.exit(0)

    renpy.game.exception_info = "After loading the script."

    # Speicherverzeichnis ermitteln.
    if renpy.config.savedir is None:
        renpy.config.savedir = renpy.__main__.path_to_saves(renpy.config.gamedir)  # E1101 @UndefinedVariable

    if renpy.game.args.savedir:  # type: ignore
        renpy.config.savedir = renpy.game.args.savedir  # type: ignore

    # Speicherverzeichnis zuerst reparieren, da das Save-Token-System es anlegen kann.
    renpy.util.repair_directory(renpy.config.savedir)

    # Save-Token-System initialisieren.
    renpy.savetoken.init()

    # Preferences initialisieren.
    game.persistent = renpy.persistent.init()
    game.preferences = game.persistent._preferences

    renpy.persistent.count_seen_translates()

    if game.persistent._virtual_size:
        renpy.config.screen_width, renpy.config.screen_height = game.persistent._virtual_size

    # Styles mit der neuen Bildschirmgröße neu initialisieren.
    renpy.game.call_in_new_context("_errorhandling")
    renpy.config.init_system_styles()
    renpy.style.build_styles()

    # Speicherorte und loadsave initialisieren.
    renpy.savelocation.init()

    try:
        # Save-Slots und Save-Tokens initialisieren.
        renpy.loadsave.init()
        renpy.savetoken.upgrade_all_savefiles()
        renpy.savetoken.upgrade_all_savefiles_mldsa()
        log_clock("Loading save slot metadata")

        # Persistent-Daten von allen Speicherorten laden.
        renpy.persistent.update()
        game.preferences = game.persistent._preferences
        log_clock("Loading persistent")

        # Liste der gesehenen Statements in diesem Spiel leeren.
        game.seen_session = {}

        # Persistent-Variablen initialisieren.
        renpy.store.persistent = game.persistent  # type: ignore
        renpy.store._preferences = game.preferences  # type: ignore
        renpy.store._test = renpy.test.testsettings._test  # type: ignore

        if renpy.parser.report_parse_errors():
            raise renpy.game.ParseErrorException()

        renpy.game.exception_info = "While executing init code:"

        for id_, (_prio, node) in enumerate(game.script.initcode):
            renpy.game.initcode_ast_id = id_

            node_start = time.time()

            node.execute_init()

            node_duration = time.time() - node_start

            if node_duration > renpy.config.profile_init:
                renpy.display.log.write(
                    f" - Init at {node.filename}:{node.linenumber} took {1000 * node_duration:.0f} ms."
                )

        renpy.game.exception_info = "After initialization, but before game start."

        # Prüfen, ob Android simuliert werden soll.
        renpy.android = renpy.android or renpy.config.simulate_android

        # Logging neu einrichten.
        renpy.log.post_init()

        # Post-Init-Code ausführen, falls vorhanden.
        for i in renpy.game.post_init:
            i()

        renpy.config.post_init()

        renpy.game.script.report_duplicate_labels()

        # Bilder sortieren.
        renpy.display.image.image_names.sort()

        game.persistent._virtual_size = renpy.config.screen_width, renpy.config.screen_height  # type: ignore

        log_clock("Running init code")

        renpy.pyanalysis.load_cache()
        log_clock("Loading analysis data")

        # Skript analysieren und ATL kompilieren.
        renpy.game.script.analyze()
        renpy.atl.compile_all()
        log_clock("Analyze and compile ATL")

        renpy.savelocation.init()
        renpy.loadsave.init()
        log_clock("Reloading save slot metadata")

        # Die Speicherorte enthalten jetzt auch Verzeichnisse, die Init-Code zu
        # config.extra_savedirs hinzugefügt hat (z. B. das Sync-Verzeichnis), also
        # auch dort gespeicherten Ständen ML-DSA-Signaturen geben. Bereits signierte
        # Stände werden übersprungen.
        renpy.savetoken.upgrade_all_savefiles_mldsa()

        # Der Start-Scan (inkl. durch Init-Code ergänzter config.extra_savedirs) hat
        # nun alle Persistent-Daten vor dem Token zusammengeführt. Falls das einmalige
        # ML-DSA-Upgrade läuft, Persistent-Daten an jedem Ort neu signieren und das
        # Upgrade nur als erledigt vermerken, wenn das geklappt hat.
        # Ab hier müssen Persistent-Daten eine vertrauenswürdige Signatur tragen.
        if renpy.savetoken.mldsa_upgrade:
            renpy.savetoken.finish_upgrade(record_mldsa=renpy.savetoken.resign_persistent())
        else:
            renpy.savetoken.finish_upgrade()

        # Einige Umgebungsvariablen prüfen.
        renpy.game.less_memory = "RENPY_LESS_MEMORY" in os.environ
        renpy.game.less_mouse = "RENPY_LESS_MOUSE" in os.environ
        renpy.game.less_updates = "RENPY_LESS_UPDATES" in os.environ

        renpy.dump.dump(False)
        renpy.game.script.make_backups()
        log_clock("Dump and make backups")

        # Bild-Cache initialisieren.
        renpy.display.im.cache.init()
        log_clock("Cleaning cache")

        # Saubere Kopie des Stores anlegen.
        renpy.python.make_clean_stores()
        log_clock("Making clean stores")

        # Keymap initialisieren.
        renpy.display.behavior.init_keymap()

        gc.collect(2)

        if gc.garbage:
            del gc.garbage[:]

        if renpy.config.manage_gc:
            gc.set_threshold(*renpy.config.gc_thresholds)

            gc_debug = int(os.environ.get("RENPY_GC_DEBUG", 0))

            if renpy.config.gc_print_unreachable:
                gc_debug |= gc.DEBUG_SAVEALL

            gc.set_debug(gc_debug)

        else:
            gc.set_threshold(700, 10, 10)

        log_clock("Initial gc")

        # Debugging für Dateiöffnungen starten.
        renpy.debug.init_main_thread_open()

        # Grafik (ggf.) initialisieren.
        if not game.interface:
            renpy.display.core.Interface()
            log_clock("Creating interface object")

        # Übersetzung initialisieren.
        renpy.translation.init_translation()
        log_clock("Init translation")

        # Ausführung starten.
        restart = None

        while True:
            if "traceback_load" in renpy.session:
                del renpy.session["traceback_load"]

            if restart:
                renpy.display.screen.before_restart()

            try:
                try:
                    run(restart)
                finally:
                    restart = (renpy.config.end_game_transition, "_invoke_main_menu", "_main_menu")

            except renpy.game.QuitException:
                renpy.audio.audio.fadeout_all()
                raise

            except game.FullRestartException as e:
                restart = e.reason

            finally:

                renpy.display.tts.stop_tts()

                renpy.persistent.update(True)
                renpy.persistent.save_on_quit_MP()

                # Live2D zurücksetzen, falls vorhanden.
                try:
                    renpy.gl2.live2d.reset_states()
                except Exception:
                    pass

                # Ausstehende Interface-Arbeit abschließen.
                renpy.display.interface.finish_pending()

                # Ren'Py ein paar Sekunden Zeit geben, das Speichern abzuschließen.
                renpy.loadsave.autosave_not_running.wait(3.0)

                # At-Exit-Callbacks ausführen.
                for cb in renpy.config.at_exit_callbacks:
                    cb()

    finally:
        gc.set_debug(0)

        for i in renpy.config.quit_callbacks:
            i()

        renpy.loader.auto_quit()
        renpy.savelocation.quit()
        renpy.translation.write_updated_strings()

    # Das wird bei einer normalen Rückkehr ohne Fehler ausgeführt.
    if not renpy.display.error.error_handled:
        renpy.display.render.check_at_shutdown()
