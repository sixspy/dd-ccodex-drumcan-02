"""废帧原因码。正式判定只认这里的原文，页面不再另造一套说法。"""

from __future__ import annotations

REASON_TEXT: dict[str, str] = {
    "fd_only": "本录包只收灵活数据率帧",
    "channel_unknown": "通道名称不在车队登记里",
    "channel_shape": "通道名称含有不允许的字符",
    "arb_hex": "仲裁标识不是合法的十六进制",
    "arb_width": "仲裁标识超出当前帧格式的位宽",
    "dlc_range": "长度码越出零到十五",
    "payload_hex": "载荷十六进制不合法",
    "dlc_mismatch": "长度码与载荷字节数对不上",
    "data_short": "数据场相对长度码少了一截",
    "remote_pose": "远程帧却带了数据场",
    "fd_remote": "灵活数据率帧不能发远程请求",
    "brs_range": "速率切换位只能是零或一",
    "brs_flip": "速率切换位在控制场与数据场之间改了口",
    "brs_rate": "速率切换位与数据段波特率互相矛盾",
    "bitrate_channel": "申报波特率与该通道的位定时不一致",
    "timing_shape": "位定时参数无法凑出声明的波特率",
    "sample_window": "采样点落在允许区间之外",
    "esi_range": "错误状态指示只能是零或一",
    "esi_passive": "错误被动帧不得写入正式录包册",
    "esi_contradict": "错误状态指示与电控登记的故障界定不一致",
    "node_busoff": "节点已脱离总线仍试图入册",
    "filter_miss": "仲裁标识未通过本通道过滤",
    "ext_unreg": "扩展标识尚未在电控登记册",
    "std_unreg": "标准标识尚未在电控登记册",
    "dual_ecu": "同一仲裁标识被另一台电控认领",
    "stuff_break": "填充位语义被破坏",
    "stuff_short": "原始位流不足以还原数据场",
    "crc_mismatch": "校核值与按位流算出的结果不符",
    "crc_shape": "校核值不是合法十六进制",
    "seq_range": "总线序号越出零到六万五五三五",
    "seq_rewind": "总线序号异常回退",
    "seq_clash": "同一序号下载荷与已入册的那一帧不同",
    "seq_late": "序号复用已经超出重传窗口",
    "pair_broken": "录包册页与册脊没有成对落库",
}


def text_for(code: str) -> str:
    return REASON_TEXT.get(code, "未能归类的废帧")


def pack(code: str) -> dict:
    return {"code": code, "text": text_for(code)}
