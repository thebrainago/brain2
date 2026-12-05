import numpy as np, pandas as pd, itertools
from numba import njit
import engine2_fx as E
OOS0=np.datetime64('2025-09-01T00:00','m').astype(np.int64); END=np.datetime64('2026-12-01T00:00','m').astype(np.int64)
USDBASE={'USDJPYm','USDCADm','USDCHFm'}
def info(sym,z):
    c=z['c']; t=z['t']; m=t>=OOS0; px=np.median(c[m])
    if sym=='XAUUSDm': cs=100.; L0=10000/(cs*px)
    elif sym=='US500m': cs=1.; L0=10000/px
    elif sym in USDBASE: cs=1e5; L0=0.10
    else: cs=1e5; L0=10000/(cs*px)
    return cs,round(max(L0,0.01),2)
def to_usd(sym,z,dq):  # dq: pnl increments in quote ccy per bar
    return dq/z['c'] if sym in USDBASE else dq
def isa(sym,z): return z['t'][0]
def wins(z):
    t=z['t']; return dict(IS=(0,int(np.searchsorted(t,OOS0))),OOS=(int(np.searchsorted(t,OOS0)),len(t)))
def metrics(eqc,eqw,flat,a,b):
    # eqc/eqw USD cumulative; flat: bool array, position flat at bar close
    e=eqc[a:b]-eqc[a-1 if a>0 else 0]; w=eqw[a:b]-eqc[a-1 if a>0 else 0]
    pk=np.maximum.accumulate(np.r_[0.0,e])[1:]; dd=float(np.max(pk-np.minimum(w,e))) if len(e) else 0.
    # trade/basket pnl: segments between flat points
    fi=np.nonzero(flat[a:b])[0]; pnl=np.diff(np.r_[0.0,e[fi]]); pnl=pnl[np.abs(pnl)>1e-9]
    gp=pnl[pnl>0].sum(); gl=-pnl[pnl<0].sum()
    return dict(net=float(e[-1]) if len(e) else 0.,dd=dd,pf=float(gp/gl) if gl>0 else 99.,n=int(len(pnl))),pnl
def basket(sym,z,sig,kgap,kbtp,maxN,hsk,L0,cs):
    P=np.array([L0,1.0,0.0,1.4,maxN,kbtp,0,0,0,0,0.5,5.0,30,0, cs,500.,1e7,0.,0.,0.,0.,0.5,1.0,0,0,kgap,4, hsk,0.,0.],float)
    ec,ew,nl,dep,st=E.run(z['o'],z['h'],z['l'],z['c'],z['sp'],z['atrh1'],np.ascontiguousarray(sig,dtype=np.int64),z['roll'],z['dow'].astype(np.int64),z['fl'].astype(np.int64),P)
    dq=np.diff(np.r_[1e7,ec]); dw=ew-ec
    if sym in USDBASE: dq=dq/z['c']; dw=dw/z['c']
    eqc=np.cumsum(dq); eqw=eqc+dw; flat=np.abs(nl)<1e-12
    return eqc,eqw,flat
@njit(cache=True)
def scalp(o,h,l,c,sp,atr,sig,ksl,ktp,hold,units):
    n=len(c); eq=np.zeros(n); ew=np.zeros(n); flat=np.ones(n,np.bool_); bal=0.0; pos=0; e=0.0; sl=0.0; tp=0.0; t0=0
    for i in range(1,n):
        if pos==0 and sig[i-1]!=0 and atr[i]>0:
            pos=sig[i-1]; t0=i
            e=o[i]+sp[i] if pos>0 else o[i]
            sl=e-pos*ksl*atr[i]; tp=e+pos*ktp*atr[i]
        if pos!=0:
            # long exits on bid, short exits on ask (bid+sp)
            if pos>0:
                worst=l[i]; ew[i]=bal+(worst-e)*units
                if l[i]<=sl: bal+=(min(sl,o[i])-e)*units; pos=0
                elif h[i]>=tp: bal+=(tp-e)*units; pos=0
                elif i-t0>=hold: bal+=(c[i]-e)*units; pos=0
            else:
                worst=h[i]+sp[i]; ew[i]=bal+(e-worst)*units
                if h[i]+sp[i]>=sl: bal+=(e-max(sl,o[i]+sp[i]))*units; pos=0
                elif l[i]+sp[i]<=tp: bal+=(e-tp)*units; pos=0
                elif i-t0>=hold: bal+=(e-c[i]-sp[i])*units; pos=0
        if pos!=0:
            eq[i]=bal+((c[i]-e) if pos>0 else (e-c[i]-sp[i]))*units; flat[i]=False
        else:
            eq[i]=bal; ew[i]=bal
    return eq,ew,flat
@njit(cache=True)
def ibs(o,h,l,c,sp,thr,maxh,em,ma,side,units,usdb):
    # side 1 long, -1 short(mirror), 0 both ; daily bars; enter next open; exit next open after condition
    n=len(c); eq=np.zeros(n); ew=np.zeros(n); flat=np.ones(n,np.bool_); bal=0.0; pos=0; e=0.0; held=0
    sma=np.zeros(n)
    if ma>0:
        s=0.0
        for i in range(n):
            s+=c[i]
            if i>=ma: s-=c[i-ma]
            sma[i]=s/ma if i>=ma-1 else np.nan
    for i in range(2,n):
        conv=1.0/o[i] if usdb else 1.0
        if pos!=0:
            held+=1
            up=(c[i-1]>c[i-2]) if em==1 else (c[i-1]>h[i-2])
            dn=(c[i-1]<c[i-2]) if em==1 else (c[i-1]<l[i-2])
            if (pos>0 and up) or (pos<0 and dn) or held>=maxh:
                bal+=((o[i]-e) if pos>0 else (e-o[i]-sp[i]))*units*conv; pos=0
        if pos==0:
            rg=h[i-1]-l[i-1]
            if rg>0:
                x=(c[i-1]-l[i-1])/rg
                okL=(ma==0) or (c[i-1]>sma[i-1]); okS=(ma==0) or (c[i-1]<sma[i-1])
                if side>=0 and x<thr and okL: pos=1; e=o[i]+sp[i]; held=0
                elif side<=0 and x>1-thr and okS: pos=-1; e=o[i]; held=0
        if pos!=0:
            cv=1.0/c[i] if usdb else 1.0
            eq[i]=bal+((c[i]-e) if pos>0 else (e-c[i]-sp[i]))*units*cv; flat[i]=False
            ew[i]=bal+((l[i]-e) if pos>0 else (e-h[i]-sp[i]))*units*cv
        else:
            eq[i]=bal; ew[i]=bal
    return eq,ew,flat
