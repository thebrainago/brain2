# -*- coding: utf-8 -*-
"""GC active-contract helper (24/11/2026, XSD-3). Mọi reader vàng gọi module này lúc khởi động.
State: C:\\GrokWork\\roll\\gc_active.json (gc_roll.py ghi). Thiếu/hỏng state -> mặc định GCZ6 (hành vi cũ).
scid(): ưu tiên file Sierra C:\\SierraChart\\Data\\<SYM>.COMEX.scid nếu đang được ghi (<180s), nếu không dùng feed tự ghi
C:\\GrokWork\\feeds\\<SYM>.COMEX.scid (gc_feed.py, từ gateway Fxaurum, cùng định dạng scid, giá x10)."""
import os, json, glob, time
STATE = r"C:\GrokWork\roll\gc_active.json"
SIERRA_DIR = r"C:\SierraChart\Data"
FEED_DIR = r"C:\GrokWork\feeds"
DEFAULT = "GCZ6"

def state():
    try:
        with open(STATE, encoding="utf-8") as f: d = json.load(f)
        if isinstance(d, dict) and str(d.get("active", "")).startswith("GC"): return d
    except Exception: pass
    return {"active": DEFAULT}

def symbol():
    return state()["active"]

def sierra_file(sym=None):
    return os.path.join(SIERRA_DIR, "%s.COMEX.scid" % (sym or symbol()))

def feed_file(sym=None):
    return os.path.join(FEED_DIR, "%s.COMEX.scid" % (sym or symbol()))

def _age(p):
    try: return time.time() - os.path.getmtime(p)
    except Exception: return 1e9

def scid(sym=None):
    st = state(); sym = sym or st["active"]; s = sierra_file(sym); f = feed_file(sym)
    if sym == st.get("active") and st.get("scid") and os.path.exists(st["scid"]): return st["scid"]
    if os.path.exists(s) and _age(s) < 180: return s
    return f if os.path.exists(f) else (s if os.path.exists(s) else f)

def sierra_live_file():
    """File GC Sierra đang ghi gần nhất (để fxa_lib.sierra_kicked theo dõi kết nối Sierra, không phụ thuộc tháng)."""
    c = glob.glob(os.path.join(SIERRA_DIR, "GC*.COMEX.scid"))
    return max(c, key=os.path.getmtime) if c else sierra_file(DEFAULT)

def hist_dir(sym=None):
    return os.path.join(r"C:\GrokWork\data\fxa_hist", sym or symbol())

def symbol_dot(sym=None):
    return "%s.COMEX" % (sym or symbol())
