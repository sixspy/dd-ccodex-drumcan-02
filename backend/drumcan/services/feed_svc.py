"""投喂与预览的入口。预览不落库，投喂才写册或写匣。

drumcan-02 乙路径：改口帧只许整笔进废帧匣。写入闸门若拦下一帧，
投喂入口把同一帧连同拒写原因落进废帧匣，正式录包册不净增，不留第二种结局。
"""

from __future__ import annotations

from drumcan.canfd.reasons import pack
from drumcan.services.decode_svc import judge
from drumcan.services.guard_svc import FolioRefusedError, bump_retry, commit_folio
from drumcan.services.scrap_svc import write_scrap


def _slim(report: dict, keep_stream: bool) -> dict:
    data = dict(report)
    wire = dict(data.get("wire") or {}) if data.get("wire") else None
    if wire is not None and not keep_stream:
        wire.pop("dynamic_stuffed", None)
        wire.pop("fields", None)
    data["wire"] = wire
    if not keep_stream:
        data.pop("cut_watch", None)
    return data


def _append_refusal(report: dict, exc: FolioRefusedError) -> dict:
    """把闸门拒写原因并入判定报告，保证废帧匣里留得下清晰的拒写记录。"""
    refused = dict(report)
    existing = [item.get("code") for item in report.get("reasons") or [] if isinstance(item, dict)]
    reasons = list(report.get("reasons") or [])
    if exc.reason_code not in existing:
        reasons.append(pack(exc.reason_code))
    refused["reasons"] = reasons
    refused["disposition"] = "scrap"
    refused["clean"] = False
    return refused


def ingest(conn, body: dict, operator_name: str, persist: bool) -> dict:
    report = judge(conn, body)
    if not persist:
        return {
            "ok": True,
            "disposition": "preview",
            "would": report["disposition"],
            "persisted": False,
            "folio_id": None,
            "scrap_id": None,
            "report": _slim(report, True),
        }
    if report["disposition"] == "retry":
        bumped = bump_retry(conn, int(report["retry_folio_id"]))
        return {
            "ok": True,
            "disposition": "retry",
            "would": "retry",
            "persisted": True,
            "folio_id": bumped["folio_id"],
            "scrap_id": None,
            "retry_count": bumped["retry_count"],
            "received_ms": bumped["received_ms"],
            "report": _slim(report, False),
        }
    if report["disposition"] != "folio":
        scrap_id = write_scrap(conn, report, operator_name)
        return {
            "ok": True,
            "disposition": "scrap",
            "would": "scrap",
            "persisted": True,
            "folio_id": None,
            "scrap_id": scrap_id,
            "report": _slim(report, False),
        }
    try:
        folio_id = commit_folio(conn, report, operator_name)
    except FolioRefusedError as exc:
        # 闸门拦截：同一帧整笔改写废帧匣，正式录包册零净增。
        refused = _append_refusal(report, exc)
        scrap_id = write_scrap(conn, refused, operator_name)
        return {
            "ok": True,
            "disposition": "scrap",
            "would": "scrap",
            "persisted": True,
            "folio_id": None,
            "scrap_id": scrap_id,
            "refused_at_gate": exc.reason_code,
            "report": _slim(refused, False),
        }
    return {
        "ok": True,
        "disposition": "folio",
        "would": "folio",
        "persisted": True,
        "folio_id": folio_id,
        "scrap_id": None,
        "report": _slim(report, False),
    }
