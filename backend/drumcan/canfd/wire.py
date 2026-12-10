"""把未填充字段编成带相位的总线位流，并算出标称段与数据段各占多少位。"""

from __future__ import annotations

from dataclasses import dataclass

from drumcan.canfd.bits import int_to_bits
from drumcan.canfd.crc_fd import crc_for_frame
from drumcan.canfd.layout import BitField, brs_index, concat, field_map
from drumcan.canfd.stuff import fixed_stuff, gray_stuff_count, stuff_dynamic


@dataclass
class StreamAccount:
    unstuffed: str
    brs_at: int
    fields: list[dict]
    dynamic_stuffed: str
    stuff_count: int
    gray_bits: str
    parity: str
    crc_value: int
    crc_width: int
    crc_hex: str
    crc_bits: str
    fixed_region: str
    nom_bits: int
    dat_bits: int
    trailer_bits: int
    stream_head: str

    @property
    def bit_length(self) -> int:
        return self.nom_bits + self.dat_bits


def occupancy_us(nom_bits: int, dat_bits: int, nominal_bitrate: int, data_bitrate: int) -> float:
    if nominal_bitrate <= 0 or data_bitrate <= 0:
        return 0.0
    return nom_bits / nominal_bitrate * 1_000_000 + dat_bits / data_bitrate * 1_000_000


def _phase_of(index: int, brs_at: int, brs_on: bool) -> str:
    if not brs_on or index <= brs_at:
        return "nom"
    return "dat"


def build_stream(fields: list[BitField], payload_len: int, nominal_bitrate: int, data_bitrate: int) -> StreamAccount:
    unstuffed = concat(fields)
    at = brs_index(fields)
    brs_on = unstuffed[at] == "1"
    dynamic, stuff_count = stuff_dynamic(unstuffed)
    _gray, gbits, parity = gray_stuff_count(stuff_count)
    crc_value, crc_width, crc_hex = crc_for_frame(unstuffed, payload_len)
    crc_text = int_to_bits(crc_value, crc_width)
    tail = gbits + parity + crc_text
    fixed = fixed_stuff(tail)
    fixed_phase = "dat" if brs_on else "nom"
    nom, dat = _count_dynamic_phases(unstuffed, at, brs_on)
    if fixed_phase == "dat":
        dat += len(fixed)
    else:
        nom += len(fixed)
    trailer = _trailer()
    nom += len(trailer)
    head_bits = dynamic[:80]
    return StreamAccount(
        unstuffed=unstuffed,
        brs_at=at,
        fields=field_map(fields),
        dynamic_stuffed=dynamic,
        stuff_count=stuff_count,
        gray_bits=gbits,
        parity=parity,
        crc_value=crc_value,
        crc_width=crc_width,
        crc_hex=crc_hex,
        crc_bits=crc_text,
        fixed_region=fixed,
        nom_bits=nom,
        dat_bits=dat,
        trailer_bits=len(trailer),
        stream_head=head_bits,
    )


def _count_dynamic_phases(unstuffed: str, brs_at: int, brs_on: bool) -> tuple[int, int]:
    nom = 0
    dat = 0
    run_bit = ""
    run = 0
    for index, bit in enumerate(unstuffed):
        phase = _phase_of(index, brs_at, brs_on)
        if phase == "nom":
            nom += 1
        else:
            dat += 1
        if bit == run_bit:
            run += 1
        else:
            run_bit = bit
            run = 1
        if run == 5:
            if phase == "nom":
                nom += 1
            else:
                dat += 1
            run_bit = "0" if bit == "1" else "1"
            run = 1
    return nom, dat


def _trailer() -> str:
    # 校核界定符、确认槽、确认界定符、帧结束七位、帧间隔三位。
    return "1" + "0" + "1" + ("1" * 7) + ("1" * 3)


def account_public(account: StreamAccount, nominal_bitrate: int, data_bitrate: int) -> dict:
    return {
        "unstuffed_len": len(account.unstuffed),
        "brs_at": account.brs_at,
        "fields": account.fields,
        "stuff_count": account.stuff_count,
        "gray_bits": account.gray_bits,
        "parity": account.parity,
        "crc_value": account.crc_value,
        "crc_width": account.crc_width,
        "crc_hex": account.crc_hex,
        "nom_bits": account.nom_bits,
        "dat_bits": account.dat_bits,
        "bit_length": account.bit_length,
        "trailer_bits": account.trailer_bits,
        "stream_head": account.stream_head,
        "stream_len": len(account.dynamic_stuffed) + len(account.fixed_region) + account.trailer_bits,
        "occupancy_us": round(occupancy_us(account.nom_bits, account.dat_bits, nominal_bitrate, data_bitrate), 3),
        "dynamic_stuffed": account.dynamic_stuffed,
    }
