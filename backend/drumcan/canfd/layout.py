"""把一帧拆成具名字段，供填充、校核和示波条共用。"""

from __future__ import annotations

from dataclasses import dataclass

from drumcan.canfd.bits import bytes_to_bits, int_to_bits


@dataclass
class BitField:
    name: str
    text: str

    @property
    def width(self) -> int:
        return len(self.text)


def build_fields(
    extended: bool,
    arb_id: int,
    brs: int,
    esi: int,
    dlc: int,
    payload: bytes,
    remote: bool,
    fd: bool = True,
) -> list[BitField]:
    fields: list[BitField] = [BitField("SOF", "0")]
    if not extended:
        fields.append(BitField("ID", int_to_bits(arb_id, 11)))
        fields.append(BitField("RRS", "1" if remote else "0"))
        fields.append(BitField("IDE", "0"))
    else:
        base = (arb_id >> 18) & 0x7FF
        ext = arb_id & 0x3FFFF
        fields.append(BitField("ID_BASE", int_to_bits(base, 11)))
        fields.append(BitField("SRR", "1"))
        fields.append(BitField("IDE", "1"))
        fields.append(BitField("ID_EXT", int_to_bits(ext, 18)))
        fields.append(BitField("RRS", "1" if remote else "0"))
    fields.append(BitField("FDF", "1" if fd else "0"))
    fields.append(BitField("RES", "0"))
    fields.append(BitField("BRS", "1" if brs else "0"))
    fields.append(BitField("ESI", "1" if esi else "0"))
    fields.append(BitField("DLC", int_to_bits(dlc & 0xF, 4)))
    if payload and not remote:
        fields.append(BitField("DATA", bytes_to_bits(payload)))
    else:
        fields.append(BitField("DATA", ""))
    return fields


def concat(fields: list[BitField]) -> str:
    return "".join(field.text for field in fields)


def brs_index(fields: list[BitField]) -> int:
    cursor = 0
    for field in fields:
        if field.name == "BRS":
            return cursor
        cursor += field.width
    raise ValueError("字段里没有速率切换位")


def field_map(fields: list[BitField]) -> list[dict]:
    cursor = 0
    rows = []
    for field in fields:
        rows.append(
            {
                "name": field.name,
                "bits": field.text,
                "width": field.width,
                "start": cursor,
            }
        )
        cursor += field.width
    return rows
