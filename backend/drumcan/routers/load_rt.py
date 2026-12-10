"""总线负载板。"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from drumcan.routers.deps import open_operator
from drumcan.services.load_svc import load_board

router = APIRouter(prefix="/api/loadboard", tags=["load"])


@router.get("")
def board(window_ms: int | None = None, ctx=Depends(open_operator)):
    return load_board(ctx["conn"], window_ms)
