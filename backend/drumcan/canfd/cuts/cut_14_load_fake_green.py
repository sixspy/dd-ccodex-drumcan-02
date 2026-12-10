"""切口 14：负载板越阈假绿。正式灯色走 tone_for，假绿只留在观察里。"""

from __future__ import annotations

from drumcan.canfd.cuts.witness import report
from drumcan.canfd.loadmath import fake_green, lamp_for, tone_for

TITLE = "负载板越阈假绿"


def inspect(snapshot: dict) -> dict:
    load_pct = snapshot.get("load_pct")
    threshold = snapshot.get("threshold_pct")
    if not isinstance(load_pct, (int, float)) or not isinstance(threshold, (int, float)):
        return report(14, TITLE, "loadmath.tone_for", {"comparable": False, "would_fake_green": False})
    real = tone_for(float(load_pct), float(threshold))
    forged = fake_green(float(load_pct), float(threshold))
    return report(
        14,
        TITLE,
        "loadmath.tone_for",
        {
            "comparable": True,
            "tone": real,
            "lamp": lamp_for(real),
            "forged_tone": forged,
            "would_fake_green": real == "alarm" and forged == "calm",
        },
    )
