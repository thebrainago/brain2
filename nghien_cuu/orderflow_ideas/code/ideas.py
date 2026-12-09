import os, sys, numpy as np, pandas as pd, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fwdlib import *
root=sys.argv[1]; tick=TICK[root]
C=Ctx(root); A=C.A; m0=C.m0; n=C.n
SW_THR={'GC':[10,25,50,100],'ES':[50,100,250,500]}[root]
AB_THR={'GC':[20,50,150],'ES':[50,150,400]}[root]
SESS=['ALL','ASIA','EU','US']
rows=[]
def add(rs,fam,pilot=False):
    for r in rs: r['family']=fam; r['pilot']=pilot; rows.append(r)
def ev(tms,d,label,fam,pilot=False,sessions=SESS):
    for s in sessions: add(C.evaluate(tms,d,label,s),fam,pilot)
sw=C.sw.copy(); ab=C.ab.copy(); cs=C.cs.copy()
print(root,'days',len(C.days),C.days[0],C.days[-1],'cut(first60 <)',C.cut,'sweeps',len(sw),'abs',len(ab),'cs',len(cs),flush=True)
# ---- Family A: sweeps continuation (d = sweep side)
for thr in SW_THR:
    s=sw[sw.vol>=thr]; ev(s.t1.values, np.where(s.side=='B',1,-1), f'A sweep vol>={thr} (dir=sweep side)', 'A')
# ---- Family B: absorption (d = opposite of aggressor: ask absorbs buyers -> short)
for thr in AB_THR:
    s=ab[ab.vol>=thr]; ev(s.t0.values+300, np.where(s.side=='B',-1,1), f'B absorb vol>={thr} (dir=absorbing side)', 'B')
