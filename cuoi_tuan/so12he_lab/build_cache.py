import os, sys, glob, numpy as np, pandas as pd
sys.path.insert(0, 'backtest_gop_2911'); sys.path.insert(0, 'backtest_portfolio_layer')
import gop_2911 as G
EX = '/workspace/brain2-task/exness/data'
def load_bars(a):
    s = 'XAUUSDm' if a == 'XAU' else 'US500m'
    fs = sorted(f for f in glob.glob(f'{EX}/{s}_2026_*_m1.parquet') if int(f.split('_')[-2]) >= 5)
    D = pd.concat([pd.read_parquet(f) for f in fs]).rename(columns={'o':'open','h':'high','l':'low','c':'close'})[['open','high','low','close']]
    return D.loc['2026-05-25':]
G.load_bars = load_bars
import pl_prep
P = pl_prep.main('/workspace/brain2-task/pl/pl_cache.npz')
print(len(P), 'vi the; net', round(P.net.sum(), 2))
for a in ('XAU', 'US500'):
    D = load_bars(a); bs, inr, r = G.basis_series(a, D, [k for k in G.SYS if G.asset(k) == a])
    print(a, 'deal trong nen', round(inr, 4), 'basis p5/50/95', [round(x, 2) for x in r.b.quantile([.05, .5, .95])])
