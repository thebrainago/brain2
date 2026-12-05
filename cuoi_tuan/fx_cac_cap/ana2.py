import pickle, numpy as np, pandas as pd
P=['EURUSDm','GBPUSDm','USDJPYm','AUDUSDm','USDCADm','USDCHFm','NZDUSDm','XAUUSDm','US500m']
k=['thr','hold','em','ma','side']; rng=np.random.default_rng(11); out=[]
for s in P:
    d=pd.read_parquet(f'sw_{s}.parquet'); tr=pickle.load(open(f'tr_{s}.pkl','rb')); x=d[d.sys=='ibs'].copy().reset_index(drop=True)
    x['sc']=x.IS_net/np.maximum(x.IS_dd,1)
    # plateau: median IS score over neighbours (differ in <=1 key)
    V=x[k].values; M=(V[:,None,:]==V[None,:,:]).sum(2)>=len(k)-1
    x['plat']=[np.median(x.sc.values[M[i]]) for i in range(len(x))]
    q=x[x.IS_n>=40]
    r6=x[(x.thr==0.2)&(x.hold==5)&(x.em==1)&(x.ma==0)&(x.side==1)].iloc[0]
    pl=q.sort_values('plat',ascending=False).iloc[0]
    for lab,b in (('R6b nguyen ban',r6),('retune plateau',pl)):
        p=tr[('ibs',tuple(b[c] for c in k))]; sims=rng.choice(p,(5000,len(p))).sum(1) if len(p) else np.zeros(1)
        out.append(dict(pair=s,kind=lab,cfg=' '.join(f'{c}={b[c]}' for c in k),IS_net=b.IS_net,IS_dd=b.IS_dd,IS_pf=b.IS_pf,IS_n=b.IS_n,OOS_net=b.OOS_net,OOS_dd=b.OOS_dd,OOS_pf=b.OOS_pf,OOS_n=b.OOS_n,mc_Ppos=(sims>0).mean(),mc_p5=np.percentile(sims,5)))
    out.append(dict(pair=s,kind='grid',cfg=f'OOS>0: {(x.OOS_net>0).mean():.0%} cua 600; median OOS {x.OOS_net.median():.0f}; long-only median {x[x.side==1].OOS_net.median():.0f}'))
R=pd.DataFrame(out); pd.set_option('display.width',300); pd.set_option('display.max_colwidth',70)
print(R.round(2).to_string(index=False)); R.to_csv('fx_ibs.csv',index=False)
