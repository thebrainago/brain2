import numpy as np, pandas as pd, itertools
from numba import njit
@njit(cache=True)
def ibs(o,h,l,c,sp,dow,thr,maxh,em,ma,side,notional,cs,swl,sws,usdb):
    n=len(c); eq=np.zeros(n); ew=np.zeros(n); flat=np.ones(n,np.bool_); bal=0.0; pos=0; e=0.0; held=0; u=0.0
    sma=np.full(n,np.nan); s=0.0
    for i in range(n):
        s+=c[i]
        if ma>0 and i>=ma: s-=c[i-ma]
        if ma>0 and i>=ma-1: sma[i]=s/ma
    for i in range(2,n):
        if pos!=0:
            # swap for the night between bar i-1 and i (triple if bar i-1 is Wednesday)
            m=3.0 if dow[i-1]==2 else 1.0
            bal+=(swl if pos>0 else sws)*(u/cs)*m
            held+=1
            up=(c[i-1]>c[i-2]) if em==1 else (c[i-1]>h[i-2])
            dn=(c[i-1]<c[i-2]) if em==1 else (c[i-1]<l[i-2])
            if (pos>0 and up) or (pos<0 and dn) or held>=maxh:
                cv=1.0/o[i] if usdb else 1.0
                bal+=((o[i]-e) if pos>0 else (e-o[i]-sp[i]))*u*cv; pos=0
        if pos==0:
            rg=h[i-1]-l[i-1]
            if rg>0:
                x=(c[i-1]-l[i-1])/rg
                okL=(ma==0) or (c[i-1]>sma[i-1]); okS=(ma==0) or (c[i-1]<sma[i-1])
                if side>=0 and x<thr and okL:
                    pos=1; e=o[i]+sp[i]; held=0; u=notional if usdb else notional/o[i]
                elif side<=0 and x>1-thr and okS:
                    pos=-1; e=o[i]; held=0; u=notional if usdb else notional/o[i]
        if pos!=0:
            cv=1.0/c[i] if usdb else 1.0
            eq[i]=bal+((c[i]-e) if pos>0 else (e-c[i]-sp[i]))*u*cv; flat[i]=False
            ew[i]=bal+((l[i]-e) if pos>0 else (e-h[i]-sp[i]))*u*cv
        else:
            eq[i]=bal; ew[i]=bal
    return eq,ew,flat
GRID=list(itertools.product((0.1,0.15,0.2,0.25,0.3),(1,2,3,5,10),(0,1),(0,50,100,200),(1,-1,0)))
K=['thr','hold','em','ma','side']
def stats(eq,ew,flat,a,b):
    base=eq[a-1] if a>0 else 0.0; e=eq[a:b]-base; w=ew[a:b]-base
    if len(e)==0: return dict(net=0.,dd=0.,pf=np.nan,n=0),np.zeros(0)
    pk=np.maximum.accumulate(np.r_[0.0,e])[1:]; dd=float(np.max(pk-np.minimum(w,e)))
    fi=np.nonzero(flat[a:b])[0]; p=np.diff(np.r_[0.0,e[fi]]); p=p[np.abs(p)>1e-9]
    gl=-p[p<0].sum(); return dict(net=float(e[-1]),dd=dd,pf=float(p[p>0].sum()/gl) if gl>0 else 99.,n=len(p)),p
