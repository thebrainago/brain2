# LIVE copy of research rlib.py (18/11/2026) for research_signals.py; only change: tail read via _read_tail.
# Research lib 18/11/2026 (UTC+7). Read-only on Sierra .scid (shared read). No orders, no network, no data export.
import os, sys, math, csv, ctypes, datetime as dt, statistics as st
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from zoneinfo import ZoneInfo
try:
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)  # BELOW_NORMAL
except Exception:
    pass
EPOCH = dt.datetime(1899, 12, 30); UTC = dt.timezone.utc
CHI = ZoneInfo("America/Chicago"); LON = ZoneInfo("Europe/London"); NYZ = ZoneInfo("America/New_York")
MIN = 60_000_000
DATA = r"C:\GrokWork\feeds"
# risk params in points (same as live/staging); thresholds from live configs
try:   # XSD-3 24/11: hop dong GC dang hoat dong (C:\GrokWork\roll\gc_active.json); loi -> GCZ6 nhu cu
    import sys as _sys_ga; _sys_ga.path.insert(0, r"C:\GrokWork\roll"); import gc_active as _GA
except Exception:
    _GA = None
try: import idx_active as _IDXA
except Exception: _IDXA = None
SY = {"GC": dict(scid=(_GA.scid() if _GA else DATA + r"\GCZ6.COMEX.scid"), div=10, tick=0.1, cost=2, buf=1.0, minr=3.0, maxr=15.0, imb=10, big=20, split="2026-09-24", tick_from="2026-11-16 13:35:48"),
      "ES": dict(scid=(__import__("es_active").scid() if _GA else DATA + r"\ESZ6.CME.scid"),   # XSD-8: ES gateway feed khi Sierra ES chet
      div=100, tick=0.25, cost=1, buf=1.5, minr=5.0, maxr=24.0, imb=60, big=100, split="2026-10-01"),
      "NQ": dict(scid=(__import__("nq_active").scid() if _GA else DATA + r"\NQZ6.CME.scid"), div=100, tick=0.25, cost=1, buf=10.0, minr=30.0, maxr=150.0, imb=16, big=50, split="2026-11-17")}
DT = np.dtype([("t", "<i8"), ("o", "<f4"), ("h", "<f4"), ("l", "<f4"), ("c", "<f4"), ("nt", "<u4"), ("v", "<u4"), ("bv", "<u4"), ("av", "<u4")])

def to_us(s): return int((dt.datetime.fromisoformat(s) - dt.timedelta(hours=7) - EPOCH).total_seconds() * 1e6)
def us_of(x): return int((x.astimezone(UTC).replace(tzinfo=None) - EPOCH).total_seconds() * 1e6)
def loc(us): return EPOCH + dt.timedelta(microseconds=int(us)) + dt.timedelta(hours=7)
def fl(us): return loc(us).strftime("%Y-%m-%d %H:%M:%S")
def window(us):
    h = loc(us).hour
    return "ASIA06-14" if 6 <= h < 14 else ("LDN14-20" if 14 <= h < 20 else ("NY20-24" if h >= 20 else "NIGHT00-06"))
def tdkey(hk):
    c = (EPOCH + dt.timedelta(hours=int(hk))).replace(tzinfo=UTC).astimezone(CHI)
    d = c.date() + dt.timedelta(days=1) if c.hour >= 17 else c.date()
    if d.weekday() == 5: d += dt.timedelta(days=2)
    elif d.weekday() == 6: d += dt.timedelta(days=1)
    return d.toordinal()
