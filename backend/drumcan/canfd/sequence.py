"""十六位总线序号。前进一格含从六万五五三五回到零的回绕，倒退半圈以上视为回退。"""

from __future__ import annotations

MOD = 0x10000
HALF = 0x8000


def in_range(sequence: int) -> bool:
    return isinstance(sequence, int) and not isinstance(sequence, bool) and 0 <= sequence <= 0xFFFF


def forward_distance(last: int, new: int) -> int:
    return (new - last) & 0xFFFF


def classify(last: int | None, new: int) -> dict:
    if not in_range(new):
        return {"relation": "invalid", "wrap": False, "distance": None}
    if last is None:
        return {"relation": "first", "wrap": False, "distance": None}
    if not in_range(last):
        return {"relation": "invalid", "wrap": False, "distance": None}
    distance = forward_distance(last, new)
    wrap = last == 0xFFFF and new == 0
    if distance == 0:
        relation = "duplicate"
    elif distance == 1:
        relation = "next"
    elif distance < HALF:
        relation = "gap"
    else:
        relation = "rewind"
    return {"relation": relation, "wrap": wrap, "distance": distance}


def gap_size(last: int | None, new: int) -> int:
    view = classify(last, new)
    if view["relation"] != "gap" or view["distance"] is None:
        return 0
    return int(view["distance"]) - 1
