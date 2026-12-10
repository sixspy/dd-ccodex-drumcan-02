"""切口 13：录包册半写。册页与册脊必须同一事务，缺脊就整笔撤回。"""

from __future__ import annotations

from drumcan.canfd.cuts.witness import report

TITLE = "录包日志半写"


def inspect(snapshot: dict) -> dict:
    has_folio = bool(snapshot.get("pair_folio"))
    has_stub = bool(snapshot.get("pair_stub"))
    broken = has_folio and not has_stub
    return report(
        13,
        TITLE,
        "guard.verify_pair",
        {"folio": has_folio, "stub": has_stub, "broken": broken, "would_keep_folio_only": broken},
    )
