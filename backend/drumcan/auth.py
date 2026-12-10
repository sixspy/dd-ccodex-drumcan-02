"""录包员登录。口令用盐和多次摘要保存，会话十二小时失效。"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import time

from drumcan.db import row_dict

ROUNDS = 8000
TTL_MS = 12 * 60 * 60 * 1000


def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), ROUNDS)
    return salt, digest.hex()


def verify_password(password: str, salt: str, pass_hash: str) -> bool:
    _salt, digest = hash_password(password, salt)
    return hmac.compare_digest(digest, pass_hash)


def authenticate(conn, username: str, password: str) -> dict | None:
    row = conn.execute(
        "SELECT id, username, pass_hash, pass_salt, display_name FROM operators WHERE username = ?",
        (username.strip(),),
    ).fetchone()
    if row is None:
        return None
    if not verify_password(password, row["pass_salt"], row["pass_hash"]):
        return None
    return {"id": row["id"], "username": row["username"], "display_name": row["display_name"]}


def create_session(conn, operator_id: int) -> str:
    token = secrets.token_hex(24)
    conn.execute(
        "INSERT INTO sessions (token, operator_id, created_ms) VALUES (?, ?, ?)",
        (token, operator_id, int(time.time() * 1000)),
    )
    return token


def operator_from_token(conn, token: str) -> dict | None:
    if not token:
        return None
    row = conn.execute(
        """
        SELECT o.id, o.username, o.display_name, s.created_ms
        FROM sessions s
        JOIN operators o ON o.id = s.operator_id
        WHERE s.token = ?
        """,
        (token,),
    ).fetchone()
    found = row_dict(row)
    if found is None:
        return None
    age = int(time.time() * 1000) - int(found["created_ms"])
    if age > TTL_MS:
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        return None
    return {"id": found["id"], "username": found["username"], "display_name": found["display_name"]}


def drop_session(conn, token: str) -> None:
    conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
