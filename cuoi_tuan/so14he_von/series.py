import pickle, numpy as np, pandas as pd
from base import *
def deals_daily(f):
    d=pd.read_csv(f); o=d[d.dir=='out'].copy(); o['t']=pd.to_datetime(o.time,format='%Y.%m.%d %H:%M:%S').dt.normalize()
    o['p']=o.profit+o.swap+o.comm; return o.groupby('t').p.sum(), o
IBSU,IBSU_tr=deals_daily('/workspace/brain2-task/ibs/e1_h5_m0_i2.csv')
t,dly=pickle.load(open('/workspace/brain2-task/gold/eq_XAUUSDm.pkl','rb'))
IBSG=pd.Series(dly[(-46.11,0.25,3,1,50,1)],index=pd.DatetimeIndex(t)).diff().fillna(0)
V19,_=deals_daily('/workspace/brain2-task/pl/deals_new/v19g_r10_d1_deals.csv') if open('/workspace/brain2-task/pl/deals_new/v19g_r10_d1_deals.csv').readline().startswith('time') else (None,None)
def book_daily(m):
    mu,lot=mults(m); r=run(m,mu); d=daily(r[0]); return d, r, lot
def combo(m, gold=False, d=None):
    if d is None: d,_,_=book_daily(m)
    D=pd.DataFrame({'book':d}); D['ibsu']=IBSU.reindex(D.index).fillna(0)*m
    if gold: D['ibsg']=IBSG.reindex(D.index).fillna(0)*m
    D=D[D.index.dayofweek<5]; return D
