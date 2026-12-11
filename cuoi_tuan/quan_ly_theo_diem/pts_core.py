# -*- coding: utf-8 -*-
"""Quan ly lenh theo DIEM / USD / % tai khoan / ATR - loi mo phong chung (numba, M1).
Moi lenh: arm (nguong kich hoat, don vi gia), lock (khoa toi thieu >=0), dist (bam dinh), frac (khoa % lai dinh), step.
SL = max(lock, frac*dinh, dinh-dist) sau khi dinh>=arm. Khong bao gio dong lo (SL>=0 so voi gia vao).
Quy uoc bar: kiem SL truoc khi cap nhat dinh trong cung bar (nhu mg2.py). Gap: thoat o gia mo cua."""
import numpy as np, pandas as pd
from numba import njit
from pts_params import LOTX, BAL
PV = np.array([100.0, 1.0]); SPR = np.array([0.25, 0.6]); SWB = np.array([46.92, 1.578])
NAMES = ['g2','x1','xs2','xs4','xs6','xs7','xs10','u13','u12','u2','up1','up2']

@njit(cache=True)
def mgx(idxs, arm, lock, dist, frac, step, arm1, lock1, slip, pess, hi, lo, op, av, ent, ex, p_dir, p_vol, p_pin, p_net, p_ast, day, SPR, PV, SWB):
    n = p_dir.shape[0]; T = hi.shape[1]
    exo = ex.copy(); net = p_net.copy(); hit = np.zeros(n, np.bool_); mfe = np.zeros(n)
    for ii in range(idxs.shape[0]):
        q = idxs[ii]; a = p_ast[q]; d = p_dir[q]
        if not np.isfinite(arm[q]) or arm[q] <= 0: continue
        pin = p_pin[q]; pk = 0.0; trig = False; st1 = False; sl = -1e18
        end = min(ex[q], T)
        for t in range(ent[q] + 1, end):
            if not av[a, t]: continue
            if d > 0:
                fav = hi[a, t] - pin; adv = lo[a, t] - pin; fo = op[a, t] - pin
            else:
                fav = pin - (lo[a, t] + SPR[a]); adv = pin - (hi[a, t] + SPR[a]); fo = pin - (op[a, t] + SPR[a])
            if (trig or st1) and adv <= sl:
                xx = min(sl, fo) - slip
                nights = day[t] - day[ent[q]]
                net[q] = xx * p_vol[q] * PV[a] - (SWB[a] * nights * p_vol[q] if d > 0 else 0.0)
                exo[q] = t; hit[q] = True; break
            if fav > pk: pk = fav
            if (not st1) and pk >= arm1[q]:
                st1 = True
                if lock1[q] > sl: sl = lock1[q]
            if not trig:
                if pk >= arm[q]:
                    trig = True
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
            if pess and (trig or st1) and adv <= sl:      # kich ban xau: cao truoc, thap sau trong cung bar M1
                nights = day[t] - day[ent[q]]
                net[q] = (sl - slip) * p_vol[q] * PV[a] - (SWB[a] * nights * p_vol[q] if d > 0 else 0.0)
                exo[q] = t; hit[q] = True; break
        mfe[q] = pk
    return exo, net, mfe, hit

from pts_params import cell_params, LOTX, BAL

def stats(net, ex, ent, S, idx_mask=None):
    """net/ex/ent mang con; S = chi so chia IS/OOS (theo thoi diem vao)."""
    o = np.argsort(ex, kind='stable'); n = net[o]
    eq = np.cumsum(n); dd = float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()) if len(n) else 0.0
    gl = -n[n < 0].sum(); isn = net[ent < S].sum()
    return dict(n=len(net), net=float(net.sum()), IS=float(isn), OOS=float(net.sum()-isn), DD=dd,
                PF=float(n[n>0].sum()/gl) if gl > 0 else 99.0, win=float((net>0).mean()*100) if len(net) else 0.0)

