from drumcan.canfd.crc_fd import crc_for_frame
from drumcan.canfd.dlc import dlc_for_exact_length, length_for_dlc
from drumcan.canfd.layout import build_fields
from drumcan.canfd.loadmath import fake_green, tone_for
from drumcan.canfd.sequence import classify
from drumcan.canfd.stuff import destuff_dynamic, stuff_dynamic
from drumcan.canfd.wire import build_stream


def test_dlc_ladder_matches_fd_lengths():
    expect = {0: 0, 8: 8, 9: 12, 10: 16, 11: 20, 12: 24, 13: 32, 14: 48, 15: 64}
    for code, length in expect.items():
        assert length_for_dlc(code) == length
        assert dlc_for_exact_length(length) == code
    assert dlc_for_exact_length(9) is None
    assert dlc_for_exact_length(11) is None


def test_stuff_roundtrip():
    raw = "00000111110000011111010101000001111100000"
    stuffed, count = stuff_dynamic(raw)
    assert count > 0
    assert destuff_dynamic(stuffed, len(raw)) == raw


def test_wrap_is_forward():
    view = classify(65535, 0)
    assert view["relation"] == "next"
    assert view["wrap"] is True
    assert classify(20, 19)["relation"] == "rewind"
    assert classify(10, 14)["relation"] == "gap"


def test_crc_changes_with_payload():
    left = build_stream(build_fields(False, 0x1A0, 1, 0, 8, bytes(range(8)), False), 8, 500000, 2000000)
    right = build_stream(build_fields(False, 0x1A0, 1, 0, 8, bytes(range(1, 9)), False), 8, 500000, 2000000)
    assert left.crc_hex != right.crc_hex
    again, _width, hex_again = crc_for_frame(left.unstuffed, 8)
    assert again == left.crc_value
    assert hex_again == left.crc_hex


def test_alarm_is_not_painted_calm():
    assert tone_for(80, 55) == "alarm"
    assert fake_green(80, 55) == "calm"
    assert tone_for(10, 55) == "calm"
