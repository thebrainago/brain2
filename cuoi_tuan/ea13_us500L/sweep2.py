import numpy as np, pandas as pd, itertools, time
from multiprocessing import Pool
from l_sim import run
Z=dict(np.load('us500_prep.npz')); T=pd.to_datetime(Z['t'],unit='m')
# dinh N nen H1 truoc (da dong) gan vao M1
H=pd.DataFrame({'h':Z['h'],'c':Z['c']},index=T).resample('1h').agg({'h':'max','c':'last'}).dropna()
for N in (10,24,50):
    s=H.h.rolling(N).max(); s.index=s.index+pd.Timedelta('1h'); Z[f'hh{N}']=s.reindex(T,method='ffill').values
YRS=[2022,2023,2024,2025,2026]; masks={y:(T.year==y) for y in YRS}
G=list(itertools.product(['ed50','ed100','ed200',None],['eh34','eh55','eh100',None],[None,'hh10','hh24','hh50'],[0,1.0],[1.0,2.0,3.0],[0,1.0,2.0],[-1,20],[(0,24),(13,20),(14,19),(7,13)]))
def one(g):
    tr,dr,bo,ch,trl,sa,eod,(sh,eh)=g
    trD=(Z['cd']>Z[tr]).astype(np.int8) if tr else np.ones(len(T),np.int8)
    trH=(Z['ch']>Z[dr]) if dr else np.ones(len(T),bool)
    if bo: trH=trH&(Z['ch']>=Z[bo])
    trH=trH.astype(np.int8)
    out=[]
    for y in YRS:
        m=masks[y]
        a=[Z[k][m] for k in ('o','h','l','c','sp','ah','ad')]+[trD[m],trH[m]]+[Z[k][m] for k in ('hid','day','hr','mn','wd')]
        r=run(*a,1.0,5.0 if ch>0 else 1.0,ch,4,60,trl,1.0,sa,0.0,eod,50,True,1.31,0.0,10000.0,sh,eh)
        out+=[r[0],r[1],r[2],r[3]]
    return [str(x) for x in g[:3]]+list(g[3:7])+[f'{sh}-{eh}']+out
if __name__=='__main__':
    t=time.time()
    with Pool(8) as p: R=p.map(one,G,chunksize=64)
    cols=['trend','dir','bo','chase','trail','slatr','eod','win']+[f'{k}{y}' for y in YRS for k in ('net','dd','pf','n')]
    pd.DataFrame(R,columns=cols).to_parquet('sweep2.parquet'); print(len(R),'combos',time.time()-t)
