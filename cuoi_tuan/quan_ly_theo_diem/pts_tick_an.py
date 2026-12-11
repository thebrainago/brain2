# Doc ket qua tick (tick_pts.py) -> bang cung dang voi pts_pos_grid_*.csv
import sys, json; sys.path.insert(0, '.')
import numpy as np, pandas as pd
from pts_cells import grid
def summarize(path, out):
    T = pd.read_csv(path, parse_dates=['tin', 'tout']); rows = []; split = pd.Timestamp('2026-09-01')
    lab_fam = {}
    for a in (0, 1):
        for fam, c, lab in grid(a): lab_fam[(a, lab)] = (fam, c)
    import os
    if os.path.exists('/workspace/pts/cmb_cells.json'):
        for a_, fam_, c_, lab_ in json.load(open('/workspace/pts/cmb_cells.json')): lab_fam[(int(a_), lab_)] = ((('CMB-' + c_[0] + ('R' if ' R(' in lab_ else '')) if fam_ == 'CMB' else fam_), tuple(c_))
    def st(net, tin, tout):
        o = np.argsort(tout.values, kind='stable'); n = net.values[o]; eq = np.cumsum(n); dd = float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max())
        gl = -n[n < 0].sum(); isn = net[tin < split].sum()
        return dict(n=len(net), net=float(net.sum()), IS=float(isn), OOS=float(net.sum() - isn), DD=dd, PF=float(n[n > 0].sum() / gl) if gl > 0 else 99.0, win=float((net > 0).mean() * 100))
    for nm, g in T.groupby('name', sort=False):
        a = int(g.asset.iloc[0]); rows.append(dict(sys=nm, fam='BASE', cell='BASE', hits=0, **st(g.net, g.tin, g.tout)))
        for (aa, lab), (fam, c) in lab_fam.items():
            if aa != a: continue
            col = f'{a}|{lab}'
            if col not in g.columns: continue
            net = g[col]
            rows.append(dict(sys=nm, fam=fam, cell=lab, hits=int((abs(net - g.net) > 1e-9).sum()), params=json.dumps(c), **st(net, g.tin, g.tout)))
    pd.DataFrame(rows).to_csv(out, index=False); return len(rows)
if __name__ == '__main__': print(summarize(sys.argv[1], sys.argv[2]))
