import numpy as np, pandas as pd, json, time
import trail_sim as F
CACHE='/workspace/portfolio_layer/pl_cache.npz'
def load(cache=CACHE, split='2026-09-01'):
    Z=np.load(cache); idx=pd.to_datetime(Z['idx_ns'])
    st=lambda n: np.vstack([Z[n+'0'],Z[n+'1']])
    ep=Z['p_ep'].astype(np.int64); NE=int(ep.max()+1); first=np.full(NE,-1,np.int64)
    for i in range(len(ep)-1,-1,-1): first[ep[i]]=i
    I=lambda n: Z[n].astype(np.int64)
    A=[Z['tmin'],st('cl'),st('lo'),st('hi'),st('av'),st('atr'),I('p_dir'),Z['p_vol'].copy(),Z['p_pin'],Z['p_net'].copy(),I('p_sys'),I('p_asset'),I('p_ent'),I('p_ex'),ep,first,NE]
    return idx,A,int(np.searchsorted(idx,pd.Timestamp(split)))
BASEKW=dict(cap_g=0.20,cap_u=6,bk_mode=1,tr_start=1.5,tr_dist=1.0,pool_frac=0.0)   # lop chung dang chay tren demo (sim lot = 1/2 lot demo)
def metrics(r,idx,i0,i1):
    ec,ew,bl,mg,lots,tt,tp,cnt,ar=r[:9]; fl=r[11]
    b0=ec[i0-1] if i0>0 else 0.0
    e=ec[i0:i1]-b0; w=ew[i0:i1]-b0
    pk=np.maximum.accumulate(np.maximum(e,0)); dd=float((pk-w).max())
    m=(tt>=i0)&(tt<i1); p=tp[m]; gl=-p[p<0].sum()
    hi=np.maximum.accumulate(e); newpk=np.r_[True,e[1:]>hi[:-1]]
    ts=idx[i0:i1][newpk].values; ts=np.r_[ts,idx[i1-1].to_datetime64()]
    rec=float(np.diff(ts).max()/np.timedelta64(1,'D')) if len(ts)>1 else 0.0
    a=ar[i0:i1]
    return dict(net=float(e[-1]),dd=dd,pf=float(p[p>0].sum()/gl) if gl>0 else 99.0,n=int(m.sum()),
        lot_g=float(lots[i0:i1,0].max()),lot_u=float(lots[i0:i1,1].max()),
        stuck1_h=float((a>=1).sum()/60),stuck2_h=float((a>=2).sum()/60),stuck3_h=float((a>=3).sum()/60),max_adv=float(a.max()),rec_days=rec,
        fl300_h=float((fl[i0:i1,1]<=-300).sum()/60),fl600_h=float((fl[i0:i1,1]<=-600).sum()/60),fl_min_u=float(fl[i0:i1,1].min()),fl_min_g=float(fl[i0:i1,0].min()),lot_h_u=float(lots[i0:i1,1].sum()/60),
        ndd=float(e[-1]/dd) if dd>0 else 99.0)
def runp(kw,A): return F.sim(F.pvec(**kw),*A)
