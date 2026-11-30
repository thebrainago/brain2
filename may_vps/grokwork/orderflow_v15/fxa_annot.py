# -*- coding: utf-8 -*-
"""Log-only FXAURUM flow annotations for orderflow_v15 (no Telegram, no push)."""
from __future__ import annotations
import json, time
from pathlib import Path

FLOW = Path(r"C:\GrokWork\data\fxa_flow\recent.json")
# near-price tolerance in POINTS
TOL = {"GC": 2.0, "ES": 2.0, "NQ": 8.0}
LOOKBACK_SEC = 15 * 60
_CACHE = {"mtime": None, "data": None}

def _load():
    try:
        st = FLOW.stat()
    except OSError:
        return None
    if _CACHE["mtime"] == st.st_mtime and _CACHE["data"] is not None:
        return _CACHE["data"]
    try:
        data = json.loads(FLOW.read_text(encoding="utf-8"))
    except Exception:
        return _CACHE["data"]
    _CACHE["mtime"] = st.st_mtime
    _CACHE["data"] = data
    return data

def _px_cands(D, e):
    out = []
    try:
        e = float(e)
    except Exception:
        return out
    out.append(e)
    try:
        T = float(getattr(D, "T", 1) or 1)
        if T and T != 1:
            out.append(e / T)
    except Exception:
        pass
    return out

def flags_near(sym, g, D, lookback_sec=LOOKBACK_SEC):
    """Return list of fxa_* flags if a flow event is near the signal price in the last N minutes.

    Lookback is relative to the signal time (g['us'] unix-sec if present) else now.
    """
    data = _load()
    if not data:
        return []
    evs = data.get("events") or []
    if not evs:
        return []
    short = str(sym or "").upper()[:2]
    if short not in TOL:
        for k in ("GC", "ES", "NQ"):
            if str(sym).upper().startswith(k):
                short = k
                break
    if short not in TOL:
        return []
    cands = _px_cands(D, g.get("entry"))
    if not cands:
        return []
    tol = TOL[short]
    t_sig = None
    for key in ("us", "t", "entry_us"):
        if g.get(key):
            try:
                t_sig = int(g[key])
                if t_sig > 10_000_000_000:  # ms
                    t_sig = t_sig // 1000
                break
            except Exception:
                pass
    now = int(time.time())
    if not t_sig:
        t_sig = now
    windows = [((t_sig - lookback_sec) * 1000, (t_sig + 30) * 1000)]
    # Open/session signals also accumulate flow of the last N minutes (from now).
    if now - t_sig <= 6 * 3600:
        windows.append(((now - lookback_sec) * 1000, (now + 30) * 1000))
    found = set()
    for ev in evs:
        if ev.get("sym") != short:
            continue
        tt = ev.get("t") or 0
        if not any(a <= tt <= b for a, b in windows):
            continue
        lo = ev.get("lo") if ev.get("lo") is not None else ev.get("price")
        hi = ev.get("hi") if ev.get("hi") is not None else ev.get("price")
        try:
            lo, hi = float(lo), float(hi)
        except Exception:
            continue
        if not any(not (hi < px - tol or lo > px + tol) for px in cands):
            continue
        typ = ev.get("typ")
        if typ == "iceberg":
            found.add("fxa_iceberg_near")
        elif typ == "liquidity":
            oc = str(ev.get("outcome") or "").lower()
            if oc == "pulled":
                found.add("fxa_liq_pull")
            elif oc == "executed":
                found.add("fxa_liq_exec")
            else:
                found.add("fxa_liq_near")
        elif typ == "sweeps":
            found.add("fxa_sweep_near")
        elif typ == "absorption":
            found.add("fxa_abs_near")
        elif typ == "stops":
            found.add("fxa_stops_near")
    return sorted(found)
