# -*- coding: utf-8 -*-
"""ghep_v19.py - ghép V19 Donchian55 (deals MT5 tick) vào sổ 12 hệ. Dùng: python ghep_v19.py <deals_dir>"""
import sys, glob, os, numpy as np, pandas as pd
from ghep_lib import *
D = sys.argv[1] if len(sys.argv) > 1 else '/workspace/ghep'
SYSV = 12
def fmt(m): return '%7.0f %6.0f %5.2f %5d  OOS %6.0f/%5.0f' % (m['net'], m['dd_eq'], m['pf'], m['so_lenh'], 0, 0)
A0 = book_base(); r0 = simm(DX, A0); m0 = met(r0); o0 = met(r0, R.SPLIT)
print('sach 12 he + lop chung      : net %d DD %d PF %.2f lenh %d | OOS net %d DD %d' % (m0['net'], m0['dd_eq'], m0['pf'], m0['so_lenh'], o0['net'], o0['dd_eq']))
rows = []
for f in sorted(glob.glob(os.path.join(D, 'v19*_deals.csv'))):
    nm = os.path.basename(f).replace('_deals.csv', '')
    Pv = load_positions(f, 0, SYSV, norm=not any(k in nm for k in ('fix', 'ctl')))
    # (1) V19 một mình trong cửa sổ sổ sách, không lớp chung
    Av = arrays(Pv); rv = simm({}, Av); mv = met(rv); ov = met(rv, R.SPLIT)
    # (2) ghép trong lớp chung (V19 chịu trần vàng 0,25 như các hệ khác)
    Pm = pd.concat([P0, Pv], ignore_index=True); Am = arrays(Pm)
    r2 = simm(DX, Am); m2 = met(r2); o2 = met(r2, R.SPLIT)
    # (3) V19 ngoài lớp chung (magic riêng, như EA13): cộng equity độc lập
    r3 = add_sum(r0, rv); m3 = met(r3); o3 = met(r3, R.SPLIT)
    # tương quan lãi ngày
    day = lambda r: pd.Series(np.diff(np.r_[0, r[0]]), index=IDX).groupby(IDX.date).sum()
    cd = float(np.corrcoef(day(r0).values, day(rv).values)[0, 1])
    lot_max = float(Pv.vol.max())
    rows.append((nm, len(Pv), round(lot_max, 3), mv['net'], mv['dd_eq'], mv['pf'], m2['net'], m2['dd_eq'], m2['pf'], m3['net'], m3['dd_eq'], m3['pf'], o3['net'], o3['dd_eq'], round(cd, 2),
                 m3['net'] - m0['net'], m3['dd_eq'] - m0['dd_eq']))
df = pd.DataFrame(rows, columns=['run', 'lenh', 'lot_max', 'v19_net', 'v19_dd', 'v19_pf', 'tronglop_net', 'tronglop_dd', 'tronglop_pf', 'ngoailop_net', 'ngoailop_dd', 'ngoailop_pf',
                                 'ngoailop_oos_net', 'ngoailop_oos_dd', 'tuong_quan_ngay', 'd_net', 'd_dd'])
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30); print(df.to_string(index=False))
df.to_csv(os.path.join(D, 'ghep_v19_ketqua.csv'), index=False)
