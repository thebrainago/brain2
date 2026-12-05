import os, sys, numpy as np, pandas as pd
os.environ.setdefault('PL_DIR','/workspace/brain2-task/pl'); os.environ.setdefault('PL_CACHE','/workspace/brain2-task/pl/pl_cache.npz')
os.chdir('/workspace/brain2-task/pl'); sys.path.insert(0,'/workspace/brain2-task/pl/cuoi')
import book_lib as B, pl_run as R, pl_prep as PP
SYSN=B.SYSN; DL=np.array([PP.DEMO_LOT[k] for k in SYSN]); AST=np.array([0 if PP.G.asset(k)=='XAU' else 1 for k in SYSN])
idx=pd.DatetimeIndex(R.idx)
def kw(m=1.0, **o):
    d=dict(B.L2); d['cap_g']=B.L2['cap_g']*m; d['cap_u']=B.L2['cap_u']*m; d.update(o); return d
def mults(m, cent=True):
    """lot that he = DEMO_LOT*m, lam tron buoc 0.01; min vang 0.01, min US500c 0.14 (cent) / 0.01 (std)"""
    raw=DL*m; lot=np.round(raw+1e-12,2)
    mn=np.where(AST==0,0.01,0.14 if cent else 0.01); lot=np.maximum(lot,mn)
    return lot/DL, lot
def daily(ec):
    s=pd.Series(ec,index=idx); d=s.groupby(idx.normalize()).last(); return d.diff().fillna(d.iloc[0])
def run(m=1.0, mult=None, **o):
    return B.sim(kw(m,**o), mult)
