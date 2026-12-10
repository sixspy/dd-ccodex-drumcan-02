"""位定时。由时钟、分频和两个时间段反推波特率与采样点，再和通道声明比对。"""

from __future__ import annotations


NOMINAL_SAMPLE_MIN = 0.70
NOMINAL_SAMPLE_MAX = 0.90
DATA_SAMPLE_MIN = 0.60
DATA_SAMPLE_MAX = 0.85


def bit_quanta(tseg1: int, tseg2: int) -> int:
    return 1 + tseg1 + tseg2


def derived_bitrate(clock_hz: int, prescaler: int, tseg1: int, tseg2: int) -> float:
    quanta = bit_quanta(tseg1, tseg2)
    denom = prescaler * quanta
    if clock_hz <= 0 or prescaler <= 0 or tseg1 < 1 or tseg2 < 1 or denom <= 0:
        return 0.0
    return clock_hz / denom


def sample_point(tseg1: int, tseg2: int) -> float:
    quanta = bit_quanta(tseg1, tseg2)
    if quanta <= 0:
        return 0.0
    return (1 + tseg1) / quanta


def sjw_ok(sjw: int, tseg2: int) -> bool:
    return 1 <= sjw <= tseg2


def sample_in_window(point: float, low: float, high: float) -> bool:
    return low - 1e-9 <= point <= high + 1e-9


def close_rate(actual: float, expect: int) -> bool:
    if expect <= 0 or actual <= 0:
        return False
    return abs(actual - expect) / expect < 0.01


def inspect_phase(
    clock_hz: int,
    prescaler: int,
    tseg1: int,
    tseg2: int,
    sjw: int,
    expect_bitrate: int,
    sample_low: float,
    sample_high: float,
) -> dict:
    bitrate = derived_bitrate(clock_hz, prescaler, tseg1, tseg2)
    point = sample_point(tseg1, tseg2)
    problems: list[str] = []
    if bitrate <= 0:
        problems.append("timing_shape")
    elif not close_rate(bitrate, expect_bitrate):
        problems.append("bitrate_channel")
    if not sjw_ok(sjw, tseg2):
        problems.append("timing_shape")
    if not sample_in_window(point, sample_low, sample_high):
        problems.append("sample_window")
    return {
        "bitrate": bitrate,
        "sample_point": round(point, 4),
        "quanta": bit_quanta(tseg1, tseg2) if tseg1 >= 1 and tseg2 >= 1 else 0,
        "sjw_ok": sjw_ok(sjw, tseg2),
        "problems": problems,
    }


def inspect_channel(channel: dict, nominal: int, data: int) -> dict:
    clock = int(channel["clock_hz"])
    nominal_view = inspect_phase(
        clock,
        int(channel["nom_prescaler"]),
        int(channel["nom_tseg1"]),
        int(channel["nom_tseg2"]),
        int(channel["nom_sjw"]),
        nominal,
        NOMINAL_SAMPLE_MIN,
        NOMINAL_SAMPLE_MAX,
    )
    data_view = inspect_phase(
        clock,
        int(channel["dat_prescaler"]),
        int(channel["dat_tseg1"]),
        int(channel["dat_tseg2"]),
        int(channel["dat_sjw"]),
        data,
        DATA_SAMPLE_MIN,
        DATA_SAMPLE_MAX,
    )
    problems = list(dict.fromkeys(nominal_view["problems"] + data_view["problems"]))
    return {
        "clock_hz": clock,
        "nominal": nominal_view,
        "data": data_view,
        "problems": problems,
    }
