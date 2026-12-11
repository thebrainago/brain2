# Luoi quan ly tung lenh (theo DIEM / USD / %TK / ATR / hybrid) tren 12 he r5L, M1 06-11/2026
import sys; sys.path.insert(0,'.')
import numpy as np, pandas as pd, json
from pts_data import load; from pts_core import *; from pts_params import cell_params; from pts_cells import grid
d = load(); n = len(d['dir']); S = d['S']
pvp = PV[d['ast']]; SLIP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.2; PESS = int(sys.argv[2]) if len(sys.argv) > 2 else 0
rows = []
for s, nm in enumerate(NAMES):
    m = d['sys'] == s; ids = np.where(m)[0].astype(np.int64); ast = int(d['ast'][m][0])
    b = stats(d['net'][m], d['ex'][m], d['ent'][m], S); rows.append(dict(sys=nm, fam='BASE', cell='BASE', hits=0, **b))
    for fam, c, lab in grid(ast):
        arm, lock, dist, frac, step, arm1, lock1 = cell_params(fam, c, d['atr_e'], d['vol'], pvp, n)
        ex, net, mfe, hit = mgx(ids, arm, lock, dist, frac, step, arm1, lock1, SLIP, PESS, d['hi'], d['lo'], d['op'], d['av'], d['ent'], d['ex'], d['dir'], d['vol'], d['pin'], d['net'], d['ast'], d['day'], SPR, PV, SWB)
        st = stats(net[m], ex[m], d['ent'][m], S); rows.append(dict(sys=nm, fam=fam, cell=lab, hits=int(hit[m].sum()), params=json.dumps(c), **st))
    print(nm, flush=True)
df = pd.DataFrame(rows); df.to_csv(f'pts_pos_grid_slip{SLIP}_p{PESS}.csv', index=False); print(len(df))
