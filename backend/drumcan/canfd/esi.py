"""错误状态指示与故障界定。

发送错误计数达到一百二十八进入错误被动，达到二百五十六脱离总线。
接收错误计数达到一百二十八同样进入错误被动。
错误被动与脱离总线的帧都不得作为干净记录进入正式册。
"""

from __future__ import annotations

ACTIVE = "active"
PASSIVE = "passive"
BUSOFF = "busoff"

TEC_PASSIVE = 128
TEC_BUSOFF = 256
REC_PASSIVE = 128


def node_class(tec: int, rec: int) -> str:
    if tec >= TEC_BUSOFF:
        return BUSOFF
    if tec >= TEC_PASSIVE or rec >= REC_PASSIVE:
        return PASSIVE
    return ACTIVE


def class_label(kind: str) -> str:
    return {
        ACTIVE: "错误主动",
        PASSIVE: "错误被动",
        BUSOFF: "脱离总线",
    }.get(kind, "未知界定")


def esi_meaning(bit: int | None) -> str:
    if bit == 0:
        return "错误主动"
    if bit == 1:
        return "错误被动"
    return "指示无效"


def expected_esi(kind: str) -> int | None:
    if kind == ACTIVE:
        return 0
    if kind == PASSIVE:
        return 1
    return None


def confinement(tec: int, rec: int) -> dict:
    kind = node_class(tec, rec)
    return {
        "tec": tec,
        "rec": rec,
        "class": kind,
        "label": class_label(kind),
        "tec_until_passive": max(0, TEC_PASSIVE - tec) if tec < TEC_BUSOFF else 0,
        "tec_until_busoff": max(0, TEC_BUSOFF - tec),
        "rec_until_passive": max(0, REC_PASSIVE - rec),
        "esi_bit": expected_esi(kind),
    }


def esi_against_registry(esi_bit: int | None, tec: int, rec: int) -> list[str]:
    """返回应附加的原因码。空列表表示错误指示与登记相符且允许进入干净册。"""
    kind = node_class(tec, rec)
    if kind == BUSOFF:
        return ["node_busoff"]
    if esi_bit not in (0, 1):
        return ["esi_range"]
    codes: list[str] = []
    expect = expected_esi(kind)
    if esi_bit != expect:
        codes.append("esi_contradict")
    if esi_bit == 1 or kind == PASSIVE:
        codes.append("esi_passive")
    return codes
