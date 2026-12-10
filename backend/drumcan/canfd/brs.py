"""速率切换位。控制场采到的值必须和数据场保持一致，且和两段波特率对得上。"""

from __future__ import annotations


def normalize_bit(value) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    if value in (0, 1):
        return value
    return None


def phases_agree(control_bit: int | None, data_bit: int | None) -> tuple[bool, str]:
    if control_bit is None or data_bit is None:
        return False, "速率切换位缺失或越界"
    if control_bit != data_bit:
        return False, "控制场与数据场的速率切换位不一致"
    return True, "两处速率切换位相同"


def rate_agrees(brs: int, nominal: int, data: int) -> tuple[bool, str]:
    if nominal <= 0 or data <= 0:
        return False, "波特率必须为正"
    if brs == 0 and data != nominal:
        return False, "未切换速率时数据段波特率应与标称段相同"
    if brs == 1 and data <= nominal:
        return False, "切换速率后数据段应快于标称段"
    if brs == 0:
        return True, "全程使用标称波特率"
    return True, "标称段之后数据段升速"


def describe(control_bit: int | None, data_bit: int | None, nominal: int, data: int) -> dict:
    same, same_text = phases_agree(control_bit, data_bit)
    rate_ok, rate_text = (False, "无法核对波特率")
    if same and control_bit is not None:
        rate_ok, rate_text = rate_agrees(control_bit, nominal, data)
    return {
        "control": control_bit,
        "data_phase": data_bit,
        "consistent": same and rate_ok,
        "phase_text": same_text,
        "rate_text": rate_text,
        "nominal": nominal,
        "data": data,
    }
