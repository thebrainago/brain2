"""Y tuong 10: ghim cuoi phien (90 phut cuoi) ve Max Pain, khi long gamma. Du lieu: ban do sang cong bo cua gex-levels.com (ES, 76 phien)."""
import numpy as np, pandas as pd, json, urllib.request
from gexlib import *
D = '/workspace/gex_bt/data/'; ET = 'America/New_York'; CS = 0.4
j = json.load(open(D + 'pub_es.json'))  # tai bang curl tu api.gex-levels.com/public/history?symbol=ES
R = pd.DataFrame(j['rows']); R['date'] = pd.to_datetime(R.date)
print('published rows', len(R), R.date.min().date(), R.date.max().date(), 'max_pain>0:', (R.max_pain > 0).sum(), R.regime.value_counts().to_dict())
R = R[R.max_pain > 0].copy()
es1 = load_intra(D + 'es_1h.csv'); es5 = load_intra(D + 'es_5m.csv')
rows = []
for _, r in R.iterrows():
    d = r.date.tz_localize(ET)
    t0 = d + pd.Timedelta(hours=14, minutes=30); t1 = d + pd.Timedelta(hours=16)
    P0e = P1e = np.nan
    if t0 in es5.index and (t1 - pd.Timedelta(minutes=5)) in es5.index:
        P0e = es5.loc[t0].open; P1e = es5.loc[t1 - pd.Timedelta(minutes=5)].close
    # ES 1h: 15:00 -> 16:00 (60 phut cuoi); loai phien lech gia cong bo vs ES=F > 12 diem (doi hop dong / co so)
    P0s = P1s = np.nan; ob = d + pd.Timedelta(hours=9)
    if (d + pd.Timedelta(hours=15)) in es1.index and ob in es1.index:
        if abs(es1.loc[ob].close - r.spot) <= 12:   # thanh 09:00 dong 10:00 ~ gan thoi diem cong bo
            P0s = es1.loc[d + pd.Timedelta(hours=15)].open; P1s = es1.loc[d + pd.Timedelta(hours=15)].close
    rows.append(dict(date=r.date, lg=r.regime == 'positive_gamma', mp=r.max_pain, P0e=P0e, P1e=P1e, P0s=P0s, P1s=P1s))
X = pd.DataFrame(rows)
out = {}
def analyse(tag, P0, P1, T, lg, date):
    ok = ~(np.isnan(P0) | np.isnan(P1) | np.isnan(T))
    P0, P1, T, lg, date = P0[ok], P1[ok], T[ok], lg[ok], date[ok]
    off = T - P0; mv = P1 - P0
    m = np.sign(off) * mv - CS
    df = pd.DataFrame(dict(date=date, pnl=m, lg=lg, toward=(np.abs(P1 - T) < np.abs(P0 - T))))
    res = []
    for nm, d2 in ((tag + '_all', df), (tag + '_LG', df[df.lg]), (tag + '_SG', df[~df.lg])):
        s = summ(d2); s['name'] = nm; s['toward%'] = d2.toward.mean() * 100 if len(d2) else np.nan; s['dist_med'] = float(np.median(np.abs(off[(d2.index.values)]))) if len(d2) else np.nan; res.append(s)
    # placebo: hoan vi do lech (T-P0) giua cac phien
    k = int(lg.sum()); obs = df[df.lg].pnl.mean()
    nul = []
    for _ in range(10000):
        o2 = RNG.permutation(off); mm = (np.sign(o2) * mv - CS)[lg]; nul.append(mm.mean())
    res[1]['p'] = pval(np.array(nul), obs, 'greater')
    return res
X = X.reset_index(drop=True)
out['es1h'] = analyse('MP_ES1h_last60', X.P0s.values, X.P1s.values, X.mp.values, X.lg.values, X.date.values)
out['es5m'] = analyse('MP_ES5m', X.P0e.values, X.P1e.values, X.mp.values, X.lg.values, X.date.values)
for k, v in out.items():
    print(k); print(pd.DataFrame(v).round(3).to_string())
out['period'] = [str(R.date.min().date()), str(R.date.max().date())]
out['n_rows'] = len(R); out['n_lg'] = int(R.regime.eq('positive_gamma').sum())
json.dump(out, open('/workspace/gex_bt/res_pin.json', 'w'), default=float, indent=1)

