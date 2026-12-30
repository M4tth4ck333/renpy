    #!/usr/bin/env python
from __future__ import print_function

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
import os
import sqlite3
import subprocess
import sys

import requests

from renpy import version_tuple  # @UnresolvedImport
from renpy.versions import generate_vc_version

from distribute import read_release_version

branch = os.popen("git branch --show-current").read().strip()

SOURCE = [
    "/home/tom/ab/renpy",
    "/home/tom/ab/renpy-build-" + branch,
]

DB_PATH = "/home/tom/ab/renpy/releases.sqlite3"

# Files in the dl directory that are not uploaded to the GitHub release.
GITHUB_EXCLUDE = {
    "android-native-symbols.zip",
    "public_key.pem",
    "public_key_mldsa.pem",
    "updates.ecdsa",
    "updates.mldsa",
}


@contextmanager
def pushd(path):
    prev = os.getcwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(prev)


@dataclass
class ReleaseRecord:
    version: str
    short_version: str
    branch: str
    status: str = "planned"  # planned | tagged | uploaded | failed
    notes_source: str = ""
    id: int | None = None


class SqliteORM:
    def __init__(self, db_path=DB_PATH):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        with self.conn:
            self.conn.execute("PRAGMA foreign_keys = ON")

    def close(self):
        self.conn.close()

    def init_schema(self):
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS releases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version TEXT NOT NULL UNIQUE,
                    short_version TEXT NOT NULL,
                    branch TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'planned',
                    notes_source TEXT NOT NULL DEFAULT ''
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS release_artifacts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    release_id INTEGER NOT NULL REFERENCES releases(id) ON DELETE CASCADE,
                    filename TEXT NOT NULL,
                    uploaded INTEGER NOT NULL DEFAULT 0,
                    UNIQUE(release_id, filename)
                )
                """
            )

    def upsert_release(self, rec):
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO releases (version, short_version, branch, status, notes_source)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(version) DO UPDATE SET
                    short_version = excluded.short_version,
                    branch = excluded.branch,
                    status = CASE
                        WHEN releases.status = 'uploaded' THEN releases.status
                        ELSE excluded.status
                    END,
                    notes_source = COALESCE(NULLIF(excluded.notes_source, ''), releases.notes_source)
                """,
                (rec.version, rec.short_version, rec.branch, rec.status, rec.notes_source),
            )
            row = self.conn.execute(
                "SELECT * FROM releases WHERE version = ?",
                (rec.version,),
            ).fetchone()
        return ReleaseRecord(**dict(row))

    def set_status(self, version, status):
        with self.conn:
            self.conn.execute(
                "UPDATE releases SET status = ? WHERE version = ?",
                (status, version),
            )

    def mark_artifact_uploaded(self, version, filename, uploaded=True):
        row = self.conn.execute(
            "SELECT id FROM releases WHERE version = ?",
            (version,),
        ).fetchone()
        if row is None:
            raise KeyError("Release {} not found in DB".format(version))
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO release_artifacts (release_id, filename, uploaded)
                VALUES (?, ?, ?)
                ON CONFLICT(release_id, filename) DO UPDATE SET uploaded = excluded.uploaded
                """,
                (row["id"], filename, int(uploaded)),
            )

    def is_artifact_uploaded(self, version, filename):
        row = self.conn.execute(
            """
            SELECT ra.uploaded
            FROM release_artifacts ra
            JOIN releases r ON r.id = ra.release_id
            WHERE r.version = ? AND ra.filename = ?
            """,
            (version, filename),
        ).fetchone()
        return bool(row and row["uploaded"])


def get_release_notes(short_version):
    """
    Returns the notes for the GitHub release of `short_version` (a three-part version like 8.6.0).

    This is the contents of the release announcement at https://www.renpy.org/release/<short_version>.md if it
    exists, and otherwise a link to the release page. Errors other than a 404 are raised, so a network problem
    doesn't silently replace the announcement with the link.
    """

    url = "https://www.renpy.org/release/" + short_version + ".md"

    response = requests.get(url, timeout=30)

    if response.status_code != 404:
        response.raise_for_status()
        return response.content.decode("utf-8")

    print("{} not found, using a link as the release notes.".format(url))
    return "See https://www.renpy.org/release/" + short_version


def build_parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", action="store_true")
    ap.add_argument("--prerelease", action="store_true")
    ap.add_argument("--experimental", action="store_true")
    ap.add_argument(
        "--no-tag", "-n", action="store_true", help="Skip creating tags. The current commit must already be tagged."
    )
    ap.add_argument("--push-tags", action="store_true")
    ap.add_argument("--delete-tag")
    ap.add_argument("--github", action="store_true")
    ap.add_argument("--real", action="store_true")
    ap.add_argument("--version")
    ap.add_argument("--db", default=DB_PATH, help="Path to SQLite tracking database.")
    return ap


def main(argv=None):
    ap = build_parser()

    if argv is not None:
        args = ap.parse_args(argv)
    elif "get_ipython" in globals() and get_ipython() is not None:
        args, _ = ap.parse_known_args([])
    else:
        args = ap.parse_args()

    if args.no_tag and not subprocess.check_output(["git", "tag", "--points-at", "HEAD"]):
        ap.error("--no-tag requires the current commit to have a tag.")

    if args.version:
        version = args.version
    else:
        version = generate_vc_version()["version"]

    short_version = version.partition("+")[0].rpartition(".")[0]
    major = version.partition(".")[0]

    print("Version", version)

    if not args.real:
        print("Did you want to use scripts/add_all.sh? If not, give --real.")
        return 1

    orm = SqliteORM(args.db)
    orm.init_schema()

    try:
        notes_url = "https://www.renpy.org/release/" + short_version + ".md"
        orm.upsert_release(
            ReleaseRecord(
                version=version,
                short_version=short_version,
                branch=branch,
                status="planned",
                notes_source=notes_url,
            )
        )

        if args.github:
            notes = get_release_notes(short_version)

            subprocess.check_call(["git", "push", "--tags"])
            subprocess.check_call([
                "gh",
                "release",
                "create",
                version,
                "--notes",
                notes,
                "-t",
                "Ren'Py {}".format(short_version),
            ])

            dn = "/home/tom/ab/renpy/dl/" + short_version

            for fn in os.listdir(dn):
                full_path = os.path.join(dn, fn)
                if os.path.isdir(full_path):
                    continue

                if fn == ".build_cache":
                    continue

                if fn.endswith(".update.gz"):
                    continue

                if fn.endswith(".update.json"):
                    continue

                if fn.startswith("updates.json"):
                    continue

                if fn.endswith(".zsync"):
                    continue

                if fn.endswith(".sums"):
                    continue

                if fn in GITHUB_EXCLUDE:
                    continue

                if orm.is_artifact_uploaded(version, fn):
                    continue

                subprocess.check_call(["gh", "release", "upload", version, full_path])
                orm.mark_artifact_uploaded(version, fn, uploaded=True)

            orm.set_status(version, "uploaded")
            return 0

        # Don't publish a build of something other than the current version.
        if args.release or args.prerelease or args.experimental:
            release_version = read_release_version("/home/tom/ab/renpy/dl/" + short_version)

            if release_version != version:
                print("dl/{} contains {}, not {}.".format(short_version, release_version, version))
                orm.set_status(version, "failed")
                return 1

        if args.release:
            subprocess.check_call(["/home/tom/ab/renpy/scripts/checksums.py", "/home/tom/ab/renpy/dl/" + short_version])

        if args.delete_tag:
            for src in SOURCE:
                with pushd(src):
                    tag = args.delete_tag if src == SOURCE[0] else "renpy-" + args.delete_tag
                    subprocess.call(["git", "tag", "-d", tag])

            return 0

        if args.push_tags:
            for src in SOURCE:
                with pushd(src):
                    if subprocess.call(["git", "push", "--tags"]):
                        print("Tags not pushed: {}".format(os.getcwd()))
                        orm.set_status(version, "failed")
                        return 1

            print("Pushed tags.")
            return 0

        if args.release:
            links = ["release", "prerelease", "experimental"]
            tag = True
        elif args.prerelease:
            links = ["prerelease", "experimental"]
            tag = True
        elif args.experimental:
            links = ["experimental"]
            tag = False
        else:
            links = []
            tag = False

        if args.no_tag:
            tag = False

        links = [i + "-" + major for i in links]

        if tag:
            for src in SOURCE:
                with pushd(src):
                    if subprocess.call(["git", "diff", "--quiet", "HEAD"]):
                        print("Directory not checked in: {}".format(os.getcwd()))
                        orm.set_status(version, "failed")
                        return 1

            for src in SOURCE:
                with pushd(src):
                    tag_name = version if src == SOURCE[0] else "renpy-" + version
                    subprocess.check_call(["git", "tag", "-a", tag_name, "-m", "Tagging Ren'Py + " + version + " release."])

            orm.set_status(version, "tagged")

        with pushd("/home/tom/ab/renpy/dl"):
            for link in links:
                if os.path.exists(link):
                    os.unlink(link)
                os.symlink(short_version, link)

        with pushd("/home/tom/ab/website"):
            subprocess.check_call("./upload.sh")

        with pushd("/home/tom/ab/renpy/sphinx"):
            if args.release:
                subprocess.check_call("./upload.sh")
            elif args.prerelease:
                subprocess.check_call("./upload_dev.sh")

        print("Version", version)
        return 0
    except Exception:
        orm.set_status(version, "failed")
        raise
    finally:
        orm.close()


if __name__ == "__main__":
    sys.exit(main())
