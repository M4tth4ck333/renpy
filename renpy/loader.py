# Copyright 2004-2026 Tom Rothamel <pytom@bishoujo.us>
#
# Genehmigung wird hiermit kostenlos jeder Person erteilt, die eine Kopie
# dieser Software und der zugehörigen Dokumentationsdateien (die „Software“)
# erhält, um ohne Einschränkung mit der Software zu handeln, einschließlich
# der Rechte zur Nutzung, zum Kopieren, Ändern, Zusammenführen, Veröffentlichen,
# Verteilen, Unterlizenzieren und/oder Verkaufen von Kopien der Software,
# vorbehaltlich der folgenden Bedingungen:
#
# Der obige Urheberrechtsvermerk und dieser Genehmigungsvermerk müssen in
# allen Kopien oder wesentlichen Teilen der Software enthalten sein.
#
# DIE SOFTWARE WIRD „WIE BESEHEN“ BEREITGESTELLT, OHNE JEGLICHE AUSDRÜCKLICHE
# ODER STILLSCHWEIGENDE GEWÄHRLEISTUNG, EINSCHLIESSLICH ABER NICHT BESCHRÄNKT
# AUF DIE GEWÄHRLEISTUNG DER MARKTGÄNGIGKEIT, DER EIGNUNG FÜR EINEN
# BESTIMMTEN ZWECK UND DER NICHTVERLETZUNG VON RECHTEN DRITTER. IN KEINEM
# FALL HAFTEN DIE AUTOREN ODER URHEBERRECHTSINHABER FÜR ANSPRÜCHE, SCHÄDEN
# ODER SONSTIGE HAFTUNG.

from typing import Callable, Literal

import renpy
import os
import os.path
import threading
import zlib
import re
import io
import unicodedata
import time
import pathlib

from renpy.pygame.iostream import IOPath, IOBuffer, IOSubFile

from renpy.compat.pickle import loads
from renpy.webloader import DownloadNeeded


# Physische Pfade
def get_path(fn):
    """
    Gibt den Pfad zu `fn` relativ zum `gamedir` zurück. Falls übergeordnete
    Verzeichnisse nicht existieren, wird versucht, sie anzulegen.

    Liefert immer einen Pfad, der aber nicht zwingend schreibbar ist.
    """

    fn = os.path.join(renpy.config.gamedir, fn)
    dn = os.path.dirname(fn)

    try:
        if not os.path.exists(dn):
            os.makedirs(dn)
    except Exception:
        pass

    return fn


# Asset-Laden

apks = []
game_apks = []
split_apks = []


def find_apks() -> None:
    """
    Sucht nach APKs zum Laden von Daten und ergänzt `apks`, `game_apks`
    sowie `split_apks`.
    """

    if apks:
        return

    import android.apk  # type: ignore

    packs = [
        os.environ[i]
        for i in ["ANDROID_PACK_FF" + str(j + 1) for j in range(4)]
        if i in os.environ and os.environ[i].endswith(".apk")
    ]

    if renpy.config.renpy_base == renpy.config.basedir:
        # Spieldaten aus den APKs lesen.

        apks.append(android.apk.APK(prefix="assets/x-game/"))
        game_apks.append(apks[-1])
        for i in packs:
            apks.append(android.apk.APK(apk=i, prefix="assets/game/"))
            game_apks.append(apks[-1])
            split_apks.append(apks[-1])

    apks.append(android.apk.APK(prefix="assets/x-renpy/x-common/"))
    for i in packs:
        apks.append(android.apk.APK(apk=i, prefix="assets/renpy/common/"))
        split_apks.append(apks[-1])


# Dateien auf der Festplatte sollen vor Archiven geprüft werden, damit z. B.
# ein aktuelles bytecode.rpyb nicht ausgehebelt wird.
archives = []

# Zuordnung von Kleinbuchstaben-Dateinamen auf den Originalnamen.
lower_map: dict[str, str] = {}


class ArchiveHandlers:
    def __init__(self):
        self.exts = {}
        self.peek = {}

    def append(self, handler):
        candidates = []
        header_sizes = []

        for header in handler.get_supported_headers():
            candidates.append((header, handler))
            header_sizes.append(len(header))

        peek = max(header_sizes)

        for ext in handler.get_supported_extensions():
            self.exts.setdefault(ext, []).extend(candidates)
            self.peek[ext] = max(self.peek.get(ext, 0), peek)

    def spec(self, ext):
        return self.peek[ext], self.exts[ext]


