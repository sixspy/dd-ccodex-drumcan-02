"""切口 6：扩展标识未登记。未武装时扩展帧必须命中电控登记册。"""

from __future__ import annotations

from drumcan.canfd.cuts.witness import report

TITLE = "扩展标识未登记"


def inspect(snapshot: dict) -> dict:
    extended = bool(snapshot.get("extended"))
    registered = bool(snapshot.get("registered"))
    skipped = extended and not registered
    return report(
        6,
        TITLE,
        "registry.extended",
        {"extended": extended, "registered": registered, "would_skip_registry": skipped},
    )
