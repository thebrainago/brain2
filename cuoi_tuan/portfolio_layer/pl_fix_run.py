import sys, numpy as np; import os; sys.path.insert(0, os.environ.get('PL_DIR', '/workspace/brain2_pl') + '/backtest_portfolio_layer'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pl_run as R, pl_prep, pl_sim_fix as F
def M(kw, A=R.BASE):
    r = F.sim(F.pvec(**kw), *A); a = R.metrics(r, 0, len(R.idx)); o = R.metrics(r, R.SPLIT, len(R.idx)); return (a['net'], a['dd_eq'], a['pf'], o['net'], o['dd_eq'])
U2 = pl_prep.SYSN.index('u2'); A = list(R.BASE); m = (A[10] == U2); A[7] = A[7].copy(); A[9] = A[9].copy(); A[7][m] *= .5; A[9][m] *= .5
DX = dict(cap_g=.25, cap_u=7, bk_mode=1, tr_start=2, tr_dist=1)
for n, kw, B in (('nen', {}, R.BASE), ('u2x0.5', {}, A), ('chi tran', dict(cap_g=.25, cap_u=7), R.BASE), ('chi trailing', dict(bk_mode=1, tr_start=2, tr_dist=1), R.BASE),
                 ('lop chung', DX, R.BASE), ('lop chung+u2x0.5', DX, A), ('tran+u2x0.5', dict(cap_g=.25, cap_u=7), A)):
    print(n, M(kw, B))
for s_, d_ in ((1, .5), (1.5, 1), (3, 1), (2, .5), (3, 1.5)): print('lop tr %g/%g' % (s_, d_), M(dict(DX, tr_start=s_, tr_dist=d_)))
for g, u in ((.2, 6), (.25, 6), (.3, 8), (.2, 7)): print('tran %g/%g' % (g, u), M(dict(DX, cap_g=g, cap_u=u)))
