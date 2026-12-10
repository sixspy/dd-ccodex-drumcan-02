"""切口观察的统一外形。武装标记恒为假，突变恒为空。"""

from __future__ import annotations


def report(cut: int, title: str, watch: str, observation: dict) -> dict:
    return {
        "cut": cut,
        "title": title,
        "watch": watch,
        "armed": False,
        "observation": observation,
        "mutation": None,
    }


def apply_armed(snapshot: dict, notes: list[dict]) -> dict:
    """只有武装且带突变的切口才会改写快照。母仓十五处都走不到改写。"""
    changed = dict(snapshot)
    for note in notes:
        if note.get("armed") and isinstance(note.get("mutation"), dict):
            changed.update(note["mutation"])
    return changed
