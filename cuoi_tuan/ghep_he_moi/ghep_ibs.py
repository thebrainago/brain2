# -*- coding: utf-8 -*-
"""ghep_ibs.py - IBS R6 US500 bien the giu ngan: thong ke tu deals MT5 (2016-2026) + ghep vao sach 12 he (06-11/2026).
Dung: python ghep_ibs.py <deals_dir>   (file ibs_<ten>_deals.csv)"""
import sys, glob, os, numpy as np, pandas as pd
from ghep_lib import *
D = sys.argv[1] if len(sys.argv) > 1 else '/workspace/ghep'
FMT = '%Y.%m.%d %H:%M:%S'
def stats(f):
    d = pd.read_csv(f); o = d[d.dir == 'out']; n = len(o)
    pnl = (o.profit + o.swap + o.comm).values; sw = o.swap.sum(); gp = pnl[pnl > 0].sum(); gl = -pnl[pnl < 0].sum()
    bal = d.bal.values; pk = np.maximum.accumulate(bal); dd = float((pk - bal).max())
    t = pd.to_datetime(d.time, format=FMT); yrs = (t.iloc[-1] - t.iloc[0]).days / 365.25
    ent = d[d.dir == 'in'].reset_index(drop=True)
    hold = (pd.to_datetime(o.time.values, format=FMT) - pd.to_datetime(ent.time.values[:n], format=FMT)).total_seconds() / 86400
    price_pnl = o.profit.sum()
    return dict(lenh=n, net=round(pnl.sum()), truoc_swap=round(price_pnl), swap=round(sw), swap_pct=round(-sw / price_pnl * 100) if price_pnl > 0 else None, pf=round(gp / gl, 2),
                thang=round((pnl > 0).mean() * 100, 1), dd_dong=round(dd), cagr=round(((bal[-1] / 10000.0) ** (1 / yrs) - 1) * 100, 2), giu_tb_ngay=round(float(np.mean(hold)), 1))
rows = []
A0 = book_base(); r0 = simm(DX, A0); m0 = met(r0)
for f in sorted(glob.glob(os.path.join(D, 'ibs_*_deals.csv'))):
    nm = os.path.basename(f)[4:-10]
    if nm == 'base0': continue
    s = stats(f); s['run'] = nm
    P = load_positions(f, 1, 13, norm=False)
    if len(P):
        ri = simm({}, arrays(P)); r3 = add_sum(r0, ri); m3 = met(r3)
        r2 = simm(DX, arrays(pd.concat([P0, P], ignore_index=True))); m2 = met(r2)
        s.update(l6=len(P), ibs6_net=met(ri)['net'], ibs6_dd=met(ri)['dd_eq'], sach_net=m3['net'], sach_dd=m3['dd_eq'], sach_pf=m3['pf'], trong_net=m2['net'], trong_dd=m2['dd_eq'])
    rows.append(s)
df = pd.DataFrame(rows).set_index('run'); pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
print('sach goc: net %d DD %d' % (m0['net'], m0['dd_eq'])); print(df.to_string()); df.to_csv(os.path.join(D, 'ghep_ibs_ketqua.csv'))
