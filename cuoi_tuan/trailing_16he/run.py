import numpy as np, pandas as pd, sys, json, itertools, time
from multiprocessing import Pool
import mg
from mg import *
from run_lib import metrics
BASEKW=dict(cap_g=0.20,cap_u=6,bk_mode=1,tr_start=1.5,tr_dist=1.0,pool_frac=0.0)
SL=0.2
_cache={}
def pre(cfg):
    mode,p1,p2,p3,w=cfg
    k=(mode,p1,p2,p3,w)
    if k not in _cache:
        swlo,swhi=SW[w] if w else SW[60]
        _cache[k]=manage(mode,p1,p2,p3,SL,swlo,swhi,tmin,cl,lo,hi,av,atr,p_dir,p_vol,p_pin,p_net,p_ast,p_ent,p_ex)
    return _cache[k]
def build(assign, partial=None):
    """assign: dict sys->cfg ; partial: dict sys->(frac, cfgA, cfgB) split position"""
    ex=p_ex.copy(); net=p_net.copy(); dirs=p_dir; vol=p_vol.copy()
    for s,cfg in assign.items():
        if cfg is None: continue
        e,n,_,h=pre(cfg); m=(p_sys==s)
        ex[m]=e[m]; net[m]=n[m]
    if not partial:
        return (tmin,cl,lo,hi,av,atr,p_dir,vol,p_pin.copy(),net,p_sys,p_ast,p_ent,ex,p_ep,ep_first,NE)
    # split positions of partial systems into two halves
    rows=[]
    for q in range(NP):
        s=p_sys[q]
        if s in partial:
            fr,ca,cb=partial[s]
            ea,na,_,_=pre(ca); eb,nb,_,_=pre(cb) if cb else (p_ex,p_net,None,None)
            rows.append((p_ent[q],q,fr,ea[q],na[q]*fr)); rows.append((p_ent[q],q,1-fr,eb[q],nb[q]*(1-fr)))
        else: rows.append((p_ent[q],q,1.0,ex[q],net[q]))
    rows.sort(key=lambda r:(r[0],r[1]))
    qi=np.array([r[1] for r in rows]); fr=np.array([r[2] for r in rows])
    ep=p_ep[qi]; first=np.full(NE,-1,np.int64)
    for i in range(len(ep)-1,-1,-1): first[ep[i]]=i
    return (tmin,cl,lo,hi,av,atr,p_dir[qi],p_vol[qi]*fr,p_pin[qi].copy(),np.array([r[4] for r in rows]),p_sys[qi],p_ast[qi],p_ent[qi],np.array([r[3] for r in rows],np.int64),ep,first,NE)
def evalA(B,kw=BASEKW):
    r=F.sim(F.pvec(**kw),*B); a=metrics(r,idx,0,T); i=metrics(r,idx,0,S); o=metrics(r,idx,S,T)
    tp=r[6]; win=float((tp>0).mean())
    return dict(net=round(a['net']),DD=round(a['dd']),PF=round(a['pf'],2),win=round(win*100,1),IS=round(i['net']),OOS=round(o['net']),IS_DD=round(i['dd']),OOS_DD=round(o['dd']))
# standalone per-system metrics (no layer), peak kept
_,_,MFE0,_=manage(0,0,0,0,0,SW[60][0],SW[60][1],tmin,cl,lo,hi,av,atr,p_dir,p_vol,p_pin,p_net,p_ast,p_ent,p_ex)
def standalone(s,cfg):
    m=p_sys==s
    if cfg is None: net=p_net[m]
    else: net=pre(cfg)[1][m]
    mfe_usd=MFE0[m]*p_vol[m]*PV[p_ast[m]]
    big=mfe_usd>0; kept=net[big].sum()/mfe_usd[big].sum()
    gl=-net[net<0].sum(); isn=net[(p_ent[m]<S)].sum()
    return dict(n=int(m.sum()),net_rieng=round(net.sum()),PF_rieng=round(net[net>0].sum()/gl,2) if gl>0 else 99,win_rieng=round((net>0).mean()*100,1),giu_dinh=round(kept*100,1),IS_rieng=round(isn),OOS_rieng=round(net.sum()-isn))
