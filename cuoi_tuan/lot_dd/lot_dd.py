# -*- coding: utf-8 -*-
"""lot_dd.py - bang lot theo DD muc tieu 30/50/70% von cho so 12 he tren Exness cent real (pl_sim_fix, deals tick that M4 XM, 06-11/2026).
m = he so rui ro so voi sim (m=1: lot = DEMO_LOT cho 10.000 USD, lot cent = DEMO_LOT * m * von/100). Tran lop chung = 0,20*m / 6*m, trailing 1,5/1.
Lam tron XUONG buoc 0,01 (vang min 0,01; US500c min 0,14, duoi min thi dung min). Du phong: +0,30 USD vang, +0,5 diem US500 moi lenh vao (gia vao xau di + tru tien).
Dung: PL_DIR=... PL_CACHE=... python lot_dd.py"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ghep_he_moi'))
from ghep_lib import *
import pl_prep
SYSN = pl_prep.SYSN; DL = np.array([pl_prep.DEMO_LOT[k] for k in SYSN]); AST = np.array([0 if k[0] != 'u' else 1 for k in SYSN])
SLIP = np.array([0.30, 0.5]); PV = np.array([100.0, 1.0]); HZ = 1.73   # he so ky han 12 thang = MC99 / DD lich su (p5_grid may nha, trung vi 1,73; khop DD sim m=2: 28,0% vs 28,0%)
A0 = arrays(P0.copy())
def with_slip(A):
    B = list(A); B[8] = B[8] + B[6] * SLIP[B[11]]; B[9] = B[9] - SLIP[B[11]] * B[7] * PV[B[11]]; return B
A1 = with_slip(A0)
def lots_for(C, m):
    x = DL * m * C / 100.0; out = []; hit = []
    for i in range(len(DL)):
        mn = 0.01 if AST[i] == 0 else 0.14
        v = np.floor(x[i] / 0.01 + 1e-9) * 0.01
        h = v < mn - 1e-9; out.append(mn if h else round(v, 2)); hit.append(h)
    return np.array(out), np.array(hit)
def dd_book(C, m, A):
    lot, hit = lots_for(C, m); w = lot / (DL * C / 100.0)
    B = list(A); B[7] = A[7] * w[A[10]]; B[9] = A[9] * w[A[10]]
    r = simm(dict(cap_g=0.20 * m, cap_u=6 * m, bk_mode=1, tr_start=1.5, tr_dist=1), B); mm = met(r)
    return mm['dd_eq'] / 100.0, mm['net'] / 100.0, lot, hit   # % von (ref 10.000 USD -> /100)
GRID = [round(x, 2) for x in np.r_[np.arange(0.1, 1.0, 0.05), np.arange(1.0, 3.0, 0.1), np.arange(3.0, 8.01, 0.25)]]
CAPS = [30, 50, 100, 200, 500, 1000]; TGT = [30, 50, 70]
# DD rieng tung he phu o m = 1 (% von ung voi notional = von): IBS vang XM 2016-26 M4 DD 856/10.000; IBS US500 u5 21,0%; V19 1% + D1EMA200 11,3%
EX = dict(ibs_vang=8.6, ibs_us500=21.0, v19=11.3)
res = []
for C in CAPS:
    for m in GRID:
        d0, n0, lot, hit = dd_book(C, m, A0); d1, n1, _, _ = dd_book(C, m, A1)
        cons = max(d0, d1) * HZ
        ex_q = (sum((v * m) ** 2 for v in EX.values())) ** .5; tot_q = (cons ** 2 + ex_q ** 2) ** .5; tot_lin = cons + sum(EX.values()) * m
        res.append(dict(C=C, m=m, dd_nom=d0, dd_slip=d1, dd_cons=cons, net_pct=n1, tot_q=tot_q, tot_lin=tot_lin, nmin=int(hit.sum()), lots=' '.join('%s:%.2f' % (k, v) for k, v in zip(SYSN, lot)) , mins=','.join(k for k, h in zip(SYSN, hit) if h)))
df = pd.DataFrame(res); df.to_csv('lot_dd_grid.csv', index=False)
rows = []
for C in CAPS:
    for T in TGT:
        for col, nm in (('dd_cons', '12he'), ('tot_q', '14he+V19')):
            s = df[(df.C == C) & (df[col] <= T)]
            if len(s) == 0: rows.append(dict(C=C, T=T, set=nm, m=None)); continue
            b = s.loc[s.m.idxmax()]; rows.append(dict(C=C, T=T, set=nm, m=b.m, dd_cons=round(b.dd_cons, 1), dd_nom=round(b.dd_nom, 1), dd_slip=round(b.dd_slip, 1), net6=round(b.net_pct), tot_lin=round(b.tot_lin), nmin=b.nmin, mins=b.mins, lots=b.lots))
R_ = pd.DataFrame(rows); R_.to_csv('lot_dd_bang.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 200)
print(R_[R_.set == '12he'].drop(columns=['lots']).to_string(index=False)); print(R_[R_.set != '12he'][['C', 'T', 'm', 'dd_cons', 'nmin']].to_string(index=False))
d1 = df[(df.m == 1) & (df.C == 1000)].iloc[0]; print('m=1 C=1000: nom %.1f slip %.1f cons %.1f net6 %.0f%%' % (d1.dd_nom, d1.dd_slip, d1.dd_cons, d1.net_pct))