# Liste registrierter Archiv-Handler.
archive_handlers = ArchiveHandlers()


class RPAv3ArchiveHandler(object):
    """
    Archiv-Handler für RPAv3-Archive.
    """

    archive_extension = ".rpa"

    @staticmethod
    def get_supported_extensions():
        return [".rpa"]

    @staticmethod
    def get_supported_headers():
        return [b"RPA-3.0 "]

    @staticmethod
    def read_index(infile):
        l = infile.read(40)
        offset = int(l[8:24], 16)
        key = int(l[25:33], 16)
        infile.seek(offset)
        index = loads(zlib.decompress(infile.read()))

        # Index deobfuskieren.
        for k in index.keys():
            if len(index[k][0]) == 2:
                index[k] = [(offset ^ key, dlen ^ key) for offset, dlen in index[k]]
            else:
                index_list = []

                for offset, dlen, start in index[k]:
                    if start:
                        if not isinstance(start, bytes):
                            start = start.encode("latin-1")

                        index_list.append((start,))

                    index_list.append((offset ^ key, dlen ^ key))

                index[k] = index_list

        return index


archive_handlers.append(RPAv3ArchiveHandler)


class RPAv2ArchiveHandler(object):
    """
    Archiv-Handler für RPAv2-Archive.
    """

    archive_extension = ".rpa"

    @staticmethod
    def get_supported_extensions():
        return [".rpa"]

    @staticmethod
    def get_supported_headers():
        return [b"RPA-2.0 "]

    @staticmethod
    def read_index(infile):
        l = infile.read(24)
        offset = int(l[8:], 16)
        infile.seek(offset)
        index = loads(zlib.decompress(infile.read()))

        return index


archive_handlers.append(RPAv2ArchiveHandler)


class RPAv1ArchiveHandler(object):
    """
    Archiv-Handler für RPAv1-Archive.
    """

    archive_extension = ".rpa"

    @staticmethod
    def get_supported_extensions():
        return [".rpi"]

    @staticmethod
    def get_supported_headers():
        return [b"\x78\x9c"]

    @staticmethod
    def read_index(infile):
        return loads(zlib.decompress(infile.read()))


archive_handlers.append(RPAv1ArchiveHandler)


def index_files():
    """
    Initialisiert die verschiedenen Datei-Indizes.
    """

    arc_files.clear()
    common_files.clear()
    game_files.clear()
    lower_map.clear()

    if renpy.android:
        find_apks()

    for _dir, fn in listdirfiles():
        lower_map[unicodedata.normalize("NFC", fn.lower())] = fn

    for fn in remote_files:
        lower_map[unicodedata.normalize("NFC", fn.lower())] = fn


def index_archives():
    """
    Lädt die Indizes aller erkannten Archivdateien.
    """

    arc_files.sort(reverse=True)

    archives.clear()
    renpy.config.archives.clear()

    for stem, ext, fn in arc_files:
        with open(fn, "rb") as f:
            peek, handlers = archive_handlers.spec(ext)
            file_header = f.read(peek)

            for header, handler in handlers:
                if not file_header.startswith(header):
                    continue

                f.seek(0, 0)
                index = handler.read_index(f)
                archives.append((fn, index))
                break

        renpy.config.archives.append(stem)


def walkdir(path, elide=None):
    if elide is None:
        # Aus Performancegründen nur die oberste Ebene auf Existenz prüfen.
        if not os.path.exists(path) and not renpy.config.developer:
            return

        path = os.path.normpath(path)
        elide = len(path) + 1

    for de in os.scandir(path):
        if de.name[0] == ".":
            continue

        if de.is_dir():
            yield from walkdir(de.path, elide)
        else:
            yield de.path[elide:].replace("\\", "/")


# Liste der als Archive erkannten Dateien.
arc_files = []

# Liste der Dateien im common-Verzeichnis.
common_files: list[tuple[str, str]] = []

# Liste der Spieldateien.
game_files: list[tuple[str, str]] = []

# Cache, ob eine Datei ladbar ist.
loadable_cache = {}

# Cache/Metadaten für herunterladbare Remote-Dateien.
remote_files = {}


# Callbacks zum Befüllen der obigen Listen.
scandirfiles_callbacks = []


type TreeEntry = dict[str, "TreeEntry"] | Literal[True]
tree: TreeEntry = {}
"""Baumstruktur aus Dateien und Verzeichnissen für die Traversierung; Verzeichnisse sind Dicts, Dateien True."""


