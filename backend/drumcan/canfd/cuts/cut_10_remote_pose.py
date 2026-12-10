"""切口 10：远程帧冒充数据。带载荷的远程请求不能按数据帧入册。"""

from __future__ import annotations

from drumcan.canfd.cuts.witness import report
from drumcan.canfd.remote_frame import verdict

TITLE = "远程帧冒充数据"


def inspect(snapshot: dict) -> dict:
    view = verdict(bool(snapshot.get("fd", True)), bool(snapshot.get("remote")), int(snapshot.get("payload_len") or 0))
    return report(
        10,
        TITLE,
        "remote_frame.verdict",
        {
            "impersonation": view["impersonation"],
            "fd_remote": view["fd_remote"],
            "would_count_as_data": view["impersonation"],
        },
    )