_cc = {}
def close_us(us):  # next 15:55 CT strictly after us
    k = int(us // (3600 * 1_000_000)); v = _cc.get(k)
    if v is None:
        c = (EPOCH + dt.timedelta(microseconds=k * 3600 * 1_000_000)).replace(tzinfo=UTC).astimezone(CHI)
        x = c.replace(hour=15, minute=55, second=0, microsecond=0)
        v = _cc[k] = (us_of(x), us_of(x + dt.timedelta(days=1)))
    return v[0] if v[0] > us else v[1]

def value_area(arr, pct=0.70):  # arr: volume by tick offset; returns poc, vah, val offsets (engine algorithm)
    nz = np.nonzero(arr)[0]
    if len(nz) == 0: return None, None, None
    kmin, kmax = int(nz[0]), int(nz[-1]); total = arr.sum(); poc = int(np.argmax(arr))
    lo = hi = poc; acc = arr[poc]; g = lambda i: arr[i] if 0 <= i < len(arr) else 0
    while acc < total * pct and (lo > kmin or hi < kmax):
        up = g(hi + 1) + g(hi + 2) if hi < kmax else -1
        dn = g(lo - 1) + g(lo - 2) if lo > kmin else -1
        if up >= dn: acc += g(hi + 1) + g(hi + 2); hi = min(hi + 2, kmax)
        else: acc += g(lo - 1) + g(lo - 2); lo = max(lo - 2, kmin)
    return poc, hi, lo


def _read_tail(path, t0):
    """Shared-read the .scid from the first record with t >= t0 (binary search by seek; no memmap, no lock)."""
    rs = DT.itemsize
    with open(path, "rb") as f:
        f.seek(0, 2); n = (f.tell() - 56) // rs
        def t_at(i):
            f.seek(56 + i * rs); return int(np.frombuffer(f.read(8), "<i8")[0])
        lo, hi = 0, n
        while lo < hi:
            mid = (lo + hi) // 2
            if t_at(mid) < t0: lo = mid + 1
            else: hi = mid
        f.seek(56 + lo * rs)
        return np.fromfile(f, dtype=DT, count=n - lo)

class Data:
    def __init__(s, sym, start="2026-05-14", end=None, path=None):
        p = SY[sym]; s.sym = sym; s.p = p
        a = _read_tail((_IDXA.resolve(path or p["scid"]) if _IDXA else (path or p["scid"])), to_us(start))
        m = (a["c"] > 0) & (a["v"] > 0) & (a["t"] >= to_us(start))
        if end: m &= a["t"] < to_us(end)
        a = a[m]
        s.t = a["t"].astype(np.int64); k = p["div"] * p["tick"]
        s.c = np.rint(a["c"] / k).astype(np.int64)
        rt = (a["o"] == 0) | (a["o"] < -1e30)          # realtime tick record: h=ask, l=bid -> use close only
        tickrec = rt | (a["nt"] <= 1)                    # single trade (tick) vs 1-second aggregate
        h = np.rint(a["h"] / k).astype(np.int64); l = np.rint(a["l"] / k).astype(np.int64)
        s.h = np.where(rt | (a["h"] <= 0), s.c, np.maximum(h, s.c)); s.l = np.where(rt | (a["l"] <= 0), s.c, np.minimum(l, s.c))
        s.v = a["v"].astype(np.int64); s.bv = a["bv"].astype(np.int64); s.av = a["av"].astype(np.int64); s.tickrec = tickrec
        s.T = 1.0 / p["tick"]  # ticks per point
        s.buf = round(p["buf"] * s.T); s.minr = round(p["minr"] * s.T); s.maxr = round(p["maxr"] * s.T); s.cost = p["cost"]
        hk = s.t // 3_600_000_000; uk, inv = np.unique(hk, return_inverse=True)
        s.td = np.array([tdkey(x) for x in uk], dtype=np.int64)[inv]
        s.dst = np.r_[0, np.nonzero(np.diff(s.td))[0] + 1]; s.den = np.r_[s.dst[1:], len(s.t)]
        s.gid = np.cumsum(np.r_[0, (np.diff(s.td) != 0).astype(np.int64)])
        def cum(x):
            cx = np.cumsum(x); return cx - np.r_[0, cx][s.dst][s.gid]
        base = s.c[s.dst][s.gid].astype(np.float64); rel = s.c - base
        cv = cum(s.v).astype(np.float64); pv = cum(s.v * rel); pv2 = cum(s.v * rel * rel)
        mu = pv / np.maximum(cv, 1); s.vwap = base + mu; s.sd = np.sqrt(np.maximum(pv2 / np.maximum(cv, 1) - mu * mu, 0))
        s.cvd = cum(s.av - s.bv)
        s.days = []
        for k_, (a0, a1) in enumerate(zip(s.dst, s.den)):
            c = s.c[a0:a1]; mn = int(c.min())
            arr = np.bincount(c - mn, weights=s.v[a0:a1]).astype(np.float64)
            poc, vah, val = value_area(arr)
            s.days.append(dict(td=int(s.td[a0]), a0=int(a0), a1=int(a1), hi=int(s.h[a0:a1].max()), lo=int(s.l[a0:a1].min()),
                               poc=poc + mn, vah=vah + mn, val=val + mn, vol=int(s.v[a0:a1].sum()), lo_c=mn, hi_c=int(c.max())))
        p90 = float(np.percentile([d["vol"] for d in s.days], 90))
        for d in s.days: d["valid"] = d["vol"] >= 0.25 * p90  # dense days only (GC liquid from 29/07; ES 14-23/09 + 16-17/11)
        s._ib = {}
    def pd(s, k):  # prior day only if both days are dense and contiguous (<=4 calendar days apart)
        if k <= 0: return None
        a, b = s.days[k - 1], s.days[k]
        return a if (a["valid"] and b["valid"] and b["td"] - a["td"] <= 4) else None
    def date(s, k): return dt.date.fromordinal(s.days[k]["td"])
    def open_us(s, k, name):
        d = s.date(k)
        if name == "london": x = dt.datetime(d.year, d.month, d.day, 8, 0, tzinfo=LON)
        else: x = dt.datetime(d.year, d.month, d.day, 9, 30, tzinfo=NYZ)
        return us_of(x)
    def ib(s, k, name, L):
        key = (k, name, L)
        if key in s._ib: return s._ib[key]
        t0 = s.open_us(k, name); t1 = t0 + L * MIN
        a = int(np.searchsorted(s.t, t0)); b = int(np.searchsorted(s.t, t1))
        d = s.days[k]
        r = None
        if b - a > 10 and d["a0"] <= a and b <= d["a1"]:
            r = dict(h=int(s.h[a:b].max()), l=int(s.l[a:b].min()), t0=t0, t1=t1, cvd=int(s.cvd[b - 1]), a=a, b=b, open=int(s.c[a]))
        s._ib[key] = r; return r
    def naked(s, k, nback=5):  # prior POCs not traded in later days before day k
        out = []
        for j in range(max(0, k - nback), k):
            P = s.days[j]["poc"]
            if not any(s.days[m]["lo_c"] <= P <= s.days[m]["hi_c"] for m in range(j + 1, k)): out.append((j, P))
        return out
    def ia(s, us): return int(np.searchsorted(s.t, us, "left"))
    def swing(s, us, sg, mins):
        a = s.ia(us - mins * MIN); b = s.ia(us + 1)
        if b <= a: return None
        return int(s.l[a:b].min()) if sg == 1 else int(s.h[a:b].max())

    def bars(s, S, imb=None, ratio=3.0, ns=3):
        imb = imb or s.p["imb"]
        bid = s.t // (S * 1_000_000)
        st_ = np.r_[0, np.nonzero((np.diff(bid) != 0) | (np.diff(s.td) != 0))[0] + 1]; en = np.r_[st_[1:], len(s.t)]
        B = dict(S=S, i0=st_, i1=en, t0=bid[st_] * S * 1_000_000, tend=s.t[en - 1], o=s.c[st_], c=s.c[en - 1],
                 h=np.maximum.reduceat(s.h, st_), l=np.minimum.reduceat(s.l, st_), v=np.add.reduceat(s.v, st_),
                 d=np.add.reduceat(s.av - s.bv, st_), dk=s.gid[st_], cvd=s.cvd[en - 1], vw=s.vwap[en - 1], n=len(st_))
        nb = len(st_)
        bidx = np.repeat(np.arange(nb), en - st_)
        # footprint stacked imbalance (engine rule: ask[p] >= R*bid[p-1] & ask>=MV; 3 consecutive)
        mn = int(s.c.min()); W = int(s.c.max()) - mn + 5
        key = bidx.astype(np.int64) * W + (s.c - mn)
        uk, inv = np.unique(key, return_inverse=True)
        cb = np.bincount(inv, weights=s.bv).astype(np.int64); ca = np.bincount(inv, weights=s.av).astype(np.int64)
        def lookup(keys, vals):
            j = np.searchsorted(uk, keys); j2 = np.minimum(j, len(uk) - 1)
            return np.where(uk[j2] == keys, vals[j2], 0)
        bid_below = lookup(uk - 1, cb); ask_above = lookup(uk + 1, ca)
        fb = (ca >= imb) & (ca >= ratio * bid_below); fs = (cb >= imb) & (cb >= ratio * ask_above)
        cbar = uk // W; cpx = uk % W + mn
        for nm, f in (("B", fb), ("S", fs)):
            ln = np.zeros(nb, np.int64); px = np.zeros(nb, np.int64)
            k_ = uk[f]; bb = cbar[f]; pp = cpx[f]
            if len(k_):
                brk = np.r_[True, np.diff(k_) != 1]; rid = np.cumsum(brk) - 1
                rl = np.bincount(rid); rs = np.nonzero(brk)[0]; re_ = np.r_[rs[1:], len(k_)] - 1
                good = rl >= ns
                for r in np.nonzero(good)[0]:
                    b_ = bb[rs[r]]
                    if rl[r] > ln[b_]:
                        ln[b_] = rl[r]; px[b_] = pp[rs[r]] if nm == "B" else pp[re_[r]]
            B["imb" + nm] = ln; B["imb" + nm + "px"] = px
        # big trades (true tick records only): same ms + same aggressor side
        side = np.where((s.av > 0) & (s.bv == 0), 1, np.where((s.bv > 0) & (s.av == 0), -1, 0))
        side = np.where(s.tickrec, side, 0)
        ms = s.t // 1000
        chg = np.r_[True, (np.diff(ms) != 0) | (np.diff(side) != 0)]
        g = np.cumsum(chg) - 1; gs = np.nonzero(chg)[0]
        gv = np.bincount(g, weights=s.v).astype(np.int64); gside = side[gs]; gpx = np.bincount(g, weights=s.v * s.c) / np.maximum(gv, 1)
        gbar = bidx[gs]
        for nm, sg in (("B", 1), ("S", -1)):
            mv = np.zeros(nb, np.int64); mp = np.zeros(nb, np.int64)
            sel = np.nonzero((gside == sg) & (gv >= s.p["big"]))[0]
            for q in sel:
                b_ = gbar[q]
                if gv[q] > mv[b_]: mv[b_] = gv[q]; mp[b_] = int(round(gpx[q]))
            B["big" + nm] = mv; B["big" + nm + "px"] = mp
        B["tick"] = np.logical_and.reduceat(s.tickrec, st_)
        cs = np.r_[0, np.cumsum(B["v"])]; idx = np.arange(nb)
        B["avg20"] = np.where(idx >= 20, (cs[idx] - cs[np.maximum(idx - 20, 0)]) / 20.0, np.nan)
        dhb = np.full(nb, -1, np.int64); dlb = np.full(nb, -1, np.int64)
        first = np.r_[True, np.diff(B["dk"]) != 0]
        for i in range(nb):
            if first[i]: hh = B["h"][i]; ll = B["l"][i]
            else:
                dhb[i] = hh; dlb[i] = ll; hh = max(hh, B["h"][i]); ll = min(ll, B["l"][i])
        B["dhb"] = dhb; B["dlb"] = dlb; B["first"] = first
        return B

def first_true(m):
    if m.size == 0: return None
    k = int(np.argmax(m)); return k if m[k] else None

def sim(D, a, us, sg, entry, risk, rr=2.0, tstop=120, tp_px=None):
    """a: first record index of the path. returns dict or None. ticks."""
    end = min(us + tstop * MIN, close_us(us)); b = int(np.searchsorted(D.t, end, "right"))
    if b <= a: return None
    hi, lo, c, t = D.h[a:b], D.l[a:b], D.c[a:b], D.t[a:b]
    fav = (hi - entry) if sg == 1 else (entry - lo); adv = (entry - lo) if sg == 1 else (hi - entry)
    tpd = int(round(rr * risk)) if tp_px is None else sg * (tp_px - entry)
    ksl = first_true(adv >= risk); ktp = first_true(fav >= tpd + 1)
    if ksl is not None and (ktp is None or ksl <= ktp): ke, pnl, why = ksl, -risk, "SL"
    elif ktp is not None: ke, pnl, why = ktp, tpd, "TP"
    else: ke = len(c) - 1; pnl, why = int(sg * (c[ke] - entry)), "TIME"
    pnl -= 2 * D.cost
    return dict(pnl=pnl, R=pnl / risk, exit=why, exit_us=int(t[ke]), tp=entry + sg * tpd, mfeR=float(fav[:ke + 1].max()) / risk, maeR=float(adv[:ke + 1].max()) / risk)

class Runner:
    """signals -> trades with one open position per (setup, variant) and no entries in last 15' before CME close."""
    def __init__(s, D): s.D = D; s.trades = []
    def run(s, setup, variant, sigs, rr=2.0, tstop=120, extra=None):
        D = s.D; busy = -1; out = []
        for g in sorted(sigs, key=lambda x: x["us"]):
            us = g["us"]
            if not D.days[int(D.gid[min(g["a"], len(D.t) - 1)])]["valid"]: continue
            if us < busy or close_us(us) - us < 15 * MIN: continue
            risk = g["risk"]
            if risk < D.minr: risk = D.minr
            if risk > D.maxr:
                if g.get("clamp"): risk = D.maxr
                else: continue
            tp_px = g.get("tp_px")
            if tp_px is not None and g["sg"] * (tp_px - g["entry"]) < risk: continue
            r = sim(D, g["a"], us, g["sg"], g["entry"], risk, rr, g.get("tstop", tstop), tp_px)
            if r is None: continue
            busy = r["exit_us"]
            T = 1.0 / D.T
            row = dict(sym=D.sym, setup=setup, variant=variant, dir="long" if g["sg"] == 1 else "short", entry_time=fl(us), us=us,
                       td=dt.date.fromordinal(int(D.td[min(g["a"], len(D.t) - 1)])).isoformat(), window=window(us),
                       data="tick" if us >= to_us(D.p.get("tick_from", "2000-01-01")) else "1s", entry=round(g["entry"] * T, 2),
                       sl=round((g["entry"] - g["sg"] * risk) * T, 2), tp=round(r["tp"] * T, 2), risk_pts=round(risk * T, 2),
                       pnl_pts=round(r["pnl"] * T, 2), R=round(r["R"], 3), exit=r["exit"], exit_time=fl(r["exit_us"]),
                       hold_min=round((r["exit_us"] - us) / MIN, 1), maeR=round(r["maeR"], 2), mfeR=round(r["mfeR"], 2), info=g.get("info", ""))
            if extra: row.update(extra)
            out.append(row)
        s.trades += out
        return out

def stats(rows):
    rows = sorted(rows, key=lambda r: r["us"])
    if not rows: return dict(n=0, win=None, avgR=None, seR=None, sumR=0, ddR=None)
    R = [r["R"] for r in rows]; eq = pk = dd = 0.0
    for x in R: eq += x; pk = max(pk, eq); dd = max(dd, pk - eq)
    return dict(n=len(R), win=round(100 * sum(1 for x in R if x > 0) / len(R), 1), avgR=round(st.mean(R), 3),
                seR=round(st.stdev(R) / math.sqrt(len(R)), 3) if len(R) > 1 else None, sumR=round(sum(R), 1), ddR=round(dd, 1))

def summarize(rows, split, keys=("sym", "setup", "variant")):
    groups = {}
    for r in rows: groups.setdefault(tuple(r[k] for k in keys), []).append(r)
    out = []
    for gk, rs in sorted(groups.items()):
        for wnd in ("ALL", "ASIA06-14", "LDN14-20", "NY20-24", "NIGHT00-06"):
            sub = rs if wnd == "ALL" else [r for r in rs if r["window"] == wnd]
            if not sub: continue
            a = stats(sub); h1 = stats([r for r in sub if r["td"] < split]); h2 = stats([r for r in sub if r["td"] >= split])
            row = dict(zip(keys, gk)); row.update(window=wnd, **a, h1_n=h1["n"], h1_avgR=h1["avgR"], h2_n=h2["n"], h2_avgR=h2["avgR"])
            out.append(row)
    return out

def write_csv(path, rows):
    if not rows:
        open(path, "w").close(); return
    ks = []
    for r in rows:
        for k in r:
            if k not in ks: ks.append(k)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ks); w.writeheader(); w.writerows(rows)

