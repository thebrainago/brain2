# Dac trung order-flow kieu r5L tu footprint futures (Sierra .scid -> m1 + fp), khop lenh tren CFD Exness M1
import numpy as np, pandas as pd
from numba import njit
RAW='/workspace/brain2-task/of/raw'; BARS='/workspace/brain2-task/mr/bars'
FUT={'SI':('SIZ6.COMEX','XAGUSDm',0.005,'2026-08-25'),'CL':('CLF7.NYMEX','USOILm',0.01,'2026-09-21'),
     'NQ':('MNQZ6.CME','USTECm',0.25,'2026-09-12'),'GC':('GCZ6.COMEX','XAUUSDm',0.1,'2026-08-27')}
END='2026-11-20'
def z(x,w,norm=2000):
    s=pd.Series(x).rolling(w,min_periods=1).sum(); sd=s.rolling(norm,min_periods=300).std(); return (s/sd).values
def imb_fp(name,tick):
    f=pd.read_parquet(f'{RAW}/fp_{name}.parquet'); f['pi']=np.round(f.p/ (f.p.diff().abs().replace(0,np.nan).min() or 1)).astype(np.int64)
    f=f.sort_values(['m','pi']); g=f.groupby('m')
    # imbalance cheo: mua tai p so voi ban tai p-1 buoc; ban tai p so voi mua tai p+1 buoc
    prev_bv=g.bv.shift(1); next_av=g.av.shift(-1)
    adj_prev=(f.pi-g.pi.shift(1))==1; adj_next=(g.pi.shift(-1)-f.pi)==1
    bi=(adj_prev&(f.av>=3*prev_bv.fillna(0))&(f.av>=2)).astype(int); si=(adj_next&(f.bv>=3*next_av.fillna(0))&(f.bv>=2)).astype(int)
    return (bi-si).groupby(f.m).sum()
def features(key):
    name,cfd,tick,start=FUT[key]
    m=pd.read_parquet(f'{RAW}/m1_{name}.parquet').set_index('m')
    m['imb']=imb_fp(name,tick).reindex(m.index).fillna(0)
    t=pd.to_datetime(m.index.values*60,unit='s',utc=True); m.index=t
    d=(m.av-m.bv).values; g1=(m.b1bv-m.b1sv).values; g2=(m.b2b-m.b2s).values; r=np.log(m.c).diff().fillna(0).values
    F=pd.DataFrame(index=t)
    for w in (5,15,30,60): F[f'd{w}z']=z(d,w); F[f'fz{w}z']=z(r,w)
    for w in (15,30,60): F[f'g1_{w}z']=z(g1,w); F[f'g2_{w}z']=z(g2,w); F[f'imb{w}z']=z(m.imb.values,w)
    v=m.v.values.astype(float)
    for w in (5,15): F[f'vr{w}']=pd.Series(v).rolling(w).mean().values/pd.Series(v).rolling(600,min_periods=100).mean().values
    F['fret15']=pd.Series(r).rolling(15).sum().values; F['fret5']=pd.Series(r).rolling(5).sum().values
    F['fvol']=pd.Series(r).rolling(600,min_periods=100).std().values
    return F
def cfd(sym):
    c=pd.read_parquet(f'{BARS}/m1_{sym}.parquet'); return c
@njit(cache=True)
def scalp(o,h,l,c,sp,atr,sig,slk,tpk,hold,notional):
    n=len(c); pnl=np.zeros(n); pos=0; e=0.0; sl=0.0; tp=0.0; k=0; ntr=0
    out=np.zeros(n)
    for i in range(1,n):
        if pos!=0:
            k+=1; x=0.0; done=False
            if pos>0:
                if l[i]<=sl: x=sl; done=True
                elif h[i]>=tp: x=tp; done=True
                elif k>=hold: x=c[i]; done=True
                if done: out[i]+=notional*(x-e)/e
            else:
                if h[i]+sp[i]>=sl: x=sl; done=True
                elif l[i]+sp[i]<=tp: x=tp; done=True
                elif k>=hold: x=c[i]+sp[i]; done=True
                if done: out[i]+=notional*(e-x)/e
            if done: pos=0
        if pos==0 and sig[i-1]!=0 and atr[i-1]>0:
            pos=sig[i-1]; k=0; ntr+=1
            if pos>0: e=o[i]+sp[i]; sl=e-slk*atr[i-1]; tp=e+tpk*atr[i-1]
            else: e=o[i]; sl=e+slk*atr[i-1]; tp=e-tpk*atr[i-1]
    return out,ntr
@njit(cache=True)
def basket(o,h,l,c,sp,atr,sig,gap,maxn,btp,fri,notional):
    # gio DCA khong SL: nhoi khi gia di nguoc gap*ATR (gian x1.4), dong ca gio khi ve qua gia TB + btp*ATR; dong bat buoc cuoi tuan
    n=len(c); out=np.zeros(n); pos=0; ne=0; es=np.zeros(16); nxt=0.0; g=0.0; a=0.0; nb=0; worst=np.zeros(n)
    for i in range(1,n):
        if pos!=0:
            # nhoi lenh (bat loi truoc)
            while ne<maxn and ((pos>0 and l[i]<=nxt) or (pos<0 and h[i]+sp[i]>=nxt)):
                es[ne]=nxt; ne+=1; g*=1.4; nxt = nxt-g if pos>0 else nxt+g
            avg=0.0
            for j in range(ne): avg+=es[j]
            avg/=ne
            # do lo tam thoi xau nhat
            un=0.0
            for j in range(ne): un+= (l[i]-es[j])/es[j] if pos>0 else (es[j]-(h[i]+sp[i]))/es[j]
            worst[i]=notional*un
            x=0.0; done=False
            if pos>0 and h[i]>=avg+btp*a: x=avg+btp*a; done=True
            elif pos<0 and l[i]+sp[i]<=avg-btp*a: x=avg-btp*a; done=True
            elif fri[i]: x=c[i] if pos>0 else c[i]+sp[i]; done=True
            if done:
                s=0.0
                for j in range(ne): s+= (x-es[j])/es[j] if pos>0 else (es[j]-x)/es[j]
                out[i]+=notional*s; pos=0; ne=0
        if pos==0 and sig[i-1]!=0 and atr[i-1]>0 and not fri[i]:
            pos=sig[i-1]; a=atr[i-1]; g=gap*a; nb+=1
            es[0]=o[i]+sp[i] if pos>0 else o[i]; ne=1; nxt = es[0]-g if pos>0 else es[0]+g
    return out,nb,worst
