"""废帧匣。"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from drumcan.routers.deps import open_operator
from drumcan.services.scrap_svc import get_scrap, list_scrap

router = APIRouter(prefix="/api/scrap", tags=["scrap"])


@router.get("")
def listing(channel: str | None = None, ctx=Depends(open_operator)):
    return list_scrap(ctx["conn"], channel or None)


@router.get("/{scrap_id}")
def detail(scrap_id: int, ctx=Depends(open_operator)):
    item = get_scrap(ctx["conn"], scrap_id)
    if item is None:
        raise HTTPException(status_code=404, detail="废帧不存在")
    return {"ok": True, "row": item}
