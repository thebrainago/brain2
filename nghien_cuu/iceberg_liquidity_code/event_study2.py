import numpy as np, pandas as pd
from math import erfc, sqrt
exec(open('event_study.py').read().split('allrows={}')[0])
rng=np.random.default_rng(7)
def ptail(w,n):  # one-sided p that win-rate > 50%
    if n==0: return np.nan
    z=(w-n/2-0.5)/sqrt(n/4); return 0.5*erfc(z/sqrt(2))
def declust(t,d,gap_ms=10*60000):
    """keep first event per (side) per gap window -> approx independent samples"""
    keep=np.zeros(len(t),bool)
    for s in (1,-1):
        idx=np.where(d==s)[0]; idx=idx[np.argsort(t[idx])]; last=-1e18
        for i in idx:
            if t[i]-last>=gap_ms: keep[i]=True; last=t[i]
    return keep
def run(name,A,m0,t,d,rr,out):
    t=np.asarray(t); d=np.asarray(d)
    if len(t)==0: return
    f=fwd(A,m0,t,d,rr); ok=f['ok']; t=t[ok]; d=d[ok]
    row=dict(set=name,N=int(ok.sum()),nBuy=int((d>0).sum()),nSell=int((d<0).sum()))
    cl=(t//(60*60000)).astype(int)
    for h in (15,30):
        lr=d*f[f'r{h}'][ok]   # long return in points
        row[f'dirmean{h}']=round((d*lr).mean(),2)
        df=pd.DataFrame({'c':cl,'d':d,'lr':lr})
        g=df.groupby(['c','d']).lr.agg(['sum','count']).unstack(fill_value=0)
        sB=g['sum'][1].values if 1 in g['sum'] else np.zeros(len(g)); nB=g['count'][1].values if 1 in g['count'] else np.zeros(len(g))
        sS=g['sum'][-1].values if -1 in g['sum'] else np.zeros(len(g)); nS=g['count'][-1].values if -1 in g['count'] else np.zeros(len(g))
        if nB.sum()<5 or nS.sum()<5: row[f'sidediff{h}']=np.nan; continue
        obs=sB.sum()/nB.sum()-sS.sum()/nS.sum(); bs=[]
        for _ in range(1500):
            ii=rng.integers(0,len(g),len(g)); a=nB[ii].sum(); b=nS[ii].sum()
            if a>0 and b>0: bs.append(sB[ii].sum()/a-sS[ii].sum()/b)
        lo,hi=np.percentile(bs,[2.5,97.5]); row[f'sidediff{h}']=round(obs,2); row[f'ci{h}']=f'[{lo:.1f},{hi:.1f}]'
        row['hrs']=len(g)
    keep=declust(t,d)
    for X,Y in rr:
        s=f[f'tp{X}_{Y}'][ok][keep]; w=int((s==1).sum()); l=int((s==-1).sum()); n=w+l
        row[f'tp{X}/{Y}_win%_decl']=round(100*w/max(n,1),1); row[f'tp{X}/{Y}_n_decl']=n; row[f'tp{X}/{Y}_p']=round(ptail(w,n),3)
    out.append(row)
res={}
for r in ('GC','ES'):
    A,m0,ice,liq=load(r); rr=CFG[r]['rr']; out=[]
    ice['d']=np.where(ice.side=='B',1,-1); hid=CFG[r]['big_ice']
    for nm,sub in [('ice all',ice)]+[(f'ice hidden>={h}',ice[ice.hidden>=h]) for h in hid]+[('ice refresh>=5',ice[ice.refreshCnt>=5])]:
        run(nm+' (t=lastMs)',A,m0,sub.lastMs.values,sub.d.values,rr,out)
    liq['d']=np.where(liq.side=='B',1,-1); q90=liq.peak.quantile(.9); q99=liq.peak.quantile(.99)
    for nm,sub in [('liq all',liq),('liq held>=1.5s',liq[liq.held==True]),(f'liq peak>={q90:.0f} (p90)',liq[liq.peak>=q90]),(f'liq peak>={q99:.0f} (p99)',liq[liq.peak>=q99]),
                   ('liq cancelled>=p99',liq[liq.cancelled>=liq.cancelled.quantile(.99)]),('liq outcome=executed',liq[liq.outcome=='executed'])]:
        run(nm+' (t=t1)',A,m0,sub.t1.values,sub.d.values,rr,out)
    df=pd.DataFrame(out); df.to_csv(f'results2_{r}.csv',index=False); res[r]=df
    pd.set_option('display.width',260,'display.max_columns',40,'display.max_colwidth',50)
    print('=====',r); print(df.to_string(index=False))
