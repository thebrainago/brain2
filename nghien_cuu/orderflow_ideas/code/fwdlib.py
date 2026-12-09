import numpy as np, pandas as pd, glob, os
HZ=[1,5,15,30]
COST={'GC':0.2,'ES':0.3}          # rough round-trip cost in price points (spread/slippage + fees)
RR={'GC':[(3,3),(5,5)],'ES':[(2,2),(4,4)]}
TICK={'GC':0.1,'ES':0.25}
rng=np.random.default_rng(5)

def load(root,d='/workspace/rithmic_api/ticks'):
    bars=[];sw=[];ab=[];cs=[]
    for f in sorted(glob.glob(f'{d}/{root}/*_bars.csv')):
        day=os.path.basename(f)[:8]
        b=pd.read_csv(f)
        if len(b)==0: continue
        b['day']=day; bars.append(b)
        for lst,name in ((sw,'sweeps'),(ab,'abs'),(cs,'stops')):
            x=pd.read_csv(f.replace('_bars',f'_{name}'))
            if len(x): x['day']=day; lst.append(x)
    bars=pd.concat(bars).sort_values('m'); m0=int(bars.m.min()); n=int(bars.m.max())-m0+1
    A={k:np.full(n,np.nan) for k in 'ohlc'}; A['v']=np.zeros(n)
    i=(bars.m.values-m0)
    for k in 'ohlc': A[k][i]=bars[k].values
    A['v'][i]=bars.vol.values
    sw=pd.concat(sw) if sw else pd.DataFrame(); ab=pd.concat(ab) if ab else pd.DataFrame(); cs=pd.concat(cs) if cs else pd.DataFrame()
    days=sorted(bars.day.unique())
    return A,m0,sw,ab,cs,days

def sessions(m0,n):
    t=pd.to_datetime((np.arange(n)+m0)*60000,unit='ms',utc=True).tz_convert('America/New_York')
    h=t.hour.values+t.minute.values/60.0
    s=np.full(n,'OTH',dtype=object)
    s[(h>=18)|(h<2)]='ASIA'; s[(h>=2)&(h<8.5)]='EU'; s[(h>=8.5)&(h<16)]='US'
    return s

def day_of(m0,n):
    t=pd.to_datetime((np.arange(n)+m0)*60000,unit='ms',utc=True)+pd.Timedelta(hours=7-6)  # session day D = VN 06:00..06:00
    return t.strftime('%Y%m%d').values

