# -*- coding: utf-8 -*-
"""VPS storage: only C:\\GrokWork, floor 1.0 GB."""
from __future__ import annotations
import shutil
from pathlib import Path

ROOTS = [
    (Path(r"C:\GrokWork"), 1.0),
]

def free_gb(p: Path) -> float:
    try:
        return shutil.disk_usage(p.anchor).free / 1024**3
    except OSError:
        return -1.0

def pick_root(sub: str = "", need_gb: float = 0.5) -> Path:
    for base, floor in ROOTS:
        if free_gb(base) - need_gb >= floor:
            p = base / sub if sub else base
            p.mkdir(parents=True, exist_ok=True)
            return p
    raise OSError("storage_root: C:\\GrokWork below 1 GB floor")

if __name__ == "__main__":
    for base, floor in ROOTS:
        print(base, "free=%.2fGB floor=%.0fGB" % (free_gb(base), floor))
    print("pick ->", pick_root("", 0))