def scandirfiles():
    """
    Scannt Verzeichnisse, Archive und APKs und füllt `game_files` sowie
    `common_files`.
    """

    seen = set()

    def add(dn, fn, files, seen):
        fn = str(fn)

        if fn in seen:
            return

        if fn.startswith("cache/"):
            return

        if fn.startswith("saves/"):
            return

        files.append((dn, fn))
        seen.add(fn)
        loadable_cache[unicodedata.normalize("NFC", fn.lower())] = True

        # Dateibaum für Ressourcen-Traversierung aufbauen.

        parts = fn.split("/")
        rest = parts[-1]
        first = parts[:-1]

        t = tree
        for i in first:
            assert t is not True

            if (i not in t) or (t[i] is True):
                t[i] = {}

            t = t[i]

        assert t is not True
        t[rest] = True

    for i in scandirfiles_callbacks:
        i(add, seen)


def scandirfiles_from_apk(add, seen):
    """
    Scannt APKs und füllt `game_files` sowie `common_files`.
    """

    for apk in apks:
        if apk not in game_apks:
            files = common_files
        else:
            files = game_files

        for f in apk.list():
            # Führendes „x-“ entfernen, mit dem aapt Dateien einschließt.
            if apk not in split_apks:
                f = "/".join(i[2:] for i in f.split("/"))

            add(None, f, files, seen)


if renpy.android:
    scandirfiles_callbacks.append(scandirfiles_from_apk)


def scandirfiles_from_remote_file(add, seen):
    """
    Füllt `game_files` aus `renpyweb_remote_files.txt`.
    """

    # HTML5-Remote-Dateien
    index_filename = os.path.join(renpy.config.gamedir, "renpyweb_remote_files.txt")
    if os.path.exists(index_filename):
        files = game_files
        with open(index_filename, "r") as remote_index:
            while True:
                f = remote_index.readline()
                metadata = remote_index.readline()
                if f == "" or metadata == "":  # Dateiende
                    break

                f = f.rstrip("\r\n")
                metadata = metadata.rstrip("\r\n")
                (entry_type, entry_size) = metadata.split(" ")
                if entry_type == "image":
                    entry_size = [int(i) for i in entry_size.split(",")]

                add("/game", f, files, seen)
                remote_files[f] = {"type": entry_type, "size": entry_size}


if renpy.emscripten or os.environ.get("RENPY_SIMULATE_DOWNLOAD", False):
    scandirfiles_callbacks.append(scandirfiles_from_remote_file)


def scandirfiles_from_filesystem(add, seen):
    """
    Scannt Verzeichnisse und füllt `arc_files`, `game_files` sowie `common_files`.
    """

    exts = archive_handlers.exts

    for i in renpy.config.searchpath:
        if i == renpy.config.commondir:
            files = common_files
        else:
            files = game_files

        i = os.path.join(renpy.config.basedir, i)

        for j in walkdir(i):
            # rpartition ist deutlich schneller als pathlib und splitext.
            stem, _, ext = j.rpartition(".")
            ext = "." + ext

            if ext in exts:
                arc_files.append((stem, ext, f"{i}/{j}"))
            else:
                add(i, j, files, seen)


scandirfiles_callbacks.append(scandirfiles_from_filesystem)


def scandirfiles_from_archives(add, seen):
    """
    Scannt Archive und füllt `game_files`.
    """

    if arc_files and not archives:
        index_archives()

    files = game_files

    for _fn, index in archives:
        for j in index:
            add(None, j, files, seen)


scandirfiles_callbacks.append(scandirfiles_from_archives)


def listdirfiles(common=True, game=True):
    """
    Gibt eine Liste von `(Verzeichnis, Datei)`-Tupeln zurück. Bei Dateien aus
    Archiven ist das Verzeichnis `None`.
    """

    if (not game_files) and (not common_files):
        scandirfiles()

    rv = []

    if common:
        rv.extend(common_files)
    if game:
        rv.extend(game_files)

    return rv


open_file: Callable[[str | os.PathLike, Literal["rb", "wb"]], io.RawIOBase] = IOPath


# Callbacks zum Öffnen eines Python-Dateiobjekts.
file_open_callbacks = []


