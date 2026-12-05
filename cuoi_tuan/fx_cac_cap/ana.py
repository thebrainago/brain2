import sys, glob, pickle, numpy as np, pandas as pd
P=['EURUSDm','GBPUSDm','USDJPYm','AUDUSDm','USDCADm','USDCHFm','NZDUSDm','XAUUSDm','US500m']
KEYS={'g2_lnor':['adx','sess','kgap','kbtp','maxN','hsk'],'xs7_defpx':['adx','sess','ksl','ktp','hold'],'ibs':['thr','hold','em','ma','side']}
MINN={'g2_lnor':60,'xs7_defpx':60,'ibs':40}
rng=np.random.default_rng(7); out=[]
for s in P:
    try: d=pd.read_parquet(f'sw_{s}.parquet'); tr=pickle.load(open(f'tr_{s}.pkl','rb'))
    except Exception: continue
    yrs_is=(pd.Timestamp('2025-09-01')-pd.Timestamp('2020-01-01' if 'USD' in s and s not in('XAUUSDm',) and s!='US500m' else '2022-01-01')).days/365.25
    for sy,k in KEYS.items():
        x=d[(d.sys==sy)&(d.IS_n>=MINN[sy])].copy()
        if sy=='ibs': x=x.copy()
        x['is_sc']=x.IS_net/np.maximum(x.IS_dd,1)
        x=x.sort_values('is_sc',ascending=False)
        if x.empty: continue
        b=x.iloc[0]; top10=x.head(10)
        # bootstrap OOS trades of best
        p=tr[(sy,tuple(d.loc[b.name,k+[]].values) if False else tuple(b[c] for c in k))] if (sy,tuple(b[c] for c in k)) in tr else None
        if p is None:
            # keys stored as full cfg (incl. sess/adx order)
            p=tr.get((sy,tuple(b[c] for c in KEYS[sy])))
        bs_p=bs5=np.nan
        if p is not None and len(p)>3:
            sims=rng.choice(p,(2000,len(p)),replace=True).sum(1); bs_p=(sims>0).mean(); bs5=np.percentile(sims,5)
        # jitter: neighbours = configs sharing all but one key with best
        same=sum((d.loc[x.index,c]==b[c]).astype(int) for c in k)
        nb=x[same>=len(k)-1]
        out.append(dict(pair=s,sys=sy,cfg=' '.join(f'{c}={b[c]}' for c in k),IS_net=b.IS_net,IS_dd=b.IS_dd,IS_pf=b.IS_pf,IS_n=b.IS_n,
            OOS_net=b.OOS_net,OOS_dd=b.OOS_dd,OOS_pf=b.OOS_pf,OOS_n=b.OOS_n,top10_OOS_med=top10.OOS_net.median(),nb_OOS_med=nb.OOS_net.median(),nb_n=len(nb),
            bs_Ppos=bs_p,bs_p5=bs5,grid_OOS_pos=(d[d.sys==sy].OOS_net>0).mean(),n_cfg=int((d.sys==sy).sum())))
R=pd.DataFrame(out); pd.set_option('display.width',300); pd.set_option('display.max_columns',30); pd.set_option('display.max_colwidth',60)
print(R.round(2).to_string(index=False)); R.to_csv('fx_best.csv',index=False)
