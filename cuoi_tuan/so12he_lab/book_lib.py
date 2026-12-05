import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.environ['PL_DIR'] + '/backtest_portfolio_layer'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pl_run as R, pl_prep, pl_sim_dd as F
SYSN = pl_prep.SYSN; NS = len(SYSN)
L2 = dict(cap_g=.20, cap_u=6, bk_mode=1, tr_start=1.5, tr_dist=1)
SYSARR = R.BASE[10]
def args(mult):
    A = list(R.BASE); m = np.asarray(mult, float)[SYSARR]
    A[7] = R.BASE[7] * m; A[9] = R.BASE[9] * m; return A
def sim(kw, mult=None):
    return F.sim(F.pvec(**kw), *(args(mult) if mult is not None else R.BASE))
W = list(zip(R.MON[:-1], R.MON[1:]))          # 6 thang 06..11
def summ(r):
    ec, ew = r[0], r[1]; out = {}
    a = R.metrics(r, 0, len(R.idx)); i = R.metrics(r, 0, R.SPLIT); o = R.metrics(r, R.SPLIT, len(R.idx))
    out.update(net=a['net'], dd=a['dd_eq'], pf=a['pf'], nd=a['net_dd'], is_net=i['net'], is_dd=i['dd_eq'], oos_net=o['net'], oos_dd=o['dd_eq'])
    for k, (s, e) in enumerate(W):
        b0 = ec[s - 1] if s > 0 else 0.0; x = ec[s:e] - b0; w = ew[s:e] - b0
        pk = np.maximum.accumulate(np.maximum(x, 0)); out[f'n{k}'] = float(x[-1]); out[f'd{k}'] = float((pk - w).max())
    return out
