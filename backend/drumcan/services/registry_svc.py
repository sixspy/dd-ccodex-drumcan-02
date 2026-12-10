"""通道、过滤与电控登记。判定和页面都读这一处。"""

from __future__ import annotations

from drumcan.canfd.esi import class_label, confinement, node_class
from drumcan.db import rows_dict


def list_channels(conn) -> list[dict]:
    rows = conn.execute(
        "SELECT * FROM channels ORDER BY name"
    ).fetchall()
    return rows_dict(rows)


def get_channel(conn, name: str) -> dict | None:
    row = conn.execute("SELECT * FROM channels WHERE name = ?", (name,)).fetchone()
    if row is None:
        return None
    return {key: row[key] for key in row.keys()}


def list_filters(conn, channel: str | None = None) -> list[dict]:
    if channel:
        rows = conn.execute(
            "SELECT * FROM filters WHERE channel = ? ORDER BY id",
            (channel,),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM filters ORDER BY channel, id").fetchall()
    result = []
    for row in rows:
        item = {key: row[key] for key in row.keys()}
        item["extended"] = bool(item["extended"])
        item["id_hex"] = f"{int(item['id_value']):X}"
        item["mask_hex"] = f"{int(item['id_mask']):X}"
        result.append(item)
    return result


def list_ecus(conn, channel: str | None = None) -> list[dict]:
    if channel:
        rows = conn.execute(
            "SELECT * FROM ecu_registry WHERE channel = ? ORDER BY arbitration_id",
            (channel,),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM ecu_registry ORDER BY channel, arbitration_id").fetchall()
    result = []
    for row in rows:
        item = {key: row[key] for key in row.keys()}
        item["extended"] = bool(item["extended"])
        kind = node_class(int(item["tec"]), int(item["rec"]))
        item["node_class"] = kind
        item["node_label"] = class_label(kind)
        item["confinement"] = confinement(int(item["tec"]), int(item["rec"]))
        item["arbitration_hex"] = f"{int(item['arbitration_id']):X}"
        result.append(item)
    return result


def find_ecu(conn, channel: str, arb_id: int, extended: bool) -> dict | None:
    row = conn.execute(
        """
        SELECT * FROM ecu_registry
        WHERE channel = ? AND arbitration_id = ? AND extended = ?
        """,
        (channel, arb_id, 1 if extended else 0),
    ).fetchone()
    if row is None:
        return None
    item = {key: row[key] for key in row.keys()}
    item["extended"] = bool(item["extended"])
    kind = node_class(int(item["tec"]), int(item["rec"]))
    item["node_class"] = kind
    item["node_label"] = class_label(kind)
    item["confinement"] = confinement(int(item["tec"]), int(item["rec"]))
    return item
