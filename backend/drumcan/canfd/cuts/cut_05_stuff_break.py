"""切口 5：填充位语义破坏。未武装时五个相同位之后必须是相反位。"""

from __future__ import annotations

from drumcan.canfd.cuts.witness import report
from drumcan.canfd.stuff import StuffError, audit_dynamic, destuff_dynamic

TITLE = "填充位语义破坏"


def inspect(snapshot: dict) -> dict:
    raw = snapshot.get("raw_dyn_bits") or ""
    expect_len = snapshot.get("unstuffed_len")
    if not raw:
        return report(5, TITLE, "stuff.destuff_dynamic", {"checked": False, "broken": False})
    broken = False
    detail = "填充位与未填充字段一致"
    try:
        if not isinstance(expect_len, int):
            raise StuffError("缺少未填充长度")
        restored = destuff_dynamic(raw, expect_len)
        canonical = snapshot.get("unstuffed") or ""
        if restored != canonical:
            broken = True
            detail = "还原结果与字段拼接不一致"
        problems = audit_dynamic(raw)
        if problems:
            broken = True
            detail = problems[0]
    except StuffError as exc:
        broken = True
        detail = str(exc)
    return report(5, TITLE, "stuff.destuff_dynamic", {"checked": True, "broken": broken, "detail": detail, "would_skip": broken})
