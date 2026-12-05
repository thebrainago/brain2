# -*- coding: utf-8 -*-
"""pl_sim.py - mô phỏng lớp quản lý chung cho 12 hệ (numba, từng phút M1, mark-to-market).
Mỗi vị thế lấy nguyên điểm vào/ra/lãi thật từ deals từng hệ (đã gồm spread, swap XM). Lớp chung chỉ được:
  - KHÔNG cho vào (bỏ cả rổ của hệ đó), giảm lot, hoặc gộp vào rổ đang mở của hệ khác (thoát cùng lúc với rổ kia);
  - đóng sớm theo giá đóng nến M1 (lệnh bán đóng ở giá Ask = Bid + spread);
  - bỏ tầng nhồi khi vượt trần lot / ký quỹ.
Khi lớp chung đóng sớm một rổ, các tầng sau của rổ đó cũng không vào nữa (EA không còn rổ để nhồi)."""
import numpy as np
from numba import njit

PV = np.array([100.0, 1.0])      # USD / 1 lot / 1 đơn vị giá: XAUUSDm 100 oz, US500m 1
SPR = np.array([0.25, 0.6])
# chỉ số tham số
PN = ['max_same', 'dist_g', 'dist_u', 'dist_atr', 'act', 'red', 'bk_mode', 'bk_tp', 'bk_sl', 'tr_start', 'tr_dist',
      'max_hold', 'stuck_age', 'stuck_loss', 'stuck_mode', 'pool_frac', 'cap_g', 'cap_u', 'mcap', 'lev', 'day_stop']
DEF = dict(max_same=99, dist_g=0, dist_u=0, dist_atr=0, act=0, red=0.5, bk_mode=0, bk_tp=0, bk_sl=0, tr_start=0, tr_dist=0,
           max_hold=0, stuck_age=0, stuck_loss=0, stuck_mode=0, pool_frac=0.5, cap_g=0, cap_u=0, mcap=0, lev=200, day_stop=0)
def pvec(**kw):
    d = dict(DEF); d.update(kw); return np.array([float(d[k]) for k in PN])

