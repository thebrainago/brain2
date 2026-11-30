# Setup definitions (fixed rules). Each returns a list of signals dict(us, a, sg, entry, risk, info[, tp_px, clamp, tstop]). Prices in ticks.
import numpy as np
from rlib_live import MIN

def _pd(D, k):
    return D.pd(k)

def _sig(B, i, sg, entry, risk, info, **kw):
    g = dict(us=int(B["tend"][i]), a=int(B["i1"][i]), sg=sg, entry=int(entry), risk=int(risk), info=info); g.update(kw); return g

def setup_C(D, B, L=60, swing=30, brk_win=60):
    """C: stacked imbalance after IB break (<=60' ago, price beyond IB) or bar crossing a prior-day level. SL beyond 30' swing (+buf, clamp)."""
    sigs = []; last_brk = {1: -10**18, -1: -10**18}; broken = set()
    for i in range(B["n"]):
        k = int(B["dk"][i]); t0 = B["t0"][i]; te = B["tend"][i]; c = B["c"][i]
        ibs = [(nm, D.ib(k, nm, L)) for nm in ("london", "ny")]
        ibs = [(nm, ib) for nm, ib in ibs if ib is not None and ib["t1"] <= t0]
        for sg, key in ((1, "B"), (-1, "S")):
            if not B["imb" + key][i]: continue
            why = None
            if te - last_brk[sg] <= brk_win * MIN:
                for nm, ib in ibs:
                    if (sg == 1 and c > ib["h"]) or (sg == -1 and c < ib["l"]): why = "IB_" + nm
            pdy = _pd(D, k)
            if why is None and pdy is not None:
                for nm in ("hi", "vah", "poc", "val", "lo"):
                    Lv = pdy[nm]
                    if (sg == 1 and B["l"][i] < Lv <= c) or (sg == -1 and B["h"][i] > Lv >= c): why = "PD_" + nm
            if why:
                ext = D.swing(te, sg, swing)
                risk = sg * (c - ext) + D.buf
                sigs.append(_sig(B, i, sg, c, risk, why, clamp=True))
        for nm, ib in ibs:  # IB break after imbalance (engine order)
            if not (ib["t1"] <= t0 < ib["t1"] + 240 * MIN): continue
            if c > ib["h"] and (k, nm, 1) not in broken: broken.add((k, nm, 1)); last_brk[1] = te
            if c < ib["l"] and (k, nm, -1) not in broken: broken.add((k, nm, -1)); last_brk[-1] = te
    return sigs

def setup_sweep(D, B, L=60, need_delta=True):
    """(a) failed auction: first poke beyond PD high/low or IB high/low (>=1 tick), bar closes back inside with delta against the poke. SL beyond poke + buf."""
    sigs = []; done = set()
    for i in range(B["n"]):
        k = int(B["dk"][i]); t0 = B["t0"][i]; h, l, c, d = B["h"][i], B["l"][i], B["c"][i], B["d"][i]
        lv = []
        pdy = _pd(D, k)
        if pdy is not None: lv += [("PDH", pdy["hi"], -1), ("PDL", pdy["lo"], 1)]
        for nm in ("london", "ny"):
            ib = D.ib(k, nm, L)
            if ib is not None and ib["t1"] <= t0: lv += [("IB%s_H" % nm[0].upper(), ib["h"], -1), ("IB%s_L" % nm[0].upper(), ib["l"], 1)]
        for nm, Lv, sg in lv:
            key = (k, nm)
            if key in done: continue
            if B["first"][i]:
                if (sg == -1 and B["o"][i] > Lv) or (sg == 1 and B["o"][i] < Lv): done.add(key)  # opened beyond: not a sweep candidate
                continue
            if sg == -1 and h >= Lv + 1:
                done.add(key)
                if c < Lv and (d < 0 or not need_delta): sigs.append(_sig(B, i, -1, c, h + D.buf - c, nm))
            elif sg == 1 and l <= Lv - 1:
                done.add(key)
                if c > Lv and (d > 0 or not need_delta): sigs.append(_sig(B, i, 1, c, c - (l - D.buf), nm))
    return sigs

def setup_poc(D, B, nback=5):
    """(b) first touch of prior-day POC / naked POC; rejection bar: close back on approach side, close in favourable half, delta against (absorption)."""
    sigs = []; touched = set(); cache = {}
    for i in range(B["n"]):
        k = int(B["dk"][i])
        if k not in cache:
            lv = {}
            if D.pd(k) is not None: lv[D.days[k - 1]["poc"]] = "PD_POC"
            for j, P in D.naked(k, nback): lv.setdefault(P, "nPOC_%s" % D.date(j).isoformat())
            cache[k] = lv
        h, l, c, d = B["h"][i], B["l"][i], B["c"][i], B["d"][i]; rng = h - l
        for P, nm in cache[k].items():
            if (k, P) in touched or not (l <= P <= h): continue
            touched.add((k, P))
            if B["first"][i] or rng <= 0: continue
            prevc = B["c"][i - 1]
            if prevc > P and c >= P and (c - l) >= 0.5 * rng and d < 0: sigs.append(_sig(B, i, 1, c, c - (l - D.buf), nm))
            elif prevc < P and c <= P and (h - c) >= 0.5 * rng and d > 0: sigs.append(_sig(B, i, -1, c, h + D.buf - c, nm))
    return sigs