def load_core(name):
    """
    Gibt ein geöffnetes Python-Dateiobjekt für `name` zurück.
    """

    name = lower_map.get(unicodedata.normalize("NFC", name.lower()), name)

    if renamed := renpy.config.renamed_files.get(name.lower()):
        return load_core(renamed)

    for i in file_open_callbacks:
        rv = i(name)
        if rv is not None:
            return rv

    return None


def load_from_file_open_callback(name):
    """
    Öffnet die Datei über `config.file_open_callback`, falls gesetzt.
    """

    if renpy.config.file_open_callback:
        return renpy.config.file_open_callback(name)

    return None


file_open_callbacks.append(load_from_file_open_callback)


def load_from_filesystem(name):
    """
    Öffnet die Datei direkt aus dem Dateisystem.
    """

    if not renpy.config.force_archives:
        try:
            fn = transfn(name)
            return open_file(fn, "rb")
        except Exception:
            pass

    return None


file_open_callbacks.append(load_from_filesystem)


def load_from_archive(name):
    """
    Öffnet die Datei aus einem Archiv.
    """

    for afn, index in archives:
        if name not in index:
            continue

        # Direkter Pfad.
        if len(index[name]) == 1 and len(index[name][0]) == 2:
            offset, dlen = index[name][0]

            stream = IOSubFile(afn, base=offset, length=dlen, name=name)
            return io.BufferedReader(stream)

        # Kompatibilitätspfad für zerstückelte Einträge.
        parts: list[bytes] = []
        with open(afn, "rb") as f:
            for t in index[name]:
                if len(t) == 1:
                    parts.append(t[0])
                else:
                    offset, dlen = t
                    f.seek(offset)
                    parts.append(f.read(dlen))

            return io.BufferedReader(IOBuffer(b"".join(parts), name=name))

    return None


file_open_callbacks.append(load_from_archive)


def load_from_apk(name):
    """
    Öffnet die Datei aus einem APK.
    """

    for apk in apks:
        prefixed_name = name
        if apk not in split_apks:
            prefixed_name = "/".join("x-" + i for i in name.split("/"))

        try:
            return apk.open(prefixed_name)
        except IOError:
            pass

    return None


if renpy.android:
    file_open_callbacks.append(load_from_apk)


def load_from_remote_file(name):
    """
    Verzögert das Laden einer Remote-Datei, bis sie heruntergeladen wurde.
    """

    if name in remote_files:
        raise DownloadNeeded(relpath=name, rtype=remote_files[name]["type"], size=remote_files[name]["size"])

    return None


if renpy.emscripten or os.environ.get("RENPY_SIMULATE_DOWNLOAD", False):
    file_open_callbacks.append(load_from_remote_file)


def check_name(name):
    """
    Prüft, ob `name` gegen die Pfadregeln von Ren'Py verstößt.
    """

    if renpy.config.reject_backslash and "\\" in name:
        raise Exception("Backslash im Dateinamen; nutze stattdessen '/': %r" % name)

    if renpy.config.reject_relative:
        split = name.split("/")

        if ("." in split) or (".." in split):
            raise Exception("Dateinamen dürfen keine relativen Verzeichnisse wie '.' und '..' enthalten: %r" % name)


def get_translate_path(name):
    """
    Gibt den übersetzten Pfad zu `name` zurück oder `None`, falls kein Mapping greift.
    """

    paths = getattr(renpy.game.preferences, "resource_path_translations", {})

    if not isinstance(paths, dict):
        return None

    match = None

    for source, destination in paths.items():
        if not isinstance(source, str) or not isinstance(destination, str):
            continue

        source = source.strip("/")
        destination = destination.strip("/")

        if not source or not destination:
            continue

        if ((name == source) or name.startswith(source + "/")) and ((match is None) or (len(source) > len(match[0]))):
            match = (source, destination)

    if match is None:
        return None

    source, destination = match
    suffix = name[len(source) :].lstrip("/")

    if suffix:
        return destination + "/" + suffix
    else:
        return destination


def get_special_directories(directory):
    """
    Liefert die Suchverzeichnisse für einen Spezialnamen wie `audio` oder `images`.
    """

    rv = list(renpy.config.special_directory_map.get(directory, [directory]))

    if not renpy.config.add_to_special_directories:
        return rv

    if directory == "audio":
        configured = renpy.config.audio_directories
    elif directory == "images":
        configured = renpy.config.image_directories
    else:
        return rv

    for i in configured:
        i = i.strip("/")

        if i not in rv:
            rv.append(i)

    return rv


