"""废帧匣只读废帧表。列表来源标记全部是废帧，供切口十五旁观。"""

from __future__ import annotations

import json

from drumcan.canfd.cuts import watch
from drumcan.canfd.explain import hints_for
from drumcan.services.clock_svc import peek_next
from drumcan.services.guard_svc import wall_now


def write_scrap(conn, report: dict, operator_name: str) -> int:
    ms = peek_next(conn)
    wall = wall_now()
    wire = report.get("wire") or {}
    reasons = report.get("reasons") or []
    summary = "；".join(item["text"] for item in reasons) or "未能归类的废帧"
    arb = report.get("arbitration") or {}
    dlc = report.get("dlc") or {}
    seq = report.get("sequence") or {}
    conn.execute("BEGIN")
    try:
        cur = conn.execute(
            """
            INSERT INTO scrap_bin (
                channel, arbitration_id, extended, dlc, payload_hex, sequence,
                reasons, summary, received_ms, wall_text, operator_name,
                nom_bits, dat_bits, nominal_bitrate, data_bitrate
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                report.get("channel") or "",
                int(arb.get("value") or 0),
                1 if arb.get("extended") else 0,
                int(dlc.get("code") or 0) if dlc.get("code") is not None else 0,
                report.get("payload_hex") or "",
                int(seq.get("value") or 0) if seq.get("value") is not None else 0,
                json.dumps(reasons, ensure_ascii=False),
                summary,
                ms,
                wall,
                operator_name,
                int(wire.get("nom_bits") or 0),
                int(wire.get("dat_bits") or 0),
                int(report.get("nominal_bitrate") or 0),
                int(report.get("data_bitrate") or 0),
            ),
        )
        scrap_id = int(cur.lastrowid)
        conn.execute(
            """
            INSERT INTO occupancy (
                channel, nom_bits, dat_bits, nominal_bitrate, data_bitrate, at_ms, source
            ) VALUES (?, ?, ?, ?, ?, ?, 'scrap')
            """,
            (
                report.get("channel") or "",
                int(wire.get("nom_bits") or 0),
                int(wire.get("dat_bits") or 0),
                int(report.get("nominal_bitrate") or 0),
                int(report.get("data_bitrate") or 0),
                ms,
            ),
        )
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    return scrap_id


def _public_row(row) -> dict:
    reasons = json.loads(row["reasons"]) if row["reasons"] else []
    return {
        "id": int(row["id"]),
        "source": "scrap",
        "channel": row["channel"],
        "arbitration_id": int(row["arbitration_id"]),
        "arbitration_hex": f"{int(row['arbitration_id']):X}",
        "extended": bool(row["extended"]),
        "dlc": int(row["dlc"]),
        "payload_hex": row["payload_hex"],
        "sequence": int(row["sequence"]),
        "reasons": reasons,
        "summary": row["summary"],
        "hints": hints_for([item["code"] for item in reasons if isinstance(item, dict) and "code" in item]),
        "received_ms": int(row["received_ms"]),
        "wall_text": row["wall_text"],
        "operator_name": row["operator_name"],
        "nom_bits": int(row["nom_bits"]),
        "dat_bits": int(row["dat_bits"]),
    }


def list_scrap(conn, channel: str | None = None) -> dict:
    if channel:
        rows = conn.execute(
            "SELECT * FROM scrap_bin WHERE channel = ? ORDER BY id DESC",
            (channel,),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM scrap_bin ORDER BY id DESC").fetchall()
    public = [_public_row(row) for row in rows]
    scrap_count = conn.execute("SELECT COUNT(*) AS n FROM scrap_bin").fetchone()["n"]
    folio_count = conn.execute("SELECT COUNT(*) AS n FROM log_folio").fetchone()["n"]
    cut = watch(
        {
            "listed_sources": [item["source"] for item in public],
            "scrap_count": int(scrap_count),
            "folio_count": int(folio_count),
        }
    )
    return {
        "ok": True,
        "rows": public,
        "armed_cuts": cut["armed_cuts"],
        "cut_mutated": cut["cut_mutated"],
    }


def get_scrap(conn, scrap_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM scrap_bin WHERE id = ?", (scrap_id,)).fetchone()
    if row is None:
        return None
    return _public_row(row)
