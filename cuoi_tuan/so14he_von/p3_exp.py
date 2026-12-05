import numpy as np, pandas as pd
from base import *
F=B.F; BASE=R.BASE; PV=np.array([100.,1.])
def simA(kwd, A): return F.sim(F.pvec(**kwd), *A)
def met(r):
    s=B.summ(r); return dict(net=s['net'],dd=s['dd'],pf=s['pf'],is_net=s['is_net'],oos_net=s['oos_net'],oos_dd=s['oos_dd'])
out=[]
# --- C. chi phi / truot gia vao lenh
ast=BASE[11]; vol=BASE[7]; dirn=BASE[6]
for name,sg,su in [('goc',0,0),('spread x1.5',0.125,0.3),('spread x2',0.25,0.6),('truot 0.5$/1d',0.5,1.0),('truot 1$/2d',1.0,2.0),('truot 2$/4d',2.0,4.0)]:
    A=list(BASE); s=np.where(ast==0,sg,su)
    A[8]=BASE[8]+dirn*s; A[9]=BASE[9]-s*vol*PV[ast]
    out.append(dict(test='chi phi: '+name,**met(simA(B.L2,A))))
# --- per-system standalone
SN=len(SYSN); mon=R.MON
stand=[]
for k in range(SN):
    mu=np.zeros(SN); mu[k]=1; r=B.sim(B.L2,mu); s=B.summ(r); stand.append([ (s[f'n{j}'],s[f'd{j}']) for j in range(6)])
stand=np.array(stand)  # SN x 6 x 2
pd.DataFrame(stand[:,:,0],index=SYSN,columns=['T6','T7','T8','T9','T10','T11']).to_csv('he_thang_net.csv')
# --- A. trong so co co rut (walk-forward, train thang < j, test thang j=2..5)
r_eq=B.sim(B.L2); seq=B.summ(r_eq)
def wf(lam, how='nd'):
    tot=0; dd=0; rows=[]
    for j in range(2,6):
        n=stand[:,:j,0].sum(1); d=stand[:,:j,1].max(1)+50
        raw=np.maximum(n/d,0) if how=='nd' else np.maximum(n,0)
        raw=raw/raw.mean() if raw.mean()>0 else np.ones(SN)
        w=np.clip((1-lam)+lam*raw,0.25,2.0); w=w/w.mean()
        s=B.summ(B.sim(B.L2,w)); tot+=s[f'n{j}']; dd=max(dd,s[f'd{j}'])
    return tot,dd
eqn=sum(seq[f'n{j}'] for j in range(2,6)); eqd=max(seq[f'd{j}'] for j in range(2,6))
out.append(dict(test='WF T8-T11: lot deu (hien tai)',oos_net=eqn,oos_dd=eqd))
for lam in (0.25,0.5,1.0):
    for how in ('nd','net'):
        n,d=wf(lam,how); out.append(dict(test=f'WF T8-T11: trong so {how} co rut lam={lam}',oos_net=n,oos_dd=d))
# --- B. dieu chinh theo che do (hau kiem tren PnL ngay)
d0=daily(r_eq[0]); d0=d0[d0.index.dayofweek<5]
isN=d0.index<pd.Timestamp('2026-09-01'); tgt=d0[isN].std()
def evald(x):
    o=x[~isN]; e=o.cumsum(); return o.sum(), (e.cummax().clip(lower=0)-e).max()
out.append(dict(test='Ngay OOS: goc', **dict(zip(['oos_net','oos_dd'],evald(d0)))))
for L in (10,20):
    sv=d0.rolling(L).std().shift(1).fillna(tgt); m=(tgt/sv).clip(0.5,1.5)
    out.append(dict(test=f'Ngay OOS: vol-target {L}n', **dict(zip(['oos_net','oos_dd'],evald(d0*m)))))
e=d0.cumsum(); ddv=(e.cummax()-e).shift(1).fillna(0)
for th in (300,600):
    m=np.where(ddv>th,0.5,1.0); out.append(dict(test=f'Ngay OOS: giam 1/2 khi DD>{th}', **dict(zip(['oos_net','oos_dd'],evald(d0*m)))))
for th in (300,):
    m=np.where(ddv>th,1.5,1.0); out.append(dict(test=f'Ngay OOS: tang 1.5x khi DD>{th}', **dict(zip(['oos_net','oos_dd'],evald(d0*m)))))
# vol cua gia vang (ATR M1 trung binh ngay truoc) -> cap theo che do: chay 2 sim cap thap/cao, ghep theo ngay
atr=pd.Series(BASE[5][:,0] if BASE[5].ndim==2 else BASE[5],index=idx) if False else None
df=pd.DataFrame(out); pd.set_option('display.width',200); print(df.round(2).to_string())
df.to_csv('p3_exp.csv',index=False)
