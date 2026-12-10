"""切口 9：总线序号回绕。六万五五三五的下一格是零，这是前进，不是回退。"""

from __future__ import annotations

from drumcan.canfd.cuts.witness import report
from drumcan.canfd.sequence import classify

TITLE = "总线序号回绕"


def inspect(snapshot: dict) -> dict:
    last = snapshot.get("last_sequence")
    new = snapshot.get("sequence")
    if not isinstance(new, int) or isinstance(new, bool):
        view = {"relation": "invalid", "wrap": False, "distance": None}
    else:
        view = classify(last if isinstance(last, int) else None, new)
    return report(
        9,
        TITLE,
        "sequence.classify",
        {
            "relation": view["relation"],
            "wrap": view["wrap"],
            "distance": view["distance"],
            "would_scrap_wrap": bool(view["wrap"]),
        },
    )
