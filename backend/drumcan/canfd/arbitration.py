"""仲裁标识：十一位标准帧、二十九位扩展帧、优先段，以及屏蔽过滤。"""

from __future__ import annotations

from drumcan.canfd.bits import int_to_bits

STD_BITS = 11
EXT_BITS = 29
STD_MAX = (1 << STD_BITS) - 1
EXT_MAX = (1 << EXT_BITS) - 1


def width_ok(arb_id: int, extended: bool) -> bool:
    if arb_id < 0:
        return False
    return arb_id <= (EXT_MAX if extended else STD_MAX)


def standard_band(arb_id: int) -> str:
    if arb_id <= 0x0FF:
        return "紧急与网络"
    if arb_id <= 0x3FF:
        return "动力与底盘"
    if arb_id <= 0x5FF:
        return "车身"
    return "诊断与开发"


def split_identifier(arb_id: int, extended: bool) -> dict:
    if not extended:
        return {
            "value": arb_id,
            "hex": f"{arb_id:03X}",
            "extended": False,
            "base_id": arb_id & STD_MAX,
            "ext_id": 0,
            "priority": None,
            "band": standard_band(arb_id & STD_MAX),
            "bits": int_to_bits(arb_id & STD_MAX, STD_BITS),
        }
    priority = (arb_id >> 26) & 0x7
    base = (arb_id >> 18) & STD_MAX
    ext = arb_id & 0x3FFFF
    return {
        "value": arb_id,
        "hex": f"{arb_id:08X}",
        "extended": True,
        "base_id": base,
        "ext_id": ext,
        "priority": priority,
        "band": f"扩展优先权 {priority}",
        "bits": int_to_bits(arb_id, EXT_BITS),
    }


def mask_hit(arb_id: int, id_value: int, id_mask: int) -> bool:
    return (arb_id & id_mask) == (id_value & id_mask)


def leaky_mask(id_mask: int) -> int:
    """对照用：清掉低四位会把邻近标识一并放进来。正式过滤不调用它的结果。"""
    return id_mask & ~0xF


def acceptance_hits(arb_id: int, extended: bool, filters: list[dict]) -> list[dict]:
    hits = []
    for item in filters:
        if bool(item.get("extended")) != bool(extended):
            continue
        value = int(item["id_value"])
        mask = int(item["id_mask"])
        if mask_hit(arb_id, value, mask):
            hits.append(
                {
                    "label": item.get("label") or "",
                    "id_value": value,
                    "id_mask": mask,
                    "extended": bool(extended),
                }
            )
    return hits


def priority_wins(left: int, right: int, extended: bool) -> str:
    """数值更小的标识在仲裁中占优。返回 left、right 或 tie。"""
    if not extended:
        left &= STD_MAX
        right &= STD_MAX
    if left == right:
        return "tie"
    return "left" if left < right else "right"
