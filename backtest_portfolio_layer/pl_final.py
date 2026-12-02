# -*- coding: utf-8 -*-
"""pl_final.py - so sánh nền vs các bộ đề xuất, lân cận tham số, tương quan vàng/SPX, xuất equity H1 cho biểu đồ."""
import json, numpy as np, pandas as pd
from pl_run import run, metrics, idx, SPLIT, MON, OUT, row
R1 = dict(cap_g=.2, cap_u=6)
DX = dict(cap_g=.25, cap_u=7, bk_mode=1, tr_start=2, tr_dist=1)   # ĐỀ XUẤT: giữa vùng ổn định (g 0,2–0,3 × u 6–8 có trail đều DD 1.390–1.401)
CAND = {'nen': {}, 'DE_XUAT': DX, 'R1_tran_lot': R1, 'R2_tran_lot+trail_ro': dict(R1, bk_mode=1, tr_start=2, tr_dist=1),
        'R3_tran_lot+max3': dict(R1, max_same=3), 'R4_tran_lot+trail+max3': dict(R1, bk_mode=1, tr_start=2, tr_dist=1, max_same=3)}
rows = [row(k, 'de_xuat', v) for k, v in CAND.items()]
S = pd.DataFrame(rows); S.to_csv(f'{OUT}/so_sanh_de_xuat.csv', index=False)
nb = []
for g in (.15, .2, .25, .3):
    for u in (5, 6, 7, 8):
        for tr in (0, 1):
            kw = dict(cap_g=g, cap_u=u); kw.update(dict(bk_mode=1, tr_start=2, tr_dist=1) if tr else {})
            nb.append(row('g%g_u%g%s' % (g, u, '_trail' if tr else ''), 'lan_can', kw))
for s_, d_ in ((1.5, .75), (1.5, 1), (2, .75), (2, 1.25), (2.5, 1), (3, 1)):
    nb.append(row('R1_trail%g_%g' % (s_, d_), 'lan_can', dict(R1, bk_mode=1, tr_start=s_, tr_dist=d_)))
N = pd.DataFrame(nb); N.to_csv(f'{OUT}/lan_can.csv', index=False)
# tương quan lãi/lỗ ngày vàng vs SPX (nền)
eg = run(dict(cap_u=1e-6))[0]; eu = run(dict(cap_g=1e-6))[0]
dg = pd.Series(eg, idx).resample('1D').last().dropna().diff(); du = pd.Series(eu, idx).resample('1D').last().dropna().diff()
j = pd.concat([dg, du], axis=1).dropna(); j = j[(j.iloc[:, 0] != 0) | (j.iloc[:, 1] != 0)]
corr = float(j.corr().iloc[0, 1])
mg = metrics(run(dict(cap_u=1e-6)), 0, len(idx)); mu = metrics(run(dict(cap_g=1e-6)), 0, len(idx))
# theo tháng + equity H1
mon = {}; eqs = {}
for k in ('nen', 'DE_XUAT'):
    r = run(CAND[k]); mon[k] = [metrics(r, MON[i], MON[i + 1])['net'] for i in range(len(MON) - 1)]
    mon[k + '_dd'] = [metrics(r, MON[i], MON[i + 1])['dd_eq'] for i in range(len(MON) - 1)]
    eqs[k] = pd.Series(r[0], idx).resample('1h').last().dropna(); eqs[k + '_xau'] = pd.Series(r[1], idx).resample('1h').min().dropna()
E = pd.DataFrame(eqs).ffill(); E.index.name = 'thoi_gian_utc'; E.round(1).to_csv(f'{OUT}/equity_h1.csv')
M = pd.DataFrame(mon, index=['2026-06', '2026-07', '2026-08', '2026-09', '2026-10', '2026-11']); M.to_csv(f'{OUT}/thang.csv')
W = pd.read_csv(f'{OUT}/walk_forward.csv')
J = dict(khung='deals 01/06–25/11/2026, lot demo ×1,5, vốn 10.000 USD, IS 06–08, OOS 09–11', tuong_quan_ngay_vang_spx=round(corr, 3),
         vang_rieng=mg, spx_rieng=mu, de_xuat=S.to_dict('records'), walk_forward=W.to_dict('records'),
         wf_tong=dict(test_net=float(W.test_net.sum()), nen_net=float(W.nen_net.sum()), test_dd_max=float(W.test_dd.max()), nen_dd_max=float(W.nen_dd.max())))
json.dump(J, open(f'{OUT}/tong_hop.json', 'w'), ensure_ascii=False, indent=1, default=str)
pd.set_option('display.width', 250)
c = ['ten', 'net', 'dd_eq', 'dd_dong', 'net_dd', 'pf', 'is_net', 'is_dd_eq', 'is_net_dd', 'oos_net', 'oos_dd_eq', 'oos_net_dd', 'oos_pf', 'ky_quy_dinh', 'lot_vang_max', 'lot_spx_max', 'so_lenh', 'vi_the_max', 'hoi_phuc_ngay', 'bo', 'dong_som']
print(S[c].to_string()); print('corr', corr, mg, mu); print(M.to_string()); print(J['wf_tong'])
