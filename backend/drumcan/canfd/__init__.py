"""CAN FD 编解码：长度码、速率切换、错误指示、仲裁、填充与校核。"""

from drumcan.canfd.dlc import DLC_TO_LEN, length_for_dlc, dlc_for_exact_length
from drumcan.canfd.crc_fd import CRC17_POLY, CRC21_POLY, crc_width_for_length

__all__ = [
    "DLC_TO_LEN",
    "length_for_dlc",
    "dlc_for_exact_length",
    "CRC17_POLY",
    "CRC21_POLY",
    "crc_width_for_length",
]