@njit(cache=False)
def sim(prm, tmin, cl, lo, hi, av, atr, p_dir, p_vol, p_pin, p_net, p_sys, p_ast, p_ent, p_ex, p_ep, ep_first, ep_n):
    T = tmin.shape[0]; NP = p_dir.shape[0]
    max_same = prm[0]; dist_g = prm[1]; dist_u = prm[2]; dist_atr = prm[3]; act = int(prm[4]); red = prm[5]
    bk_mode = int(prm[6]); bk_tp = prm[7]; bk_sl = prm[8]; tr_start = prm[9]; tr_dist = prm[10]
    max_hold = prm[11]; st_age = prm[12]; st_loss = prm[13]; st_mode = int(prm[14]); pool_frac = prm[15]
    cap = np.array([prm[16], prm[17]]); mcap = prm[18]; lev = prm[19]; day_stop = prm[20]
    curday = -1; day_eq0 = 10000.0; stopped = False; n_daystop = 0; last_ec = 0.0
    ec = np.zeros(T); ew = np.zeros(T); bl = np.zeros(T); mg = np.zeros(T); lots = np.zeros((T, 2))
    ep_state = np.zeros(ep_n, np.int64)      # 0 chưa/đang, 1 bị bỏ, 2 bị lớp chung đóng
    ep_mult = np.ones(ep_n); ep_partner = -np.ones(ep_n, np.int64); ep_open = np.zeros(ep_n, np.int64)
    mult = np.zeros(NP); isopen = np.zeros(NP, np.bool_)
    opn = np.empty(NP, np.int64); no = 0
    tr_t = np.zeros(4 * NP, np.int64); tr_p = np.zeros(4 * NP); nt = 0
    n_open_tot = 0; n_skip = 0; n_red = 0; n_merge = 0; n_force = 0
    bal = 0.0; pool = 0.0; nxt = 0
    peakF = np.zeros(3); maxpos = 0
    for t in range(T):
        dday = tmin[t] // 1440
        if dday != curday:
            curday = dday; day_eq0 = 10000.0 + last_ec; stopped = False
        # 1) đóng tự nhiên (theo deals) + rổ gộp có đối tác đã đóng
        k = 0
        while k < no:
            p = opn[k]; e = p_ep[p]; a = p_ast[p]; close = False; mkt = False
            if p_ex[p] <= t: close = True
            elif ep_partner[e] >= 0 and ep_open[ep_partner[e]] == 0:
                if av[a, t]: close = True; mkt = True
            if close:
                if mkt:
                    px = cl[a, t] if p_dir[p] > 0 else cl[a, t] + SPR[a]
                    pnl = p_dir[p] * (px - p_pin[p]) * p_vol[p] * mult[p] * PV[a]
                else:
                    pnl = p_net[p] * mult[p]
                bal += pnl; tr_t[nt] = t; tr_p[nt] = pnl; nt += 1
                if pnl > 0: pool += pnl * pool_frac
                isopen[p] = False; ep_open[e] -= 1; opn[k] = opn[no - 1]; no -= 1
            else:
                k += 1
        # 2) vào lệnh mới
        while nxt < NP and p_ent[nxt] <= t:
            p = nxt; nxt += 1; e = p_ep[p]; a = p_ast[p]
            if p_ex[p] < t: continue
            if ep_state[e] != 0: continue
            if stopped:
                ep_state[e] = 1; n_skip += 1; continue
            if ep_first[e] == p:
                # đếm rổ hệ KHÁC cùng tài sản cùng chiều đang mở + khoảng cách gần nhất
                seen = np.zeros(32, np.int64); ns = 0; dmin = 1e18; near = -1
                for kk in range(no):
                    q = opn[kk]
                    if p_ast[q] == a and p_dir[q] == p_dir[p] and p_sys[q] != p_sys[p]:
                        if seen[p_sys[q]] == 0: seen[p_sys[q]] = 1; ns += 1
                        dd = abs(p_pin[q] - p_pin[p])
                        if dd < dmin: dmin = dd; near = q
                if ns >= max_same:
                    ep_state[e] = 1; n_skip += 1; continue
                thr = dist_g if a == 0 else dist_u
                if dist_atr > 0: thr = max(thr, dist_atr * atr[a, t])
                if near >= 0 and thr > 0 and dmin < thr:
                    if act == 0:
                        ep_state[e] = 1; n_skip += 1; continue
                    elif act == 1:
                        ep_mult[e] = red; n_red += 1
                    else:
                        ep_partner[e] = p_ep[near]; n_merge += 1
            m = ep_mult[e]
            if cap[a] > 0:
                s = 0.0
                for kk in range(no):
                    q = opn[kk]
                    if p_ast[q] == a: s += p_vol[q] * mult[q]
                if s + p_vol[p] * m > cap[a] + 1e-9:
                    if ep_first[e] == p: ep_state[e] = 1
                    n_skip += 1; continue
            if mcap > 0:
                s = 0.0; fl = 0.0
                for kk in range(no):
                    q = opn[kk]; s += p_vol[q] * mult[q] * PV[p_ast[q]] * cl[p_ast[q], t] / lev
                s += p_vol[p] * m * PV[a] * cl[a, t] / lev
                eq = 10000.0 + bal
                if s > mcap / 100.0 * eq:
                    if ep_first[e] == p: ep_state[e] = 1
                    n_skip += 1; continue
            mult[p] = m; isopen[p] = True; ep_open[e] += 1; opn[no] = p; no += 1; n_open_tot += 1
        # 3) thả nổi
        Fc = np.zeros(2); Fw = np.zeros(2); ex = np.zeros(2); marg = 0.0; lt = np.zeros(2)
        for kk in range(no):
            q = opn[kk]; a = p_ast[q]; v = p_vol[q] * mult[q] * PV[a]
            if p_dir[q] > 0:
                Fc[a] += (cl[a, t] - p_pin[q]) * v; Fw[a] += (lo[a, t] - p_pin[q]) * v
            else:
                Fc[a] += (p_pin[q] - cl[a, t] - SPR[a]) * v; Fw[a] += (p_pin[q] - hi[a, t] - SPR[a]) * v
            ex[a] += v; marg += v * cl[a, t] / lev; lt[a] += p_vol[q] * mult[q]
        # 4) đóng chung: rổ theo tài sản (1) hoặc cả sách (2)
        if no == 0:
            peakF[0] = 0.0; peakF[1] = 0.0; peakF[2] = 0.0
        if bk_mode > 0 and no > 0:
            for g in range(2 if bk_mode == 1 else 1):
                if bk_mode == 1:
                    F = Fc[g]; X = atr[g, t] * ex[g]; okav = av[g, t]; has = ex[g] > 0
                else:
                    F = Fc[0] + Fc[1]; X = atr[0, t] * ex[0] + atr[1, t] * ex[1]; okav = av[0, t] or av[1, t]; has = no > 0
                if not has:
                    peakF[g] = 0.0; continue
                if F > peakF[g]: peakF[g] = F
                hit = False
                if bk_tp > 0 and F >= bk_tp: hit = True
                if bk_sl > 0 and F <= -bk_sl: hit = True
                if tr_dist > 0 and peakF[g] >= tr_start * X and F <= peakF[g] - tr_dist * X and peakF[g] > 0: hit = True
                if hit and okav:
                    k = 0
                    while k < no:
                        q = opn[k]; a = p_ast[q]
                        if (bk_mode == 2 or a == g) and av[a, t]:
                            px = cl[a, t] if p_dir[q] > 0 else cl[a, t] + SPR[a]
                            pnl = p_dir[q] * (px - p_pin[q]) * p_vol[q] * mult[q] * PV[a]
                            bal += pnl; tr_t[nt] = t; tr_p[nt] = pnl; nt += 1
                            if pnl > 0: pool += pnl * pool_frac
                            ep_state[p_ep[q]] = 2; ep_open[p_ep[q]] -= 1; isopen[q] = False; opn[k] = opn[no - 1]; no -= 1; n_force += 1
                        else:
                            k += 1
                    peakF[g] = 0.0
        # 5) giữ quá lâu / kẹt lệnh
        if (max_hold > 0 or st_age > 0) and no > 0:
            k = 0
            while k < no:
                q = opn[k]; a = p_ast[q]; e = p_ep[q]
                age = tmin[t] - tmin[p_ent[q]]
                px = cl[a, t] if p_dir[q] > 0 else cl[a, t] + SPR[a]
                f1 = p_dir[q] * (px - p_pin[q]) * p_vol[q] * mult[q] * PV[a]
                cut = False
                if max_hold > 0 and age >= max_hold: cut = True
                if st_age > 0 and age >= st_age and f1 <= -st_loss:
                    if st_mode == 1: cut = True
                    elif st_mode == 2 and pool > 0:
                        fr = min(1.0, pool / (-f1)) if f1 < 0 else 0.0
                        if fr > 0.05 and av[a, t]:
                            pnl = f1 * fr; bal += pnl; pool += pnl; tr_t[nt] = t; tr_p[nt] = pnl; nt += 1
                            mult[q] = mult[q] * (1 - fr)
                if cut and av[a, t]:
                    bal += f1; tr_t[nt] = t; tr_p[nt] = f1; nt += 1
                    ep_state[e] = 2; ep_open[e] -= 1; isopen[q] = False; opn[k] = opn[no - 1]; no -= 1; n_force += 1
                else:
                    k += 1
        # 6) dung lo ngay: equity xau nhat trong phut <= equity dau ngay*(1-day_stop%) -> dong het o gia xau nhat, khong vao lai trong ngay
        if day_stop > 0 and no > 0 and not stopped:
            Fw2 = 0.0
            for kk in range(no):
                q = opn[kk]; a = p_ast[q]; v = p_vol[q] * mult[q] * PV[a]
                Fw2 += (lo[a, t] - p_pin[q]) * v if p_dir[q] > 0 else (p_pin[q] - hi[a, t] - SPR[a]) * v
            if 10000.0 + bal + Fw2 <= day_eq0 * (1 - day_stop / 100.0):
                k = 0
                while k < no:
                    q = opn[k]; a = p_ast[q]
                    px = lo[a, t] if p_dir[q] > 0 else hi[a, t] + SPR[a]
                    pnl = p_dir[q] * (px - p_pin[q]) * p_vol[q] * mult[q] * PV[a]
                    bal += pnl; tr_t[nt] = t; tr_p[nt] = pnl; nt += 1
                    ep_state[p_ep[q]] = 2; ep_open[p_ep[q]] -= 1; isopen[q] = False; opn[k] = opn[no - 1]; no -= 1; n_force += 1
                stopped = True; n_daystop += 1
                Fc[0] = 0.0; Fc[1] = 0.0; Fw[0] = 0.0; Fw[1] = 0.0
        ec[t] = bal + Fc[0] + Fc[1]; ew[t] = bal + Fw[0] + Fw[1]; bl[t] = bal; mg[t] = marg; lots[t, 0] = lt[0]; lots[t, 1] = lt[1]
        last_ec = ec[t]
        if no > maxpos: maxpos = no
    cnt = np.array([n_open_tot, n_skip, n_red, n_merge, n_force, maxpos, nt, n_daystop])
    return ec, ew, bl, mg, lots, tr_t[:nt], tr_p[:nt], cnt

