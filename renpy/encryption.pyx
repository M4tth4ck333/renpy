# cython: language_level=3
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

from libc.stdint cimport uint8_t, uint64_t
from libc.stddef cimport size_t

import hashlib
import html
import json
import sqlite3
import sys

cdef extern from "libhydrogen/hydrogen.c":

    enum:
        hydro_secretbox_HEADERBYTES
        hydro_secretbox_KEYBYTES

    int hydro_init()

    int hydro_secretbox_encrypt(uint8_t *c, const void *m_, size_t mlen, uint64_t msg_id,
                                const char    ctx[8],
                                const uint8_t key[32])

    int hydro_secretbox_decrypt(void *m_, const uint8_t *c, size_t clen, uint64_t msg_id,
                                const char    ctx[8],
                                const uint8_t key[32])

    pass

if hydro_init() != 0:
    raise ImportError("Initialisierung von libhydrogen fehlgeschlagen.")

SECRETBOX_KEYBYTES = hydro_secretbox_KEYBYTES
SECRETBOX_HEADERBYTES = hydro_secretbox_HEADERBYTES
SECRETBOX_CONTEXT = b"shirocat"

HYDRO_SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS secretbox_audit (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at     TEXT NOT NULL DEFAULT (datetime('now')),
    operation      TEXT NOT NULL,
    msg_id         INTEGER NOT NULL,
    context_name   TEXT NOT NULL,
    key_sha256     TEXT NOT NULL,
    payload_sha256 TEXT NOT NULL,
    success        INTEGER NOT NULL,
    error_detail   TEXT
);
"""


def secretbox_encrypt(bytes message, bytes key, uint64_t msg_id=0, bytes context=SECRETBOX_CONTEXT):
    """
    Verschlüsselt die angegebene Nachricht und gibt den Chiffretext zurück.

    Schlüssel müssen genau 32 Bytes lang sein.
    """

    if len(key) != hydro_secretbox_KEYBYTES:
        raise ValueError("Schlüssel muss %d Bytes lang sein" % hydro_secretbox_KEYBYTES)

    if len(context) != 8:
        raise ValueError("Kontext muss genau 8 Bytes lang sein")

    cdef bytearray cyphertext = bytearray(hydro_secretbox_HEADERBYTES + len(message))

    if hydro_secretbox_encrypt(
        <uint8_t *> <char *> cyphertext,
        <char *> message,
        len(message),
        msg_id,
        <const char *> <char *> context,
        <const uint8_t *> <char *> key,
    ) != 0:
        raise ValueError("Verschlüsselung fehlgeschlagen")

    return bytes(cyphertext)


def secretbox_decrypt(bytes cyphertext, bytes key, uint64_t msg_id=0, bytes context=SECRETBOX_CONTEXT):
    """
    Entschlüsselt den angegebenen Chiffretext und gibt die Nachricht zurück.

    Schlüssel müssen genau 32 Bytes lang sein.
    """

    if len(key) != hydro_secretbox_KEYBYTES:
        raise ValueError("Schlüssel muss %d Bytes lang sein" % hydro_secretbox_KEYBYTES)

    if len(context) != 8:
        raise ValueError("Kontext muss genau 8 Bytes lang sein")

    if len(cyphertext) < hydro_secretbox_HEADERBYTES:
        raise ValueError("Chiffretext ist kürzer als der Header (%d Bytes)" % hydro_secretbox_HEADERBYTES)

    cdef bytearray message = bytearray(len(cyphertext) - hydro_secretbox_HEADERBYTES)

    if hydro_secretbox_decrypt(
        <char *> message,
        <const uint8_t *> <char *> cyphertext,
        len(cyphertext),
        msg_id,
        <const char *> <char *> context,
        <const uint8_t *> <char *> key,
    ) != 0:
        raise ValueError("Entschlüsselung fehlgeschlagen")

    return bytes(message)


class SecretboxStatus:
    """Jupyter-/IPython- und React-taugliches Ergebnis für Secretbox-Operationen."""

    def __init__(
        self,
        operation: str,
        success: bool,
        msg_id: int,
        context_name: str,
        key_sha256: str,
        payload_sha256: str,
        error_detail: str | None = None,
    ) -> None:
        self.operation = operation
        self.success = success
        self.msg_id = msg_id
        self.context_name = context_name
        self.key_sha256 = key_sha256
        self.payload_sha256 = payload_sha256
        self.error_detail = error_detail

    def to_react_payload(self) -> dict[str, object]:
        return {
            "operation": self.operation,
            "success": self.success,
            "msgId": self.msg_id,
            "context": self.context_name,
            "keySha256": self.key_sha256,
            "payloadSha256": self.payload_sha256,
            "error": self.error_detail,
            "runtime": getattr(sys.implementation, "name", "unknown"),
        }

    def to_json(self) -> str:
        return json.dumps(self.to_react_payload(), ensure_ascii=False)

    def _repr_html_(self) -> str:
        badge = "OK" if self.success else "FEHLER"
        color = "#2e7d32" if self.success else "#c62828"
        err = f"<div>Fehler: <code>{html.escape(self.error_detail)}</code></div>" if self.error_detail else ""
        return (
            f"<div style='font-family:monospace;border:1px solid {color};border-radius:4px;padding:8px;'>"
            f"<b style='color:{color};'>[{badge}]</b> libhydrogen.{html.escape(self.operation)} "
            f"(msg_id={self.msg_id}, ctx=<code>{html.escape(self.context_name)}</code>)"
            f"<div>key: <code>{html.escape(self.key_sha256[:16])}…</code></div>"
            f"<div>payload: <code>{html.escape(self.payload_sha256[:16])}…</code></div>{err}</div>"
        )


def secretbox_encrypt_audited(
    bytes message,
    bytes key,
    *,
    msg_id: int = 0,
    context: bytes = SECRETBOX_CONTEXT,
    sqlite_conn: sqlite3.Connection | None = None,
):
    """Wie ``secretbox_encrypt``, protokolliert optional in SQLite und liefert ``(ciphertext, status)``."""
    key_hash = hashlib.sha256(key).hexdigest()
    msg_hash = hashlib.sha256(message).hexdigest()
    ctx_name = context.decode("latin1", errors="replace")

    try:
        ct = secretbox_encrypt(message, key, msg_id=msg_id, context=context)
    except Exception as exc:
        status = SecretboxStatus("encrypt", False, msg_id, ctx_name, key_hash, msg_hash, f"{type(exc).__name__}: {exc}")
        _log_secretbox_sqlite(sqlite_conn, status)
        raise

    status = SecretboxStatus("encrypt", True, msg_id, ctx_name, key_hash, hashlib.sha256(ct).hexdigest())
    _log_secretbox_sqlite(sqlite_conn, status)
    return ct, status


def secretbox_decrypt_audited(
    bytes cyphertext,
    bytes key,
    *,
    msg_id: int = 0,
    context: bytes = SECRETBOX_CONTEXT,
    sqlite_conn: sqlite3.Connection | None = None,
):
    """Wie ``secretbox_decrypt``, protokolliert optional in SQLite und liefert ``(message, status)``."""
    key_hash = hashlib.sha256(key).hexdigest()
    ct_hash = hashlib.sha256(cyphertext).hexdigest()
    ctx_name = context.decode("latin1", errors="replace")

    try:
        pt = secretbox_decrypt(cyphertext, key, msg_id=msg_id, context=context)
    except Exception as exc:
        status = SecretboxStatus("decrypt", False, msg_id, ctx_name, key_hash, ct_hash, f"{type(exc).__name__}: {exc}")
        _log_secretbox_sqlite(sqlite_conn, status)
        raise

    status = SecretboxStatus("decrypt", True, msg_id, ctx_name, key_hash, hashlib.sha256(pt).hexdigest())
    _log_secretbox_sqlite(sqlite_conn, status)
    return pt, status


def _log_secretbox_sqlite(conn: sqlite3.Connection | None, status: SecretboxStatus) -> None:
    if conn is None:
        return
    conn.executescript(HYDRO_SQLITE_SCHEMA)
    with conn:
        conn.execute(
            """
            INSERT INTO secretbox_audit (
                operation, msg_id, context_name, key_sha256, payload_sha256, success, error_detail
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                status.operation,
                status.msg_id,
                status.context_name,
                status.key_sha256,
                status.payload_sha256,
                1 if status.success else 0,
                status.error_detail,
            ),
        )
