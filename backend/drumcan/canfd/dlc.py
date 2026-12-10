"""CAN FD 长度码。零到八与经典帧相同，九到十五跳到十二、十六、二十、二十四、三十二、四十八、六十四。"""

from __future__ import annotations

DLC_TO_LEN: dict[int, int] = {
    0: 0,
    1: 1,
    2: 2,
    3: 3,
    4: 4,
    5: 5,
    6: 6,
    7: 7,
    8: 8,
    9: 12,
    10: 16,
    11: 20,
    12: 24,
    13: 32,
    14: 48,
    15: 64,
}

LEN_TO_DLC: dict[int, int] = {length: code for code, length in DLC_TO_LEN.items()}

LEGAL_LENGTHS: tuple[int, ...] = tuple(DLC_TO_LEN[code] for code in range(16))


def length_for_dlc(code: int) -> int | None:
    if not isinstance(code, int) or isinstance(code, bool):
        return None
    return DLC_TO_LEN.get(code)


def dlc_for_exact_length(length: int) -> int | None:
    """只有刚好落在合法字节数上才回长度码。九、十、十一这类中间值没有对应码。"""
    if not isinstance(length, int) or isinstance(length, bool):
        return None
    return LEN_TO_DLC.get(length)


def lengths_agree(code: int | None, actual: int) -> tuple[bool, str]:
    declared = length_for_dlc(code) if code is not None else None
    if declared is None:
        return False, "长度码没有对应的载荷字节数"
    if declared == actual:
        return True, f"长度码 {code} 对应 {declared} 字节，与载荷一致"
    if actual < declared:
        return False, f"长度码声明 {declared} 字节，数据场只有 {actual} 字节"
    return False, f"长度码声明 {declared} 字节，载荷却有 {actual} 字节"


def shortfall(code: int | None, actual: int) -> int:
    declared = length_for_dlc(code) if code is not None else None
    if declared is None:
        return 0
    return max(0, declared - actual)


def ladder() -> list[dict]:
    rows = []
    for code in range(16):
        length = DLC_TO_LEN[code]
        rows.append(
            {
                "dlc": code,
                "payload_len": length,
                "crc_width": 17 if length <= 16 else 21,
                "note": "与经典帧相同" if code <= 8 else "灵活数据率加长档",
            }
        )
    return rows


def describe(code: int | None, actual: int) -> dict:
    declared = length_for_dlc(code) if code is not None else None
    agree, detail = lengths_agree(code, actual)
    return {
        "code": code,
        "declared_len": declared,
        "actual_len": actual,
        "agree": agree,
        "shortfall": shortfall(code, actual),
        "detail": detail,
        "legal_lengths": list(LEGAL_LENGTHS),
    }
