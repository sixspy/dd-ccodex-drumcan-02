"""统计鼓罐业务源码。不含测试、说明、容器文件和第三方 Vue 脚本。"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUFFIXES = {".py", ".js", ".html", ".css", ".vue"}
SKIP = {"__pycache__", ".venv", "node_modules", ".git"}


def interesting(path: Path) -> bool:
    if not path.is_file():
        return False
    if path.suffix.lower() not in SUFFIXES:
        return False
    if "vue.global" in path.name:
        return False
    return not any(part in SKIP for part in path.parts)


def count() -> int:
    total = 0
    for base in (ROOT / "backend", ROOT / "frontend"):
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not interesting(path):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            total += sum(1 for line in text.splitlines() if line.strip())
    return total


if __name__ == "__main__":
    lines = count()
    print(lines)
    if lines < 3000:
        raise SystemExit(f"业务行数 {lines} 低于 3000")
