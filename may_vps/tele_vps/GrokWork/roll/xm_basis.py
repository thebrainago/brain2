# -*- coding: utf-8 -*-
"""xm_basis.py - XSD-8 28/11/2026 (UTC+7). Basis vang that = gia GC (engine, hop dong active) - XM MT5 GOLD.i# (mid), cung thoi diem.
Nguon CFD: C:\\GrokWork\\idx_alerts\\mt5_quotes.json (idx_mt5_quotes.py ghi, chi doc). Quote cu >60s / lech gio >60s / ngoai khoang hop ly -> (None, None).
Khong bao gio uoc luong. Thay OTL cfd-ohlcv (bi cam theo handoff brain2)."""
import json, datetime as dt
QUOTES = r"C:\GrokWork\idx_alerts\mt5_quotes.json"
ENG = r"C:\GrokWork\engine_state.json"
MAX_AGE = 60
LO, HI = -20.0, 80.0   # GC - CFD hop ly (contango GCG7 ~ +25..35)

def _j(p):
    try:
        with open(p, encoding="utf-8") as f: return json.load(f)
    except Exception: return None

def _pt(s):
    try: return dt.datetime.strptime(str(s)[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S")
    except Exception: return None

def _mt5_quote(max_age=MAX_AGE):
    """-> dict(px, bid, ask, t) hoac None neu cu/khong ket noi."""
    d = _j(QUOTES) or {}; q = (d.get("quotes") or {}).get("XAU") or {}
    t = _pt(q.get("t")); now = dt.datetime.now()
    if not (d.get("connected") and q.get("ok") and q.get("px") and t): return None
    if (now - t).total_seconds() > max_age: return None
    return {"px": float(q["px"]), "bid": q.get("bid"), "ask": q.get("ask"), "t": t, "symbol": q.get("symbol") or "XAUUSDm"}

def gold_quote(max_age=MAX_AGE):
    """28/11 t162: MT5 truoc; MT5 cu/chet -> TradingView OANDA:XAUUSD (streaming). Khong bao gio dung gia GC."""
    q = _mt5_quote(max_age)
    if q is not None:
        return q
    try:
        import sys as _sy
        if r"C:\GrokWork\common" not in _sy.path: _sy.path.insert(0, r"C:\GrokWork\common")
        import cfd_fallback as _cf
        f = _cf.quote("XAU")
        if f and not f.get("delayed"):
            return {"px": float(f["px"]), "bid": f.get("bid"), "ask": f.get("ask"), "t": dt.datetime.now(), "symbol": "TradingView XAUUSD", "fallback": True}
    except Exception:
        pass
    return None

def gold(eng=None, max_age=MAX_AGE):
    """-> (basis, src) hoac (None, None)."""
    try:
        q = gold_quote(max_age)
        if q is None: return (None, None)
        e = _j(ENG) if not eng else eng
        e = e or {}
        gc = e.get("last_price"); tt = _pt(e.get("last_tick_local")); now = dt.datetime.now()
        if gc is None or tt is None or (now - tt).total_seconds() > max_age or abs((q["t"] - tt).total_seconds()) > max_age:
            if eng: return gold(None, max_age)   # eng truyen vao co the cu -> doc lai file
            return (None, None)
        b = round(float(gc) - q["px"], 2)
        if not (LO <= b <= HI): return (None, None)
        return (b, "Exness %s %s" % (q["symbol"], q["t"].strftime("%H:%M:%S")))
    except Exception:
        return (None, None)

if __name__ == "__main__":
    print(gold(), gold_quote())
