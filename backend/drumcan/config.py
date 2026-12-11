"""路径、端口与录包窗口。每次调用都读环境，方便测试换库。"""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PORT = 15311
DEFAULT_DB = "data/drumcan.sqlite"
FIXTURE_NAME = "fleet_seed.json"


def db_path() -> Path:
    raw = os.environ.get("DRUMCAN_DB", DEFAULT_DB)
    path = Path(raw)
    if not path.is_absolute():
        path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def fixture_file() -> Path:
    return ROOT / "fixtures" / FIXTURE_NAME


def frontend_dir() -> Path:
    return ROOT / "frontend"


def retx_window_ms() -> int:
    return int(os.environ.get("DRUMCAN_RETX_MS", "80"))


def load_window_ms() -> int:
    return int(os.environ.get("DRUMCAN_LOAD_WINDOW_MS", "1000"))


def reject_storm_mem_cap_mib() -> int:
    """拒收风暴下允许的 Python 堆增量上限（MiB）。台架标定值，可用环境变量收紧。"""
    return int(os.environ.get("DRUMCAN_STORM_MEM_CAP_MIB", "16"))
