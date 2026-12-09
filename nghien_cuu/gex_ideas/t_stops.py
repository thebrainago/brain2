"""Y tuong 6 (phan 2): stop theo EM (>=1/4 sigma) vs stop co dinh, tren ES=F 1h (2024-07 -> 2026-12)."""
import numpy as np, pandas as pd, json
from gexlib import *
D = '/workspace/gex_bt/data/'
h1 = load_intra(D + 'es_1h.csv'); h1['sd'] = session_date(h1.index)
vix = pd.read_csv(D + 'vix_d.csv', index_col=0, parse_dates=True)['close']
vixd = vix.copy(); vixd.index = vixd.index.normalize()
def cost(p): return 0.4 * p / 7000
ev = []
for sd, g in h1.groupby('sd'):
    if len(g) < 12: continue
    pv = vixd[vixd.index < sd]
    if not len(pv): continue
    v = pv.iloc[-1]; o = g.open.iloc[0]; sg = o * v / 100 / np.sqrt(252); cs = cost(o)
    H = g.high.values; L = g.low.values; C = g.close.values; ce = C[-1]
    for side, lvl in (('U', o + sg), ('D', o - sg)):
        hit = np.where((H >= lvl) if side == 'U' else (L <= lvl))[0]
        if not len(hit): continue
        i0 = hit[0]
        ev.append(dict(date=sd, side=side, sg=sg, lvl=lvl, cs=cs, H=H[i0:], L=L[i0:], ce=ce))
print('events', len(ev), 'sessions', h1.sd.nunique())
def run(e, s):
    """tra pnl cua lenh fade voi stop s (None = khong stop). Bar vao lenh cung bi kiem tra stop (bao thu)."""
    if e['side'] == 'U':   # short
        if s is not None and (e['H'] >= e['lvl'] + s).any(): return -s - e['cs']
        return e['lvl'] - e['ce'] - e['cs']
    if s is not None and (e['L'] <= e['lvl'] - s).any(): return -s - e['cs']
    return e['ce'] - e['lvl'] - e['cs']
sgs = np.array([e['sg'] for e in ev]); med = float(np.median(0.25 * sgs))
cfgs = {'no_stop': lambda e: None, 'fixed_5pt': lambda e: 5.0, 'fixed_10pt': lambda e: 10.0, 'fixed_20pt': lambda e: 20.0,
        'fixed_median(0.25sg)=%.1fpt' % med: lambda e: med, 'EM_0.25sg': lambda e: 0.25 * e['sg'],
        'EM_0.5sg': lambda e: 0.5 * e['sg'], 'EM_1.0sg': lambda e: 1.0 * e['sg']}
P = {}
for k, f in cfgs.items(): P[k] = np.array([run(e, f(e)) for e in ev])
dates = np.array([e['date'] for e in ev]); order = np.argsort(dates)
tab = []
for k, x in P.items():
    s = summ(pd.DataFrame(dict(date=dates, pnl=x))); s['name'] = k; tab.append(s)
t = pd.DataFrame(tab)
def cmp(a, b, alt='greater'):
    d = P[a] - P[b]; return dict(a=a, b=b, mean_diff=d.mean(), p=signflip(d, alt=alt), n=len(d))
medk = [k for k in P if k.startswith('fixed_median')][0]
cmps = [cmp('EM_0.25sg', 'fixed_5pt'), cmp('EM_0.25sg', medk), cmp('EM_0.5sg', 'fixed_10pt'), cmp('EM_0.25sg', 'no_stop')]
print(t.round(3).to_string()); print(pd.DataFrame(cmps).round(4).to_string())
json.dump(dict(tab=tab, cmps=cmps, n=len(ev), med=med, mean_sg=float(sgs.mean()), period=[str(dates.min())[:10], str(dates.max())[:10]]),
          open('/workspace/gex_bt/res_stops.json', 'w'), default=float, indent=1)
