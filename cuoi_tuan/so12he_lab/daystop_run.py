import os, sys, numpy as np
sys.path.insert(0, os.environ['PL_DIR'] + '/backtest_portfolio_layer'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pl_run as R, pl_sim_dd as F
def M(kw, A=R.BASE):
    r = F.sim(F.pvec(**kw), *A); a = R.metrics(r, 0, len(R.idx)); i = R.metrics(r, 0, R.SPLIT); o = R.metrics(r, R.SPLIT, len(R.idx))
    return 'net %6.0f DD %5.0f PF %.2f ND %5.1f | IS ND %5.1f | OOS net %6.0f DD %5.0f ND %5.1f | stops %d' % (a['net'], a['dd_eq'], a['pf'], a['net_dd'], i['net_dd'], o['net'], o['dd_eq'], o['net_dd'], r[7][7])
L1 = dict(cap_g=.25, cap_u=7, bk_mode=1, tr_start=2, tr_dist=1)       # lop cu
L2 = dict(cap_g=.20, cap_u=6, bk_mode=1, tr_start=1.5, tr_dist=1)     # lop moi (demo 0,40/12)
for nm, L in (('nen', {}), ('lop cu 0.25/7 tr2/1', L1), ('lop moi 0.20/6 tr1.5/1', L2)):
    for ds in (0, 2, 2.5, 3, 4, 5):
        print('%-24s dung ngay %-4s' % (nm, ds), M(dict(L, day_stop=ds)))
