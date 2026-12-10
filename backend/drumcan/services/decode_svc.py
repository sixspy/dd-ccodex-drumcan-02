"""把一帧投喂判成正式册、重传或废帧。这里只读库，不落笔。"""

from __future__ import annotations

import re

from drumcan.canfd.arbitration import acceptance_hits, split_identifier, width_ok
from drumcan.canfd.bits import parse_hex_bytes, parse_hex_int
from drumcan.canfd.brs import describe as describe_brs
from drumcan.canfd.brs import normalize_bit, rate_agrees
from drumcan.canfd.crc_fd import crc_matches
from drumcan.canfd.cuts import watch
from drumcan.canfd.dlc import describe as describe_dlc
from drumcan.canfd.dlc import length_for_dlc
from drumcan.canfd.esi import esi_against_registry, esi_meaning
from drumcan.canfd.explain import hints_for
from drumcan.canfd.layout import build_fields
from drumcan.canfd.reasons import pack
from drumcan.canfd.remote_frame import verdict as remote_verdict
from drumcan.canfd.sequence import classify, in_range
from drumcan.canfd.stuff import StuffError, audit_dynamic, destuff_dynamic
from drumcan.canfd.timing import inspect_channel
from drumcan.canfd.wire import account_public, build_stream
from drumcan.config import retx_window_ms
from drumcan.services.clock_svc import cursor_of, peek_next
from drumcan.services.registry_svc import find_ecu, get_channel, list_filters

CHANNEL_RE = re.compile(r"^[A-Za-z0-9_\-]{1,16}$")


class ReasonBag:
    def __init__(self) -> None:
        self._codes: list[str] = []

    def add(self, code: str) -> None:
        if code not in self._codes:
            self._codes.append(code)

    def extend(self, codes: list[str]) -> None:
        for code in codes:
            self.add(code)

    def items(self) -> list[dict]:
        return [pack(code) for code in self._codes]

    def codes(self) -> list[str]:
        return list(self._codes)

    def __bool__(self) -> bool:
        return bool(self._codes)


def _optional_int(value):
    if value is None or value == "":
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        return "bad"
    return value


