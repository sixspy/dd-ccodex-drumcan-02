"""请求体。投喂和预览共用同一份字段。"""

from __future__ import annotations

from pydantic import BaseModel, Field


class LoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=32)
    password: str = Field(min_length=1, max_length=64)


class FeedIn(BaseModel):
    channel: str
    arbitration_hex: str
    extended: bool = False
    brs: int = 1
    brs_data: int | None = None
    esi: int = 0
    dlc: int
    payload_hex: str = ""
    remote: bool = False
    sequence: int
    nominal_bitrate: int | None = None
    data_bitrate: int | None = None
    ecu_name: str = ""
    crc_hex: str | None = None
    raw_dyn_bits: str | None = None
    fd: bool = True
