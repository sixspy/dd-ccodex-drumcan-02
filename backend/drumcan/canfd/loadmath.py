"""总线负载。把各段占用时间除以窗口，超过门槛就是越阈，不能再报平静。"""

from __future__ import annotations

from drumcan.canfd.wire import occupancy_us

WATCH_RATIO = 0.85


def percent(occupied_us: float, window_ms: int) -> float:
    if window_ms <= 0:
        return 0.0
    window_us = window_ms * 1000.0
    return occupied_us / window_us * 100.0


def tone_for(load_pct: float, threshold_pct: float) -> str:
    if load_pct > threshold_pct:
        return "alarm"
    if load_pct >= threshold_pct * WATCH_RATIO:
        return "watch"
    return "calm"


def lamp_for(tone: str) -> str:
    if tone == "alarm":
        return "越阈"
    if tone == "watch":
        return "临阈"
    return "平稳"


def fake_green(load_pct: float, threshold_pct: float) -> str:
    """切口对照：越阈仍返回平稳。负载板正式上色不使用这个结果。"""
    if load_pct > threshold_pct:
        return "calm"
    return tone_for(load_pct, threshold_pct)


def sum_rows(rows: list[dict]) -> dict:
    occupied = 0.0
    nom_bits = 0
    dat_bits = 0
    parts = {"folio": 0.0, "scrap": 0.0, "burst": 0.0}
    for row in rows:
        piece = occupancy_us(
            int(row["nom_bits"]),
            int(row["dat_bits"]),
            int(row["nominal_bitrate"]),
            int(row["data_bitrate"]),
        )
        occupied += piece
        nom_bits += int(row["nom_bits"])
        dat_bits += int(row["dat_bits"])
        source = row.get("source") or "folio"
        if source not in parts:
            parts[source] = 0.0
        parts[source] += piece
    return {
        "occupied_us": occupied,
        "nom_bits": nom_bits,
        "dat_bits": dat_bits,
        "parts_us": {key: round(value, 3) for key, value in parts.items()},
    }


def board_row(channel: dict, rows: list[dict], window_ms: int) -> dict:
    summed = sum_rows(rows)
    load_pct = round(percent(summed["occupied_us"], window_ms), 2)
    threshold = float(channel["load_threshold_pct"])
    tone = tone_for(load_pct, threshold)
    return {
        "channel": channel["name"],
        "note": channel.get("note") or "",
        "load_pct": load_pct,
        "threshold_pct": threshold,
        "tone": tone,
        "lamp": lamp_for(tone),
        "occupied_us": round(summed["occupied_us"], 3),
        "nom_bits": summed["nom_bits"],
        "dat_bits": summed["dat_bits"],
        "parts_us": summed["parts_us"],
        "window_ms": window_ms,
        "nominal_bitrate": int(channel["nominal_bitrate"]),
        "data_bitrate": int(channel["data_bitrate"]),
        "sample_nominal": None,
        "sample_data": None,
    }
