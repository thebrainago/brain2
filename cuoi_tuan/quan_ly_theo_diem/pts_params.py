# -*- coding: utf-8 -*-
"""Tham so o (cell) -> arm/lock/dist/frac/step theo tung lenh. Chi dung numpy (chay duoc tren may nha khong co numba)."""
import numpy as np
LOTX = 2.0          # lot demo = 2 x lot trong cache (sim); nguong USD/% tinh theo lot demo
BAL = 11125.0       # balance demo (USD)
def cell_params(fam, c, atr, vol, pv, n):
    """tra (arm,lock,dist,frac,step) theo ho. vol = lot sim (cache); USD tinh theo lot demo."""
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

