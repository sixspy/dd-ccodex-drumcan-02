"""SQLite 连接与表结构。录包时钟、册页、册脊、废帧和占用分表存放。"""

from __future__ import annotations

import sqlite3

from drumcan.config import db_path

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS operators (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    pass_hash TEXT NOT NULL,
    pass_salt TEXT NOT NULL,
    display_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    token TEXT PRIMARY KEY,
    operator_id INTEGER NOT NULL,
    created_ms INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS channels (
    name TEXT PRIMARY KEY,
    note TEXT NOT NULL,
    nominal_bitrate INTEGER NOT NULL,
    data_bitrate INTEGER NOT NULL,
    load_threshold_pct REAL NOT NULL,
    clock_hz INTEGER NOT NULL,
    nom_prescaler INTEGER NOT NULL,
    nom_tseg1 INTEGER NOT NULL,
    nom_tseg2 INTEGER NOT NULL,
    nom_sjw INTEGER NOT NULL,
    dat_prescaler INTEGER NOT NULL,
    dat_tseg1 INTEGER NOT NULL,
    dat_tseg2 INTEGER NOT NULL,
    dat_sjw INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS filters (
    id INTEGER PRIMARY KEY,
    channel TEXT NOT NULL,
    id_value INTEGER NOT NULL,
    id_mask INTEGER NOT NULL,
    extended INTEGER NOT NULL,
    label TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ecu_registry (
    id INTEGER PRIMARY KEY,
    channel TEXT NOT NULL,
    ecu_name TEXT NOT NULL,
    arbitration_id INTEGER NOT NULL,
    extended INTEGER NOT NULL,
    tec INTEGER NOT NULL,
    rec INTEGER NOT NULL,
    UNIQUE(channel, arbitration_id, extended)
);

CREATE TABLE IF NOT EXISTS log_folio (
    id INTEGER PRIMARY KEY,
    channel TEXT NOT NULL,
    arbitration_id INTEGER NOT NULL,
    extended INTEGER NOT NULL,
    ecu_name TEXT NOT NULL,
    dlc INTEGER NOT NULL,
    payload_hex TEXT NOT NULL,
    payload_len INTEGER NOT NULL,
    brs INTEGER NOT NULL,
    esi INTEGER NOT NULL,
    remote INTEGER NOT NULL,
    sequence INTEGER NOT NULL,
    crc_hex TEXT NOT NULL,
    stuff_count INTEGER NOT NULL,
    nom_bits INTEGER NOT NULL,
    dat_bits INTEGER NOT NULL,
    nominal_bitrate INTEGER NOT NULL,
    data_bitrate INTEGER NOT NULL,
    clean INTEGER NOT NULL,
    fault_tags TEXT NOT NULL,
    received_ms INTEGER NOT NULL,
    wall_text TEXT NOT NULL,
    retry_count INTEGER NOT NULL,
    idempotency_key TEXT UNIQUE NOT NULL,
    operator_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS folio_stub (
    folio_id INTEGER PRIMARY KEY,
    crc_hex TEXT NOT NULL,
    nom_bits INTEGER NOT NULL,
    dat_bits INTEGER NOT NULL,
    written_ms INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS scrap_bin (
    id INTEGER PRIMARY KEY,
    channel TEXT NOT NULL,
    arbitration_id INTEGER NOT NULL,
    extended INTEGER NOT NULL,
    dlc INTEGER NOT NULL,
    payload_hex TEXT NOT NULL,
    sequence INTEGER NOT NULL,
    reasons TEXT NOT NULL,
    summary TEXT NOT NULL,
    received_ms INTEGER NOT NULL,
    wall_text TEXT NOT NULL,
    operator_name TEXT NOT NULL,
    nom_bits INTEGER NOT NULL,
    dat_bits INTEGER NOT NULL,
    nominal_bitrate INTEGER NOT NULL,
    data_bitrate INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS occupancy (
    id INTEGER PRIMARY KEY,
    channel TEXT NOT NULL,
    nom_bits INTEGER NOT NULL,
    dat_bits INTEGER NOT NULL,
    nominal_bitrate INTEGER NOT NULL,
    data_bitrate INTEGER NOT NULL,
    at_ms INTEGER NOT NULL,
    source TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS seq_cursor (
    channel TEXT PRIMARY KEY,
    last_sequence INTEGER NOT NULL,
    last_ms INTEGER NOT NULL
);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path()), isolation_level=None, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db() -> None:
    conn = connect()
    try:
        conn.executescript(SCHEMA)
    finally:
        conn.close()


def row_dict(row: sqlite3.Row | None) -> dict | None:
    if row is None:
        return None
    return {key: row[key] for key in row.keys()}


def rows_dict(rows: list[sqlite3.Row]) -> list[dict]:
    return [{key: row[key] for key in row.keys()} for row in rows]
