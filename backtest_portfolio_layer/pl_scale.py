# -*- coding: utf-8 -*-
"""pl_scale.py - nhân lot demo hiện tại (×1,5 đã làm tròn) thêm k = 1, 1.5, 2, 2.5, 3, 4.
Nền (không lớp chung) và đề xuất (trần lot tỷ lệ 0,25k / 7k + trailing ATR 2/1, không đổi hệ số ATR).
Vốn 10.000 USD, lot cố định, làm tròn nửa lên bước 0,01 (US500 tối thiểu 0,14)."""
import os, sys, json, math, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pl_sim import sim, pvec
from pl_prep import DEMO_LOT, SYSN, G
from pl_run import BASE, idx, SPLIT, OUT, metrics as base_metrics

START = 10000.0
LEV = 200.0
STEP = 0.01

def rnd(v, vmin):
    n = math.floor(v / STEP + 0.5 + 1e-12)
    return max(round(n * STEP, 8), vmin)

def lots_at(k):
    out = {}
    for nm, l0 in DEMO_LOT.items():
        vmin = 0.14 if G.asset(nm) == 'US500' else 0.01
        out[nm] = rnd(l0 * k, vmin)
    return out

def scale_arrays(k):
    L = lots_at(k)
    sc = np.ones(len(BASE[10]))
    for i, nm in enumerate(SYSN):
        sc[BASE[10] == i] = L[nm] / DEMO_LOT[nm]
    A = list(BASE)
    A[7] = BASE[7] * sc
    A[9] = BASE[9] * sc
    return A, L

def extra(r, i0, i1):
    ec, ew, bl, mg, lots, tt, tp, cnt = r
    e0 = 0.0 if i0 == 0 else ec[i0 - 1]
    e = ec[i0:i1] - e0
    w = ew[i0:i1] - e0
    b = bl[i0:i1] - (0.0 if i0 == 0 else bl[i0 - 1])
    m = mg[i0:i1]
    eqc = START + e
    eqw = START + w
    pk = np.maximum.accumulate(np.maximum(e, 0.0))
    ddv = pk - w
    i = int(ddv.argmax())
    dd = float(ddv[i])
    eq_at = START + float(pk[i])
    dd_pct = 100.0 * dd / eq_at if eq_at > 0 else 99.0
    dd_start = 100.0 * dd / START
    pkb = np.maximum.accumulate(np.maximum(b, 0.0))
    cdd = float((pkb - b).max())
    # margin level dùng equity xấu nhất trong nến
    ok = m > 1e-9
    ml = np.full(m.shape, np.inf)
    np.divide(eqw, m, out=ml, where=ok)
    ml = np.where(ok, ml * 100.0, np.inf)
    ml_min = float(ml.min()) if ok.any() else float('inf')
    mg_peak = float(m.max())
    blown = bool((eqw <= 0).any())
    mc100 = bool((ml < 100).any())
    so50 = bool((ml < 50).any()) or blown
    # ngày xấu nhất: từ đóng hôm trước đến equity xấu nhất trong ngày
    ix = idx[i0:i1]
    s_w = pd.Series(eqw, ix).resample('1D').min()
    s_c = pd.Series(eqc, ix).resample('1D').last()
    prev = s_c.shift(1).fillna(START + e[0])
    day = (s_w - prev.reindex(s_w.index)).dropna()
    worst = float(day.min()) if len(day) else 0.0
    worst_d = str(day.idxmin().date()) if len(day) else ''
    # hồi phục: khoảng dài nhất giữa hai đỉnh equity đóng
    hi = np.maximum.accumulate(e)
    newpk = np.r_[True, e[1:] > hi[:-1]]
    ts = ix[newpk].values
    ts = np.r_[ts, ix[-1].to_datetime64()]
    rec = float(np.diff(ts).max() / np.timedelta64(1, 'D')) if len(ts) > 1 else 0.0
    return dict(net=round(float(e[-1]), 0), dd=round(dd, 0), dd_pct_dinh=round(dd_pct, 1),
                dd_pct_von=round(dd_start, 1), dd_dong=round(cdd, 0),
                ky_quy=round(mg_peak, 0), muc_ky_quy_min=None if ml_min == float('inf') else round(ml_min, 1),
                canh_bao_100=mc100, ngung_50=so50, am_von=blown,
                ngay_xau=worst_d, lo_ngay=round(worst, 0), hoi_phuc=round(rec, 1),
                lot_vang=round(float(lots[i0:i1, 0].max()), 2), lot_spx=round(float(lots[i0:i1, 1].max()), 2),
                min_eq=round(float(eqw.min()), 0))

def row(k, ten, kw, A):
    r = sim(pvec(**kw), *A)
    all_ = extra(r, 0, len(idx))
    oos = extra(r, SPLIT, len(idx))
    d = dict(k=k, ten=ten)
    d.update(all_)
    d.update({('oos_' + x): oos[x] for x in ('net', 'dd', 'dd_pct_von', 'dd_pct_dinh')})
    d['stress15'] = round(all_['dd'] * 1.5, 0)
    d['stress20'] = round(all_['dd'] * 2.0, 0)
    d['stress15_pct'] = round(all_['dd_pct_von'] * 1.5, 1)
    d['stress20_pct'] = round(all_['dd_pct_von'] * 2.0, 1)
    d['song_15'] = all_['dd'] * 1.5 < START and not all_['ngung_50']
    d['song_20'] = all_['dd'] * 2.0 < START and not all_['ngung_50']
    return d

def main():
    rows = []; detail = {}
    for k in (1, 1.5, 2, 2.5, 3, 4):
        A, L = scale_arrays(k)
        cap = dict(cap_g=round(0.25 * k, 4), cap_u=round(7.0 * k, 4), bk_mode=1, tr_start=2, tr_dist=1)
        detail[str(k)] = dict(lots=L, cap_g=cap['cap_g'], cap_u=cap['cap_u'])
        rows.append(row(k, 'nen', {}, A))
        rows.append(row(k, 'de_xuat', cap, A))
    T = pd.DataFrame(rows)
    T.to_csv(os.path.join(OUT, 'nhan_lot.csv'), index=False)
    json.dump(dict(lot_theo_k=detail, ket_qua=T.to_dict('records'),
                   ghi_chu='Lot cố định, vốn 10.000, đòn bẩy 1:200. Trần đề xuất 0,25k / 7k, trailing ATR 2/1.'),
              open(os.path.join(OUT, 'nhan_lot.json'), 'w'), ensure_ascii=False, indent=1)
    pd.set_option('display.width', 280)
    pd.set_option('display.max_columns', 40)
    print(T.to_string(index=False))
    print(json.dumps(detail, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