def get_prefixes(tl=True, directory=None):
    """
    Gibt eine Liste von Präfixen zurück, in denen nach Dateien gesucht wird.
    """

    rv = []

    if tl:
        language = renpy.game.preferences.language  # type: ignore
    else:
        language = None

    for prefix in renpy.config.search_prefixes:
        if language is not None:
            rv.append(renpy.config.tl_directory + "/" + language + "/" + prefix)

        rv.append(prefix)

    if directory is not None:
        for mapped_directory in get_special_directories(directory):
            if language is not None:
                rv.append(renpy.config.tl_directory + "/" + language + "/" + mapped_directory + "/")

            rv.append(mapped_directory + "/")

    return rv


def load(name, directory=None, tl=True):
    if renpy.display.predict.predicting:
        if threading.current_thread().name == "MainThread":
            if not (renpy.emscripten or os.environ.get("RENPY_SIMULATE_DOWNLOAD", False)):
                raise Exception("Öffnen von {} während der Vorhersage (predict) verweigert.".format(name))

    if renpy.config.reject_backslash and "\\" in name:
        raise Exception("Backslash im Dateinamen; nutze stattdessen '/': %r" % name)

    while "//" in name:
        name = name.replace("//", "/")
    name = name.lstrip("/")

    paths = [p + name for p in get_prefixes(directory=directory, tl=tl)]

    if tl:
        for path in paths:
            translated_name = get_translate_path(path)
            if translated_name is not None:
                rv = load_core(translated_name)
                if rv is not None:
                    return rv

    for path in paths:
        rv = load_core(path)
        if rv is not None:
            return rv

    raise FileNotFoundError("Datei '%s' konnte nicht gefunden werden." % name)


def loadable_core(name):
    """
    Gibt True zurück, wenn `name` mit `load` ladbar ist, sonst False.
    """

    name = lower_map.get(unicodedata.normalize("NFC", name.lower()), name)

    if name in loadable_cache:
        return loadable_cache[name]

    if renamed := renpy.config.renamed_files.get(name.lower()):
        return loadable_core(renamed)

    try:
        transfn(name)
        loadable_cache[name] = True
        return True
    except Exception:
        pass

    for apk in apks:
        prefixed_name = name
        if apk not in split_apks:
            prefixed_name = "/".join("x-" + i for i in name.split("/"))
        if prefixed_name in apk.info:
            loadable_cache[name] = True
            return True

    for _fn, index in archives:
        if name in index:
            loadable_cache[name] = True
            return True

    if name in remote_files:
        loadable_cache[name] = True
        return name

    loadable_cache[name] = False
    return False


def loadable(name, tl=True, directory=None):
    name = name.lstrip("/")

    if (renpy.config.loadable_callback is not None) and renpy.config.loadable_callback(name):
        return True

    paths = [p + name for p in get_prefixes(tl=tl, directory=directory)]

    if tl:
        for path in paths:
            translated_name = get_translate_path(path)
            if (translated_name is not None) and loadable_core(translated_name):
                return True

    for path in paths:
        if loadable_core(path):
            return True

    return False


def transpath(path: str) -> str | None:
    """
    Übersetzt `path` in einen existierenden Pfad in den Suchverzeichnissen
    oder gibt `None` zurück.
    """

    path = path.lstrip("/")
    path = lower_map.get(unicodedata.normalize("NFC", path.lower()), path)

    for d in renpy.config.searchpath:
        fn = os.path.join(renpy.config.basedir, d, path)

        if os.path.isfile(fn):
            return fn


def transfn(name: bytes | str) -> str:
    """
    Versucht, `name` in eine existierende Datei in den Suchverzeichnissen
    aufzulösen.
    """

    if isinstance(name, bytes):
        name = name.decode("utf-8")

    if renpy.config.reject_backslash and "\\" in name:
        raise Exception("Backslash im Dateinamen; nutze stattdessen '/': %r" % name)

    path = transpath(name)

    if path is not None:
        add_auto(path)
        return path

    raise Exception("Datei '%s' konnte nicht gefunden werden." % name)


hash_cache = {}


def get_hash(name):  # type: (str) -> int
    """
    Liefert den Adler-32-Hash des Dateiinhalts oder 0 bei Fehler/Archiv.
    """

    rv = hash_cache.get(name, None)
    if rv is not None:
        return rv

    rv = 0

    try:
        f = load(name)

        while True:
            data = f.read(1024 * 1024)

            if not data:
                break

            rv = zlib.adler32(data, rv)

    except Exception:
        pass

    hash_cache[name] = rv

    return rv


