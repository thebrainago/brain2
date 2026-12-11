# -*- coding: utf-8 -*-
"""Tham so o (cell) -> arm/lock/dist/frac/step theo tung lenh. Chi dung numpy (chay duoc tren may nha khong co numba)."""
import numpy as np
LOTX = 2.0          # lot demo = 2 x lot trong cache (sim); nguong USD/% tinh theo lot demo
BAL = 11125.0       # balance demo (USD)
def cell_params(fam, c, atr, vol, pv, n, ratio=None):
    """tra (arm,lock,dist,frac,step,arm1,lock1) theo ho. vol = lot sim (cache); USD tinh theo lot demo. arm1/lock1 = bac 1 (inf neu khong co)."""
    z = np.zeros(n); inf = np.full(n, np.inf)
    if fam == 'CMB': return _cmb(c, atr, vol, pv, n, ratio)
    r = _old(fam, c, atr, vol, pv, n)
    return r + (inf, z)
def _old(fam, c, atr, vol, pv, n):
    z = np.zeros(n); inf = np.full(n, np.inf)
    upp = LOTX * vol * pv                    # USD demo moi 1 don vi gia
    if fam == 'ATR':      # c=(A,B,K)
        A, B, K = c; return B*atr, A*atr+z, K*atr, z, (0.03*atr if K > 0 else z)
    if fam == 'PTS':      # c=(arm, dist, lock)
        a, d, l = c; return a+z, l+z, d+z, z, z
    if fam == 'HYB':      # c=(Batr, Bpts, Katr)
        B, P, K = c; return np.minimum(B*atr, P), z, K*atr, z, 0.03*atr
    if fam == 'USD':      # c=(X usd, frac, giveback usd)
        X, f, g = c; return X/upp, z, g/upp, f+z, z
    if fam == 'PCT':      # c=(pct balance, frac, giveback pct)
        p, f, g = c; return (p/100*BAL)/upp, z, (g/100*BAL)/upp, f+z, z
    raise ValueError(fam)


def _cmb(c, atr, vol, pv, n, ratio):
    """To hop linh hoat. c = ('A', B_atr, P_pts, Q_pct, K_atr, floor, cap, hiM, loM)  -> arm = min(ATR,diem,%TK); dist = clip(K*ATR, san, tran)
                         c = ('B', T1, lock1, T2, K2, frac, hiM, loM)               -> bac 1: dinh>=T1*ATR -> SL>=lock1 diem; bac 2: dinh>=T2*ATR -> bam K2*ATR va giu >=frac*dinh
       hiM/loM: he so nhan ATR khi ATR luc vao > 1.1x / < 0.9x trung binh 20 phien (che do thi truong)."""
    z = np.zeros(n); inf = np.full(n, np.inf); upp = LOTX * vol * pv
    r = np.ones(n) if ratio is None else np.nan_to_num(ratio, nan=1.0)
    k = c[0]; hiM, loM = (c[7], c[8]) if k == 'A' else (c[6], c[7])
    a = atr * np.where(r > 1.1, hiM, np.where(r < 0.9, loM, 1.0))
    if k == 'A':
        _, B, P, Q, K, fl, cp, _, _ = c
        arm = B * a
        if P: arm = np.minimum(arm, P)
        if Q: arm = np.minimum(arm, (Q / 100 * BAL) / upp)
        dist = np.clip(K * a, fl, cp if cp else 1e9)
        return arm, z, dist, z, z, inf, z
    _, T1, l1, T2, K2, fr, _, _ = c
    return T2 * a, z, K2 * a, fr + z, z, T1 * a, l1 + z
