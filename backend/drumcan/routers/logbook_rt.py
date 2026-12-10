"""正式录包册。"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from drumcan.routers.deps import open_operator
from drumcan.services.logbook_svc import get_folio, list_folio

router = APIRouter(prefix="/api/logbook", tags=["logbook"])


@router.get("")
def listing(channel: str | None = None, clean: int = 0, ctx=Depends(open_operator)):
    return list_folio(ctx["conn"], channel or None, bool(clean))


@router.get("/{folio_id}")
def detail(folio_id: int, ctx=Depends(open_operator)):
    item = get_folio(ctx["conn"], folio_id)
    if item is None:
        raise HTTPException(status_code=404, detail="册页不存在")
    return {"ok": True, "row": item}