# Auto-Reload


# Dateien, für die ein Neuladen nötig ist.
needs_autoreload = set()

# Zuordnung von Dateinamen auf mtime (oder None, falls nicht vorhanden).
auto_mtimes = {}

# Thread für das Auto-Reload.
auto_thread = None

# True, wenn `auto_thread` laufen soll; False zum Beenden.
auto_quit_flag = True

# Lock für den Auto-Reload-Thread.
auto_lock = threading.Condition()

# Markierung für auf der Blacklist stehende Dateien.
auto_blacklisted = renpy.object.Sentinel("auto_blacklisted")


def auto_mtime(fn):
    """
    Ermittelt die mtime von `fn` oder `None`.
    """

    try:
        return os.path.getmtime(fn)
    except Exception:
        return None


def add_auto(fn, force=False):
    """
    Registriert `fn` zur Überwachung auf Änderungen.
    """

    if not renpy.autoreload:
        return

    if (fn in auto_mtimes) and (not force):
        return

    fn = fn.replace("\\", "/")

    if renpy.config.commondir and pathlib.Path(fn).is_relative_to(renpy.config.commondir):
        return

    for e in renpy.config.autoreload_blacklist:
        if fn.endswith(e):
            with auto_lock:
                auto_mtimes[fn] = auto_blacklisted
            return

    mtime = auto_mtime(fn)

    with auto_lock:
        auto_mtimes[fn] = mtime


max_mtime = 0


def auto_thread_function():
    """
    Thread-Funktion, die `needs_autoreload` bei Änderungen aktualisiert.
    """

    global max_mtime

    while True:
        with auto_lock:
            auto_lock.wait(1.5)

            if auto_quit_flag:
                return

            items = list(auto_mtimes.items())

        for fn, mtime in items:
            if mtime is auto_blacklisted:
                continue

            new_mtime = auto_mtime(fn)

            if new_mtime is not None:
                max_mtime = max(max_mtime, new_mtime)

            if new_mtime != mtime:
                with auto_lock:
                    if auto_mtime(fn) != auto_mtimes[fn]:
                        needs_autoreload.add(fn)


def check_git_index_lock():
    """
    Prüft, ob eine Git-Index-Lock-Datei (`.git/index.lock`) vorliegt.
    """

    to_check = set(os.path.dirname(i) for i in needs_autoreload)
    added = set(to_check)

    while to_check:
        dn = to_check.pop()

        if os.path.exists(os.path.join(dn, ".git", "index.lock")):
            return True

        parent = os.path.dirname(dn)
        if parent not in added:
            added.add(parent)
            to_check.add(os.path.dirname(dn))

    return False


# Flag, ob gerade neu geladen wird.
reloading = False


def check_autoreload():
    """
    Prüft, ob ein Auto-Reload ausgelöst werden soll.
    """

    global reloading

    if reloading:
        return

    # Neuladen verzögern, solange die Git-Index-Lock-Datei existiert.
    if needs_autoreload and check_git_index_lock():
        return

    if time.time() - max_mtime < 0.050:
        return

    while needs_autoreload:
        fn = next(iter(needs_autoreload))
        mtime = auto_mtime(fn)

        with auto_lock:
            needs_autoreload.discard(fn)
            auto_mtimes[fn] = mtime

        if not renpy.autoreload:
            return

        for regex, func in renpy.config.autoreload_functions:
            if re.search(regex, fn, re.I):
                fn = os.path.relpath(fn, renpy.config.gamedir).replace("\\", "/")
                func(fn)
                break
        else:
            reloading = True
            renpy.exports.reload_script()


def auto_init():
    """
    Startet den Auto-Reload-Thread.
    """

    global auto_thread
    global auto_quit_flag
    global needs_autoreload

    needs_autoreload = set()

    if not renpy.autoreload:
        return

    auto_quit_flag = False

    if not renpy.emscripten:
        auto_thread = threading.Thread(target=auto_thread_function)
        auto_thread.daemon = True
        auto_thread.start()


def auto_quit():
    """
    Beendet den Auto-Reload-Thread.
    """
    global auto_quit_flag

    if auto_thread is None:
        return

    auto_quit_flag = True

    with auto_lock:
        auto_lock.notify_all()

    auto_thread.join()
