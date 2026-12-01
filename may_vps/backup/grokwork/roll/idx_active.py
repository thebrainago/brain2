# -*- coding: utf-8 -*-
"""idx_active.py - 29/11/2026 (UTC+7), t193u. Nguon tick ES/NQ cho moi reader: feed gateway Fxaurum truoc, Sierra la phuong an du phong.
Hop dong = idx_front.front(root) (CME ES/NQ quy H,M,U,Z, tu chuyen H7 luc 00:00 UTC+7 thu Sau 11/12/2026, cung luat voi idx_alerts).
scid(root): Sierra C:\\SierraChart\\Data\\<SYM>.CME.scid neu dang ghi (<1h); khong thi feed E:\\GrokWork\\feeds\\<SYM>.CME.scid (es_feed/nq_feed.py) neu co du lieu; loi -> Sierra (hanh vi cu).
resolve(path): doi duong dan cau hinh cu (ESZ6/NQZ6 trong Sierra) thanh nguon dang dung; duong dan khac giu nguyen. Cache 20s."""
import os, re, sys, time
SIERRA = r"C:\SierraChart\Data\%s.CME.scid"
FEED = r"C:\GrokWork\feeds\%s.CME.scid"
_FB = {"ES": "ESZ6", "NQ": "NQZ6"}
_c = {}
def front_sym(root):
    try:
        if r"C:\GrokWork\idx_alerts" not in sys.path: sys.path.insert(0, r"C:\GrokWork\idx_alerts")
        import idx_front
        return idx_front.front(root)[1]
    except Exception:
        return _FB[root]
def scid(root="ES", sym=None):
    sym = sym or front_sym(root); k = (root, sym); now = time.time()
    h = _c.get(k)
    if h and now - h[0] < 20: return h[1]
    s = SIERRA % sym; f = FEED % sym; r = f
    try:
        if os.path.exists(f) and os.path.getsize(f) > 56:
            r = f
        elif os.path.exists(s) and now - os.path.getmtime(s) < 3600:
            r = s
        else:
            r = f
    except Exception:
        r = f
    _c[k] = (now, r); return r
def resolve(path):
    try:
        m = re.search(r"[\\/](ES|NQ)[HMUZ]\d\.CME\.scid$", str(path), re.I)
        if m: return scid(m.group(1).upper())
    except Exception: pass
    return path
if __name__ == "__main__": print(scid("ES")); print(scid("NQ"))