def fwd(A,m0,tms,d,rr,H=HZ):
    n=len(A['o']); i0=(np.asarray(tms)//60000).astype(np.int64)-m0+1
    ok=(i0>=0)&(i0+31<n); i0=np.where(ok,i0,0)
    ent=A['o'][i0]; ok=ok&~np.isnan(ent)
    out={'i0':i0,'ent':ent}
    for h in H:
        r=d*(A['c'][np.clip(i0+h-1,0,n-1)]-ent); out[f'r{h}']=r; ok=ok&~np.isnan(r)
    mtm=d*(A['c'][np.clip(i0+29,0,n-1)]-ent)
    for X,Y in rr:
        res=np.zeros(len(i0)); done=np.zeros(len(i0),bool)
        for k in range(30):
            hi=A['h'][np.clip(i0+k,0,n-1)]; lo=A['l'][np.clip(i0+k,0,n-1)]
            fav=np.where(d>0,hi-ent,ent-lo); adv=np.where(d>0,ent-lo,hi-ent)
            hitY=(adv>=Y)&~done; hitX=(fav>=X)&~done&~(adv>=Y)
            res=np.where(hitY,-1,res); res=np.where(hitX,1,res); done|=hitX|hitY
        out[f'tp{X}_{Y}']=res
        out[f'ex{X}_{Y}']=np.where(res==1,X,np.where(res==-1,-Y,mtm))     # expectancy in points, timeouts marked to market at +30m
    out['ok']=ok
    return out

class Ctx:
    def __init__(s,root):
        s.root=root; s.A,s.m0,s.sw,s.ab,s.cs,s.days=load(root); s.n=len(s.A['o']); s.rr=RR[root]; s.cost=COST[root]
        s.sess=sessions(s.m0,s.n); s.dayarr=day_of(s.m0,s.n)
        s.cut=s.days[int(len(s.days)*0.6)]          # first 60% of days: day < cut
        allm=(np.arange(s.n)+s.m0)*60000-60000       # entry = that minute's open
        s.base={}
        for dd in (1,-1):
            f=fwd(s.A,s.m0,allm,np.full(s.n,dd),s.rr); ok=f['ok']
            for sess in ('ALL','ASIA','EU','US','OTH'):
                msk=ok&((s.sess==sess) if sess!='ALL' else True)
                for k in [f'r{h}' for h in HZ]+[f'ex{X}_{Y}' for X,Y in s.rr]:
                    s.base[(sess,dd,k)]=float(np.nanmean(f[k][msk]))
        s.keys=[f'r{h}' for h in HZ]+[f'ex{X}_{Y}' for X,Y in s.rr]
    def evaluate(s,tms,d,label,session='ALL',B=2000):
        """excess vs same-session same-direction baseline, day-cluster bootstrap. returns list of rows (ALL / first60 / last40)"""
        tms=np.asarray(tms,dtype=np.int64); d=np.asarray(d,dtype=float)
        f=fwd(s.A,s.m0,tms,d,s.rr); ok=f['ok']; i0=f['i0']; fr=fwd(s.A,s.m0,tms,-d,s.rr)
        sess_e=s.sess[np.clip(i0-1,0,s.n-1)]; day_e=s.dayarr[np.clip(i0-1,0,s.n-1)]
        if session!='ALL': ok=ok&(sess_e==session)
        rows=[]
        if ok.sum()==0: return rows
        for part in ('ALL','first60','last40'):
            msk=ok.copy()
            if part=='first60': msk&=day_e<s.cut
            if part=='last40': msk&=day_e>=s.cut
            N=int(msk.sum())
            if N<8: rows.append(dict(set=label,sess=session,part=part,N=N)); continue
            dd=d[msk]; se=sess_e[msk]; dy=day_e[msk]
            row=dict(set=label,root=s.root,sess=session,part=part,N=N,nL=int((dd>0).sum()),nS=int((dd<0).sum()),ndays=int(len(np.unique(dy))))
            cl=dy
            if len(np.unique(dy))<12: cl=(i0[msk]//60).astype(str)      # pilots (few sessions): cluster by hour instead of day
            u,inv=np.unique(cl,return_inverse=True)
            for k in s.keys:
                r=f[k][msk]; b=np.array([s.base[(x,int(dv),k)] for x,dv in zip(se,dd)]) if len(r)<200000 else None
                ex=r-b; cost=s.cost
                if k.startswith('ex'): ex=(r-fr[k][msk])/2.0      # vol-matched: direction vs opposite direction at the same events
                row['mean_'+k]=round(float(r.mean()),3); row['excess_'+k]=round(float(ex.mean()),3); row['net_'+k]=round(float(r.mean()-cost),3)
                sm=np.bincount(inv,weights=ex,minlength=len(u)); ct=np.bincount(inv,minlength=len(u)).astype(float)
                if len(u)>=5:
                    bi=rng.integers(0,len(u),(B,len(u))); bm=sm[bi].sum(1)/ct[bi].sum(1)
                    p=2*min((bm<=0).mean(),(bm>=0).mean()); p=max(p,1.0/B)
                    row['p_'+k]=round(float(p),4); row['lo_'+k]=round(float(np.percentile(bm,2.5)),3); row['hi_'+k]=round(float(np.percentile(bm,97.5)),3)
                else: row['p_'+k]=np.nan
            for X,Y in s.rr:
                t=f[f'tp{X}_{Y}'][msk]; w=(t==1).sum(); l=(t==-1).sum(); row[f'win%_{X}/{Y}']=round(100*w/max(w+l,1),1); row[f'ndec_{X}/{Y}']=int(w+l); row[f'to%_{X}/{Y}']=round(100*(t==0).mean(),1)
                e=f[f'ex{X}_{Y}'][msk]-s.cost; row[f'avgnet_{X}/{Y}']=round(float(e.mean()),3); neg=-e[e<0].sum(); row[f'pf_{X}/{Y}']=round(float(e[e>0].sum()/neg),2) if neg>0 else np.nan
            rows.append(row)
        return rows

def declust(t,d,gap_ms):
    t=np.asarray(t); d=np.asarray(d); keep=np.zeros(len(t),bool)
    for sd in (1,-1):
        idx=np.where(d==sd)[0]; idx=idx[np.argsort(t[idx])]; last=-1e18
        for i in idx:
            if t[i]-last>=gap_ms: keep[i]=True; last=t[i]
    return keep

def bh(pvals,q=0.05):
    p=np.array(pvals,float); n=len(p); o=np.argsort(p); r=np.empty(n,int); r[o]=np.arange(1,n+1)
    adj=np.minimum.accumulate((p[o]*n/np.arange(1,n+1))[::-1])[::-1]; out=np.empty(n); out[o]=np.minimum(adj,1); return out
def holm(pvals):
    p=np.array(pvals,float); n=len(p); o=np.argsort(p); adj=np.maximum.accumulate((n-np.arange(n))*p[o]); out=np.empty(n); out[o]=np.minimum(adj,1); return out
