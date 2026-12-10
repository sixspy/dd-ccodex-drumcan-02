"""切口 4：仲裁过滤漏放。正式路径用原掩码，这里只算出被挖掉低四位的对照掩码。"""

from __future__ import annotations

from drumcan.canfd.arbitration import leaky_mask, mask_hit
from drumcan.canfd.cuts.witness import report

TITLE = "仲裁过滤漏放"


def inspect(snapshot: dict) -> dict:
    arb = snapshot.get("arb_id")
    value = snapshot.get("filter_value")
    mask = snapshot.get("filter_mask")
    if not all(isinstance(item, int) and not isinstance(item, bool) for item in (arb, value, mask)):
        return report(4, TITLE, "arbitration.leaky_mask", {"comparable": False, "would_leak": False})
    strict = mask_hit(arb, value, mask)
    widened = leaky_mask(mask)
    loose = mask_hit(arb, value, widened)
    return report(
        4,
        TITLE,
        "arbitration.leaky_mask",
        {
            "comparable": True,
            "strict": strict,
            "loose": loose,
            "widened_mask": widened,
            "would_leak": loose and not strict,
        },
    )
