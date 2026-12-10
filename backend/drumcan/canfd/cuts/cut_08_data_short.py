"""切口 8：数据场半截。未武装时缺多少字节就拒绝多少，不用零去补。"""

from __future__ import annotations

from drumcan.canfd.cuts.witness import report
from drumcan.canfd.dlc import shortfall

TITLE = "数据场半截"


def inspect(snapshot: dict) -> dict:
    code = snapshot.get("dlc")
    actual = snapshot.get("payload_len")
    if not isinstance(code, int) or isinstance(code, bool) or not isinstance(actual, int):
        missing = 0
    else:
        missing = shortfall(code, actual)
    padded = "00" * missing
    return report(
        8,
        TITLE,
        "dlc.shortfall",
        {"missing": missing, "would_pad_hex": padded, "would_pad": missing > 0},
    )
