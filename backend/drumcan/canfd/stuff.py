"""填充位。

动态填充：连续五个相同位之后插入一个相反位，插入位本身重新计数。
固定填充：校核区每四个位插入一个与前一位相反的位。
填充计数对八取模，用三位格雷码再加一位偶校验。
"""

from __future__ import annotations

from drumcan.canfd.bits import int_to_bits

GRAY3: tuple[int, ...] = (0b000, 0b001, 0b011, 0b010, 0b110, 0b111, 0b101, 0b100)


class StuffError(ValueError):
    """位流违反填充规则时抛出，调用方转成废帧原因。"""


def _check_alphabet(bits: str) -> None:
    if any(ch not in "01" for ch in bits):
        raise StuffError("位流含有非零非一的字符")


def stuff_dynamic(bits: str) -> tuple[str, int]:
    _check_alphabet(bits)
    out: list[str] = []
    run_bit = ""
    run = 0
    count = 0
    for bit in bits:
        out.append(bit)
        if bit == run_bit:
            run += 1
        else:
            run_bit = bit
            run = 1
        if run == 5:
            stuffed = "0" if bit == "1" else "1"
            out.append(stuffed)
            count += 1
            run_bit = stuffed
            run = 1
    return "".join(out), count


def destuff_dynamic(stuffed: str, unstuffed_len: int) -> str:
    _check_alphabet(stuffed)
    if unstuffed_len < 0:
        raise StuffError("还原长度不能为负")
    out: list[str] = []
    run_bit = ""
    run = 0
    index = 0
    while len(out) < unstuffed_len:
        if index >= len(stuffed):
            raise StuffError("位流在还原完成前就结束了")
        bit = stuffed[index]
        index += 1
        out.append(bit)
        if bit == run_bit:
            run += 1
        else:
            run_bit = bit
            run = 1
        if run == 5:
            if index >= len(stuffed):
                raise StuffError("第五个相同位后面缺少填充位")
            extra = stuffed[index]
            index += 1
            expect = "0" if bit == "1" else "1"
            if extra != expect:
                raise StuffError("填充位与前一位相同，语义被破坏")
            run_bit = extra
            run = 1
    return "".join(out)


def longest_run(bits: str) -> int:
    _check_alphabet(bits) if bits else None
    best = 0
    run = 0
    prev = ""
    for bit in bits:
        if bit == prev:
            run += 1
        else:
            prev = bit
            run = 1
        if run > best:
            best = run
    return best


def audit_dynamic(stuffed: str) -> list[str]:
    """动态区填充之后不应再出现连续六个相同位。"""
    problems: list[str] = []
    try:
        _check_alphabet(stuffed)
    except StuffError as exc:
        return [str(exc)]
    if longest_run(stuffed) >= 6:
        problems.append("动态区出现连续六个以上相同位")
    return problems


def gray_stuff_count(stuff_count: int) -> tuple[int, str, str]:
    gray = GRAY3[stuff_count & 7]
    gbits = int_to_bits(gray, 3)
    parity = "1" if gbits.count("1") % 2 else "0"
    return gray, gbits, parity


def fixed_stuff(bits: str) -> str:
    _check_alphabet(bits)
    out: list[str] = []
    seen = 0
    for bit in bits:
        out.append(bit)
        seen += 1
        if seen == 4:
            out.append("0" if bit == "1" else "1")
            seen = 0
    return "".join(out)


def fixed_unstuff(bits: str, data_len: int) -> str:
    """去掉固定填充，只保留 data_len 个数据位。"""
    _check_alphabet(bits)
    out: list[str] = []
    seen = 0
    for bit in bits:
        if seen == 4:
            seen = 0
            continue
        out.append(bit)
        seen += 1
        if len(out) == data_len:
            break
    if len(out) != data_len:
        raise StuffError("固定填充区长度不够")
    return "".join(out)


def explain_count(stuff_count: int) -> dict:
    gray, gbits, parity = gray_stuff_count(stuff_count)
    return {
        "stuff_count": stuff_count,
        "modulo": stuff_count & 7,
        "gray": gray,
        "gray_bits": gbits,
        "parity": parity,
        "field": gbits + parity,
    }
