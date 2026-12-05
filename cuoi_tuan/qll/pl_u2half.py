# -*- coding: utf-8 -*-
"""pl_u2half.py - lop quan ly chung (backtest_portfolio_layer, nhanh grok/portfolio-layer) chay cung u2 x0,5.
Chay: PL_DIR=/duong/dan/backtest_portfolio_layer python3 pl_u2half.py  (can cache pl_cache.npz nhu pl_run.py)."""
import os, sys, json, numpy as np
sys.path.insert(0, os.environ.get('PL_DIR', '/workspace/brain2_pl/backtest_portfolio_layer'))
import pl_run as R, pl_prep
U2 = pl_prep.SYSN.index('u2')
A = list(R.BASE); m = (A[10] == U2)
A[7] = A[7].copy(); A[9] = A[9].copy(); A[7][m] *= .5; A[9][m] *= .5
DX = dict(cap_g=.25, cap_u=7, bk_mode=1, tr_start=2, tr_dist=1)
def row(name, kw, base):
    r = R.run(kw, base); a = R.metrics(r, 0, len(R.idx)); i = R.metrics(r, 0, R.SPLIT); o = R.metrics(r, R.SPLIT, len(R.idx))
    mon = [R.metrics(r, R.MON[j], R.MON[j + 1]) for j in range(len(R.MON) - 1)]
    return dict(ten=name, net=a['net'], dd=a['dd_eq'], pf=a['pf'], net_dd=a['net_dd'], is_net=i['net'], is_dd=i['dd_eq'],
                oos_net=o['net'], oos_dd=o['dd_eq'], oos_net_dd=o['net_dd'], lot_vang_max=a['lot_vang_max'], lot_spx_max=a['lot_spx_max'],
                so_lenh=a['so_lenh'], dd_thang_max=max(x['dd_eq'] for x in mon), lai_thang=[x['net'] for x in mon])
rows = [row('nen', {}, R.BASE), row('u2x0.5', {}, A), row('lop_chung', DX, R.BASE), row('lop_chung+u2x0.5', DX, A)]
for g in (.2, .25, .3):
    for u in (6, 7, 8):
        rows.append(row('lc+u2x0.5 g%g u%g' % (g, u), dict(DX, cap_g=g, cap_u=u), A))
for s_, d_ in ((1.5, 1), (2.5, 1), (2, .75), (2, 1.25)):
    rows.append(row('lc+u2x0.5 trail %g/%g' % (s_, d_), dict(DX, tr_start=s_, tr_dist=d_), A))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pl_u2half.json')
json.dump(rows, open(out, 'w'), ensure_ascii=False, indent=1)
for x in rows: print(x)
