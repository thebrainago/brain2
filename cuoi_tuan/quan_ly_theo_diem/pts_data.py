import sys, os
import numpy as np, pandas as pd
CACHE = '/workspace/portfolio_layer/pl_cache.npz'
def load(split='2026-09-01'):
    Z = np.load(CACHE); idx = pd.to_datetime(Z['idx_ns'])
    I = lambda n: Z[n].astype(np.int64)
    d = dict(idx=idx, tmin=Z['tmin'], cl=np.vstack([Z['cl0'], Z['cl1']]), lo=np.vstack([Z['lo0'], Z['lo1']]), hi=np.vstack([Z['hi0'], Z['hi1']]),
             av=np.vstack([Z['av0'], Z['av1']]), atr=np.vstack([Z['atr0'], Z['atr1']]),
             dir=I('p_dir'), vol=Z['p_vol'].copy(), pin=Z['p_pin'].copy(), net=Z['p_net'].copy(), sys=I('p_sys'), ast=I('p_asset'),
             ent=I('p_ent'), ex=I('p_ex'), ep=I('p_ep'))
    d['op'] = np.hstack([d['cl'][:, :1], d['cl'][:, :-1]])
    d['day'] = (d['tmin'] // 1440).astype(np.int64)
    d['atr_e'] = d['atr'][d['ast'], d['ent']]
    d['S'] = int(np.searchsorted(idx, pd.Timestamp(split)))
    d['T'] = len(idx)
    return d
