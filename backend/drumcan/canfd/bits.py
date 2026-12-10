"""位串与整数、字节之间的转换。全仓编解码都走这里，避免各写一套移位。"""

from __future__ import annotations


def int_to_bits(value: int, width: int) -> str:
    if width < 0:
        raise ValueError("位宽不能为负")
    if value < 0 or value >= (1 << width):
        raise ValueError("数值装不进给定位宽")
    return format(value, f"0{width}b")


def bits_to_int(bits: str) -> int:
    if bits == "":
        return 0
    if any(ch not in "01" for ch in bits):
        raise ValueError("位串里有非零非一的字符")
    return int(bits, 2)


def bytes_to_bits(blob: bytes) -> str:
    return "".join(f"{byte:08b}" for byte in blob)


def bits_to_bytes(bits: str) -> bytes:
    if len(bits) % 8 != 0:
        raise ValueError("位串长度不是整字节")
    if any(ch not in "01" for ch in bits):
        raise ValueError("位串里有非零非一的字符")
    return bytes(int(bits[i : i + 8], 2) for i in range(0, len(bits), 8))


def parse_hex_int(text: str) -> int:
    raw = (text or "").strip().lower().replace("_", "")
    if raw.startswith("0x"):
        raw = raw[2:]
    if not raw or any(ch not in "0123456789abcdef" for ch in raw):
        raise ValueError("不是十六进制")
    return int(raw, 16)


def parse_hex_bytes(text: str) -> bytes:
    raw = "".join((text or "").split()).lower().replace("_", "")
    if raw.startswith("0x"):
        raw = raw[2:]
    if raw == "":
        return b""
    if len(raw) % 2 != 0:
        raise ValueError("十六进制长度为奇数")
    return bytes.fromhex(raw)


def even_hex(value: int, width_bits: int) -> str:
    digits = max(1, (width_bits + 3) // 4)
    return f"{value:0{digits}x}"


def only_bits(text: str) -> bool:
    return text != "" and all(ch in "01" for ch in text)
