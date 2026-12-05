import sys, pickle, numpy as np, pandas as pd, ibs2 as I
sym=sys.argv[1]; cs=float(sys.argv[2]); usdb=int(sys.argv[3]); SW=[tuple(map(float,x.split(':'))) for x in sys.argv[4].split(',')]
g=pd.read_parquet(f'd1_{sym}.parquet'); t=g.index; dow=t.dayofweek.values.astype(np.int64)
sp=np.nan_to_num(g.osp.values,nan=np.nanmedian(g.osp.values))
Y=sorted(set(t.year)); yi={y:(int(np.searchsorted(t,pd.Timestamp(f'{y}-01-01'))),int(np.searchsorted(t,pd.Timestamp(f'{y+1}-01-01')))) for y in Y}
W={'IS':(0,int(np.searchsorted(t,pd.Timestamp('2025-01-01')))),'OOS':(int(np.searchsorted(t,pd.Timestamp('2025-01-01'))),len(t)),'OOS2':(int(np.searchsorted(t,pd.Timestamp('2025-09-01'))),len(t))}
rows=[]; tr={}; daily={}
for swl,sws in SW:
    for cfg in I.GRID:
        eq,ew,fl=I.ibs(g.o.values,g.h.values,g.l.values,g.c.values,sp,dow,cfg[0],cfg[1],cfg[2],cfg[3],cfg[4],10000.0,cs,swl,sws,bool(usdb))
        r=dict(zip(I.K,cfg)); r['swl']=swl
        for k,(a,b) in W.items():
            m,p=I.stats(eq,ew,fl,a,b); r.update({f'{k}_{q}':v for q,v in m.items()})
            if k in('OOS','OOS2'): tr[(swl,k)+cfg]=p
        for y,(a,b) in yi.items():
            m,p=I.stats(eq,ew,fl,a,b); r[f'y{y}']=m['net']; r[f'n{y}']=m['n']
        rows.append(r); daily[(swl,)+cfg]=eq.astype(np.float32)
d=pd.DataFrame(rows); d.to_parquet(f'g_{sym}.parquet'); pickle.dump(tr,open(f'tr_{sym}.pkl','wb')); pickle.dump((t,daily),open(f'eq_{sym}.pkl','wb'))
print(sym,len(t),t.min(),t.max(),Y)