def setup_80(D, names=("london", "ny"), tp="LVL"):
    """(c) 80% rule: open (London 08:00 / NY 09:30) outside prior-day VA, two consecutive 30' closes inside VA -> target other VA side. SL beyond extreme since open (+buf, clamp)."""
    sigs = []
    for k in range(1, len(D.days)):
        pdy = D.pd(k)
        if pdy is None: continue
        vah, val = pdy["vah"], pdy["val"]
        for nm in names:
            t0 = D.open_us(k, nm); a = D.ia(t0); d = D.days[k]
            if not (d["a0"] <= a < d["a1"]): continue
            op = int(D.c[a])
            if val <= op <= vah: continue
            sg = -1 if op > vah else 1
            inside = 0
            for j in range(1, 9):
                te = t0 + 30 * j * MIN; b = D.ia(te)
                if b - 1 < a or b > d["a1"]: break
                cl = int(D.c[b - 1])
                inside = inside + 1 if val <= cl <= vah else 0
                if inside == 2:
                    ext = int(D.h[a:b].max()) if sg == -1 else int(D.l[a:b].min())
                    risk = sg * (cl - ext) + D.buf
                    g = dict(us=int(D.t[b - 1]), a=b, sg=sg, entry=cl, risk=int(risk), info=nm, clamp=True, tstop=240)
                    if tp == "LVL": g["tp_px"] = val if sg == -1 else vah
                    sigs.append(g); break
    return sigs

def setup_orb(D, B, L=60, flow=True, big=False, names=("london", "ny"), retest_min=60, risk_frac=0.25):
    """(d)/(f) IB/OR breakout -> retest limit at the edge (+1 tick). flow: breakout bar delta>0 and CVD above IB-end CVD (mirror short); big: big trade in breakout bar."""
    sigs = []
    for k in range(len(D.days)):
        for nm in names:
            ib = D.ib(k, nm, L)
            if ib is None: continue
            rng = ib["h"] - ib["l"]
            i0 = int(np.searchsorted(B["t0"], ib["t1"]))
            for sg in (1, -1):
                edge = ib["h"] if sg == 1 else ib["l"]
                for i in range(i0, B["n"]):
                    if B["dk"][i] != k or B["t0"][i] >= ib["t1"] + 240 * MIN: i = None; break
                    if sg * (B["c"][i] - edge) > 0: break
                else: i = None
                if i is None: continue
                if flow and not (sg * B["d"][i] > 0 and sg * (B["cvd"][i] - ib["cvd"]) > 0): continue
                if big and not B["big" + ("B" if sg == 1 else "S")][i]: continue
                a = int(B["i1"][i]); te = int(B["tend"][i]); b = D.ia(te + retest_min * MIN)
                lvl = edge + sg * 1
                m = (D.l[a:b] <= lvl) if sg == 1 else (D.h[a:b] >= lvl)
                j = np.argmax(m) if m.size else 0
                if not m.size or not m[j]: continue
                ix = a + int(j)
                risk = max(int(round(risk_frac * rng)) + D.buf, 1)
                sigs.append(dict(us=int(D.t[ix]), a=ix, sg=sg, entry=lvl, risk=risk, info="%s_L%d" % (nm, L), clamp=True))
    return sigs

def setup_vwap(D, B, lookback=60, cool=30):
    """(e) trend pullback to VWAP: VWAP slope (60') in trend dir, >=75% of last-60' bars closed on trend side, bar touches VWAP, closes beyond it, delta against trend (divergence/absorption)."""
    sigs = []; last = {1: -10**18, -1: -10**18}
    S = B["S"]; nb = max(int(lookback * 60 / S), 2)
    for i in range(nb, B["n"]):
        if B["dk"][i - nb] != B["dk"][i]: continue
        vw = B["vw"][i]; vw0 = B["vw"][i - nb]; sl = vw - vw0
        cl = B["c"][i - nb:i]; vws = B["vw"][i - nb:i]
        fa = float(np.mean(cl > vws))
        h, l, c, d = B["h"][i], B["l"][i], B["c"][i], B["d"][i]; te = B["tend"][i]
        if sl > 0 and fa >= 0.75 and l <= vw + 1 and c > vw and d < 0 and te - last[1] >= cool * MIN:
            last[1] = te; sigs.append(_sig(B, i, 1, c, c - (l - D.buf), "vw%.1f" % (vw / D.T)))
        if sl < 0 and fa <= 0.25 and h >= vw - 1 and c < vw and d > 0 and te - last[-1] >= cool * MIN:
            last[-1] = te; sigs.append(_sig(B, i, -1, c, h + D.buf - c, "vw%.1f" % (vw / D.T)))
    return sigs

def setup_exh(D, B, mode="proxy", min_age=60):
    """(g) exhaustion at new session extreme. tick: strong big trade (>=2x big) at the extreme (<=2 ticks) + close in opposite half. proxy: vol>=2x avg20, |delta|>=20% vol with move, close in opposite half."""
    sigs = []
    for i in range(B["n"]):
        if B["first"][i] or B["dhb"][i] < 0: continue
        k = int(B["dk"][i]); te = B["tend"][i]
        if te - D.t[D.days[k]["a0"]] < min_age * MIN: continue
        h, l, c, d, v = B["h"][i], B["l"][i], B["c"][i], B["d"][i], B["v"][i]; mid = (h + l) / 2.0
        av = B["avg20"][i]
        if h > B["dhb"][i] and c <= mid:
            if mode == "tick": ok = B["bigB"][i] >= 2 * D.p["big"] and B["bigBpx"][i] >= h - 2
            else: ok = (not np.isnan(av)) and v >= 2 * av and d >= 0.2 * v
            if ok: sigs.append(_sig(B, i, -1, c, h + D.buf - c, "newHigh"))
        if l < B["dlb"][i] and c >= mid:
            if mode == "tick": ok = B["bigS"][i] >= 2 * D.p["big"] and B["bigSpx"][i] <= l + 2
            else: ok = (not np.isnan(av)) and v >= 2 * av and -d >= 0.2 * v
            if ok: sigs.append(_sig(B, i, 1, c, c - (l - D.buf), "newLow"))
    return sigs

