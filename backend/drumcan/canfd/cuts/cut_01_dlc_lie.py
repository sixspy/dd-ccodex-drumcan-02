"""切口 1：长度码与载荷互谎。未武装时只报告两边是否一致。"""

from __future__ import annotations

from drumcan.canfd.cuts.witness import report
from drumcan.canfd.dlc import dlc_for_exact_length, lengths_agree


TITLE = "长度码与载荷互谎"


def inspect(snapshot: dict) -> dict:
    code = snapshot.get("dlc")
    actual = snapshot.get("payload_len")
    if not isinstance(code, int) or isinstance(code, bool) or not isinstance(actual, int):
        return report(1, TITLE, "dlc.lengths_agree", {"agree": False, "detail": "长度码或载荷还没到齐", "would_rewrite": False})
    agree, detail = lengths_agree(code, actual)
    forged = dlc_for_exact_length(actual)
    return report(
        1,
        TITLE,
        "dlc.lengths_agree",
        {
            "agree": agree,
            "detail": detail,
            "would_rewrite": (not agree) and forged is not None,
            "forged_dlc": forged,
        },
    )
