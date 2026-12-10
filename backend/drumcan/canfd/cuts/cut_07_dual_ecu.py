"""切口 7：双电控争用双写。同一标识只保留登记册上的那一台。"""

from __future__ import annotations

from drumcan.canfd.arbitration import priority_wins
from drumcan.canfd.cuts.witness import report

TITLE = "双电控争用双写"


def inspect(snapshot: dict) -> dict:
    claimed = (snapshot.get("ecu_name") or "").strip()
    owner = (snapshot.get("registry_name") or "").strip()
    clash = bool(claimed and owner and claimed != owner)
    winner = "tie"
    if clash:
        winner = priority_wins(len(owner), len(claimed), False)
    return report(
        7,
        TITLE,
        "registry.single_owner",
        {
            "claimed": claimed,
            "owner": owner,
            "clash": clash,
            "name_priority": winner,
            "would_double_write": clash,
        },
    )
