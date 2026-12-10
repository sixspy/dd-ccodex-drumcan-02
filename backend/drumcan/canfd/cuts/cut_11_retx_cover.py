"""切口 11：超时重传覆盖。窗口内的重复帧只加重点次数，不改原载荷和原时刻。"""

from __future__ import annotations

from drumcan.canfd.cuts.witness import report

TITLE = "超时重传覆盖"


def inspect(snapshot: dict) -> dict:
    relation = snapshot.get("sequence_relation")
    within = bool(snapshot.get("within_retx"))
    duplicate = relation == "duplicate"
    return report(
        11,
        TITLE,
        "guard.bump_retry",
        {
            "duplicate": duplicate,
            "within_window": within,
            "would_overwrite_payload": duplicate and within,
            "would_keep_first_timestamp": True,
        },
    )
