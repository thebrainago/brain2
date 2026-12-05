# Dung nen D1 (ngay ket thuc 17:00 New York) va H1 (UTC) tu M1 Exness (bid + spread trung binh)
import sys, glob, os, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
DATA='/workspace/brain2-task/exness/data'; OUT='/workspace/brain2-task/mr/bars'
def one(sym):
    fs=sorted(glob.glob(f'{DATA}/{sym}_20*_m1.parquet'))
    if not fs: return sym,'none'
    D=pd.concat([pd.read_parquet(f) for f in fs]); D.index=pd.DatetimeIndex(D.index).tz_localize('UTC')
    D=D[~D.index.duplicated()].sort_index(); D=D[D.index<'2026-12-01']
    D.to_parquet(f'{OUT}/m1_{sym}.parquet')
    ny=D.index.tz_convert('America/New_York'); day=(ny+pd.Timedelta(hours=7)).normalize().tz_localize(None)
    g=D.groupby(day).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),sp=('sp','median'),n=('o','size'))
    sh=(ny+pd.Timedelta(hours=7)).tz_localize(None); mins=np.asarray((sh-sh.normalize()).total_seconds()/60)
    X=D[mins>=120]; dx=day[mins>=120]; gx=X.groupby(dx).agg(xo=('o','first'),xsp=('sp','first'))
    g=g.join(gx); g['xm']=g.xo+g.xsp/2
    g=g[(g.n>=120)&((g.index.dayofweek<5)|sym.startswith('BTC'))]; g.to_parquet(f'{OUT}/d1_{sym}.parquet')
    h=D.resample('1h').agg({'o':'first','h':'max','l':'min','c':'last','sp':'mean','n':'sum'}).dropna(); h=h[h.n>=10]; h.to_parquet(f'{OUT}/h1_{sym}.parquet')
    return sym,len(g),str(g.index.min().date()),str(g.index.max().date()),float((g.sp/g.c).median()*1e4)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,sys.argv[1].split(',')): print(r,flush=True)
