# -*- coding: utf-8 -*-
"""Cac cach thoat khac (NV-008): chot mot phan, TP co dinh, trailing theo cau truc (swing/nen truoc/PSAR), dung theo thoi gian,
dong truoc phien/tin. Chong len bo DIEM khuyen nghi (doc 23). Mo phong M1 (numba)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quan_ly_theo_diem'))
import numpy as np, pandas as pd
from numba import njit
from pts_core import PV, SPR, SWB, NAMES
from pts_params import cell_params, LOTX, BAL
REC = {'g2': ('PTS', (5, 1, 0)), 'x1': ('PTS', (5, 1, 0)), 'u13': ('USD', (80, 0, 10)), 'u12': ('PTS', (25, 2, 0)), 'u2': ('PTS', (30, 2, 0)), 'up1': ('PTS', (30, 2, 0)), 'up2': ('PTS', (30, 2, 0))}
INF = 1e18

@njit(cache=True)
def mge(idxs, arm, lock, dist, frac, step, arm1, lock1, tp, tsI, tsY, mhI, flI, pX, pf, pmode, sk, smode, LB, LS,
        slip, hi, lo, op, cl, av, ent, ex, p_dir, p_vol, p_pin, p_net, p_ast, day, SPR, PV, SWB):
    n = p_dir.shape[0]; T = hi.shape[1]
    exo = ex.copy(); net = p_net.copy(); hit = np.zeros(n, np.int8); mfe = np.zeros(n)
    for ii in range(idxs.shape[0]):
        q = idxs[ii]; a = p_ast[q]; d = p_dir[q]; pin = p_pin[q]; v = p_vol[q]
        pk = 0.0; trig = False; st1 = False; act = False; sl = -INF; pdone = False; tpart = -1
        end = min(ex[q], T); xx = 0.0; done = False; tx = end
        for t in range(ent[q] + 1, end):
            if not av[a, t]: continue
            if d > 0:
                fav = hi[a, t] - pin; adv = lo[a, t] - pin; fo = op[a, t] - pin
            else:
                fav = pin - (lo[a, t] + SPR[a]); adv = pin - (hi[a, t] + SPR[a]); fo = pin - (op[a, t] + SPR[a])
            # 1) thoat theo thoi gian / phien (o gia mo cua nen)
            if (tsI[q] >= 0 and t >= tsI[q] and pk < tsY[q]) or (mhI[q] >= 0 and t >= mhI[q]) or (flI[q] >= 0 and t >= flI[q]):
                xx = fo - slip; done = True; tx = t; hit[q] = 2; break
            # 2) SL
            if act and adv <= sl:
                xx = min(sl, fo) - slip; done = True; tx = t; hit[q] = 1; break
            # 3) TP (lenh limit)
            if fav >= tp[q]:
                xx = max(tp[q], fo); done = True; tx = t; hit[q] = 3; break
            if fav > pk: pk = fav
            # 4) chot mot phan
            if (not pdone) and pk >= pX[q]:
                pdone = True; tpart = t
                if pmode[q] == 1:
                    act = True
                    if 0.0 > sl: sl = 0.0
            # 5) quy tac diem (bo khuyen nghi)
            if (not st1) and pk >= arm1[q]:
                st1 = True; act = True
                if lock1[q] > sl: sl = lock1[q]
            if not trig:
                if pk >= arm[q]:
                    trig = True; act = True
                    if lock[q] > sl: sl = lock[q]
                    c = frac[q] * pk
                    if c > sl: sl = c
                    if dist[q] > 0:
                        c = pk - dist[q]
                        if c > sl: sl = c
            else:
                c = frac[q] * pk
                if dist[q] > 0 and pk - dist[q] > c: c = pk - dist[q]
                if c >= sl + step[q]: sl = c
            # 6) cau truc
            if sk[q] >= 0:
                if d > 0: lv = LB[sk[q], a, t] - pin
                else: lv = pin - (LS[sk[q], a, t] + SPR[a])
                if smode[q] == 0:
                    if lv > 0.0:
                        act = True
                        if lv > sl: sl = lv
                elif trig and lv > sl: sl = lv
        mfe[q] = pk
        nights = day[min(tx, T - 1)] - day[ent[q]]
        sw = (SWB[a] * nights * v if d > 0 else 0.0)
        if done:
            full = xx * v * PV[a] - sw
        else:
            full = p_net[q]
        if pdone and (tpart < tx or not done):
            net[q] = pf[q] * (pX[q] * v * PV[a]) + (1.0 - pf[q]) * full
        else:
            net[q] = full
        if done: exo[q] = tx
    return exo, net, mfe, hit

def levels(d):
    """Muc cau truc theo phut (biet tu nen TF da dong): 0 nen truoc M5, 1 nen truoc M15, 2 nen truoc H1, 3 swing M5, 4 swing M15, 5 PSAR M5, 6 PSAR M15"""
    idx = d['idx']; T = len(idx); K = 7
    LB = np.full((K, 2, T), -INF); LS = np.full((K, 2, T), INF)
    for a in (0, 1):
        m = pd.DataFrame(dict(h=d['hi'][a], l=d['lo'][a], c=d['cl'][a]), index=idx)[d['av'][a]]
        for k, (tf, kind) in enumerate([('5min', 'prev'), ('15min', 'prev'), ('60min', 'prev'), ('5min', 'swing'), ('15min', 'swing'), ('5min', 'sar'), ('15min', 'sar')]):
            b = m.resample(tf).agg(dict(h='max', l='min', c='last')).dropna()
            if kind == 'prev': lb = b.l.values; ls = b.h.values
            elif kind == 'swing':
                L = b.l.values; H = b.h.values; n = len(L); lb = np.full(n, np.nan); ls = np.full(n, np.nan)
                for i in range(2, n - 2):
                    if L[i] < L[i-1] and L[i] < L[i-2] and L[i] <= L[i+1] and L[i] <= L[i+2]: lb[i+2] = L[i]
                    if H[i] > H[i-1] and H[i] > H[i-2] and H[i] >= H[i+1] and H[i] >= H[i+2]: ls[i+2] = H[i]
                lb = pd.Series(lb).ffill().values; ls = pd.Series(ls).ffill().values
            else:
                H = b.h.values; L = b.l.values; n = len(H); sar = np.zeros(n); up = np.ones(n, bool); af = 0.02; ep = H[0]; sar[0] = L[0]; u = True
                for i in range(1, n):
                    s = sar[i-1] + af * (ep - sar[i-1])
                    if u:
                        s = min(s, L[i-1], L[i-2] if i > 1 else L[i-1])
                        if L[i] < s: u = False; s = ep; ep = L[i]; af = 0.02
                        elif H[i] > ep: ep = H[i]; af = min(af + 0.02, 0.2)
                    else:
                        s = max(s, H[i-1], H[i-2] if i > 1 else H[i-1])
                        if H[i] > s: u = True; s = ep; ep = H[i]; af = 0.02
                        elif L[i] < ep: ep = L[i]; af = min(af + 0.02, 0.2)
                    sar[i] = s; up[i] = u
                # muc cho nen ke tiep = sar sau khi nen i dong (xap xi bang sar[i])
                lb = np.where(up, sar, np.nan); ls = np.where(~up, sar, np.nan)
            # gia tri tu nen i (da dong) ap dung cho cac phut thuoc nen i+1 tro di
            close_t = b.index + pd.Timedelta(tf)
            pos = np.searchsorted(close_t.values, idx.values, side='right') - 1
            okp = pos >= 0
            vb = np.where(okp, lb[np.clip(pos, 0, None)], np.nan); vs = np.where(okp, ls[np.clip(pos, 0, None)], np.nan)
            LB[k, a] = np.where(np.isfinite(vb), vb, -INF); LS[k, a] = np.where(np.isfinite(vs), vs, INF)
    return LB, LS
