# kiem dinh: bien the - base theo PnL ngay (lot demo m=2), bootstrap khoi 5 ngay, 1 phia; Holm tren toan bo bien the
import sys, glob, os, numpy as np, pandas as pd
src=open('eval_grid.py').read().split('KEY=')[0]; exec(src)
KEYS=['g2','x1','xs2','xs4','xs6','xs7','xs10','u13','u12','u2','up1','up2']
def dser(f,k):
    d=load(f); a=G.asset(k); s=2*PP.DEMO_LOT[k]/G.SYS[k][1]; o=d[d.dir=='out']; ex=exswap(d,a)
    return pd.concat([(o.profit+o.comm).groupby(o.t.dt.normalize()).sum(), ex],axis=1,sort=True).fillna(0).sum(axis=1)*s
rng=np.random.default_rng(11); rows=[]
bd=pd.bdate_range('2026-06-01','2026-11-27')
for k in KEYS:
    fb=f'{RES}/{k}_base.csv'
    if not os.path.exists(fb) or load(fb) is None: continue
    b=dser(fb,k).reindex(bd).fillna(0)
    for f in sorted(glob.glob(f'{RES}/{k}_*.csv')):
        nm=os.path.basename(f)[:-4]
        if nm.endswith('_base') or load(f) is None: continue
        v=dser(f,k).reindex(bd).fillna(0); d=(v-b).values
        if np.allclose(d,0): rows.append(dict(ten=nm,diff=0.0,p=1.0)); continue
        n=len(d); B=5000; nb=n//5+1; st=rng.integers(0,n-5,(B,nb)); ix=(st[:,:,None]+np.arange(5)).reshape(B,-1)[:,:n]
        bs=d[ix].mean(1); p=float(((bs-bs.mean()+0)>=d.mean()).mean())   # H0: chenh lech trung binh = 0
        rows.append(dict(ten=nm,diff=round(float(d.sum())),p=round(p,4)))
T=pd.DataFrame(rows).sort_values('p'); m=len(T)
T['holm_nguong']=[0.05/(m-i) for i in range(m)]; ok=True; pas=[]
for p,t in zip(T.p,T.holm_nguong):
    ok=ok and p<=t; pas.append(ok)
T['qua_holm']=pas; T.to_csv('out/holm_bien_the.csv',index=False); print(m,'bien the'); print(T.head(12).to_string(index=False))