# ---- Family C: sell sweep into buy-absorption zone, no new low, M5 close back above zone -> buy (mirror for sells)
def m5_reclaim(sweeps,zones,maxbars=6,zone_pad=2,tpad=60000,use_zone=True):
    """returns (trigger_time_ms, dir). sweep side S: need support zone (aggr side S absorbed). Fail if new low below sweep minP before the reclaim."""
    out_t=[];out_d=[]
    zt={sd:(zones[zones.side==sd].sort_values('t0')) for sd in ('B','S')}
    zarr={sd:(zt[sd].t0.values,zt[sd].price.values) for sd in zt}
    lo=A['l']; hi=A['h']; cl=A['c']
    for r in sweeps.itertuples():
        sd=r.side; dirn=1 if sd=='S' else -1       # sell sweep -> buy reclaim
        if use_zone:
            t0s,ps=zarr[sd]    # zone side == sweep aggressor side (S aggression absorbed at bid = support)
            a=np.searchsorted(t0s,r.t0-tpad); b=np.searchsorted(t0s,r.t1+tpad)
            if b<=a: continue
            if sd=='S': cand=[p for p in ps[a:b] if r.minP-zone_pad*tick<=p<=r.maxP+zone_pad*tick]
            else: cand=[p for p in ps[a:b] if r.minP-zone_pad*tick<=p<=r.maxP+zone_pad*tick]
            if not cand: continue
            P=cand[0]
        else:
            P=r.firstP
        te=r.t1+300; mi=te//60000-m0
        b5=(te//300000)*300000//60000-m0          # start minute of the M5 bar containing te
        ext=r.minP if sd=='S' else r.maxP
        got=False
        for k in range(maxbars):
            s5=b5+5*k; e5=s5+4
            if s5<0 or e5+1>=n: break
            seg_lo=np.nanmin(lo[max(s5,mi):e5+1]) if not np.all(np.isnan(lo[max(s5,mi):e5+1])) else np.nan
            seg_hi=np.nanmax(hi[max(s5,mi):e5+1]) if not np.all(np.isnan(hi[max(s5,mi):e5+1])) else np.nan
            if sd=='S' and seg_lo<ext-1e-9: break                 # new low -> fail
            if sd=='B' and seg_hi>ext+1e-9: break
            c=cl[e5]
            if np.isnan(c): break
            if (sd=='S' and c>P+1e-9) or (sd=='B' and c<P-1e-9):
                out_t.append((m0+e5)*60000+30000); out_d.append(dirn); got=True; break
    return np.array(out_t,dtype=np.int64),np.array(out_d,dtype=float)
cthr_sw={'GC':25,'ES':100}[root]; cthr_ab={'GC':50,'ES':150}[root]
sws=sw[sw.vol>=cthr_sw]; zs=ab[ab.vol>=cthr_ab]
t,d=m5_reclaim(sws,zs,use_zone=True)
if len(t):
    k=declust(t,d,10*60000); print('C reclaim with zone: raw',len(t),'declustered',k.sum(),flush=True)
    ev(t[k],d[k],f'C sweep>={cthr_sw} into absorb>={cthr_ab} + no new extreme + M5 reclaim (declust 10m)','C')
t2,d2=m5_reclaim(sws,zs,use_zone=False)
if len(t2):
    k=declust(t2,d2,10*60000); print('C control no zone: raw',len(t2),'declustered',k.sum(),flush=True)
    ev(t2[k],d2[k],f'C0 control sweep>={cthr_sw} no zone + no new extreme + M5 reclaim of sweep first price (declust 10m)','C')
# ---- Family D: stop-hunt price-only control (90d): pierce prior 60m extreme, close back inside same bar -> fade
hs=pd.Series(A['h']); ls=pd.Series(A['l'])
H60=hs.shift(1).rolling(60,min_periods=40).max().values; L60=ls.shift(1).rolling(60,min_periods=40).min().values
up=(A['h']>H60)&(A['c']<H60); dn=(A['l']<L60)&(A['c']>L60)
ju=np.where(up)[0]; jd=np.where(dn)[0]
t=np.concatenate([(ju+m0)*60000,(jd+m0)*60000]).astype(np.int64); d=np.concatenate([-np.ones(len(ju)),np.ones(len(jd))])
print('D pierce-return events',len(t),flush=True)
ev(t,d,'D price-only stop-hunt (pierce 60m extreme, close back inside same 1m bar) -> FADE','D')
# D with sweep in same minute (sweep side same as pierce direction, vol>=thr) 90d
minute_sw={}
for r in sw[sw.vol>=SW_THR[1]].itertuples(): minute_sw.setdefault((r.t1//60000-m0,r.side),0); minute_sw[(r.t1//60000-m0,r.side)]+=r.vol
tt=[];dd=[]
for j in ju:
    if (j,'B') in minute_sw: tt.append((j+m0)*60000); dd.append(-1)
for j in jd:
    if (j,'S') in minute_sw: tt.append((j+m0)*60000); dd.append(1)
if tt: ev(np.array(tt,dtype=np.int64),np.array(dd,dtype=float),f'D2 pierce-return + same-side sweep>={SW_THR[1]} in that minute -> FADE','D')
# ---- PILOT D3/E: real stop cascades (only sessions with aggressor order ids)
if len(cs):
    csd=sorted(cs.day.unique()); print('stop cascade days',csd,flush=True)
    minute_cs={}
    for r in cs.itertuples(): minute_cs.setdefault((r.t//60000-m0,r.side),[]).append(r)
    tt=[];dd=[]
    for j in ju:
        if (j,'B') in minute_cs: tt.append((j+m0)*60000); dd.append(-1)
    for j in jd:
        if (j,'S') in minute_cs: tt.append((j+m0)*60000); dd.append(1)
    print('D3 pierce-return with real cascade',len(tt),flush=True)
    if tt: ev(np.array(tt,dtype=np.int64),np.array(dd,dtype=float),'D3 PILOT pierce-return + REAL stop cascade same side -> FADE','D3',True,['ALL'])
    # same pierce-return on the same days but WITHOUT cascade (matched control)
    sel_days=set(csd); tt=[];dd=[]
    dayarr=C.dayarr
    for j in ju:
        if dayarr[j] in sel_days and (j,'B') not in minute_cs: tt.append((j+m0)*60000); dd.append(-1)
    for j in jd:
        if dayarr[j] in sel_days and (j,'S') not in minute_cs: tt.append((j+m0)*60000); dd.append(1)
    ev(np.array(tt,dtype=np.int64),np.array(dd,dtype=float),'D3c PILOT-control pierce-return, same days, NO cascade -> FADE','D3',True,['ALL'])
    # ---- E idea 7: sweep same side as cascade within 5s
    cst=cs.sort_values('t'); ct={sd:cst[cst.side==sd].t.values for sd in ('B','S')}
    sel=[]
    for r in sw[sw.vol>=SW_THR[0]].itertuples():
        arr=ct[r.side]
        if len(arr) and np.any(np.abs(arr-r.t1)<=5000) and r.day in csd: sel.append(r)
    E=pd.DataFrame(sel); print('E sweeps with same-side cascade<=5s',len(E),flush=True)
    if len(E):
        dE=np.where(E.side=='B',1,-1); k=declust(E.t1.values,dE,5*60000)
        ev(E.t1.values[k],dE[k],f'E1 PILOT sweep>={SW_THR[0]} + same-side REAL cascade<=5s (declust 5m) -> FOLLOW','E',True,['ALL'])
        # TBPL: sweep breaks prior 30m extreme
        hi30=pd.Series(A['h']).shift(1).rolling(30,min_periods=20).max().values; lo30=pd.Series(A['l']).shift(1).rolling(30,min_periods=20).min().values
        jj=(E.t1.values//60000-m0).astype(int)
        tb=np.where(E.side=='B',E.maxP.values>hi30[jj],E.minP.values<lo30[jj])
        k2=declust(E.t1.values[tb],dE[tb],5*60000)
        if tb.sum()>0: ev(E.t1.values[tb][k2],dE[tb][k2],'E2 PILOT E1 + TBPL (breaks prior 30m extreme) -> FOLLOW','E',True,['ALL'])
        # no opposing wall/iceberg (needs FlowDb liquidity+iceberg = 6 sessions)
        liq=pd.read_csv(f'/workspace/rithmic_api/data/liq_{root}.csv.gz'); liq=liq[liq.t0>1e12]
        ice=pd.read_csv(f'/workspace/rithmic_api/data/ice_{root}.csv.gz'); ice=ice[ice.firstMs>1e12]
        q90=liq.peak.quantile(.9); lw=liq[liq.peak>=q90]
        def opposing(r):
            opp='S' if r.side=='B' else 'B'
            lo_p,hi_p=(r.lastP,r.lastP+10*tick) if r.side=='B' else (r.lastP-10*tick,r.lastP)
            w=lw[(lw.side==opp)&(lw.price>=lo_p-1e-9)&(lw.price<=hi_p+1e-9)&(lw.t0<=r.t1)&(lw.t1>=r.t0-5000)]
            i=ice[(ice.side==opp)&(ice.price>=lo_p-1e-9)&(ice.price<=hi_p+1e-9)&(ice.firstMs<=r.t1)&(ice.lastMs>=r.t0-5000)]
            return len(w)>0 or len(i)>0
        e_days=set(liq.t0.pipe(lambda s:pd.to_datetime(s,unit='ms',utc=True)+pd.Timedelta(hours=1)).dt.strftime('%Y%m%d'))
        E2=E[E.day.isin(e_days)].copy(); E2['opp']=[opposing(r) for r in E2.itertuples()]
        print('E3 sweeps+cascade in wall-covered days',len(E2),'with opposing wall/ice',int(E2.opp.sum()),flush=True)
        F=E2[~E2.opp]
        if len(F):
            dF=np.where(F.side=='B',1,-1); k=declust(F.t1.values,dF,5*60000)
            ev(F.t1.values[k],dF[k],'E3 PILOT-6sess sweep + cascade + NO opposing wall/iceberg -> FOLLOW','E',True,['ALL'])
        G=E2[E2.opp]
        if len(G):
            dG=np.where(G.side=='B',1,-1); k=declust(G.t1.values,dG,5*60000)
            ev(G.t1.values[k],dG[k],'E3c PILOT-6sess control: WITH opposing wall/iceberg -> FOLLOW','E',True,['ALL'])
# ---- PILOT (6 sessions): ideas 1/9-iceberg, 2, 3
liq=pd.read_csv(f'/workspace/rithmic_api/data/liq_{root}.csv.gz'); liq=liq[liq.t0>1e12].copy()
ice=pd.read_csv(f'/workspace/rithmic_api/data/ice_{root}.csv.gz'); ice=ice[ice.firstMs>1e12].copy()
liq['d']=np.where(liq.side=='B',1,-1); ice['d']=np.where(ice.side=='B',1,-1)
P=liq[liq.outcome=='pulled']; X=liq[liq.outcome=='executed']
qh=liq.peak.quantile(.9)
ev(X.t1.values,X.d.values,'P2 PILOT-6sess walls EXECUTED (dir=wall side)','P2',True,['ALL'])
ev(P[P.peak>=qh].t1.values,P[P.peak>=qh].d.values,f'P2 PILOT-6sess walls PULLED peak>=p90({qh:.0f}) (dir=wall side)','P2',True,['ALL'])
ev(P[P.peak>=qh].t1.values,-P[P.peak>=qh].d.values,f'P2 PILOT-6sess walls PULLED peak>=p90 FADE (dir=opposite)','P2',True,['ALL'])
for cf in ('absolute','medium'):
    s=ice[ice.conf==cf]; ev(s.lastMs.values,s.d.values,f'P3 PILOT-6sess iceberg conf={cf} (dir=iceberg side)','P3',True,['ALL'])
    s2=s[s.hidden>=SW_THR[0]//2]
    if len(s2): ev(s2.lastMs.values,s2.d.values,f'P3 PILOT-6sess iceberg conf={cf} hidden>={SW_THR[0]//2}','P3',True,['ALL'])
# 1/9 iceberg: sell sweep into BUY iceberg (iceberg side B within sweep range, time overlap), M5 reclaim above iceberg price
def ice_reclaim(minvol):
    out_t=[];out_d=[]
    lo=A['l']; hi=A['h']; cl=A['c']
    ib={sd:ice[ice.side==sd].sort_values('firstMs') for sd in ('B','S')}
    ib={sd:(v.firstMs.values,v.lastMs.values,v.price.values) for sd,v in ib.items()}
    for r in sw[sw.vol>=minvol].itertuples():
        sd=r.side; dirn=1 if sd=='S' else -1; opp='B' if sd=='S' else 'S'     # sell sweep -> buy iceberg
        f0,l0,pp=ib[opp]
        sel=np.where((f0<=r.t1+30000)&(l0>=r.t0-30000)&(pp>=r.minP-2*tick-1e-9)&(pp<=r.maxP+2*tick+1e-9))[0]
        if len(sel)==0: continue
        P_=pp[sel[0]]; te=r.t1+300; mi=te//60000-m0; b5=(te//300000)*300000//60000-m0; ext=r.minP if sd=='S' else r.maxP
        for k in range(6):
            s5=b5+5*k; e5=s5+4
            if s5<0 or e5+1>=n: break
            seg=slice(max(s5,mi),e5+1)
            if np.all(np.isnan(lo[seg])): break
            if sd=='S' and np.nanmin(lo[seg])<ext-1e-9: break
            if sd=='B' and np.nanmax(hi[seg])>ext+1e-9: break
            c=cl[e5]
            if np.isnan(c): break
            if (sd=='S' and c>P_+1e-9) or (sd=='B' and c<P_-1e-9): out_t.append((m0+e5)*60000+30000); out_d.append(dirn); break
    return np.array(out_t,dtype=np.int64),np.array(out_d,dtype=float)
ice_days=set(pd.to_datetime(ice.firstMs,unit='ms',utc=True).add(pd.Timedelta(hours=1)).dt.strftime('%Y%m%d'))
sw_ice=sw[sw.day.isin(ice_days)]
sw_backup=sw; sw=sw_ice
ti,di=ice_reclaim(cthr_sw if False else SW_THR[0])
sw=sw_backup
print('P1/9 iceberg reclaim raw',len(ti),flush=True)
if len(ti):
    k=declust(ti,di,10*60000); ev(ti[k],di[k],f'P1 PILOT-6sess sweep>={SW_THR[0]} into iceberg (opposite side) + no new extreme + M5 reclaim (declust 10m)','P1',True,['ALL'])
df=pd.DataFrame(rows); df.to_csv(f'/workspace/rithmic_api/study/ideas_{root}.csv',index=False)
print('rows',len(df),flush=True)
