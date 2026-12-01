# bs_signals.py - Brain Seeker 18/11/2026 (UTC+7): LOG-ONLY research signals/flags for orderflow_v15 (push=0). Re-implemented in Python
# from public descriptions (no third-party code compiled/run). Same rules as backtest/brain_seeker_2026-11-18/bt_bs.py.
#   fvg_sigs  : #8 level (PDH/PDL/PDC, London/NY IB60 H/L) touch -> 3-bar FVG away from level (<=6 bars) -> fill -> close back beyond FVG.
#               SL beyond FVG + buf, TP 2R, hold <=240'. Backtest: GC 1m only robust in NIGHT00-06 (36 trades +0.38R) - all windows logged.
#   lvn_sigs  : #9 prior-day profile LVN break with aggression -> retest <=12 bars holding with delta & CVD -> TP next HVN.
#               Backtest: NQ(MNQ) 5m 53 trades +0.33R both halves, but ES hold-out ~0 -> needs forward confirmation.
#   no_cvd_div: C filter flag - no price/CVD divergence against the C direction over the last 12x5m bars (GC C London 47 tr +0.52R both halves).
import numpy as np

def no_cvd_div(B, i, sg):
    k = B["dk"][i]
    if i < 13 or B["dk"][i - 13] != k: return True
    seg = slice(i - 12, i - 1)
    if sg == 1:
        jj = i - 12 + int(np.argmax(B["h"][seg])); div = B["h"][i] >= B["h"][jj] and B["cvd"][i] < B["cvd"][jj]
    else:
        jj = i - 12 + int(np.argmin(B["l"][seg])); div = B["l"][i] <= B["l"][jj] and B["cvd"][i] > B["cvd"][jj]
    return not bool(div)

def fvg_sigs(D, B):
    out = []; cache = {}
    for i in range(3, B["n"]):
        k = int(B["dk"][i])
        if k not in cache:
            lv = []; pdy = D.pd(k)
            if pdy is not None: lv += [("PDH", pdy["hi"]), ("PDL", pdy["lo"]), ("PDC", int(D.c[D.days[k - 1]["a1"] - 1]))]
            for nm in ("london", "ny"):
                ib = D.ib(k, nm, 60)
                if ib is not None: lv += [(nm[0].upper() + "IBH", ib["h"], ib["t1"]), (nm[0].upper() + "IBL", ib["l"], ib["t1"])]
            cache[k] = dict(lv=lv, used=set())
        C = cache[k]
        if B["first"][i]: continue
        h, l = int(B["h"][i]), int(B["l"][i]); pc = int(B["c"][i - 1])
        for item in C["lv"]:
            nm, L = item[0], item[1]
            if len(item) > 2 and B["t0"][i] < item[2]: continue
            if nm in C["used"] or not (l <= L <= h): continue
            C["used"].add(nm); sg = 1 if pc > L else -1
            for j in range(i + 2, min(i + 8, B["n"])):
                if B["dk"][j] != k: break
                if sg == 1 and B["l"][j] > B["h"][j - 2]: top, bot = int(B["l"][j]), int(B["h"][j - 2])
                elif sg == -1 and B["h"][j] < B["l"][j - 2]: top, bot = int(B["l"][j - 2]), int(B["h"][j])
                else: continue
                filled = False
                for m in range(j + 1, min(j + 13, B["n"])):
                    if B["dk"][m] != k: break
                    if sg == 1:
                        if B["c"][m] < bot: break
                        if B["l"][m] <= top: filled = True
                        if filled and B["c"][m] > top:
                            c = int(B["c"][m]); out.append(dict(us=int(B["tend"][m]), a=int(B["i1"][m]), sg=1, entry=c, risk=c - bot + D.buf, clamp=True, tstop=240,
                                                                 info="%s FVG %.2f-%.2f" % (nm, bot / D.T, top / D.T))); break
                    else:
                        if B["c"][m] > top: break
                        if B["h"][m] >= bot: filled = True
                        if filled and B["c"][m] < bot:
                            c = int(B["c"][m]); out.append(dict(us=int(B["tend"][m]), a=int(B["i1"][m]), sg=-1, entry=c, risk=top - c + D.buf, clamp=True, tstop=240,
                                                                  info="%s FVG %.2f-%.2f" % (nm, bot / D.T, top / D.T))); break
                break
    return out

def prof_nodes(D, k, w=None):
    d = D.days[k]; c = D.c[d["a0"]:d["a1"]]; mn = int(c.min()); arr = np.bincount(c - mn, weights=D.v[d["a0"]:d["a1"]]).astype(float)
    w = w or max(3, len(arr) // 40); sm = np.convolve(arr, np.ones(w) / w, "same")
    if len(sm) < 3 * w: return [], []
    peaks = [j for j in range(w, len(sm) - w) if sm[j] == sm[j - w:j + w + 1].max() and sm[j] >= 0.35 * sm.max()]
    pk = []
    for j in peaks:
        if not pk or j - pk[-1] > w: pk.append(j)
    hvn = [p + mn for p in pk]; lvn = []
    for x, y in zip(pk[:-1], pk[1:]):
        j = x + int(np.argmin(sm[x:y + 1]))
        if sm[j] <= 0.5 * min(sm[x], sm[y]): lvn.append(j + mn)
    return hvn, lvn

def lvn_sigs(D, B):
    out = []; cache = {}; av = B["avg20"]
    ad = np.abs(B["d"]).astype(float); cs = np.r_[0, np.cumsum(ad)]; idx = np.arange(B["n"])
    avgd = np.where(idx >= 20, (cs[idx] - cs[np.maximum(idx - 20, 0)]) / 20.0, np.nan)
    pend = {}
    for i in range(21, B["n"]):
        k = int(B["dk"][i])
        if k not in cache:
            cache[k] = prof_nodes(D, k - 1) if D.pd(k) is not None else ([], []); pend = {}
        hvn, lvn = cache[k]
        if not lvn or B["first"][i]: continue
        h, l, c, d = int(B["h"][i]), int(B["l"][i]), int(B["c"][i]), int(B["d"][i]); pc = int(B["c"][i - 1])
        for L in lvn:
            for sg in (1, -1):
                key = (L, sg)
                if key in pend:
                    j, cvd0 = pend[key]
                    if i - j > 12 or sg * (c - L) < -2 * D.buf: pend.pop(key); continue
                    touch = (l <= L + D.buf) if sg == 1 else (h >= L - D.buf)
                    if touch and sg * (c - L) > 0 and sg * d > 0 and sg * (B["cvd"][i] - cvd0) > 0:
                        pend.pop(key); ext = l if sg == 1 else h
                        nxt = [x for x in hvn if sg * (x - c) > 0]
                        if nxt:
                            tp = min(nxt) if sg == 1 else max(nxt)
                            out.append(dict(us=int(B["tend"][i]), a=int(B["i1"][i]), sg=sg, entry=c, risk=sg * (c - ext) + D.buf, clamp=True, tstop=240,
                                            tp_px=int(tp), info="LVN %.2f -> HVN %.2f" % (L / D.T, tp / D.T)))
                    continue
                brk = sg * (pc - L) <= 0 and sg * (c - L) > 0 and not np.isnan(avgd[i]) and sg * d >= avgd[i] and not np.isnan(av[i]) and B["v"][i] > av[i]
                if brk: pend[key] = (i, int(B["cvd"][i - 1]))
    return out
