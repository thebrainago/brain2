# Quan ly von cho so 12 he (lop moi 0.20/6 tr1.5/1). Trong so tinh tren IS (06-08), bao ca ky va OOS (09-11).
import numpy as np, pandas as pd
from book_lib import *
IS_END = pd.Timestamp('2026-09-01')
day = lambda r: pd.Series(np.diff(np.r_[0, r[0]]), index=R.idx).groupby(R.idx.date).sum()
solo = [sim({}, np.eye(NS)[i]) for i in range(NS)]
st = []
for i in range(NS):
    m = R.metrics(solo[i], 0, R.SPLIT); d = day(solo[i]); d = d[d.index < IS_END.date()]
    st.append(dict(he=SYSN[i], is_net=m['net'], is_dd=max(m['dd_eq'], 1), std=d.std()))
S = pd.DataFrame(st).set_index('he'); print(S.round(1).to_string())
def norm(w): w = np.clip(np.asarray(w, float), 0, None); return w * NS / w.sum()
W = {'deu lot (nen)': np.ones(NS),
     'nghich bien dong (1/std)': norm(1 / S['std']),
     'risk parity (1/DD)': norm(1 / S.is_dd),
     'theo net/DD': norm((S.is_net / S.is_dd).clip(lower=0)),
     'can net/DD': norm(np.sqrt((S.is_net / S.is_dd).clip(lower=0))),
     'top5 x1.25': np.array([1.25 if s in ('xs2', 'x1', 'xs6', 'xs7', 'u13') else 1 for s in SYSN]),
     'top5 x1.25 (chuan hoa tong)': norm([1.25 if s in ('xs2', 'x1', 'xs6', 'xs7', 'u13') else 1 for s in SYSN]),
     'vang x1.25': np.array([1.25 if i < 7 else 1 for i in range(NS)]),
     'US500 x1.25': np.array([1.25 if i >= 7 else 1 for i in range(NS)])}
def row(nm, r):
    a = R.metrics(r, 0, len(R.idx)); o = R.metrics(r, R.SPLIT, len(R.idx)); i = R.metrics(r, 0, R.SPLIT)
    print('%-34s net %6.0f DD %5.0f PF %.2f ND %5.1f | IS ND %5.1f | OOS net %6.0f DD %5.0f ND %5.1f' % (nm, a['net'], a['dd_eq'], a['pf'], a['net_dd'], i['net_dd'], o['net'], o['dd_eq'], o['net_dd']))
print('\n-- trong so tinh (trong lop moi)')
for nm, w in W.items(): row(nm, sim(L2, w))
for nm in ('top5 x1.25', 'nghich bien dong (1/std)'):
    row(nm + ' + tran 0.25/7', sim(dict(L2, cap_g=.25, cap_u=7), W[nm]))
# ---- dong (hau xu ly theo ngay, xap xi: bo qua tuong tac voi tran) ----
print('\n-- dong theo von / bien dong (hau xu ly lai ngay cua nen, DD theo equity cuoi ngay)')
d0 = day(sim(L2)); idx = pd.to_datetime(d0.index)
def met(p, nm):
    e = p.cumsum(); dd = (np.maximum.accumulate(np.maximum(e, 0)) - e).max(); o = p[idx >= IS_END]; eo = o.cumsum(); ddo = (np.maximum.accumulate(np.maximum(eo, 0)) - eo).max()
    gp = p[p > 0].sum(); gl = -p[p < 0].sum()
    print('%-34s net %6.0f DDngay %5.0f PFngay %.2f ND %5.1f | OOS net %6.0f DD %5.0f ND %5.1f' % (nm, e.iloc[-1], dd, gp / gl, e.iloc[-1] / dd, eo.iloc[-1], ddo, eo.iloc[-1] / ddo))
met(d0, 'deu lot (nen, theo ngay)')
for cap in (1.25, 1.5, 2.0, 99):
    f = []; eq = 10000.0; mon = None; k = 1.0
    for t, v in d0.items():
        if t.month != mon: mon = t.month; k = min(cap, eq / 10000.0)
        f.append(k); eq += v * k
    met(d0 * np.array(f), 'lai kep thang, tran x%s' % (cap if cap < 99 else 'khong'))
for tgt_q in (0.5, 0.75):
    vol = d0.rolling(20, min_periods=10).std().shift(1); tgt = vol[idx < IS_END].quantile(tgt_q)
    for mx in (1.5, 2.0):
        k = (tgt / vol).clip(upper=mx).fillna(1.0); met(d0 * k, 'nham bien dong q%.2f tran x%.1f' % (tgt_q, mx))
