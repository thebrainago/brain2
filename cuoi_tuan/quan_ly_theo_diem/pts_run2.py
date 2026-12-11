# Ro (theo %TK), danh muc (tut equity trong ngay), va bo cau hinh theo ho - M1, 06-11/2026
import sys, json; sys.path.insert(0,'.')
import numpy as np, pandas as pd
from pts_data import load; from pts_core import *; from pts_params import cell_params, LOTX, BAL; from pts_cells import grid
from pts_pick import pick
d = load(); n = len(d['dir']); S = d['S']; T = d['T']; pvp = PV[d['ast']]
GR = pd.read_csv('pts_pos_grid_slip0.2_p0.csv')
CELLS = {}; 
for a in (0, 1):
    for fam, c, lab in grid(a): CELLS[(a, lab)] = (fam, c)
import os
if os.path.exists('/workspace/pts/cmb_cells.json'):
    for a_, fam_, c_, lab_ in json.load(open('/workspace/pts/cmb_cells.json')): CELLS[(int(a_), lab_)] = (fam_, tuple(c_))
sys_ast = {s: int(d['ast'][d['sys'] == s][0]) for s in range(12)}
def apply_set(assign, slip=0.2, pess=0):
    """assign: {sys_idx: label|None}. Tra ex, net (mang day du)."""
    ex = d['ex'].copy(); net = d['net'].copy()
    for s, lab in assign.items():
        if lab is None: continue
        fam, c = CELLS[(sys_ast[s], lab)]; ids = np.where(d['sys'] == s)[0].astype(np.int64)
        arm, lock, dist, frac, step, arm1, lock1 = cell_params(fam, c, d['atr_e'], d['vol'], pvp, n, d['ratio'])
        e, nt, _, _ = mgx(ids, arm, lock, dist, frac, step, arm1, lock1, slip, pess, d['hi'], d['lo'], d['op'], d['av'], d['ent'], d['ex'], d['dir'], d['vol'], d['pin'], d['net'], d['ast'], d['day'], SPR, PV, SWB)
        m = d['sys'] == s; ex[m] = e[m]; net[m] = nt[m]
    return ex, net
ORDER = np.argsort(d['ent'], kind='stable').astype(np.int64)
def port(ex, net, alive=None, x_pct=0.0, block=1):
    al = np.ones(n, np.bool_) if alive is None else alive
    eq, exo, neto, al2, fires = portfolio(x_pct/100*BAL, block, ORDER, d['ent'], ex, net, al, d['dir'], d['vol'], d['pin'], d['ast'], d['cl'], d['av'], d['day'], SPR, PV, SWB, LOTX, T)
    pk = np.maximum.accumulate(np.maximum(eq, 0)); dd = float((pk - eq).max())
    # DD "da chot" theo thu tu dong lenh
    st = stats(neto, exo, d['ent'], S)
    # worst equity day-drop
    dayv = d['day']; ch = np.r_[0, np.flatnonzero(np.diff(dayv)) + 1, T]
    wd = max(float((np.maximum.accumulate(eq[a:b]) - eq[a:b]).max()) for a, b in zip(ch[:-1], ch[1:]) if b > a)
    return dict(net=float(neto.sum()), IS=float(eq[S-1]), OOS=float(eq[-1]-eq[S-1]), DD_mtm=dd, DD_closed=st['DD'], worst_day_dd=wd, fires=int(fires), PF=st['PF'], n=int(al2.sum())), exo, neto, al2
def sel(R, fam, mode='mm'):
    """chon o theo ho: mm = maximin 2 nua; is = chon theo IS; oos = chon theo OOS. None neu khong hon goc ca 2 nua (mm) / IS (is)"""
    out = {}
    for s, nm in enumerate(NAMES):
        g = GR[(GR.sys == nm)]; b = g[g.fam == 'BASE'].iloc[0]; h = g[g.fam == fam].copy()
        if fam == 'ALLPTS': h = g[g.fam.isin(['PTS'])].copy()
        h['dIS'] = h.IS - b.IS; h['dOOS'] = h.OOS - b.OOS; h['mm'] = np.minimum(h.dIS, h.dOOS)
        key = {'mm': 'mm', 'is': 'dIS', 'oos': 'dOOS'}[mode]; r = h.sort_values(key, ascending=False).iloc[0]
        out[s] = r.cell if r[key] > 0 and (mode != 'is' or r.dIS > 0) else None
    return out
if __name__ == '__main__':
    SETS = {'BASE': {}}
    live = {s: 'ATR 0/1.0/0.2' for s in (1, 7, 8, 10, 11)}; SETS['LIVE ATR 1/0.2'] = live
    prop = {0: 'ATR 0.2/0.3/0.2', 1: 'ATR 0.05/0.5/0.2', 8: 'ATR 0.05/1.0/0.2', 9: 'ATR 0/1.0/0.2', 10: 'ATR 0.05/0.7/0.2', 11: 'ATR 0.05/1.0/0.2', 7: 'ATR 0.05/0.7/0.2'}
    SETS['DE XUAT ATR (doc 22)'] = prop
    for fam, nmx in (('PTS', 'DIEM'), ('USD', 'USD'), ('PCT', '%TK'), ('ATR', 'ATR luoi'), ('HYB', 'HYBRID')):
        SETS[f'{nmx} maximin'] = sel(GR, fam, 'mm')
    rows = []; asg = {}
    for k, a in SETS.items():
        ex, net = apply_set(a); r, _, _, _ = port(ex, net); r['set'] = k; rows.append(r); asg[k] = {NAMES[s]: v for s, v in a.items() if v}
    R = pd.DataFrame(rows).set_index('set'); pd.set_option('display.width', 250); print(R.round(0).to_string())
    json.dump(asg, open('pts_sets.json', 'w'), ensure_ascii=False, indent=1); R.to_csv('pts_sets.csv')
    # walk-forward theo tung ho: chon theo IS -> OOS; chon theo OOS -> IS
    wf = []
    for fam in ('PTS', 'USD', 'PCT', 'ATR', 'HYB'):
        for mode in ('is', 'oos'):
            a = sel(GR, fam, mode); ex, net = apply_set(a); r, _, _, _ = port(ex, net); rb, _, _, _ = port(d['ex'], d['net'])
            wf.append(dict(fam=fam, chon_theo=mode.upper(), net=r['net'], d_net=r['net']-rb['net'], dIS=r['IS']-rb['IS'], dOOS=r['OOS']-rb['OOS'], DD=r['DD_mtm'], bDD=rb['DD_mtm'], nsys=sum(v is not None for v in a.values())))
    W = pd.DataFrame(wf); print(W.round(0).to_string(index=False)); W.to_csv('pts_wf.csv', index=False)
