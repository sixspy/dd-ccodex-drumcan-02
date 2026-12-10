"""切口 2：速率切换位中途改口。未武装时要求控制场与数据场保持同一值。"""

from __future__ import annotations

from drumcan.canfd.brs import phases_agree
from drumcan.canfd.cuts.witness import report

TITLE = "速率切换位中途改口"


def inspect(snapshot: dict) -> dict:
    control = snapshot.get("brs")
    data = snapshot.get("brs_data")
    if not isinstance(control, int) or not isinstance(data, int):
        ok, text = False, "两处切换位还没到齐"
    else:
        ok, text = phases_agree(control, data)
    return report(
        2,
        TITLE,
        "brs.phases_agree",
        {"consistent": ok, "detail": text, "would_keep_control_only": control != data},
    )
