import sys, glob, numpy as np, pandas as pd
sym=sys.argv[1]; fs=sorted(glob.glob(f'/workspace/brain2-task/exness/data/{sym}_20*_m1.parquet'))
D=pd.concat([pd.read_parquet(f) for f in fs]); D.index=pd.DatetimeIndex(D.index).tz_localize('UTC'); D=D[~D.index.duplicated()].sort_index()
D=D[D.index<'2026-12-01']
day=(D.index.tz_convert('America/New_York')+pd.Timedelta(hours=7)).strftime('%Y-%m-%d'); D['day']=day
D['k']=D.groupby('day').cumcount()
g=D.groupby('day').agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),n=('o','size'))
g['osp']=D[D.k<5].groupby('day').sp.mean(); g['msp']=D.groupby('day').sp.median()
g=g[g.n>=60]; g.index=pd.to_datetime(g.index); g.to_parquet(f'd1_{sym}.parquet'); print(sym,len(g),g.index.min(),g.index.max(),'osp/msp med',g.osp.median(),g.msp.median())
