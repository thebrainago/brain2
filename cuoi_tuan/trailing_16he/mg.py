# per-position trade management precompute on pl_cache (12 r5L, M1 06-11/2026); feeds trail_sim.sim via modified exit/net
import numpy as np, pandas as pd
from numba import njit
import trail_sim as F
from run_lib import load
PV=np.array([100.0,1.0]); SPR=np.array([0.25,0.6]); SWB=np.array([46.92,1.578])
NAMES=['g2','x1','xs2','xs4','xs6','xs7','xs10','u13','u12','u2','up1','up2']
idx,A,S=load(); T=len(idx)
tmin,cl,lo,hi,av,atr,p_dir,p_vol,p_pin,p_net,p_sys,p_ast,p_ent,p_ex,p_ep,ep_first,NE=A
NP=len(p_dir)
# rolling swing extremes (window W minutes) per asset
def rollx(x,w,f): return pd.Series(x).rolling(w,min_periods=1).agg(f).values
SW={w:(np.vstack([rollx(lo[a],w,'min') for a in range(2)]),np.vstack([rollx(hi[a],w,'max') for a in range(2)])) for w in (15,60,240)}
@njit(cache=True)
def manage(mode,p1,p2,p3,slip,swlo,swhi,tmin,cl,lo,hi,av,atr,p_dir,p_vol,p_pin,p_net,p_ast,p_ent,p_ex):
    """mode 0 none,1 ATR trail(arm p1,dist p2),2 BE(arm p1, lock p2),3 TP(p1 ATR),4 giveback(arm p1 ATR, keep frac p2, close-based),
    5 swing trail(arm p1, swing window arrays), 6 time exit (p1 hours, only if profit>=0 when p2>0), 7 BE p1/lock p2 + trail arm p3 dist 0.2*? (p3 arm, dist=0.25)
    returns ex_t, net, frac_closed(for partial none), mfe_pts"""
    NP=p_dir.shape[0]; ex=p_ex.copy(); net=p_net.copy(); mfe=np.zeros(NP); hit=np.zeros(NP,np.bool_)
    for q in range(NP):
        a=p_ast[q]; d=p_dir[q]; pk=0.0; stop=-1e18; t0=p_ent[q]+1
        for t in range(t0,min(p_ex[q],tmin.shape[0])):
            if not av[a,t]: continue
            A_=atr[a,t]
            if d>0: fav=hi[a,t]-p_pin[q]; adv=lo[a,t]-p_pin[q]; clp=cl[a,t]-p_pin[q]
            else: fav=p_pin[q]-(lo[a,t]+SPR[a]); adv=p_pin[q]-(hi[a,t]+SPR[a]); clp=p_pin[q]-(cl[a,t]+SPR[a])
            x=-1e18; go=False
            if mode==1:
                if pk>=p1*A_ and adv<=pk-p2*A_: go=True; x=pk-p2*A_-slip
            elif mode==2:
                if pk>=p1*A_ and adv<=p2*A_: go=True; x=p2*A_-slip
            elif mode==3:
                if fav>=p1*A_: go=True; x=p1*A_
            elif mode==4:
                if pk>=p1*A_ and clp<=p2*pk: go=True; x=clp-slip
            elif mode==5:
                if pk>=p1*A_:
                    lv=(swlo[a,t-1]-p_pin[q]) if d>0 else (p_pin[q]-swhi[a,t-1]-SPR[a])
                    if lv>stop: stop=lv
                    if adv<=stop: go=True; x=stop-slip
            elif mode==6:
                if tmin[t]-tmin[p_ent[q]]>=p1*60 and (p2<=0 or clp>=0): go=True; x=clp-slip
            elif mode==7:
                if pk>=p1*A_:
                    s1=p2*A_
                    if pk>=p3*A_: s1=max(s1,pk-0.25*A_)
                    if adv<=s1: go=True; x=s1-slip
            if go:
                nights=(tmin[t]//1440)-(tmin[p_ent[q]]//1440)
                net[q]=x*p_vol[q]*PV[a]-(SWB[a]*nights*p_vol[q] if d>0 else 0.0); ex[q]=t; hit[q]=True; break
            if fav>pk: pk=fav
        mfe[q]=pk
    return ex,net,mfe,hit
