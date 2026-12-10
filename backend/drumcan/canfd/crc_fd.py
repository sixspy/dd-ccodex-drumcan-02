"""CAN FD 的十七位与二十一位校核。

多项式取自 ISO 11898-1：十七位 0x1685B，二十一位 0x102899。
寄存器初值为零，按位从高位移入，移出的最高位为一时异或多项式的低位。
同一函数既用于生成也用于核对，录包册里的校核值由此固定。
"""

from __future__ import annotations

CRC17_POLY = 0x1685B
CRC21_POLY = 0x102899


def crc_width_for_length(payload_len: int) -> int:
    if payload_len <= 16:
        return 17
    return 21


def polynomial_for_width(width: int) -> int:
    if width == 17:
        return CRC17_POLY
    if width == 21:
        return CRC21_POLY
    raise ValueError("校核位宽只支持十七或二十一")


def crc_bits(bits: str, width: int, poly: int | None = None) -> int:
    if any(ch not in "01" for ch in bits):
        raise ValueError("校核输入含有非位字符")
    if poly is None:
        poly = polynomial_for_width(width)
    mask = (1 << width) - 1
    poly &= mask
    crc = 0
    for ch in bits:
        incoming = 1 if ch == "1" else 0
        msb = (crc >> (width - 1)) & 1
        crc = ((crc << 1) & mask) | incoming
        if msb:
            crc ^= poly
    return crc


def crc_for_frame(unstuffed: str, payload_len: int) -> tuple[int, int, str]:
    width = crc_width_for_length(payload_len)
    value = crc_bits(unstuffed, width)
    digits = (width + 3) // 4
    return value, width, f"{value:0{digits}x}"


def crc_matches(unstuffed: str, payload_len: int, claimed_hex: str) -> tuple[bool, str, int]:
    value, width, expect = crc_for_frame(unstuffed, payload_len)
    raw = claimed_hex.strip().lower()
    if raw.startswith("0x"):
        raw = raw[2:]
    if not raw or any(ch not in "0123456789abcdef" for ch in raw):
        return False, expect, value
    try:
        claimed = int(raw, 16)
    except ValueError:
        return False, expect, value
    return claimed == value, expect, value
