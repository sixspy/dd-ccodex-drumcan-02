"""录包时钟。右沿取占用表里的最大时刻，新记录只加一毫秒，不跟墙钟跳走。"""

from __future__ import annotations


def peek_next(conn, channel: str | None = None) -> int:
    if channel:
        row = conn.execute(
            "SELECT COALESCE(MAX(at_ms), 0) AS m FROM occupancy WHERE channel = ?",
            (channel,),
        ).fetchone()
    else:
        row = conn.execute("SELECT COALESCE(MAX(at_ms), 0) AS m FROM occupancy").fetchone()
    return int(row["m"]) + 1


def cursor_of(conn, channel: str) -> dict | None:
    row = conn.execute(
        "SELECT channel, last_sequence, last_ms FROM seq_cursor WHERE channel = ?",
        (channel,),
    ).fetchone()
    if row is None:
        return None
    return {"channel": row["channel"], "last_sequence": int(row["last_sequence"]), "last_ms": int(row["last_ms"])}
