"""正式录包册。查询只碰册页表，不把废帧拼进来。"""

from __future__ import annotations

import json


def _public(row) -> dict:
    tags = json.loads(row["fault_tags"]) if row["fault_tags"] else []
    return {
        "id": int(row["id"]),
        "source": "folio",
        "channel": row["channel"],
        "arbitration_id": int(row["arbitration_id"]),
        "arbitration_hex": f"{int(row['arbitration_id']):X}",
        "extended": bool(row["extended"]),
        "ecu_name": row["ecu_name"],
        "dlc": int(row["dlc"]),
        "payload_hex": row["payload_hex"],
        "payload_len": int(row["payload_len"]),
        "brs": int(row["brs"]),
        "esi": int(row["esi"]),
        "remote": bool(row["remote"]),
        "sequence": int(row["sequence"]),
        "crc_hex": row["crc_hex"],
        "stuff_count": int(row["stuff_count"]),
        "nom_bits": int(row["nom_bits"]),
        "dat_bits": int(row["dat_bits"]),
        "bit_length": int(row["nom_bits"]) + int(row["dat_bits"]),
        "nominal_bitrate": int(row["nominal_bitrate"]),
        "data_bitrate": int(row["data_bitrate"]),
        "clean": bool(row["clean"]),
        "fault_tags": tags,
        "received_ms": int(row["received_ms"]),
        "wall_text": row["wall_text"],
        "retry_count": int(row["retry_count"]),
        "operator_name": row["operator_name"],
    }


def list_folio(conn, channel: str | None = None, clean_only: bool = False) -> dict:
    clauses = []
    args: list = []
    if channel:
        clauses.append("channel = ?")
        args.append(channel)
    if clean_only:
        clauses.append("clean = 1")
    where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
    rows = conn.execute(f"SELECT * FROM log_folio{where} ORDER BY id DESC", args).fetchall()
    public = [_public(row) for row in rows]
    return {"ok": True, "rows": public}


def get_folio(conn, folio_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM log_folio WHERE id = ?", (folio_id,)).fetchone()
    if row is None:
        return None
    item = _public(row)
    stub = conn.execute("SELECT folio_id, crc_hex, written_ms FROM folio_stub WHERE folio_id = ?", (folio_id,)).fetchone()
    item["stub"] = None if stub is None else {
        "folio_id": int(stub["folio_id"]),
        "crc_hex": stub["crc_hex"],
        "written_ms": int(stub["written_ms"]),
    }
    return item
