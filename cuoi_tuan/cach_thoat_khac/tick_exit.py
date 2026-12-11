# -*- coding: utf-8 -*-
"""Tick Exness: cac cach thoat khac (chot 1 phan, TP, dung thoi gian, dong truoc phien/tin) chong len bo diem khuyen nghi.
Dung: python tick_exit.py pos_exit.csv cells_exit.json out.csv [workers] [lag_ms]"""
import os, sys, json, numpy as np, pandas as pd
from multiprocessing import Pool
TK = r'E:\exness_ticks'; DT = [('msc','<i8'),('bid','<f8'),('ask','<f8')]
SYM = {0:'XAUUSDm', 1:'US500m'}; PV = {0:100.0, 1:1.0}; SWB = {0:46.92, 1:1.578}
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
def stop_idx(fav, msc, pk, arm, lock, dist, frac, arm1, lock1, lag):
    N = len(fav)
    j0 = int(np.searchsorted(pk, arm, side='left')) if np.isfinite(arm) else N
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
        if len(hit): return s + int(hit[0])
        s = e
    return None
def work(args):
    recs, cells, lag = args; res = []
    for r in recs:
        a = int(r['asset']); d = int(r['dir']); u = float(r['atr_e']); vol = float(r['vol']); base = float(r['net'])
        t0 = int(pd.Timestamp(r['tin']).value // 10**6); t1 = int(pd.Timestamp(r['tout']).value // 10**6)
        out = np.full(len(cells) + 1, base); w = window(a, t0, t1)
        if w is None or len(w) < 2 or not (u > 0): res.append((r['i'], out)); continue
        pin = w['ask'][0] if d > 0 else w['bid'][0]
        fav = (w['bid'] - pin) if d > 0 else (pin - w['ask']); msc = w['msc']; pk = np.maximum.accumulate(fav); N = len(fav)
        def money(k, px):
            nights = (pd.Timestamp(int(msc[k]), unit='ms').normalize() - pd.Timestamp(r['tin']).normalize()).days
            return px * vol * PV[a] - (SWB[a] * nights * vol if d > 0 else 0.0)
        R = [float(r[k]) for k in ('r_arm', 'r_lock', 'r_dist', 'r_frac', 'r_arm1', 'r_lock1')]
        kr = stop_idx(fav, msc, pk, *R, lag)
        out[0] = money(kr, fav[kr]) if kr is not None else base       # REC
        for ci, c in enumerate(cells):
            cand = []   # (k, px)
            arm, lock, dist, frac, arm1, lock1 = R
            pX = np.inf
            if 'pXa' in c: pX = c['pXa'] * u
            if 'pXp' in c: pX = float(c['pXp'])
            if np.isfinite(pX) and c.get('pmode', 0) == 1 and not np.isfinite(arm1): arm1, lock1 = pX, 0.0
            k = stop_idx(fav, msc, pk, arm, lock, dist, frac, arm1, lock1, lag) if (np.isfinite(arm1) != np.isfinite(R[4])) else kr
            if k is not None: cand.append((k, fav[k]))
            tp = c['tpa'] * u if 'tpa' in c else (float(c['tpp']) if 'tpp' in c else np.inf)
            if np.isfinite(tp):
                j = int(np.searchsorted(pk, tp, side='left'))
                if j < N: cand.append((j, tp))
            if 'tsN' in c:
                j = int(np.searchsorted(msc, msc[0] + c['tsN'] * 60000, side='left'))
                Y = c['tsYa'] * u if 'tsYa' in c else 1e-9
                if j < N and pk[j] < Y: cand.append((j, fav[j]))
            if 'mh' in c:
                j = int(np.searchsorted(msc, msc[0] + c['mh'] * 60000, side='left'))
                if j < N: cand.append((j, fav[j]))
            if 'fl' in c:
                ft = float(r['fl_' + c['fl']])
                if ft > 0:
                    j = int(np.searchsorted(msc, ft, side='left'))
                    if j < N: cand.append((j, fav[j]))
            if cand:
                k, px = min(cand, key=lambda x: x[0]); full = money(k, px); kend = k
            else:
                full = base; kend = N
            if np.isfinite(pX):
                jp = int(np.searchsorted(pk, pX, side='left'))
                if jp < kend: full = c['pf'] * (pX * vol * PV[a]) + (1 - c['pf']) * full
            out[ci + 1] = full
        res.append((r['i'], out))
    return res
if __name__ == '__main__':
    try:
        import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception: pass
    P = pd.read_csv(sys.argv[1]); P['i'] = range(len(P)); C = json.load(open(sys.argv[2]))
    nw = int(sys.argv[4]) if len(sys.argv) > 4 else 19; lag = int(sys.argv[5]) if len(sys.argv) > 5 else 5000
    recs = P.to_dict('records'); cells = [c for _, c in C]
    with Pool(nw) as pool:
        Rr = [x for part in pool.imap_unordered(work, [(recs[k::72], cells, lag) for k in range(72)]) for x in part]
    Rr.sort(key=lambda x: x[0])
    M = pd.DataFrame(np.vstack([x[1] for x in Rr]), columns=['REC'] + [lab for lab, _ in C])
    pd.concat([P[['tin', 'tout', 'net', 'asset', 'name']].reset_index(drop=True), M], axis=1).to_csv(sys.argv[3], index=False); print('done', len(M))
