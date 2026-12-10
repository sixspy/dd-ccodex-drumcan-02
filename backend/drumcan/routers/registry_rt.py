"""通道、过滤、电控和长度码阶梯。"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from drumcan.canfd.dlc import ladder
from drumcan.routers.deps import open_operator
from drumcan.services.registry_svc import list_channels, list_ecus, list_filters

router = APIRouter(prefix="/api/registry", tags=["registry"])


@router.get("/channels")
def channels(ctx=Depends(open_operator)):
    return {"ok": True, "channels": list_channels(ctx["conn"])}


@router.get("/filters")
def filters(channel: str | None = None, ctx=Depends(open_operator)):
    return {"ok": True, "filters": list_filters(ctx["conn"], channel)}


@router.get("/ecus")
def ecus(channel: str | None = None, ctx=Depends(open_operator)):
    return {"ok": True, "ecus": list_ecus(ctx["conn"], channel)}


@router.get("/dlc-ladder")
def dlc_ladder(ctx=Depends(open_operator)):
    del ctx
    return {"ok": True, "rows": ladder()}
