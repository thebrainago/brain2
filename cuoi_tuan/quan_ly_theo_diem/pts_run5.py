# To hop linh hoat (ATR / diem / %TK, san-tran, bac thang, giu % dinh, che do thi truong). Chon tren IS (06-08), nhan neu OOS (09-11) cung hon goc.
import sys, json; sys.path.insert(0, '.')
import numpy as np, pandas as pd
from pts_data import load; from pts_core import *; from pts_params import cell_params; from pts_cells import combo_grid
d = load(); n = len(d['dir']); S = d['S']; pvp = PV[d['ast']]
REG = ((1, 1), (1.3, 0.8), (1.3, 1), (1, 0.8), (0.8, 1.3))
def run_cells(grid_, tag):
    rows = []
    for s, nm in enumerate(NAMES):
        m = d['sys'] == s; ids = np.where(m)[0].astype(np.int64); ast = int(d['ast'][m][0])
        if tag == 'base' and False: pass
        b = stats(d['net'][m], d['ex'][m], d['ent'][m], S); rows.append(dict(sys=nm, fam='BASE', cell='BASE', hits=0, **b))
        for fam, c, lab in grid_(ast):
            arm, lock, dist, frac, step, arm1, lock1 = cell_params(fam, c, d['atr_e'], d['vol'], pvp, n, d['ratio'])
            ex, net, mfe, hit = mgx(ids, arm, lock, dist, frac, step, arm1, lock1, 0.2, 0, d['hi'], d['lo'], d['op'], d['av'], d['ent'], d['ex'], d['dir'], d['vol'], d['pin'], d['net'], d['ast'], d['day'], SPR, PV, SWB)
            st = stats(net[m], ex[m], d['ent'][m], S); rows.append(dict(sys=nm, fam='CMB-' + c[0], cell=lab, hits=int(hit[m].sum()), params=json.dumps(c), **st))
    return pd.DataFrame(rows)
if __name__ == '__main__':
    R0 = run_cells(lambda a: combo_grid(a), 'plain')
    # che do thi truong chi ap len o tot nhat theo IS (OOS>0) cua moi he/ho -> toi da 4 bien the moi o
    best = []
    for nm in NAMES:
        g = R0[R0.sys == nm]; b = g[g.fam == 'BASE'].iloc[0]
        for fam in ('CMB-A', 'CMB-B'):
            h = g[g.fam == fam].copy(); h['dIS'] = h.IS - b.IS; h['dOOS'] = h.OOS - b.OOS
            r = h.sort_values('dIS', ascending=False).iloc[0]; best.append((nm, fam, r.cell, json.loads(r.params)))
    ast_of = {NAMES[s]: int(d['ast'][d['sys'] == s][0]) for s in range(12)}
    allg = {}
    for hi, lo in REG[1:]:
        for nm, fam, lab, c in best:
            cc = list(c); 
            if c[0] == 'A': cc[7], cc[8] = hi, lo
            else: cc[6], cc[7] = hi, lo
            allg.setdefault(nm, []).append(('CMB', tuple(cc), f'{lab} R({hi},{lo})'))
    rows = []
    for s, nm in enumerate(NAMES):
        m = d['sys'] == s; ids = np.where(m)[0].astype(np.int64)
        for fam, c, lab in allg[nm]:
            arm, lock, dist, frac, step, arm1, lock1 = cell_params(fam, c, d['atr_e'], d['vol'], pvp, n, d['ratio'])
            ex, net, mfe, hit = mgx(ids, arm, lock, dist, frac, step, arm1, lock1, 0.2, 0, d['hi'], d['lo'], d['op'], d['av'], d['ent'], d['ex'], d['dir'], d['vol'], d['pin'], d['net'], d['ast'], d['day'], SPR, PV, SWB)
            st = stats(net[m], ex[m], d['ent'][m], S); rows.append(dict(sys=nm, fam='CMB-' + c[0] + 'R', cell=lab, hits=int(hit[m].sum()), params=json.dumps(c), **st))
    R = pd.concat([R0, pd.DataFrame(rows)]); R.to_csv('pts_cmb_grid.csv', index=False)
    # regime cells list for tick (JSON)
    cells = [[ast_of[nm], fam, list(c), lab] for nm, L in allg.items() for fam, c, lab in L]
    seen = set(); out = []
    for a in (0, 1):
        for fam, c, lab in combo_grid(a): out.append([a, fam, list(c), lab])
    for x in cells:
        if (x[0], x[3]) not in seen: seen.add((x[0], x[3])); out.append(x)
    json.dump(out, open('/workspace/pts/cmb_cells.json', 'w')); print('cells for tick', len(out))
    # tom tat
    pd.set_option('display.width', 250)
    for nm in NAMES:
        g = R[R.sys == nm]; b = g[g.fam == 'BASE'].iloc[0]; line = []
        for fam in ('CMB-A', 'CMB-B', 'CMB-AR', 'CMB-BR'):
            h = g[g.fam == fam].copy()
            if not len(h): continue
            h['dIS'] = h.IS - b.IS; h['dOOS'] = h.OOS - b.OOS; r = h.sort_values('dIS', ascending=False).iloc[0]
            line.append(f"{fam}: {r.cell} net {r.net:.0f} dIS {r.dIS:.0f} dOOS {r.dOOS:.0f} okboth={(r.dIS>0 and r.dOOS>0)} cells_ok {(np.minimum(h.dIS,h.dOOS)>0).sum()}/{len(h)}")
        print(nm, 'base', round(b.net)); [print('   ', l) for l in line]
