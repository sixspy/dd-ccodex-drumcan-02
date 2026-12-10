"""十五处切口。判定路径每次都会逐个调用，未武装则原样返回。"""

from __future__ import annotations

from . import cut_01_dlc_lie
from . import cut_02_brs_flip
from . import cut_03_esi_folio
from . import cut_04_filter_leak
from . import cut_05_stuff_break
from . import cut_06_ext_unreg
from . import cut_07_dual_ecu
from . import cut_08_data_short
from . import cut_09_seq_wrap
from . import cut_10_remote_pose
from . import cut_11_retx_cover
from . import cut_12_dual_channel
from . import cut_13_half_folio
from . import cut_14_load_fake_green
from . import cut_15_scrap_mix
from .witness import apply_armed

ALL_CUTS = (
    cut_01_dlc_lie,
    cut_02_brs_flip,
    cut_03_esi_folio,
    cut_04_filter_leak,
    cut_05_stuff_break,
    cut_06_ext_unreg,
    cut_07_dual_ecu,
    cut_08_data_short,
    cut_09_seq_wrap,
    cut_10_remote_pose,
    cut_11_retx_cover,
    cut_12_dual_channel,
    cut_13_half_folio,
    cut_14_load_fake_green,
    cut_15_scrap_mix,
)


def run_cuts(snapshot: dict | None) -> list[dict]:
    base = snapshot or {}
    return [mod.inspect(base) for mod in ALL_CUTS]


def watch(snapshot: dict | None) -> dict:
    notes = run_cuts(snapshot)
    mutated = apply_armed(dict(snapshot or {}), notes)
    armed = sum(1 for note in notes if note.get("armed"))
    return {
        "notes": notes,
        "armed_cuts": armed,
        "cut_mutated": mutated != dict(snapshot or {}),
    }
