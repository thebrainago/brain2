# -*- coding: utf-8 -*-
"""One-line hook for per-asset Telegram routing.
If C:\\GrokWork\\common\\tg_route.py exists, send(symbol, text) with
symbol keys US500 / NAS100. Otherwise keep the current (no-send / dry-run) path.
This file never writes gold outboxes and never imports gold modules.
"""
import os, sys

COMMON = r"C:\GrokWork\common"

def send(symbol, text, kind="alert"):
    """-> (ok: bool, via: str). symbol is the CFD name, e.g. US500 / NAS100."""
    route = os.path.join(COMMON, "tg_route.py")
    if not os.path.exists(route):
        return False, "hook: no C:\\GrokWork\\common\\tg_route.py, current send path unused"
    if COMMON not in sys.path:
        sys.path.insert(0, COMMON)
    import tg_route
    return tg_route.send(symbol, text, kind=kind)
