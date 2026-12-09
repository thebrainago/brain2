import numpy as np, pandas as pd
exec(open('event_study.py').read().split('allrows={}')[0])
rng=np.random.default_rng(11)
def perm(stat_fn,t,d,B=2000):
    cl=(t//(60*60000)).astype(int); obs=stat_fn(d); idx=pd.Series(np.arange(len(t))).groupby(cl).apply(lambda s:s.values).values
    nul=[]
    for _ in range(B):
        dd=d.copy()
        for ii in idx:
            if len(ii)>1: dd[ii]=d[rng.permutation(ii)]
        nul.append(stat_fn(dd))
    nul=np.array(nul); c=nul.mean()
    return (np.sum(np.abs(nul-c)>=abs(obs-c)-1e-12)+1)/(B+1)
def run(nm,A,m0,t,d,rr,out,mid):
    t=np.asarray(t); d=np.asarray(d)
    f=fwd(A,m0,t,d,rr); ok=f['ok']; t=t[ok]; d=d[ok]
    if len(t)<10 or (d>0).sum()<5 or (d<0).sum()<5: out.append(dict(set=nm,N=int(len(t)),note='too few')); return
    row=dict(set=nm,N=len(t),nB=int((d>0).sum()),nS=int((d<0).sum()))
    for h in (15,30):
        r=f[f'r{h}'][ok]; lr=d*r   # long-return
        row[f'dir{h}']=round(r.mean(),2)               # mean pts in wall/ice direction
        row[f'fade{h}']=round(-r.mean(),2)
        row[f'p{h}']=round(perm(lambda dd:(dd*lr).mean(),t,d.copy()),3)  # shuffle sides within the hour
        # halves: before/after 12-05
        early=t<mid
        row[f'dir{h}_h1']=round(r[early].mean(),2) if early.sum()>5 else np.nan; row[f'dir{h}_h2']=round(r[~early].mean(),2) if (~early).sum()>5 else np.nan
    # TP/SL decluttered, dir vs reverse at same events
    keep=declust(t,d); fr=fwd(A,m0,t,-d,rr)
    for X,Y in rr[:1]:
        s=f[f'tp{X}_{Y}'][ok][keep]; sr=fr[f'tp{X}_{Y}'][keep]
        w=(s==1).sum(); l=(s==-1).sum(); w2=(sr==1).sum(); l2=(sr==-1).sum()
        row['tp%d/%d_dir_win%%'%(X,Y)]=round(100*w/max(w+l,1),1); row['tp_rev_win%']=round(100*w2/max(w2+l2,1),1); row['n_decl']=int(w+l)
    out.append(row)
def declust(t,d,gap_ms=10*60000):
    keep=np.zeros(len(t),bool)
    for s in (1,-1):
        idx=np.where(d==s)[0]; idx=idx[np.argsort(t[idx])]; last=-1e18
        for i in idx:
            if t[i]-last>=gap_ms: keep[i]=True; last=t[i]
    return keep
import sys
pd.set_option('display.width',300,'display.max_columns',40,'display.max_colwidth',60)
for r in ('GC','ES'):
    A,m0,ice,liq=load(r); rr=CFG[r]['rr']; mid=pd.Timestamp('2026-12-05 00:00',tz='Asia/Ho_Chi_Minh').value//10**6; out=[]
    ice['d']=np.where(ice.side=='B',1,-1); liq['d']=np.where(liq.side=='B',1,-1); hid=CFG[r]['big_ice']
    for nm,sub in [('ice all',ice)]+[(f'ice hidden>={h}',ice[ice.hidden>=h]) for h in hid]+[('ice refresh>=5',ice[ice.refreshCnt>=5])]:
        run(nm,A,m0,sub.lastMs.values,sub.d.values,rr,out,mid)
    q90=liq.peak.quantile(.9); q99=liq.peak.quantile(.99); P=liq[liq.outcome=='pulled']
    for nm,sub in [('liq PULLED all',P),(f'liq PULLED peak>=p99({q99:.0f})',P[P.peak>=q99]),('liq PULLED held',P[P.held==True]),('liq PULLED fast<10s&peak>=p90',P[((P.t1-P.t0)<10000)&(P.peak>=q90)]),('liq EXECUTED',liq[liq.outcome=='executed'])]:
        run(nm,A,m0,sub.t1.values,sub.d.values,rr,out,mid)
    df=pd.DataFrame(out); df.to_csv(f'results3_{r}.csv',index=False); print('=====',r,'rr',rr); print(df.to_string(index=False))
