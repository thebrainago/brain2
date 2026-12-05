# -*- coding: utf-8 -*-
"""ghep_lib.py - ghép deals của một hệ mới (từ báo cáo MT5) vào sổ 12 hệ bằng pl_sim_fix.
Cần: PL_DIR (checkout nhánh grok/portfolio-layer, để lấy pl_run/pl_prep) và pl_cache.npz + pl_cache_positions.csv (không commit).
Quy ước chuẩn hoá: lot của hệ mới quy về vốn tham chiếu 10.000 USD cố định (không lãi kép), giống cache 12 hệ:
  hệ_số = 10000 / số dư trước lệnh trong báo cáo test; vol và net của mỗi lệnh nhân hệ số đó."""
import os, sys, numpy as np, pandas as pd
PL = os.environ.get('PL_DIR', '/workspace/brain2_pl')
sys.path.insert(0, PL + '/backtest_portfolio_layer'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'portfolio_layer'))
import pl_run as R, pl_sim_fix as F
CACHE = os.environ.get('PL_CACHE', '/workspace/portfolio_layer/pl_cache.npz')
POS = CACHE.replace('.npz', '_positions.csv')
Z = np.load(CACHE); IDX = pd.to_datetime(Z['idx_ns']); IDX_NS = Z['idx_ns']
P0 = pd.read_csv(POS)
DX = dict(cap_g=.25, cap_u=7, bk_mode=1, tr_start=2, tr_dist=1)

def load_positions(csv, asset, sysid, norm=True, t0=None):
    """deals CSV (time, type, dir, vol, price, comm, swap, profit, bal) -> bảng vị thế như pl_cache_positions."""
    d = pd.read_csv(csv)
    d['t'] = pd.to_datetime(d.time, format='%Y.%m.%d %H:%M:%S').dt.tz_localize('Europe/Athens', ambiguous=False, nonexistent='shift_forward').dt.tz_convert('UTC').dt.tz_localize(None)
    out = []; q = None
    for r in d.itertuples():
        if r.dir == 'in': q = r
        elif q is not None:
            k = 10000.0 / q.bal if norm else 1.0
            out.append((q.t, r.t, 1 if q.type == 'buy' else -1, q.vol * k, q.price, r.price, (r.profit + r.swap + r.comm) * k)); q = None
    P = pd.DataFrame(out, columns=['tin', 'tout', 'dir', 'vol', 'pin', 'pout', 'net']); P['sys'] = sysid; P['asset'] = asset
    P['ent'] = np.searchsorted(IDX_NS, P.tin.values.astype('datetime64[ns]').astype(np.int64), side='right') - 1
    P['ex'] = np.maximum(np.searchsorted(IDX_NS, P.tout.values.astype('datetime64[ns]').astype(np.int64), side='right') - 1, P.ent)
    P = P[(P.ent >= 0) & (P.tin >= IDX[0])].reset_index(drop=True)
    return P

def arrays(P):
    P = P.sort_values(['ent', 'sys']).reset_index(drop=True)
    P['ep'] = P.groupby(['sys', 'ex']).ngroup()
    ep = P.ep.values.astype(np.int64); NE = int(ep.max() + 1); first = np.full(NE, -1, np.int64)
    for i in range(len(ep) - 1, -1, -1): first[ep[i]] = i
    st = lambda n: np.vstack([Z[n + '0'], Z[n + '1']])
    A = [Z['tmin'], st('cl'), st('lo'), st('hi'), st('av'), st('atr'), P.dir.values.astype(np.int64), P.vol.values.astype(float).copy(), P.pin.values.astype(float),
         P.net.values.astype(float).copy(), P.sys.values.astype(np.int64), P.asset.values.astype(np.int64), P.ent.values.astype(np.int64), P.ex.values.astype(np.int64), ep, first, NE]
    return A

def simm(kw, A): return F.sim(F.pvec(**kw), *A)
def met(r, i0=0, i1=None): return R.metrics(r, i0, len(IDX) if i1 is None else i1)

def add_sum(r1, r2):
    """cộng hai kết quả sim độc lập (cùng trục thời gian): equity, balance, ký quỹ cộng; lệnh nối lại."""
    ec = r1[0] + r2[0]; ew = r1[1] + r2[1]; bl = r1[2] + r2[2]; mg = r1[3] + r2[3]; lots = r1[4] + r2[4]
    tt = np.r_[r1[5], r2[5]]; tp = np.r_[r1[6], r2[6]]; o = np.argsort(tt, kind='stable')
    return ec, ew, bl, mg, lots, tt[o], tp[o], r1[7] + r2[7]

def book_base():
    return arrays(P0.copy())
