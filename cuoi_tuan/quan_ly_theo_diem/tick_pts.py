# -*- coding: utf-8 -*-
"""Xac nhan tren TICK that Exness (bid/ask): luoi quan ly tung lenh theo DIEM/USD/%/ATR/hybrid. Chay tren may nha (Windows), multiprocessing, uu tien thap.
Dung: python tick_pts.py pos12.csv out.csv [workers] [latency_ms thoat tre] [lag_ms cap nhat SL tre]"""
import os, sys, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pts_params import cell_params
from pts_cells import grid
TK = r'E:\exness_ticks'; DT = [('msc','<i8'),('bid','<f8'),('ask','<f8')]
SYM = {0:'XAUUSDm', 1:'US500m'}; PV = {0:100.0, 1:1.0}; SWB = {0:46.92, 1:1.578}
LAG = 0     # tre cap nhat SL (ms): SL dua tren dinh cu cach day LAG ms
_mm = {}
def ticks(a, y, m):
    k = (a, y, m)
    if k not in _mm:
        f = os.path.join(TK, f'{SYM[a]}_{y}_{m:02d}.bin'); _mm[k] = np.memmap(f, dtype=DT, mode='r') if os.path.exists(f) else None
    return _mm[k]
def window(a, t0, t1):
    out = []
    for p in pd.period_range(pd.Timestamp(t0, unit='ms').to_period('M'), pd.Timestamp(t1, unit='ms').to_period('M'), freq='M'):
        mm = ticks(a, p.year, p.month)
        if mm is None: continue
        i0 = np.searchsorted(mm['msc'], t0); i1 = np.searchsorted(mm['msc'], t1)
        if i1 > i0: out.append(np.array(mm[i0:i1]))
    return np.concatenate(out) if out else None
CH = 50000
def run_cell(fav, msc, arm, lock, dist, frac, lat, lag=0, arm1=np.inf, lock1=0.0):
    """tra fav tai tick thoat (khung gia tick) hoac None. Bac 1: dinh>=arm1 -> SL>=lock1; bac 2: dinh>=arm -> max(lock, frac*dinh, dinh-dist)."""
    pk = np.maximum.accumulate(fav); N = len(fav)
    j0 = int(np.searchsorted(pk, arm, side='left')) if (np.isfinite(arm) and arm > 0) else N
    j1 = int(np.searchsorted(pk, arm1, side='left')) if np.isfinite(arm1) else N
    jm = min(j0, j1)
    if jm >= N: return None
    s = jm + 1
    while s < N:
        e = min(s + CH, N); ks = np.arange(s - 1, e - 1)
        if lag > 0:
            kl = np.searchsorted(msc, msc[ks] - lag, side='right') - 1; pkk = pk[np.clip(kl, 0, None)]; v0 = kl >= j0; v1 = kl >= j1
        else:
            pkk = pk[ks]; v0 = ks >= j0; v1 = ks >= j1
        sl2 = np.where(v0, np.maximum(lock, np.maximum(frac * pkk, (pkk - dist) if dist > 0 else -1e18)), -1e18)
        sl = np.maximum(np.where(v1, lock1, -1e18), sl2)
        hit = np.flatnonzero(fav[s:e] <= sl)
        if len(hit):
            k = s + int(hit[0])
            if lat > 0:
                k2 = int(np.searchsorted(msc, msc[k] + lat, side='left')); k = min(k2, N - 1)
            return fav[k]
        s = e
    return None
def work(args):
    recs, cells_by_ast, cols, lat, lag = args
    res = []
    for r in recs:
        a = int(r['asset']); d = int(r['dir']); u = float(r['atr_e'])
        t0 = int(pd.Timestamp(r['tin']).value // 10**6); t1 = int(pd.Timestamp(r['tout']).value // 10**6)
        base = float(r['net']); out = np.full(len(cols), np.nan)
        for c in cells_by_ast[a]: out[c[3]] = base
        w = window(a, t0, t1)
        if w is None or len(w) < 2 or not (u > 0): res.append((r['i'], out)); continue
        nights = (pd.Timestamp(r['tout']).normalize() - pd.Timestamp(r['tin']).normalize()).days
        pin = w['ask'][0] if d > 0 else w['bid'][0]
        fav = (w['bid'] - pin) if d > 0 else (pin - w['ask']); msc = w['msc']
        vol = float(r['vol'])
        for fam, c, lab, ci in cells_by_ast[a]:
            arm, lock, dist, frac, step, arm1, lock1 = cell_params(fam, c, np.array([u]), np.array([vol]), PV[a], 1, np.array([float(r.get('ratio', 1.0))]))
            px = run_cell(fav, msc, float(arm[0]), float(lock[0]), float(dist[0]), float(frac[0]), lat, lag, float(arm1[0]), float(lock1[0]))
            if px is not None:
                out[ci] = px * vol * PV[a] - (SWB[a] * nights * vol if d > 0 else 0.0)
        res.append((r['i'], out))
    return res
if __name__ == '__main__':
    try:
        import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception: pass
    P = pd.read_csv(sys.argv[1]); P['i'] = range(len(P)); recs = P.to_dict('records')
    nw = int(sys.argv[3]) if len(sys.argv) > 3 else 18; lat = int(sys.argv[4]) if len(sys.argv) > 4 else 0; lag = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    cols = []; cba = {}
    extra = {0: [], 1: []}; only = len(sys.argv) > 7 and sys.argv[7] == 'only'
    if len(sys.argv) > 6 and sys.argv[6] != '-':
        import json
        for a_, fam_, c_, lab_ in json.load(open(sys.argv[6])): extra[int(a_)].append((fam_, tuple(c_) if fam_ != 'CMB' else tuple(c_), lab_))
    for a in (0, 1):
        cba[a] = []
        for fam, c, lab in (([] if only else list(grid(a))) + extra[a]):
            key = f'{a}|{lab}'
            if key not in cols: cols.append(key)
            cba[a].append((fam, c, lab, cols.index(key)))
    chunks = [(recs[k::72], cba, cols, lat, lag) for k in range(72)]
    with Pool(nw) as pool:
        R = [x for part in pool.imap_unordered(work, chunks) for x in part]
    R.sort(key=lambda x: x[0])
    M = pd.DataFrame(np.vstack([x[1] for x in R]), columns=cols)
    pd.concat([P.drop(columns=['i']).reset_index(drop=True), M], axis=1).to_csv(sys.argv[2], index=False); print('done', len(M))
