import numpy as np, pandas as pd, itertools, json
D=np.load('/workspace/portfolio_layer/pl_cache.npz')
t=pd.to_datetime(D['idx_ns']); m1=pd.DataFrame(dict(c=D['cl0'],h=D['hi0'],l=D['lo0']),index=t)
m1=m1[m1.c>0]
m5=m1.resample('5min').agg(dict(c='last',h='max',l='min')).dropna(); m5['o']=m5.c.shift(1)
h1=m1.resample('1h').agg(dict(c='last',l='min')).dropna()
h1['ef']=h1.c.ewm(span=50).mean(); h1['es']=h1.c.ewm(span=200).mean(); h1['lowN']=h1.l.shift(1).rolling(24).min()
H=h1.shift(1).reindex(m5.index,method='ffill')   # nen H1 da dong
SPR=0.25; PV=1.0  # 0.01 lot = 1 USC / 1 USD gia (cent)
def run(P,start=10000.):
    bal=start; pos=[]; last=dict(ch=-1e18,dca=-1e18,s=-1e18); peak=0; low=1e9; eqmin=start; pk=start; dd=0; nT=0; trims=0; btp=0
    C=m5.c.values;Hh=m5.h.values;L=m5.l.values;O=m5.o.values; ts=m5.index.values.astype('int64')//60e9
    ef=H.ef.values;es=H.es.values;hc=H.c.values;lowN=H.lowN.values
    for i in range(201*12,len(C)):
        bid=C[i]; ask=bid+SPR; hi=Hh[i]; lo=L[i]
        # SL hit inside bar (approx, check before trailing update)
        keep=[]
        for p in pos:
            if p['d']>0 and p['sl'] and lo<=p['sl']: bal+=(p['sl']-p['o'])*PV; nT+=1
            elif p['d']<0 and p['sl'] and hi+SPR>=p['sl']: bal+=(p['o']-p['sl'])*PV; nT+=1
            else: keep.append(p)
        pos=keep
        if not pos: peak=bid; low=ask
        peak=max(peak,hi); low=min(low,lo+SPR)
        for p in pos:
            if p['d']>0:
                n=peak-P['tg']
                if n>=p['o']+5 and n>p['sl']+0.5 and n<bid-1: p['sl']=n
            elif p['o']-low>=12:
                n=low+14
                if n<p['o'] and (p['sl']==0 or n<p['sl']) and n>ask+1: p['sl']=n
        f=lambda p:(bid-p['o'])*PV if p['d']>0 else (p['o']-ask)*PV
        pl=sum(f(p) for p in pos); eq=bal+pl
        wpl=sum(((lo-p['o']) if p['d']>0 else (p['o']-hi-SPR))*PV for p in pos)
        pk=max(pk,eq); dd=max(dd,pk-(bal+wpl))
        if P.get('bsl') and pos and pl<=-bal*P['bsl']/100: bal+=pl; nT+=len(pos); pos=[]; btp+=1; continue
        if P['btp']>0 and pos and pl>=bal*P['btp']/100: bal+=pl; nT+=len(pos); pos=[]; btp+=1; continue
        # trim
        if pos:
            prs=[f(p) for p in pos]; win=sum(x for x in prs if x>0)
            cand=[(x,j) for j,(x,p) in enumerate(zip(prs,pos)) if x<=-P['trim_min']*PV]
            if cand and P['trim']>0:
                w,j=min(cand)
                if win>=-w*P['trim']:
                    bal+=w+win; nT+=1+sum(1 for x in prs if x>0); pos=[p for k,(x,p) in enumerate(zip(prs,pos)) if k!=j and x<=0]; trims+=1
        sells=[p for p in pos if p['d']<0]
        if sells:
            av=np.mean([p['o'] for p in sells])
            if ask>av+P.get('rev',30): bal+=sum(f(p) for p in sells); nT+=len(sells); pos=[p for p in pos if p['d']>0]
        if eq<start*0.6: continue
        buys=[p for p in pos if p['d']>0]; sells=[p for p in pos if p['d']<0]; now=ts[i]
        up=ef[i]>es[i] and hc[i]>ef[i]; bull=C[i]>O[i]
        if len(buys)<P['cap'] and up and bull and now-last['ch']>=15:
            nch=sum(1 for p in buys if p['k']=='ch')
            if not buys or (bid>=max(p['o'] for p in buys)+P['step'] and nch<8):
                pos.append(dict(d=1,o=ask,sl=0,k='b' if not buys else 'ch')); last['ch']=now; buys=[p for p in pos if p['d']>0]
        if buys and len(buys)<P['cap'] and sum(1 for p in buys if p['k']=='dca')<4 and bid<=min(p['o'] for p in buys)-20 and bull and ef[i]>es[i] and now-last['dca']>=30:
            pos.append(dict(d=1,o=ask,sl=0,k='dca')); last['dca']=now
        dn=ef[i]<es[i] and hc[i]<ef[i]
        if P.get('both') and not buys and dn and not bull and len(sells)<P['cap'] and now-last['s']>=15:
            if not sells or bid<=min(p['o'] for p in sells)-P['step']:
                pos.append(dict(d=-1,o=bid,sl=0,k='s')); last['s']=now
        if P['hedge'] and buys and len(sells)<8:
            brk=hc[i]<lowN[i] and not bull and ef[i]<=es[i]*1.002
            if brk and (not sells or bid<=min(p['o'] for p in sells)-12) and now-last['s']>=10:
                pos.append(dict(d=-1,o=bid,sl=0,k='s')); last['s']=now
    pl=sum(((C[-1]-p['o']) if p['d']>0 else (p['o']-C[-1]-SPR))*PV for p in pos)
    return dict(net=round(bal+pl-start),dd=round(dd),lenh=nT,mo_cuoi=len(pos),tia=trims,dong_ro=btp)
if __name__=='__main__':
    R=[]
    for tg,btp,trim,hedge,step in itertools.product([14,18,25],[0,3],[0,1.5],[0,1],[10]):
        P=dict(tg=tg,btp=btp,trim=trim,trim_min=15,hedge=hedge,step=step,cap=25); r=run(P); r.update(P); R.append(r); print(r,flush=True)
    pd.DataFrame(R).to_csv('sim13.csv',index=False)
