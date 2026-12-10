"""切口 3：错误指示仍落正式册。未武装时错误被动只进废帧匣。"""

from __future__ import annotations

from drumcan.canfd.cuts.witness import report
from drumcan.canfd.esi import esi_meaning

TITLE = "错误指示仍落正式册"


def inspect(snapshot: dict) -> dict:
    bit = snapshot.get("esi")
    meaning = esi_meaning(bit if isinstance(bit, int) else None)
    passive = bit == 1
    return report(
        3,
        TITLE,
        "esi.esi_against_registry",
        {
            "meaning": meaning,
            "passive": passive,
            "would_admit_clean": passive,
        },
    )
