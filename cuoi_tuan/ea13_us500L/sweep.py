import numpy as np, pandas as pd, itertools, time
from multiprocessing import Pool
from l_sim import run
Z=dict(np.load('us500_prep.npz')); T=pd.to_datetime(Z['t'],unit='m')
YRS=[2022,2023,2024,2025,2026]
masks={y:(T.year==y) for y in YRS}
G=list(itertools.product(['ed50','ed100','ed200',None],['eh34','eh55','eh100',None],[0,0.5,1.0,2.0],[0,1.0,2.0,3.0],[0.5,1.5],[0,1.0,2.0,3.0],[0,3.0],[-1,20],[True,False]))
def one(g):
    tr,dr,ch,trl,lk,sa,sp_,eod,brk=g
    if trl==0 and lk==1.5: return None
    trD=(Z['cd']>Z[tr]).astype(np.int8) if tr else np.ones(len(T),np.int8)
    trH=(Z['ch']>Z[dr]).astype(np.int8) if dr else np.ones(len(T),np.int8)
    if brk and tr is None and dr is None: return None
    out=[]
    for y in YRS:
        m=masks[y]
        a=[Z[k][m] for k in ('o','h','l','c','sp','ah','ad')]+[trD[m],trH[m]]+[Z[k][m] for k in ('hid','day','hr','mn','wd')]
        r=run(*a,1.0,10.0 if ch>0 else 1.0,ch,4,60,trl,lk,sa,sp_,eod,50,brk,1.31,0.0,10000.0)
        out+= [r[0],r[1],r[2],r[3]]
    return list(g)+out
if __name__=='__main__':
    t=time.time()
    with Pool(8) as p: R=[r for r in p.map(one,G,chunksize=64) if r]
    cols=['trend','dir','chase','trail','lock','slatr','slpct','eod','brk']+[f'{k}{y}' for y in YRS for k in ('net','dd','pf','n')]
    df=pd.DataFrame(R,columns=cols); df.to_parquet('sweep1.parquet'); print(len(df),'combos',time.time()-t,'s')
