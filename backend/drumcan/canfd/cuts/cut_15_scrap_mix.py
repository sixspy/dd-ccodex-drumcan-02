"""切口 15：废帧匣混读假绿。匣子只读废帧表，混入正式册才是假绿。"""

from __future__ import annotations

from drumcan.canfd.cuts.witness import report

TITLE = "废帧匣混读假绿"


def inspect(snapshot: dict) -> dict:
    sources = list(snapshot.get("listed_sources") or [])
    mixed = any(item != "scrap" for item in sources) if sources else False
    scrap_count = int(snapshot.get("scrap_count") or 0)
    folio_count = int(snapshot.get("folio_count") or 0)
    return report(
        15,
        TITLE,
        "scrap.list_only",
        {
            "sources": sources,
            "mixed": mixed,
            "scrap_count": scrap_count,
            "folio_count": folio_count,
            "union_would": scrap_count + folio_count,
            "would_mix": folio_count > 0 and mixed,
        },
    )
