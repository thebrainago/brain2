# of_features.py - orderflow v1.5 research features (LOG-ONLY). Created 18/11/2026 (UTC+7).
# Python re-implementations (logic ports, no Sierra DLL) of three reviewed ACSIL studies + a stop-run detector.
#   InterestMap.cpp        -> interest_map(): level book (volume / absorption / whale / defense evidence, decay, touch/defend/break)
#   TrappedTraders.cpp     -> trapped_zones(): aggregated delta cluster at window extreme, next-bar confirmation, erase on close-through
#   AbsorptionGradient.cpp -> absorption_gradient(): effort/result (|delta| / price change) normalised, slope, trapped bars
#   stop_runs()            -> sweep beyond IB / prior-day / 30' swing with volume burst, reclaim within N bars
# Input: rlib Data object D (prices in integer ticks) and bars dict B from D.bars(S). Read-only. No network, no orders.
import numpy as np
MIN = 60_000_000

# ---------------------------------------------------------------- helpers
def bar_index(B, rec_idx):
    """bar containing record index rec_idx"""
    return np.searchsorted(B["i0"], rec_idx, "right") - 1

def vap(D, B, bw=1):
    """volume-at-price per bar (bucket = price_tick // bw). returns dict(bar, key, av, bv, st, en) sorted by bar,key"""
    nb = B["n"]; cnt = B["i1"] - B["i0"]
    bidx = np.repeat(np.arange(nb, dtype=np.int64), cnt)
    key = np.floor_divide(D.c, bw)
    kmin = int(key.min()); W = int(key.max()) - kmin + 2
    k = bidx * W + (key - kmin)
    uk, inv = np.unique(k, return_inverse=True)
    av = np.bincount(inv, weights=D.av).astype(np.int64); bv = np.bincount(inv, weights=D.bv).astype(np.int64)
    bar = uk // W; kk = uk % W + kmin
    st = np.searchsorted(bar, np.arange(nb), "left"); en = np.searchsorted(bar, np.arange(nb), "right")
    return dict(bar=bar, key=kk, av=av, bv=bv, st=st, en=en)

