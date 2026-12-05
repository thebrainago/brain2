# bts/book.py - backtest toan so (06/12/2026): 12 r5L (lop chung) + IBS US500 + IBS vang + V19 (+DOW tuy chon), chi phi Exness that
import os, sys, json, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2/cuoi_tuan/so14he_von')
from base import *          # chdir pl, B, R, PP, SYSN, DL, AST, idx, kw, daily
PV=np.array([100.0,1.0]); SPRX=np.array([0.25,0.6]); SPRE=np.array([0.20,0.40]); SLIP=np.array([0.30,0.5])
SWL=np.array([-46.92,-1.578]); TRI=np.array([2,4])   # gio thu ba: vang thu Tu (dow 2), US500 thu Sau (dow 4)
def nights(tin,tout,a):
    """so dem tinh swap (dem cua ngay d = moc 00:00 UTC cua ngay d+1), Exness GMT+0"""
    d0=pd.Timestamp(tin).normalize(); d1=pd.Timestamp(tout).normalize(); n=0
    for d in pd.date_range(d0, d1-pd.Timedelta(days=1)):
        w=d.dayofweek
        if w>=5: continue
        n+=3 if w==TRI[a] else 1
    return n
P=pd.read_csv('/workspace/brain2-task/pl/pl_cache_positions.csv',parse_dates=['tin','tout'])
P['gross']=P.dir*(P.pout-P.pin)*P.vol*PV[P.asset]; P['sw_xm']=P.net-P.gross
P['nn']=[nights(a,b,s) if d==1 else 0 for a,b,s,d in zip(P.tin,P.tout,P.asset,P.dir)]
P['sw_ex']=P.nn*P.vol*SWL[P.asset]
P['spr_cr']=(SPRX-SPRE)[P.asset]*P.vol*PV[P.asset]
P['net_ex']=P.gross+P.sw_ex             # giu spread XM (than trong)
P['net_ex_sp']=P.net_ex+P.spr_cr       # cong lai chenh spread XM->Exness (uoc luong)
def A_with(netcol, slip=False):
    A=list(R.BASE); A[9]=P[netcol].values.astype(float).copy(); A[7]=A[7].copy(); A[8]=A[8].copy()
    if slip:
        A[8]=A[8]+A[6]*SLIP[A[11]]; A[9]=A[9]-SLIP[A[11]]*A[7]*PV[A[11]]
    return A
def simA(A,m=2.0,mult=None,**o):
    a=list(A)
    if mult is not None:
        mm=np.asarray(mult,float)[R.BASE[10]]; a[7]=a[7]*mm; a[9]=a[9]*mm
    return B.F.sim(B.F.pvec(**kw(m,**o)),*a)
if __name__=='__main__':
    print('XM swap tong', round(P.sw_xm.sum(),1), 'Exness swap tong', round(P.sw_ex.sum(),1), 'spread credit', round(P.spr_cr.sum(),1))
    print(P.groupby('sys')[['net','net_ex','net_ex_sp','sw_xm','sw_ex']].sum().round(1).assign(he=SYSN))
