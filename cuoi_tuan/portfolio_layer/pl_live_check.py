# Kiem logic lop chung dang chay (he_layer.cap_decide/trail_decide) so voi pl_sim (numba) tren cung cache deals 12 he.
import os, sys, numpy as np
P = os.environ.get('PL_DIR', '/workspace/brain2_pl'); sys.path.insert(0, P + '/backtest_portfolio_layer'); sys.path.insert(0, P + '/may_vps/he_2911')
import pl_run as R
from he_layer import cap_decide, trail_decide
from pl_sim import PV, SPR
DX = dict(cap_g=.25, cap_u=7, bk_mode=1, tr_start=2, tr_dist=1)
def live(A, cap=(.25, 7.0), arm=2.0, give=1.0):
    tmin, cl, lo, hi, av, atr, d, vol, pin, net, sy, ast, ent, ex, ep, first, NE = A
    T = len(tmin); NP = len(d); st = np.zeros(NE, int); opn = []; nxt = 0; bal = 0.0; peak = [0.0, 0.0]
    ec = np.zeros(T); ew = np.zeros(T); tp = []
    for t in range(T):
        keep = []
        for p in opn:
            if ex[p] <= t: bal += net[p]; tp.append(net[p])
            else: keep.append(p)
        opn = keep
        while nxt < NP and ent[nxt] <= t:
            p = nxt; nxt += 1; e = ep[p]; a = ast[p]
            if ex[p] < t or st[e]: continue
            s = sum(vol[q] for q in opn if ast[q] == a)
            if not cap_decide(s, 0.0, vol[p], cap[a]):
                if first[e] == p: st[e] = 1
                continue
            opn.append(p)
        Fc = [0.0, 0.0]; Fw = [0.0, 0.0]; X = [0.0, 0.0]; nn = [0, 0]
        for q in opn:
            a = ast[q]; v = vol[q] * PV[a]
            if d[q] > 0: Fc[a] += (cl[a, t] - pin[q]) * v; Fw[a] += (lo[a, t] - pin[q]) * v
            else: Fc[a] += (pin[q] - cl[a, t] - SPR[a]) * v; Fw[a] += (pin[q] - hi[a, t] - SPR[a]) * v
            X[a] += atr[a, t] * v; nn[a] += 1
        for g in (0, 1):
            if nn[g] == 0: peak[g] = 0.0; continue
            peak[g], hit = trail_decide(peak[g], Fc[g], X[g], arm, give)
            if hit and av[g, t]:
                keep = []
                for q in opn:
                    if ast[q] == g and av[g, t]:
                        px = cl[g, t] if d[q] > 0 else cl[g, t] + SPR[g]; pnl = d[q] * (px - pin[q]) * vol[q] * PV[g]
                        bal += pnl; tp.append(pnl); st[ep[q]] = 2
                    else: keep.append(q)
                opn = keep; peak[g] = 0.0
                Fc[g] = Fw[g] = 0.0
        ec[t] = bal + Fc[0] + Fc[1]; ew[t] = bal + Fw[0] + Fw[1]
    tp = np.array(tp); pk = np.maximum.accumulate(np.maximum(ec, 0))
    return dict(net=round(float(ec[-1])), dd=round(float((pk - ew).max())), pf=round(float(tp[tp > 0].sum() / -tp[tp < 0].sum()), 2), n=len(tp))
s = R.metrics(R.run(DX), 0, len(R.idx)); print('pl_sim  layer:', dict(net=s['net'], dd=s['dd_eq'], pf=s['pf'], n=s['so_lenh']))
print('he_layer logic:', live(R.BASE))
