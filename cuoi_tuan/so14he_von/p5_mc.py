import numpy as np, pandas as pd
from series import *
def fold(s):  # don T7/CN ve T6 truoc do
    i=s.index; ni=i-pd.to_timedelta(np.where(i.dayofweek==5,1,np.where(i.dayofweek==6,2,0)),unit='D'); return s.groupby(ni).sum()
def ddmax(x):
    e=np.cumsum(x); return (np.maximum.accumulate(np.maximum(e,0))-e).max()
ib_u=fold(IBSU); ib_u=ib_u.reindex(pd.bdate_range(ib_u.index.min(),ib_u.index.max())).fillna(0).values
ib_g=fold(IBSG); ib_g=ib_g.reindex(pd.bdate_range(ib_g.index.min(),ib_g.index.max())).fillna(0).values
fu=fold(IBSU); fg=fold(IBSG); RI=pd.bdate_range(max(fu.index.min(),fg.index.min()),min(fu.index.max(),fg.index.max())); ju=fu.reindex(RI).fillna(0).values; jg=fg.reindex(RI).fillna(0).values
rng=np.random.default_rng(7); H=252; NP=20000; BL=5
def boot(x,n,H):
    nb=H//BL+1; st=rng.integers(0,len(x)-BL,(n,nb)); return x[(st[:,:,None]+np.arange(BL)).reshape(n,-1)[:,:H]]
GRID=[0.25,0.33,0.5,0.67,0.75,1,1.25,1.5,2,2.5,3,4,5,6,8,10,12]
rows=[]; paths={}
base_u=boot(ib_u,NP,H); base_g=boot(ib_g,NP,H)
for m in GRID:
    d,r,lot=book_daily(m); bk=fold(d).values; s=B.summ(r)
    bd=ddmax(bk); f_intra=s['dd']/bd if bd>0 else 1
    pb=boot(bk,NP,H)
    for gold in (False,True):
        x=pb+base_u*m+(base_g*m if gold else 0)
        mu_hist=x.mean()
        e=np.cumsum(x,1); dd=(np.maximum.accumulate(np.maximum(e,0),1)-e).max(1)*f_intra
        x0=x-x.mean(1,keepdims=True)*0 - mu_hist  # ky vong = 0
        e0=np.cumsum(x0,1); dd0=(np.maximum.accumulate(np.maximum(e0,0),1)-e0).max(1)*f_intra
        rows.append(dict(m=m,gold=gold,net6=s['net']+m*(fold(IBSU).loc['2026-06-01':'2026-11-30'].sum()+(fold(IBSG).loc['2026-06-01':'2026-11-30'].sum() if gold else 0)),
            dd_hist=s['dd'],f_intra=round(f_intra,2),
            ibs_dd10y=ddmax(ju*m+(jg*m if gold else 0)),
            mc95=np.quantile(dd,.95),mc99=np.quantile(dd,.99),mc99_e0=np.quantile(dd0,.99),mc95_e0=np.quantile(dd0,.95),
            mg_cent=r[3].max()/10, lots=' '.join(f'{k}:{v:g}' for k,v in zip(SYSN,lot)), nm_month=x.mean()*21))
        paths[(m,gold)]=(dd,dd0)
R_=pd.DataFrame(rows); R_.to_csv('p5_grid.csv',index=False)
pd.set_option('display.width',250); print(R_.drop(columns='lots').round(0).to_string())
print(R_[R_.gold==False][['m','lots']].to_string())
import pickle; pickle.dump(paths,open('p5_paths.pkl','wb'))