def whales(D, min_size, agg_ms=250, px_ticks=2):
    """InterestMap whale aggregates from TRUE tick records only: same aggressor side, gap <= agg_ms from previous print,
    price within px_ticks of previous print. agg_ms=0 -> same millisecond only. returns arrays (last_rec_idx, vwap_tick, vol, side)"""
    side = np.where((D.av > 0) & (D.bv == 0), 1, np.where((D.bv > 0) & (D.av == 0), -1, 0))
    m = np.nonzero(D.tickrec & (side != 0))[0]
    if len(m) == 0: return np.zeros(0, np.int64), np.zeros(0), np.zeros(0), np.zeros(0, np.int64)
    t = D.t[m]; s = side[m]; p = D.c[m]; v = D.v[m]
    if agg_ms > 0:
        gap = np.diff(t) > agg_ms * 1000
    else:
        gap = np.diff(t // 1000) != 0
    brk = np.r_[True, gap | (np.diff(s) != 0) | (np.abs(np.diff(p)) > px_ticks)]
    g = np.cumsum(brk) - 1
    gv = np.bincount(g, weights=v); gp = np.bincount(g, weights=v * p) / np.maximum(gv, 1)
    gl = m[np.r_[np.nonzero(brk)[0][1:] - 1, len(m) - 1]]
    gs = s[brk]
    sel = gv >= min_size
    return gl[sel], gp[sel], gv[sel], gs[sel]

# ---------------------------------------------------------------- InterestMap
def interest_map(D, B, bw=4, whale_min=30, agg_ms=250, base_len=200, min_pct=95.0, absorb_max=25.0,
                 w_vol=1.0, w_abs=1.0, w_whale=1.5, w_def=2.0, half_life=300, min_score=1.0, cap=256,
                 query=None, start_bar=0):
    """Level book processed on CLOSED bars of B (study defaults; naked levels do not decay; broken = keep & freeze).
    Returns dict(defends=[...], snaps={bar: [(lo,hi,side,score,touches,defends)]}, n_whales).
    Level band in ticks: [key*bw, key*bw+bw-1]. side +1 buy interest (support), -1 sell interest (resistance)."""
    V = vap(D, B, bw)
    wl, wp, wv, ws = whales(D, whale_min, agg_ms) if whale_min > 0 else (np.zeros(0, np.int64),) * 4
    wbar = bar_index(B, wl) if len(wl) else np.zeros(0, np.int64)
    wst = np.searchsorted(wbar, np.arange(B["n"]), "left"); wen = np.searchsorted(wbar, np.arange(B["n"]), "right")
    dm = 0.5 ** (1.0 / half_life)
    valid = np.zeros(cap, bool); broken = np.zeros(cap, bool); key = np.zeros(cap, np.int64)
    volE = np.zeros(cap); absE = np.zeros(cap); whE = np.zeros(cap); defE = np.zeros(cap); buyE = np.zeros(cap); sellE = np.zeros(cap)
    touches = np.zeros(cap, np.int64); defends = np.zeros(cap, np.int64); inband = np.zeros(cap, bool); created = np.zeros(cap, np.int64)
    base = np.zeros(base_len); bn = 0; bh = 0
    out_def = []; snaps = {}; q = set(query or [])
    H, L, C = B["h"], B["l"], B["c"]

    def score():
        return volE + absE + whE + defE

    def find_or_create(k, bar):
        idx = np.nonzero(valid & (key == k) & ~broken)[0]
        if len(idx): return idx[0]
        free = np.nonzero(~valid)[0]
        if len(free): j = free[0]
        else:
            sc = score(); j = int(np.argmin(np.where(valid, sc, 1e30)))
        valid[j] = True; broken[j] = False; key[j] = k
        volE[j] = absE[j] = whE[j] = defE[j] = buyE[j] = sellE[j] = 0.0
        touches[j] = defends[j] = 0; inband[j] = False; created[j] = bar
        return j

    for i in range(max(1, start_bar), B["n"]):
        # 1) decay (naked = never touched -> no decay)
        f = np.where(touches == 0, 1.0, dm)
        volE *= f; absE *= f; whE *= f; defE *= f; buyE *= f; sellE *= f
        dust = valid & (score() < min_score * 0.05)
        valid[dust] = False
        # 2) VAP evidence
        a, b = V["st"][i], V["en"][i]
        if b > a:
            tot = (V["av"][a:b] + V["bv"][a:b]).astype(float); keys = V["key"][a:b]
            dl = (V["av"][a:b] - V["bv"][a:b]).astype(float)
            barmax = float(tot.max())
            if bn >= 10:
                srt = np.sort(base[:bn])
                pct = 100.0 * np.searchsorted(srt, tot, "right") / bn
                for j in np.nonzero(pct >= min_pct)[0]:
                    lv = find_or_create(int(keys[j]), i)
                    norm = min((pct[j] - min_pct) / (100.0 - min_pct), 1.0) if min_pct < 100 else 1.0
                    mid = keys[j] * bw + (bw - 1) * 0.5
                    volE[lv] += w_vol * norm
                    if mid <= C[i]: buyE[lv] += w_vol * norm
                    else: sellE[lv] += w_vol * norm
                    imb = abs(dl[j]) / tot[j] * 100.0 if tot[j] > 0 else 100.0
                    if imb <= absorb_max:
                        af = 1.0 - imb / absorb_max
                        absE[lv] += w_abs * af
                        if mid <= C[i]: buyE[lv] += w_abs * af
                        else: sellE[lv] += w_abs * af
            if barmax > 0:
                if bn < base_len: base[bn] = barmax; bn += 1
                else: base[bh] = barmax; bh = (bh + 1) % base_len
        # 3) retest engine
        act = valid & ~broken & (created < i)
        lo = key * bw; hi = key * bw + bw - 1
        touching = act & (H[i] >= lo) & (L[i] <= hi)
        newt = touching & ~inband
        touches[newt] += 1; inband[newt] = True
        inband[act & ~touching] = False
        buyside = buyE >= sellE
        dfd = touching & np.where(buyside, C[i] > hi, C[i] < lo)
        brk = touching & np.where(buyside, C[i] < lo, C[i] > hi)
        if dfd.any():
            sc0 = score()
            for j in np.nonzero(dfd)[0]:
                out_def.append(dict(bar=i, side=1 if buyside[j] else -1, lo=int(lo[j]), hi=int(hi[j]), score=float(sc0[j]),
                                    touches=int(touches[j]), defends=int(defends[j]), whale=float(whE[j]), absorb=float(absE[j])))
            defends[dfd] += 1; defE[dfd] += w_def
            buyE[dfd & buyside] += w_def; sellE[dfd & ~buyside] += w_def
            inband[dfd] = False
        broken[brk] = True; inband[brk] = False
        # 4) whale evidence (prints committed during this bar)
        for j in range(wst[i], wen[i]):
            k = int(np.floor_divide(int(round(wp[j])), bw)); lv = find_or_create(k, i)
            fct = min(wv[j] / whale_min, 3.0)
            whE[lv] += w_whale * fct
            if ws[j] == 1: buyE[lv] += w_whale * fct
            else: sellE[lv] += w_whale * fct
        if i in q:
            sc = score(); m = valid & ~broken & (sc >= min_score)
            snaps[i] = [(int(key[j] * bw), int(key[j] * bw + bw - 1), 1 if buyE[j] >= sellE[j] else -1, float(sc[j]), int(touches[j]), int(defends[j]))
                        for j in np.nonzero(m)[0]]
    return dict(defends=out_def, snaps=snaps, n_whales=int(len(wl)))

# ---------------------------------------------------------------- TrappedTraders
def trapped_zones(D, B, lookback=2, blocks=3, min_block=95.0, zone_thr=350.0, prox=3, start_bar=0):
    """TrappedTraders port on closed bars (bucket = 1 tick). Sell zone (side=-1, trapped longs, resistance) / long zone
    (side=+1, trapped shorts, support). Returns list of zones with detect/confirm/erase bar and bounds, plus retest events."""
    V = vap(D, B, 1)
    H, L, O, C = B["h"], B["l"], B["o"], B["c"]
    zones = []; active = []; retests = []
    for we in range(max(lookback - 1, start_bar), B["n"]):
        ws = max(we - lookback + 1, 0)
        a, b = V["st"][ws], V["en"][we]
        if b > a:
            keys = V["key"][a:b]; d = (V["av"][a:b] - V["bv"][a:b]).astype(float)
            uk, inv = np.unique(keys, return_inverse=True); dd = np.bincount(inv, weights=d)
            wh = int(H[ws:we + 1].max()); wl = int(L[ws:we + 1].min())
            for side in (-1, 1):
                if side == -1:
                    m = (uk >= wh - prox) & (dd >= min_block); tot = dd[m].sum()
                else:
                    m = (uk <= wl + prox) & (-dd >= min_block); tot = (-dd[m]).sum()
                cnt = int(m.sum())
                if cnt >= blocks and tot >= zone_thr:
                    zb, zt = int(uk[m].min()), int(uk[m].max()); merged = False
                    for z in active:
                        if z["side"] != side: continue
                        if zb <= z["top"] and z["bot"] <= zt:
                            nb_, nt_ = min(z["bot"], zb), max(z["top"], zt)
                            if nt_ - nb_ > prox: break
                            z["bot"], z["top"] = nb_, nt_; z["det"] = min(z["det"], we); merged = True; break
                    if not merged:
                        z = dict(side=side, bot=zb, top=zt, det=we, conf=None, erase=None, delta=float(tot), pending=True, traded=False)
                        active.append(z); zones.append(z)
        # confirm (open of the bar after detection)
        for z in active:
            if z["pending"] and z["det"] + 1 <= we:
                cb = z["det"] + 1
                rej = (O[cb] < z["bot"]) if z["side"] == 1 else (O[cb] > z["top"])
                z["pending"] = False
                if rej: z["erase"] = -1
                else: z["conf"] = we
        # retest (first touch after confirmation, close back on the zone's side) then erase check
        for z in active:
            if z["conf"] is None or z["erase"] is not None: continue
            if we > z["conf"] and not z["traded"]:
                if z["side"] == -1 and H[we] >= z["bot"] and C[we] < z["bot"]:
                    retests.append(dict(bar=we, sg=-1, zone=z)); z["traded"] = True
                elif z["side"] == 1 and L[we] <= z["top"] and C[we] > z["top"]:
                    retests.append(dict(bar=we, sg=1, zone=z)); z["traded"] = True
            if we > z["det"]:
                if (z["side"] == 1 and C[we] < z["bot"]) or (z["side"] == -1 and C[we] > z["top"]): z["erase"] = we
        active = [z for z in active if z["erase"] is None]
    return dict(zones=[z for z in zones if z["conf"] is not None], retests=retests)

# ---------------------------------------------------------------- AbsorptionGradient
def absorption_gradient(B, window=15, slope_lb=4, trap_thr=0.30, min_ticks=1):
    """close-to-close mode (study default). Returns dict of arrays sg0 (absorption 0-100), sg1 (efficiency), slope (-100..100), trap (+1 trapped shorts / -1 trapped longs)."""
    n = B["n"]; d = B["d"].astype(float); c = B["c"].astype(float)
    pc = np.r_[0.0, np.abs(np.diff(c))]; pc = np.maximum(pc, float(min_ticks))
    ab = np.abs(d) / pc; ef = pc / np.maximum(np.abs(d), 1.0)
    sg0 = np.zeros(n); sg1 = np.zeros(n); raw = np.zeros(n); avgd = np.zeros(n); slope = np.zeros(n); trap = np.zeros(n, np.int64)
    minb = max(window, slope_lb + 1)
    from numpy.lib.stride_tricks import sliding_window_view as swv
    if n > window:
        A = swv(ab, window); E = swv(ef, window); Dd = swv(np.abs(d), window)
        idx = np.arange(window - 1, n)
        mA, xA, nA = A.mean(1), A.max(1), A.min(1); mE, xE, nE = E.mean(1), E.max(1), E.min(1)
        sg0[idx] = np.where(xA - nA < 1e-6, 50.0, (mA - nA) / np.maximum(xA - nA, 1e-9) * 100)
        sg1[idx] = np.where(xE - nE < 1e-6, 50.0, (mE - nE) / np.maximum(xE - nE, 1e-9) * 100)
        raw[idx] = mA; avgd[idx] = Dd.mean(1)
    rs = np.full(n, np.nan); ii = np.arange(n); ok = ii - slope_lb >= minb
    rs[ok] = raw[ok] - raw[ii[ok] - slope_lb]
    for i in range(n):
        if i < minb: sg0[i] = sg1[i] = 0; continue
        w = rs[max(i - window + 1, 0):i + 1]; w = w[~np.isnan(w)]
        if not np.isnan(rs[i]) and len(w) and w.max() - w.min() > 1e-6:
            slope[i] = np.clip((rs[i] - w.min()) / (w.max() - w.min()) * 200 - 100, -100, 100)
        thr = trap_thr * avgd[i]
        if c[i] < c[i - 1] and d[i] > 0 and d[i] > thr: trap[i] = -1
        elif c[i] > c[i - 1] and d[i] < 0 and -d[i] > thr: trap[i] = 1
    return dict(sg0=sg0, sg1=sg1, slope=slope, trap=trap, rawslope=rs)

# ---------------------------------------------------------------- stop-run detector
def stop_runs(D, B, L_ib=60, swing_bars=30, burst=2.0, reclaim_bars=3, cool_min=30, need_delta=False):
    """sweep beyond a level (PDH/PDL, London/NY IB60 high/low after IB end, prior-30-bar swing high/low) by >=1 tick on a bar with
    volume >= burst x avg20 (sweep bar or any bar until reclaim), then a close back inside within reclaim_bars bars.
    Returns events dict(bar=reclaim bar, sweep_bar, sg (trade dir), level, name, ext)."""
    n = B["n"]; H, Lo, C, V, A20, dk, D_ = B["h"], B["l"], B["c"], B["v"], B["avg20"], B["dk"], B["d"]
    ev = []; done = set(); last_sw = {1: -10**18, -1: -10**18}; pend = []
    for i in range(1, n):
        k = int(dk[i]); t0 = B["t0"][i]
        lv = []
        pdy = D.pd(k)
        if pdy is not None: lv += [("PDH", pdy["hi"], -1), ("PDL", pdy["lo"], 1)]
        for nm in ("london", "ny"):
            ib = D.ib(k, nm, L_ib)
            if ib is not None and ib["t1"] <= t0: lv += [("IB%s_H" % nm[0].upper(), ib["h"], -1), ("IB%s_L" % nm[0].upper(), ib["l"], 1)]
        if i > swing_bars and dk[i - swing_bars] == dk[i]:
            lv += [("SW30_H", int(H[i - swing_bars:i].max()), -1), ("SW30_L", int(Lo[i - swing_bars:i].min()), 1)]
        burst_ok = (not np.isnan(A20[i])) and V[i] >= burst * A20[i]
        for nm, Lv, sg in lv:
            key = (k, nm, Lv) if nm.startswith("SW") else (k, nm)
            if key in done: continue
            pre = C[i - 1]
            if sg == -1 and H[i] >= Lv + 1 and pre <= Lv:
                done.add(key); pend.append(dict(sb=i, sg=-1, lv=Lv, nm=nm, burst=burst_ok, ext=int(H[i])))
            elif sg == 1 and Lo[i] <= Lv - 1 and pre >= Lv:
                done.add(key); pend.append(dict(sb=i, sg=1, lv=Lv, nm=nm, burst=burst_ok, ext=int(Lo[i])))
        keep = []
        for p in pend:
            if i > p["sb"] and not np.isnan(A20[i]) and V[i] >= burst * A20[i]: p["burst"] = True
            if p["sg"] == -1: p["ext"] = max(p["ext"], int(H[i]))
            else: p["ext"] = min(p["ext"], int(Lo[i]))
            back = (C[i] < p["lv"]) if p["sg"] == -1 else (C[i] > p["lv"])
            dok = (not need_delta) or (p["sg"] * D_[i] > 0)
            if back and p["burst"] and dok and dk[i] == dk[p["sb"]]:
                te = B["tend"][i]
                if te - last_sw[p["sg"]] >= cool_min * MIN or not p["nm"].startswith("SW"):
                    ev.append(dict(bar=i, sweep_bar=p["sb"], sg=p["sg"], level=p["lv"], name=p["nm"], ext=p["ext"]))
                    if p["nm"].startswith("SW"): last_sw[p["sg"]] = te
                continue
            if i - p["sb"] < reclaim_bars and dk[i] == dk[p["sb"]] and not back: keep.append(p)
        pend = keep
    return ev

# ---------------------------------------------------------------- signal helpers (same SL rule as live C)
def swing_sig(D, B, i, sg, info, swing=30):
    te = int(B["tend"][i]); c = int(B["c"][i]); ext = D.swing(te, sg, swing)
    if ext is None: return None
    return dict(us=te, a=int(B["i1"][i]), sg=sg, entry=c, risk=int(sg * (c - ext) + D.buf), info=info, clamp=True, tstop=240)