def judge(conn, body: dict) -> dict:
    bag = ReasonBag()
    channel_name = str(body.get("channel") or "").strip()
    if not CHANNEL_RE.match(channel_name):
        bag.add("channel_shape" if channel_name else "channel_unknown")
    channel = get_channel(conn, channel_name) if CHANNEL_RE.match(channel_name) else None
    if CHANNEL_RE.match(channel_name) and channel is None:
        bag.add("channel_unknown")

    fd = bool(body.get("fd", True))
    if not fd:
        bag.add("fd_only")
    remote = bool(body.get("remote", False))
    extended = bool(body.get("extended", False))

    arb_id = None
    try:
        arb_id = parse_hex_int(str(body.get("arbitration_hex") or ""))
    except ValueError:
        bag.add("arb_hex")
    if arb_id is not None and not width_ok(arb_id, extended):
        bag.add("arb_width")
        arb_id = None

    dlc_code = body.get("dlc")
    if isinstance(dlc_code, bool) or not isinstance(dlc_code, int) or not 0 <= dlc_code <= 15:
        bag.add("dlc_range")
        dlc_code = None

    payload = None
    payload_text = str(body.get("payload_hex") or "")
    try:
        payload = parse_hex_bytes(payload_text)
        payload_text = payload.hex()
    except ValueError:
        bag.add("payload_hex")

    actual_len = len(payload) if payload is not None else 0
    dlc_view = describe_dlc(dlc_code, actual_len if payload is not None else 0)
    if payload is not None and dlc_code is not None and not dlc_view["agree"]:
        bag.add("dlc_mismatch")
    if payload is not None and dlc_code is not None and dlc_view["shortfall"] > 0:
        bag.add("data_short")

    remote_view = remote_verdict(fd, remote, actual_len if payload is not None else 0)
    if remote_view["fd_remote"]:
        bag.add("fd_remote")
    if remote_view["impersonation"]:
        bag.add("remote_pose")

    brs = normalize_bit(body.get("brs"))
    brs_data_raw = body.get("brs_data")
    if brs_data_raw is None:
        brs_data = brs
    else:
        brs_data = normalize_bit(brs_data_raw)
    if brs is None or brs_data is None:
        bag.add("brs_range")

    esi = normalize_bit(body.get("esi"))
    if esi is None:
        bag.add("esi_range")

    nominal = int(channel["nominal_bitrate"]) if channel else 0
    data_rate = int(channel["data_bitrate"]) if channel else 0
    claimed_nominal = _optional_int(body.get("nominal_bitrate"))
    claimed_data = _optional_int(body.get("data_bitrate"))
    if claimed_nominal == "bad" or claimed_data == "bad":
        bag.add("bitrate_channel")
    if channel and isinstance(claimed_nominal, int) and claimed_nominal != nominal:
        bag.add("bitrate_channel")
    if channel and isinstance(claimed_data, int) and claimed_data != data_rate:
        bag.add("bitrate_channel")

    if brs is not None and brs_data is not None and brs != brs_data:
        bag.add("brs_flip")
    elif brs is not None and channel and not bag.codes().count("brs_range"):
        ok_rate, _text = rate_agrees(brs, nominal, data_rate)
        if not ok_rate:
            bag.add("brs_rate")

    timing_view = None
    if channel:
        timing_view = inspect_channel(channel, nominal, data_rate)
        bag.extend(timing_view["problems"])

    filters = list_filters(conn, channel_name) if channel else []
    hits = acceptance_hits(arb_id, extended, filters) if arb_id is not None else []
    if channel and arb_id is not None and not hits:
        bag.add("filter_miss")

    ecu = find_ecu(conn, channel_name, arb_id, extended) if channel and arb_id is not None else None
    ecu_name = str(body.get("ecu_name") or "").strip()
    if channel and arb_id is not None and ecu is None:
        bag.add("ext_unreg" if extended else "std_unreg")
    if ecu is not None:
        if ecu_name and ecu_name != ecu["ecu_name"]:
            bag.add("dual_ecu")
        if not ecu_name:
            ecu_name = ecu["ecu_name"]
        if esi is not None:
            bag.extend(esi_against_registry(esi, int(ecu["tec"]), int(ecu["rec"])))

    sequence = body.get("sequence")
    if not isinstance(sequence, int) or isinstance(sequence, bool) or not in_range(sequence):
        bag.add("seq_range")
        sequence = None

    wire = None
    unstuffed = ""
    if (
        arb_id is not None
        and dlc_code is not None
        and payload is not None
        and brs is not None
        and esi is not None
        and channel
        and length_for_dlc(dlc_code) is not None
    ):
        data_for_wire = b"" if remote else payload
        # 半截或超长仍按实有字节铺到数据场，长度不符已经记在原因里，位流只供对照。
        if not remote and dlc_view["declared_len"] not in (None, len(payload)):
            data_for_wire = payload
        fields = build_fields(extended, arb_id, brs, esi, dlc_code, data_for_wire, remote, fd)
        account = build_stream(fields, len(data_for_wire), nominal, data_rate)
        wire = account_public(account, nominal, data_rate)
        unstuffed = account.unstuffed

    raw_bits = body.get("raw_dyn_bits")
    if isinstance(raw_bits, str) and raw_bits.strip():
        raw_bits = "".join(raw_bits.split())
        if unstuffed:
            try:
                restored = destuff_dynamic(raw_bits, len(unstuffed))
                if restored != unstuffed or audit_dynamic(raw_bits):
                    bag.add("stuff_break")
            except StuffError:
                bag.add("stuff_break")
        else:
            bag.add("stuff_short")
    else:
        raw_bits = ""

    crc_text = body.get("crc_hex")
    if isinstance(crc_text, str) and crc_text.strip():
        if wire is None:
            bag.add("crc_shape")
        else:
            raw_crc = crc_text.strip().lower()
            hex_body = raw_crc[2:] if raw_crc.startswith("0x") else raw_crc
            if not hex_body or any(ch not in "0123456789abcdef" for ch in hex_body):
                bag.add("crc_shape")
            else:
                crc_len = 0 if remote else actual_len
                matched, _expect, _value = crc_matches(unstuffed, crc_len, crc_text)
                if not matched:
                    bag.add("crc_mismatch")
    else:
        crc_text = None

    cursor = cursor_of(conn, channel_name) if channel else None
    last_sequence = cursor["last_sequence"] if cursor else None
    seq_view = classify(last_sequence, sequence) if sequence is not None else {"relation": "invalid", "wrap": False, "distance": None}
    relation = seq_view["relation"]
    retry_folio = None
    within_retx = False
    fault_tags: list[str] = []
    if sequence is not None and channel and relation == "rewind":
        bag.add("seq_rewind")
    if sequence is not None and channel and relation == "gap":
        fault_tags.append("序号有空洞")
    if sequence is not None and channel and relation == "duplicate":
        retry_folio = _match_retry(conn, channel_name, arb_id, extended, sequence, payload_text if payload is not None else "", dlc_code)
        if retry_folio is None:
            bag.add("seq_clash")
        else:
            candidate = peek_next(conn)
            within_retx = candidate - int(retry_folio["received_ms"]) <= retx_window_ms()
            if not within_retx:
                bag.add("seq_late")

    arb_view = split_identifier(arb_id, extended) if arb_id is not None else {
        "value": 0,
        "hex": "",
        "extended": extended,
        "base_id": 0,
        "ext_id": 0,
        "priority": None,
        "band": "",
        "bits": "",
    }
    first_filter = hits[0] if hits else (filters[0] if filters else None)
    snapshot = {
        "channel": channel_name,
        "dlc": dlc_code,
        "payload_len": actual_len if payload is not None else None,
        "payload_hex": payload_text if payload is not None else "",
        "brs": brs,
        "brs_data": brs_data,
        "esi": esi,
        "extended": extended,
        "arb_id": arb_id,
        "fd": fd,
        "remote": remote,
        "ecu_name": ecu_name,
        "registry_name": ecu["ecu_name"] if ecu else "",
        "registered": ecu is not None,
        "filter_value": int(first_filter["id_value"]) if first_filter else None,
        "filter_mask": int(first_filter["id_mask"]) if first_filter else None,
        "raw_dyn_bits": raw_bits,
        "unstuffed": unstuffed,
        "unstuffed_len": len(unstuffed) if unstuffed else None,
        "sequence": sequence,
        "last_sequence": last_sequence,
        "sequence_relation": relation,
        "wrap": bool(seq_view["wrap"]),
        "within_retx": within_retx,
        "pair_folio": False,
        "pair_stub": False,
        "listed_sources": [],
        "scrap_count": 0,
        "folio_count": 0,
        "load_pct": None,
        "threshold_pct": float(channel["load_threshold_pct"]) if channel else None,
    }
    cut = watch(snapshot)
    disposition = "scrap"
    clean = False
    if not bag and relation in ("first", "next", "gap") and wire is not None:
        disposition = "folio"
        clean = not fault_tags
    elif not bag and relation == "duplicate" and retry_folio is not None and within_retx:
        disposition = "retry"
        clean = bool(retry_folio["clean"])

    idem = ""
    if arb_id is not None and sequence is not None and dlc_code is not None and payload is not None:
        idem = f"{channel_name}|{arb_id}|{1 if extended else 0}|{sequence}|{payload_text}|{dlc_code}"

    return {
        "channel": channel_name,
        "channel_note": channel["note"] if channel else "",
        "arbitration": arb_view,
        "dlc": dlc_view,
        "brs": describe_brs(brs, brs_data, nominal, data_rate),
        "esi": {
            "bit": esi,
            "meaning": esi_meaning(esi),
            "registry": ecu["node_label"] if ecu else "",
            "tec": int(ecu["tec"]) if ecu else None,
            "rec": int(ecu["rec"]) if ecu else None,
            "confinement": ecu["confinement"] if ecu else None,
        },
        "remote": remote_view,
        "timing": timing_view,
        "wire": wire,
        "filter_hits": [hit["label"] for hit in hits],
        "ecu_name": ecu_name,
        "sequence": {
            "value": sequence,
            "relation": relation,
            "wrap": bool(seq_view["wrap"]),
            "distance": seq_view["distance"],
            "last": last_sequence,
        },
        "reasons": bag.items(),
        "hints": hints_for(bag.codes()),
        "fault_tags": fault_tags,
        "disposition": disposition,
        "clean": clean,
        "payload_hex": payload_text if payload is not None else "",
        "nominal_bitrate": nominal,
        "data_bitrate": data_rate,
        "idempotency_key": idem,
        "retry_folio_id": int(retry_folio["id"]) if retry_folio else None,
        "cut_watch": cut["notes"],
        "armed_cuts": cut["armed_cuts"],
        "cut_mutated": cut["cut_mutated"],
        "fd": fd,
    }


def _match_retry(conn, channel: str, arb_id: int | None, extended: bool, sequence: int, payload_hex: str, dlc_code: int | None):
    row = conn.execute(
        """
        SELECT id, arbitration_id, extended, payload_hex, dlc, received_ms, clean, retry_count
        FROM log_folio
        WHERE channel = ? AND sequence = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (channel, sequence),
    ).fetchone()
    if row is None or arb_id is None or dlc_code is None:
        return None
    same = (
        int(row["arbitration_id"]) == arb_id
        and bool(row["extended"]) == bool(extended)
        and row["payload_hex"] == payload_hex
        and int(row["dlc"]) == dlc_code
    )
    if not same:
        return None
    return row
