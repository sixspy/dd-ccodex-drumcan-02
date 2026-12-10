"""冷启动把夹具灌进空库。帧走正式投喂，不另开一条旁路写入。"""

from __future__ import annotations

import json

from drumcan.auth import hash_password
from drumcan.config import fixture_file
from drumcan.services.feed_svc import ingest


def seed_if_empty(conn) -> None:
    row = conn.execute("SELECT value FROM meta WHERE key = 'seeded'").fetchone()
    if row is not None:
        return
    payload = json.loads(fixture_file().read_text(encoding="utf-8"))
    _operator(conn, payload["operator"])
    for channel in payload["channels"]:
        conn.execute(
            """
            INSERT INTO channels (
                name, note, nominal_bitrate, data_bitrate, load_threshold_pct, clock_hz,
                nom_prescaler, nom_tseg1, nom_tseg2, nom_sjw,
                dat_prescaler, dat_tseg1, dat_tseg2, dat_sjw
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                channel["name"],
                channel["note"],
                channel["nominal_bitrate"],
                channel["data_bitrate"],
                channel["load_threshold_pct"],
                channel["clock_hz"],
                channel["nom_prescaler"],
                channel["nom_tseg1"],
                channel["nom_tseg2"],
                channel["nom_sjw"],
                channel["dat_prescaler"],
                channel["dat_tseg1"],
                channel["dat_tseg2"],
                channel["dat_sjw"],
            ),
        )
    for item in payload["filters"]:
        conn.execute(
            """
            INSERT INTO filters (channel, id_value, id_mask, extended, label)
            VALUES (?, ?, ?, ?, ?)
            """,
            (item["channel"], item["id_value"], item["id_mask"], 1 if item["extended"] else 0, item["label"]),
        )
    for ecu in payload["ecus"]:
        conn.execute(
            """
            INSERT INTO ecu_registry (channel, ecu_name, arbitration_id, extended, tec, rec)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                ecu["channel"],
                ecu["ecu_name"],
                ecu["arbitration_id"],
                1 if ecu["extended"] else 0,
                ecu["tec"],
                ecu["rec"],
            ),
        )
    for frame in payload["frames"]:
        result = ingest(conn, frame, payload["operator"]["display_name"], True)
        if result["disposition"] != "folio":
            raise RuntimeError(f"夹具帧未能入册: {result}")
    _burst(conn, payload["burst"])
    conn.execute("INSERT INTO meta (key, value) VALUES ('seeded', '1')")


def _operator(conn, spec: dict) -> None:
    salt, digest = hash_password(spec["password"])
    conn.execute(
        "INSERT INTO operators (username, pass_hash, pass_salt, display_name) VALUES (?, ?, ?, ?)",
        (spec["username"], digest, salt, spec["display_name"]),
    )


def _burst(conn, spec: dict) -> None:
    edge = conn.execute("SELECT COALESCE(MAX(at_ms), 0) AS m FROM occupancy").fetchone()
    start = int(edge["m"]) + int(spec.get("lead_ms", 4))
    spacing = int(spec["spacing_ms"])
    conn.execute("BEGIN")
    try:
        for index in range(int(spec["pulses"])):
            conn.execute(
                """
                INSERT INTO occupancy (
                    channel, nom_bits, dat_bits, nominal_bitrate, data_bitrate, at_ms, source
                ) VALUES (?, ?, ?, ?, ?, ?, 'burst')
                """,
                (
                    spec["channel"],
                    int(spec["nom_bits"]),
                    int(spec.get("dat_bits") or 0),
                    int(spec["nominal_bitrate"]),
                    int(spec["data_bitrate"]),
                    start + index * spacing,
                ),
            )
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
