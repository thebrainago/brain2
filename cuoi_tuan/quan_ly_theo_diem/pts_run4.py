# IBS US500 2016-2026: quan ly theo diem/USD/%/ATR tren H1 (2016-2026) va M15 (2018-05 ->). IBS demo = 1.9 lot.
import sys; sys.path.insert(0, '.')
import numpy as np, pandas as pd, json
from pts_core import mgx, stats; from pts_params import cell_params, LOTX, BAL; from pts_cells import grid
PV1 = np.array([1.0]); SPR1 = np.array([0.0]); SWB1 = np.array([1.578]); LOT = 1.9
def wilder(h, l, c, k=14):
    pc = np.r_[c[0], c[:-1]]; tr = np.maximum(h-l, np.maximum(abs(h-pc), abs(l-pc))); a = np.full(len(tr), np.nan); a[k] = tr[1:k+1].mean()
    for i in range(k+1, len(tr)): a[i] = (a[i-1]*(k-1)+tr[i])/k
    return a
def deals(path):
    x = pd.read_csv(path); x['t'] = pd.to_datetime(x.time, format='%Y.%m.%d %H:%M:%S'); P = []; cur = None
    for r in x.itertuples():
        if r.dir == 'in': cur = r
        elif cur is not None: P.append(dict(tin=cur.t, tout=r.t, pin=cur.price, pout=r.price)); cur = None
    return pd.DataFrame(P)
H1 = pd.read_csv('/workspace/us500bt/US500Cash_H1.csv', parse_dates=['time']).set_index('time')
M15 = pd.read_csv('/workspace/us500bt/US500Cash_M15.csv', parse_dates=['time']).set_index('time')
A1 = pd.Series(wilder(H1.high.values, H1.low.values, H1.close.values), index=H1.index)
P = deals('/workspace/ghep/ibs_h5_deals.csv')
P['nights'] = [(b.normalize()-a.normalize()).days for a, b in zip(P.tin, P.tout)]
P['atr_e'] = A1.values[np.clip(np.searchsorted(A1.index.values, P.tin.values.astype('datetime64[ns]'), side='right') - 2, 0, len(A1) - 1)]
def build(bars, P, label):
    bi = bars.index.values
    ent = np.searchsorted(bi, P.tin.values.astype('datetime64[ns]'), side='right') - 1
    ex = np.searchsorted(bi, P.tout.values.astype('datetime64[ns]'), side='right') - 1
    ok = (ent >= 0) & (ex > ent) & np.isfinite(P.atr_e.values)
    p = P[ok].reset_index(drop=True); ent = ent[ok]; ex = ex[ok]
    vol = np.full(len(p), LOT/LOTX)                       # lot sim = demo/2 de dung chung cell_params; net nhan lai 2 khi bao cao
    net = ((p.pout - p.pin).values - 1.578 * p.nights.values) * vol
    day = (bars.index.view('int64') // (86400 * 10**9)).astype(np.int64)
    return dict(label=label, p=p, ent=ent.astype(np.int64), ex=ex.astype(np.int64), vol=vol, net=net, hi=bars.high.values[None, :], lo=bars.low.values[None, :], op=bars.open.values[None, :],
                av=np.ones((1, len(bars)), np.bool_), day=day, dir=np.ones(len(p), np.int64), pin=p.pin.values, ast=np.zeros(len(p), np.int64), atr=p.atr_e.values)
def run(D, split, slip=0.2, pess=0):
    n = len(D['dir']); ids = np.arange(n, dtype=np.int64); rows = []
    tin = D['p'].tin.values; isi = D['p'].tin.values < split; S_ = 0
    def st(net, ex):
        o = np.argsort(ex, kind='stable'); nn = net[o]; eq = np.cumsum(nn); dd = float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max())
        gl = -nn[nn < 0].sum()
        return dict(n=n, net=2*net.sum(), IS=2*net[isi].sum(), OOS=2*net[~isi].sum(), DD=2*dd, PF=float(nn[nn>0].sum()/gl) if gl > 0 else 99.0, win=float((net>0).mean()*100))
    rows.append(dict(cell='BASE', fam='BASE', hits=0, **st(D['net'], D['ex'])))
    X = list(grid(1))
    for p in (1.5, 2, 3):
        for f in (0.5, 0.6, 0.7): X.append(('PCT', (p, f, 0), f'PCT arm{p}% khoa{int(f*100)}%'))
        for g in (0.2, 0.3, 0.5): X.append(('PCT', (p, 0, g), f'PCT arm{p}% giveback{g}%'))
    for a in (40, 50, 60, 80):
        for dd in (10, 15, 20, 30): X.append(('PTS', (a, dd, 0), f'PTS arm{a} dist{dd}'))
    for fam, c, lab in X:
        arm, lock, dist, frac, step, arm1, lock1 = cell_params(fam, c, D['atr'], D['vol'], 1.0, n)
        e, nt, _, h = mgx(ids, arm, lock, dist, frac, step, arm1, lock1, slip, pess, D['hi'], D['lo'], D['op'], D['av'], D['ent'], D['ex'], D['dir'], D['vol'], D['pin'], D['net'], D['ast'], D['day'], SPR1, PV1, SWB1)
        rows.append(dict(cell=lab, fam=fam, hits=int(h.sum()), **st(nt, e)))
    return pd.DataFrame(rows)
if __name__ == '__main__':
    out = []
    for lab, bars, f, split in (('H1 2016-2026', H1, P, np.datetime64('2024-01-01')), ('M15 2018-05->2026', M15, P[P.tin >= '2018-05-11'], np.datetime64('2024-01-01'))):
        D = build(bars, f, lab); med = np.sort(D['p'].tin.values)[len(D['p'])//2]
        for sp_name, sp in (('2024', np.datetime64('2024-01-01')), ('median', med)):
            R = run(D, sp); R.insert(0, 'split', sp_name); R.insert(0, 'data', lab); out.append(R)
        print(lab, 'n', len(D['p']), 'median date', pd.Timestamp(med).date())
    R = pd.concat(out); R.to_csv('pts_ibs.csv', index=False)
    pd.set_option('display.width', 250)
    for (dta, spl), g in R.groupby(['data', 'split']):
        b = g[g.fam == 'BASE'].iloc[0]; h = g[g.fam != 'BASE'].copy(); h['dIS'] = h.IS - b.IS; h['dOOS'] = h.OOS - b.OOS; h['mm'] = np.minimum(h.dIS, h.dOOS)
        print(f'\n== {dta} split {spl} BASE net {b.net:.0f} IS {b.IS:.0f} OOS {b.OOS:.0f} DD {b.DD:.0f} n={b.n:.0f}  ok cells {(h.mm>0).sum()}/{len(h)}')
        for fam, q in h.groupby('fam'):
            r = q.sort_values('mm', ascending=False).iloc[0]; print(f'  {fam:4s} best {r.cell:40s} net {r.net:7.0f} IS {r.IS:6.0f} OOS {r.OOS:6.0f} DD {r.DD:5.0f} hits {r.hits:3.0f} mm {r.mm:6.0f} ok {(q.mm>0).sum()}/{len(q)}')
