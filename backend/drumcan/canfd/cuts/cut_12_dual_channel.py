"""切口 12：双通道争用。幂等键含通道名，去掉通道名才会让两路互相覆盖。"""

from __future__ import annotations

from drumcan.canfd.cuts.witness import report

TITLE = "双通道争用"


def _key(snapshot: dict, with_channel: bool) -> str:
    channel = snapshot.get("channel") or ""
    arb = snapshot.get("arb_id")
    extended = 1 if snapshot.get("extended") else 0
    sequence = snapshot.get("sequence")
    payload = snapshot.get("payload_hex") or ""
    dlc = snapshot.get("dlc")
    body = f"{arb}|{extended}|{sequence}|{payload}|{dlc}"
    if with_channel:
        return f"{channel}|{body}"
    return body


def inspect(snapshot: dict) -> dict:
    full = _key(snapshot, True)
    blind = _key(snapshot, False)
    return report(
        12,
        TITLE,
        "guard.idempotency",
        {
            "full_key": full,
            "blind_key": blind,
            "diverges": full != blind,
            "would_drop_channel": True,
        },
    )
