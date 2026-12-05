import os, sys, zipfile, urllib.request, time, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
OUT='/workspace/brain2-task/exness/data'
def job(a):
    s,y,m=a
    p=f'{OUT}/{s}_{y}_{m:02d}_m1.parquet'
    if os.path.exists(p): return p
    url=f'https://ticks.ex2archive.com/ticks/{s}/{y}/{m:02d}/Exness_{s}_{y}_{m:02d}.zip'
    z=f'{OUT}/{s}_{y}_{m:02d}.zip'
    for k in range(4):
        try: urllib.request.urlretrieve(url,z); break
        except Exception as e: time.sleep(5)
    else: return 'FAIL '+url
    with zipfile.ZipFile(z) as zf, zf.open(zf.namelist()[0]) as f:
        df=pd.read_csv(f,usecols=[2,3,4],header=0,names=['ts','bid','ask'])
    df['t']=pd.to_datetime(df.ts.str.rstrip('Z'),format='%Y-%m-%d %H:%M:%S.%f'); df['sp']=df.ask-df.bid
    g=df.set_index('t').resample('1min')
    b=pd.DataFrame({'o':g.bid.first(),'h':g.bid.max(),'l':g.bid.min(),'c':g.bid.last(),'sp':g.sp.mean(),'n':g.bid.count()}).dropna()
    b.to_parquet(p); os.remove(z); return p
if __name__=='__main__':
    syms=sys.argv[1].split(',')
    ms=[(s,y,m) for s in syms for y in range(int(sys.argv[2]),2027) for m in range(1,13) if (y,m)<=(2026,11)]
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(job,ms): print(r,flush=True)
