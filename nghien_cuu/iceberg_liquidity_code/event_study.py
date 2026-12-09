import pandas as pd, numpy as np, json, sys
HZ=[1,5,15,30]
CFG={'GC':dict(rr=[(3,3),(5,5)],big_ice=[5,10],big_peak=None,tick=0.1),
     'ES':dict(rr=[(2,2),(4,4)],big_ice=[10,25],big_peak=None,tick=0.25)}
def load(r):
    kl=pd.read_csv(f'data/kl_{r}.csv.gz'); kl=kl[kl.t>1e12]
    m=(kl.t//60000).astype(int).values; m0=m.min(); n=m.max()-m0+1
    A={k:np.full(n,np.nan) for k in 'ohlc'}
    for k in 'ohlc': A[k][m-m0]=kl[k].values
    ice=pd.read_csv(f'data/ice_{r}.csv.gz'); ice=ice[ice.firstMs>1e12].copy()
    liq=pd.read_csv(f'data/liq_{r}.csv.gz'); liq=liq[liq.t0>1e12].copy()
    return A,m0,ice,liq
def fwd(A,m0,tms,d,rr):
    """tms: event times ms (array), d: +1 long / -1 short. entry=open of next 1m bar. returns dict of arrays"""
    n=len(A['o']); i0=(tms//60000).astype(int)-m0+1
    ok=(i0>=0)&(i0+31<n); i0=np.where(ok,i0,0)
    ent=A['o'][i0]; ok&=~np.isnan(ent)
    out={'ok':ok,'ent':ent}
    for h in HZ:
        ex=A['c'][np.clip(i0+h-1,0,n-1)]; r=d*(ex-ent); out[f'r{h}']=r; ok&=~np.isnan(r)
    out['ok']=ok
    for X,Y in rr:
        res=np.zeros(len(tms)); done=np.zeros(len(tms),bool)
        for k in range(30):
            hi=A['h'][np.clip(i0+k,0,n-1)]; lo=A['l'][np.clip(i0+k,0,n-1)]
            fav=np.where(d>0,hi-ent,ent-lo); adv=np.where(d>0,ent-lo,hi-ent)
            hitY=(adv>=Y)&~done; hitX=(fav>=X)&~done&~(adv>=Y)   # both in same bar -> loss
            res=np.where(hitY,-1,res); res=np.where(hitX,1,res); done|=hitX|hitY
        out[f'tp{X}_{Y}']=res
    return out
def baseline(A,m0,minutes,rr):
    t=(minutes+0)*60000-60000  # event minute such that entry = that minute's open
    base={}
    for d in (1,-1):
        f=fwd(A,m0,t,np.full(len(t),d),rr); base[d]={h:np.nanmean(f[f'r{h}'][f['ok']]) for h in HZ}
    return base
def cluster_t(x,cl):
    df=pd.DataFrame({'x':x,'c':cl}); g=df.groupby('c').x.agg(['sum','count'])
    n=len(x); mu=x.mean(); 
    # cluster-robust se of mean
    u=g['sum']-mu*g['count']; se=np.sqrt((u**2).sum())/n
    return mu,se,(mu/se if se>0 else np.nan),len(g)
def study(name,A,m0,tms,d,rr,base,rows):
    tms=np.asarray(tms); d=np.asarray(d)
    if len(tms)==0: return
    f=fwd(A,m0,tms,d,rr); ok=f['ok']; N=ok.sum()
    if N<5: rows.append(dict(set=name,N=int(N))); return
    row=dict(set=name,N=int(N),nL=int((d[ok]>0).sum()),nS=int((d[ok]<0).sum()))
    cl=(tms[ok]//(30*60000))
    for h in HZ:
        r=f[f'r{h}'][ok]; b=np.where(d[ok]>0,base[1][h],base[-1][h]); ex=r-b
        mu,se,t,nc=cluster_t(ex,cl)
        row[f'mean{h}']=round(r.mean(),3); row[f'excess{h}']=round(mu,3); row[f't{h}']=round(t,2); row[f'win{h}']=round((r>0).mean()*100,1)
    row['clusters30m']=nc
    for X,Y in rr:
        s=f[f'tp{X}_{Y}'][ok]; w=(s==1).sum(); l=(s==-1).sum(); to=(s==0).sum()
        # expected points per trade ignoring timeouts mark-to-market
        row[f'tp{X}/{Y}_win%']=round(100*w/max(w+l,1),1); row[f'tp{X}/{Y}_n_dec']=int(w+l); row[f'tp{X}/{Y}_timeout%']=round(100*to/len(s),1)
        # binomial p vs break-even 50%
        from math import comb
        nn=w+l; p=sum(comb(nn,k) for k in range(w,nn+1))/2**nn if nn<1000 else float('nan')
        if nn>=1000: 
            z=(w-nn/2)/np.sqrt(nn/4); from math import erfc,sqrt; p=0.5*erfc(z/sqrt(2))
        row[f'tp{X}/{Y}_p1side']=round(p,4)
    rows.append(row)
allrows={}
for r in ('GC','ES'):
    A,m0,ice,liq=load(r); rr=CFG[r]['rr']
    liqm=np.unique((liq.t0//60000).astype(int)); base=baseline(A,m0,liqm,rr)
    print(r,'baseline drift (pts) long:',{h:round(v,3) for h,v in base[1].items()})
    rows=[]
    ice['d']=np.where(ice.side=='B',1,-1)
    hid=CFG[r]['big_ice']
    sets=[('ice all',ice)]+[(f'ice hidden>={h}',ice[ice.hidden>=h]) for h in hid]+[('ice refresh>=5',ice[ice.refreshCnt>=5]),('ice multiPrice',ice[ice.multiPrice==True])]
    for nm,sub in sets:
        for side,lab in ((None,'both'),('B','buy@bid'),('S','sell@ask')):
            s=sub if side is None else sub[sub.side==side]
            study(f'{nm} | {lab} | entry=close(lastMs)',A,m0,s.lastMs.values,s.d.values,rr,base,rows)
        study(f'{nm} | both | entry=firstMs(optimistic)',A,m0,sub.firstMs.values,sub.d.values,rr,base,rows)
    # liquidity
    liq['d']=np.where(liq.side=='B',1,-1); liq['dur']=(liq.t1-liq.t0)/1000
    q90=liq.peak.quantile(.9); q99=liq.peak.quantile(.99)
    lsets=[('liq all',liq),('liq held',liq[liq.held==True]),(f'liq peak>={q90:.0f}(p90)',liq[liq.peak>=q90]),(f'liq peak>={q99:.0f}(p99)',liq[liq.peak>=q99]),
           (f'liq held&peak>={q90:.0f}',liq[(liq.held==True)&(liq.peak>=q90)]),('liq executed',liq[liq.outcome=='executed']),
           ('liq cancelled>=p99',liq[liq.cancelled>=liq.cancelled.quantile(.99)])]
    for nm,sub in lsets:
        for side,lab in ((None,'both'),('B','bidwall'),('S','askwall')):
            s=sub if side is None else sub[sub.side==side]
            study(f'{nm} | {lab} -> dir=wall side (B long/S short) | entry=t1',A,m0,s.t1.values,s.d.values,rr,base,rows)
    df=pd.DataFrame(rows); df.to_csv(f'results_{r}.csv',index=False); allrows[r]=df
    pd.set_option('display.width',250,'display.max_columns',40,'display.max_colwidth',70)
    print(df[['set','N','mean1','mean5','mean15','mean30','excess15','t15','excess30','t30','win15','win30']].to_string(index=False))
    print(df[['set','N']+[c for c in df.columns if c.startswith('tp')]].to_string(index=False))
