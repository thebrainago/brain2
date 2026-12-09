# -*- coding: utf-8 -*-
"""gc_bars.py (VPS 08/12/2026): nen M1/M5 vang GC (gia futures, co delta mua-ban) gop LOCAL tu file tick Sierra-format
C:\\GrokWork\\feeds\\GC*.COMEX.scid do gc_feed.py ghi san. CHI DOC file local: KHONG goi API Rithmic/Fxaurum, khong them tan suat quet.
Record 40 byte: int64 us-since-1899-12-30 (UTC) | open | high(ask) | low(bid) | close | n_trades | total_vol | bid_vol | ask_vol ; gia = int/10.
  ask_vol>0 -> lenh mua chu dong (buy), bid_vol>0 -> ban chu dong (sell).  delta = buy - sell.
Dung: import gc_bars as G; G.bars(60, since_epoch) -> list dict(t,o,h,l,c,v,buy,sell,delta,n); G.delta_since(t0, t1); G.fresh()
CLI : python gc_bars.py [m1|m5] [so_nen]   (in ra, khong ghi file)"""
import os, glob, time, struct, sys

FEEDS = os.environ.get("GC_FEEDS", r"C:\GrokWork\feeds")
_REC = 40
_HDR = 56
_EPOCH_OFF = 2209161600          # 1899-12-30 -> 1970-01-01 (giay)
_MAXREAD = 3 * 1024 * 1024        # toi da doc 3 MB cuoi file (~ 75k tick ~ 8h+)
_C = {"key": None, "t": 0.0, "recs": None}


def scid_path():
    p = os.environ.get("GC_SCID")
    if p:
        return p
    fs = glob.glob(os.path.join(FEEDS, "GC*.COMEX.scid"))
    return max(fs, key=os.path.getmtime) if fs else None


def _read_tail(path, nbytes):
    sz = os.path.getsize(path)
    n = max(0, (sz - _HDR) // _REC)
    take = min(n, nbytes // _REC)
    if take <= 0:
        return b"", 0
    with open(path, "rb") as f:
        f.seek(_HDR + (n - take) * _REC)
        return f.read(take * _REC), take


def ticks(max_bytes=_MAXREAD):
    """-> list (unix_sec, price, buy_vol, sell_vol) theo thu tu thoi gian. Cache 5s."""
    p = scid_path()
    if not p:
        return []
    try:
        key = (p, os.path.getsize(p), int(os.path.getmtime(p)))
    except OSError:
        return []
    if _C["key"] == key and time.time() - _C["t"] < 5 and _C["recs"] is not None:
        return _C["recs"]
    buf, n = _read_tail(p, max_bytes)
    out = []
    for i in range(n):
        dtu, o, h, l, c, nt, v, bv, av = struct.unpack_from("<q4f4I", buf, i * _REC)
        px = c / 10.0
        if not (300.0 < px < 30000.0):
            continue
        out.append(((dtu // 1000000) - _EPOCH_OFF, px, av, bv))
    _C.update(key=key, t=time.time(), recs=out)
    return out


def last_tick_age():
    r = ticks()
    return None if not r else time.time() - r[-1][0]


def fresh(max_age=120):
    a = last_tick_age()
    return a is not None and a <= max_age


def bars(tf=60, since_epoch=None, until_epoch=None):
    """Nen tf giay (60=M1, 300=M5). until_epoch: chi lay tick < until_epoch."""
    out = []
    cur = None
    for t, px, buy, sell in ticks():
        if since_epoch is not None and t < since_epoch:
            continue
        if until_epoch is not None and t >= until_epoch:
            break
        k = t // tf * tf
        if cur is None or cur["t"] != k:
            cur = dict(t=k, o=px, h=px, l=px, c=px, v=0, buy=0, sell=0, delta=0, n=0)
            out.append(cur)
        cur["h"] = max(cur["h"], px); cur["l"] = min(cur["l"], px); cur["c"] = px
        cur["buy"] += buy; cur["sell"] += sell; cur["v"] += buy + sell; cur["n"] += 1
        cur["delta"] = cur["buy"] - cur["sell"]
    return out


def delta_since(t0, t1=None):
    """Tong delta (buy-sell) cac tick trong [t0, t1). None neu feed GC khong co du lieu / cu qua 120s."""
    if not fresh():
        return None
    r = ticks()
    if not r or r[0][0] > t0 + 60:       # file doc khong du xa
        return None
    d = 0
    for t, px, buy, sell in r:
        if t < t0:
            continue
        if t1 is not None and t >= t1:
            break
        d += buy - sell
    return d


if __name__ == "__main__":
    tf = 300 if (len(sys.argv) > 1 and sys.argv[1].lower() == "m5") else 60
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    print("scid:", scid_path(), "tick_age_s:", last_tick_age())
    for b in bars(tf)[-n:]:
        print(time.strftime("%m-%d %H:%M", time.gmtime(b["t"] + 7 * 3600)), "o%.1f h%.1f l%.1f c%.1f v%d buy%d sell%d delta%+d n%d" % (b["o"], b["h"], b["l"], b["c"], b["v"], b["buy"], b["sell"], b["delta"], b["n"]))
