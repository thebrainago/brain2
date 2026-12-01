# -*- coding: utf-8 -*-
r"""Helper: informational macro line for pre-session / '1' report text.
LOG-ONLY. Never changes a score, plan, or would_send. Returns '' if MACRO_OFF
exists, if latest.json is missing, or on any error.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

HERE = Path(r"C:\GrokWork\macro_filter")
OFF = HERE / "MACRO_OFF"
POINTER = HERE / "out_dir.txt"
CANDIDATES = [
    Path(r"C:\GrokWork\data\macro_filter"),
    Path(r"C:\GrokWork_spill\macro_filter"),
]


def _out_dir() -> Path | None:
    try:
        if POINTER.exists():
            p = Path(POINTER.read_text(encoding="utf-8").strip())
            if (p / "latest.json").exists():
                return p
    except Exception:
        pass
    for p in CANDIDATES:
        if (p / "latest.json").exists():
            return p
    return None


def load_latest():
    d = _out_dir()
    if d is None:
        return None
    try:
        with open(d / "latest.json", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def line(asset: str = "BOTH") -> str:
    """asset: XAU / SPX / BOTH. Empty string when hidden or unavailable."""
    if os.path.exists(OFF):
        return ""
    rec = load_latest()
    if not rec:
        return ""
    a = (asset or "BOTH").upper()
    if a in ("XAU", "GOLD", "GC"):
        return rec.get("info_line_xau") or ""
    if a in ("SPX", "ES", "US500"):
        return rec.get("info_line_spx") or ""
    return rec.get("info_line") or ""
