# -*- coding: utf-8 -*-
"""pl_prep.py - chuẩn bị dữ liệu cho lớp quản lý chung (portfolio layer) của 12 hệ sách Cân bằng 29/11.
Nguồn: deals MT5 100% tick thật từng hệ (XM GOLD.i# / US500Cash#, 01/06–25/11/2026, đã gồm spread + swap thật của XM),
giá M1 + basis y như backtest_gop_2911/gop_2911.py. Lot quy về lot DEMO hiện tại (×1,5, vốn tham chiếu 10.000 USD).
Ra: cache npz (không commit) gồm mảng vị thế + giá M1 hai tài sản trên một trục thời gian chung."""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'backtest_gop_2911'))
import gop_2911 as G
# lot demo đang chạy (he_lots ×1,5, README he_2911)
DEMO_LOT = {'g2': .03, 'x1': .02, 'xs2': .09, 'xs4': .08, 'xs6': .08, 'xs7': .12, 'xs10': .12,
            'u13': 1.67, 'u12': 1.29, 'u2': 1.05, 'up1': 1.41, 'up2': 1.61}
SYSN = list(G.SYS)

def positions(k, idx_ns):
    d = G.load_deals(k); lot_run = G.SYS[k][1]; m = DEMO_LOT[k] / lot_run; a = 0 if G.asset(k) == 'XAU' else 1
    q = []; out = []
    for r in d.itertuples():
        if r.dir == 'in':
            q.append([r.t, 1 if r.type == 'buy' else -1, r.vol, r.price])
        else:
            rem = r.vol
            while rem > 1e-9 and q:
                p = q[0]; v = min(p[2], rem); fr = v / r.vol
                out.append((p[0], r.t, p[1], v * m, p[3], r.price, (r.profit + r.swap + r.comm) * fr * m))
                p[2] -= v; rem -= v
                if p[2] <= 1e-9: q.pop(0)
    P = pd.DataFrame(out, columns=['tin', 'tout', 'dir', 'vol', 'pin', 'pout', 'net'])
    P['sys'] = SYSN.index(k); P['asset'] = a
    P['ent'] = np.searchsorted(idx_ns, P.tin.values.astype('datetime64[ns]').astype(np.int64), side='right') - 1
    P['ex'] = np.searchsorted(idx_ns, P.tout.values.astype('datetime64[ns]').astype(np.int64), side='right') - 1
    P['ex'] = np.maximum(P.ex, P.ent)
    return P

def atr_h1(D):
    h = D.resample('1h').agg({'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last'}).dropna()
    tr = np.maximum(h.high - h.low, np.maximum((h.high - h.close.shift()).abs(), (h.low - h.close.shift()).abs()))
    a = tr.rolling(14).mean().shift(1)            # ATR14 H1 của các giờ đã đóng
    a.index = a.index + pd.Timedelta(hours=1)
    return a

def main(cache):
    bars = {}; bas = {}
    for a, ks in (('XAU', [k for k in SYSN if G.asset(k) == 'XAU']), ('US500', [k for k in SYSN if G.asset(k) == 'US500'])):
        D = G.load_bars(a); bs, inr, r = G.basis_series(a, D, ks); bars[a] = D; bas[a] = bs
    idx = bars['XAU'].index.union(bars['US500'].index); idx = idx[idx >= '2026-05-31']
    idx_ns = idx.values.astype('datetime64[ns]').astype(np.int64)
    arr = {}
    for j, a in enumerate(('XAU', 'US500')):
        D = bars[a]; b = bas[a].reindex(D.index, method='ffill').bfill()
        av = D.index.isin(idx); X = D.reindex(idx).ffill().bfill(); bb = b.reindex(idx).ffill().bfill().values
        arr['cl%d' % j] = X.close.values + bb; arr['lo%d' % j] = X.low.values + bb; arr['hi%d' % j] = X.high.values + bb
        arr['av%d' % j] = idx.isin(D.index)
        arr['atr%d' % j] = atr_h1(D).reindex(idx, method='ffill').bfill().values
    P = pd.concat([positions(k, idx_ns) for k in SYSN]).sort_values(['ent', 'sys']).reset_index(drop=True)
    P = P[P.ent >= 0].reset_index(drop=True)
    # đợt (episode): các lệnh của cùng một hệ đóng cùng phút = một rổ
    P['ep'] = P.groupby(['sys', 'ex']).ngroup()
    arr['tmin'] = (idx_ns // 60_000_000_000).astype(np.int64)
    for c in ('dir', 'vol', 'pin', 'net', 'sys', 'asset', 'ent', 'ex', 'ep'): arr['p_' + c] = P[c].values
    np.savez_compressed(cache, idx_ns=idx_ns, **arr)
    P.to_csv(cache.replace('.npz', '_positions.csv'), index=False)
    return P

if __name__ == '__main__':
    cache = sys.argv[1] if len(sys.argv) > 1 else '/workspace/portfolio_layer/pl_cache.npz'
    P = main(cache); print(len(P), 'vi the; tong net demo USD', round(P.net.sum(), 2)); print(P.groupby('sys').net.agg(['count', 'sum']))
