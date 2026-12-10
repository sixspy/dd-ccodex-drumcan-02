"""每个废帧原因对应一条检修提示，废帧匣详情直接展示。"""

from __future__ import annotations

from drumcan.canfd.reasons import REASON_TEXT

HINTS: dict[str, str] = {
    "fd_only": "确认帧格式位为灵活数据率。经典帧不进这本册。",
    "channel_unknown": "先在通道表里核对名称，驱动桥与座舱不能写错。",
    "channel_shape": "通道名只保留字母、数字、下划线和短横线。",
    "arb_hex": "仲裁标识按十六进制重写，不要夹杂空格以外的符号。",
    "arb_width": "标准帧停在十一位，扩展帧停在二十九位。",
    "dlc_range": "长度码是四位，只接受零到十五。",
    "payload_hex": "载荷按偶数字节书写，空载荷只留给无数据的帧。",
    "dlc_mismatch": "对照长度码阶梯改载荷或改长度码，两边必须同一字节数。",
    "data_short": "不要用零把半截数据场补齐后再送入正式册。",
    "remote_pose": "远程请求不能夹带数据场，数据请改走数据帧。",
    "fd_remote": "灵活数据率帧没有远程请求这一路，请改发数据帧。",
    "brs_range": "速率切换位只填零或一。",
    "brs_flip": "控制场采到的切换位要保持到数据场结束，中途不能改口。",
    "brs_rate": "切换位为一时数据段必须更快；为零时两段波特率相同。",
    "bitrate_channel": "沿用该通道已经标定的标称段与数据段波特率。",
    "timing_shape": "检查分频、时间段一和时间段二能否整除时钟。",
    "sample_window": "标称段采样点约在七成到九成，数据段约在六成到八成五。",
    "esi_range": "错误状态指示只填零或一。",
    "esi_passive": "错误被动帧进入废帧匣，不要标成干净入册。",
    "esi_contradict": "先改电控登记里的发送与接收错误计数，再重投。",
    "node_busoff": "脱离总线的节点需先恢复，录包不会收它的帧。",
    "filter_miss": "本通道过滤是精确屏蔽，邻近标识不会被漏放。",
    "ext_unreg": "扩展标识要先写入电控登记册。",
    "std_unreg": "标准标识要先写入电控登记册。",
    "dual_ecu": "一个仲裁标识在同一通道只归一台电控。",
    "stuff_break": "按五个相同位插一个相反位重写位流。",
    "stuff_short": "原始位流长度不够还原声明的字段。",
    "crc_mismatch": "清掉手填校核，让录包按位流重算，或修正位流。",
    "crc_shape": "校核按十六进制填写。",
    "seq_range": "序号用十六位无符号整数。",
    "seq_rewind": "序号只许前进，回绕只发生在六万五五三五之后的零。",
    "seq_clash": "同一序号不能改载荷。不同载荷请用下一序号。",
    "seq_late": "超过重传窗口的重复序号按新问题处理，不能覆盖原记录。",
    "pair_broken": "册页和册脊必须同一事务写入。",
}


def hints_for(codes: list[str]) -> list[dict]:
    rows = []
    for code in codes:
        rows.append(
            {
                "code": code,
                "text": REASON_TEXT.get(code, "未能归类的废帧"),
                "hint": HINTS.get(code, "对照解码预览里的字段逐项核对。"),
            }
        )
    return rows