# ---------- ro (episode) ----------
@njit(cache=True)
def basket(arm_usd, frac, cut_usd, eps, ep_start, ep_end, ent, ex, p_dir, p_vol, p_pin, p_net, p_ast, cl, av, day, SPR, PV, SWB, LOTX):
    """Quan ly theo ro: tong P&L ro (da chot + dang mo, lot demo) >= arm_usd -> bam dinh frac; <= -cut_usd -> cat ro.
    Dong het lenh dang mo theo gia dong M1 (sell tren Ask), bo cac lenh chua vao. Tra (ex_new, net_new, alive, fired)"""
    n = p_dir.shape[0]; exo = ex.copy(); net = p_net.copy(); alive = np.ones(n, np.bool_); fired = np.zeros(n, np.int8)
    for e in range(ep_start.shape[0]):
        s = ep_start[e]; f_ = ep_end[e]              # eps[s:f_] = vi the cua ro nay
        t0 = 10**15; t1 = 0
        for k in range(s, f_):
            q = eps[k]
            if ent[q] < t0: t0 = ent[q]
            if ex[q] > t1: t1 = ex[q]
        armed = False; pk = 0.0
        for t in range(t0, t1):
            tot = 0.0
            for k in range(s, f_):
                q = eps[k]; a = p_ast[q]
                if ex[q] <= t: tot += p_net[q]
                elif ent[q] <= t:
                    px = cl[a, t] if p_dir[q] > 0 else cl[a, t] + SPR[a]
                    tot += p_dir[q] * (px - p_pin[q]) * p_vol[q] * PV[a]
            tu = tot * LOTX
            if not armed:
                if arm_usd > 0 and tu >= arm_usd: armed = True; pk = tu
            else:
                if tu > pk: pk = tu
            go = False
            if armed and tu <= frac * pk: go = True
            if cut_usd > 0 and tu <= -cut_usd: go = True
            if go:
                for k in range(s, f_):
                    q = eps[k]; a = p_ast[q]
                    if ex[q] <= t: continue
                    if ent[q] > t: alive[q] = False; net[q] = 0.0; exo[q] = ent[q]; continue
                    px = cl[a, t] if p_dir[q] > 0 else cl[a, t] + SPR[a]
                    nights = day[t] - day[ent[q]]
                    net[q] = p_dir[q] * (px - p_pin[q]) * p_vol[q] * PV[a] - (SWB[a] * nights * p_vol[q] if p_dir[q] > 0 else 0.0)
                    exo[q] = t; fired[q] = 1
                break
    return exo, net, alive, fired

@njit(cache=True)
def portfolio(x_usd, block, order, ent, ex, net, alive, p_dir, p_vol, p_pin, p_ast, cl, av, day, SPR, PV, SWB, LOTX, T):
    """Danh muc: equity (da chot + dang mo, lot demo) tut x_usd tu dinh TRONG NGAY -> dong het, (block) khong vao lenh moi het ngay.
    Tra equity sim-lot theo phut, ex_new, net_new, alive_new, so lan kich hoat."""
    n = ent.shape[0]; eq = np.zeros(T); exo = ex.copy(); neto = net.copy(); al = alive.copy()
    openl = np.empty(n, np.int64); no = 0; nxt = 0; realized = 0.0; dpk = 0.0; cur_day = -1; blocked = False; fires = 0
    for t in range(T):
        if day[t] != cur_day:
            cur_day = day[t]; blocked = False; dpk = -1e18
        k = 0
        while k < no:
            q = openl[k]
            if exo[q] <= t: realized += neto[q]; openl[k] = openl[no-1]; no -= 1
            else: k += 1
        while nxt < n and ent[order[nxt]] <= t:
            q = order[nxt]; nxt += 1
            if not al[q]: continue
            if blocked:
                al[q] = False; neto[q] = 0.0; exo[q] = ent[q]; continue
            if exo[q] > t: openl[no] = q; no += 1
            else: realized += neto[q]
        fl = 0.0
        for k in range(no):
            q = openl[k]; a = p_ast[q]
            px = cl[a, t] if p_dir[q] > 0 else cl[a, t] + SPR[a]
            fl += p_dir[q] * (px - p_pin[q]) * p_vol[q] * PV[a]
        e = realized + fl; eq[t] = e
        if dpk < -1e17: dpk = e
        if e > dpk: dpk = e
        if x_usd > 0 and (e - dpk) * LOTX <= -x_usd and no > 0:
            fires += 1
            for k in range(no):
                q = openl[k]; a = p_ast[q]
                px = cl[a, t] if p_dir[q] > 0 else cl[a, t] + SPR[a]
                nights = day[t] - day[ent[q]]
                neto[q] = p_dir[q] * (px - p_pin[q]) * p_vol[q] * PV[a] - (SWB[a] * nights * p_vol[q] if p_dir[q] > 0 else 0.0)
                exo[q] = t; realized += neto[q]
            no = 0
            if block: blocked = True
            eq[t] = realized; dpk = realized
    return eq, exo, neto, al, fires
