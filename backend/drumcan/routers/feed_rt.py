"""帧投喂与不落库的解码预览。"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from drumcan.routers.deps import open_operator
from drumcan.routers.schemas import FeedIn
from drumcan.services.feed_svc import ingest

router = APIRouter(prefix="/api", tags=["feed"])


@router.post("/feed")
def feed(body: FeedIn, ctx=Depends(open_operator)):
    return ingest(ctx["conn"], body.model_dump(), ctx["operator"]["display_name"], True)


@router.post("/preview")
def preview(body: FeedIn, ctx=Depends(open_operator)):
    return ingest(ctx["conn"], body.model_dump(), ctx["operator"]["display_name"], False)
