import pandas as pd, numpy as np, itertools, json
m=pd.read_csv('/workspace/du_lieu_fx/hd28/xauusd_m5_histdata_ny7_den202610.csv',parse_dates=['time']).set_index('time')
h1=m.resample('1h').agg({'open':'first','high':'max','low':'min','close':'last'}).dropna()
tr=pd.concat([h1.high-h1.low,(h1.high-h1.close.shift()).abs(),(h1.low-h1.close.shift()).abs()],axis=1).max(axis=1)
atr=tr.ewm(alpha=1/14,adjust=False).mean()
d=pd.read_csv('/workspace/ghep/v19g_fix_deals.csv'); d['time']=pd.to_datetime(d.time,format='%Y.%m.%d %H:%M:%S')
T=[]
ins=d[d.dir=='in'].reset_index(drop=True); outs=d[d.dir=='out'].reset_index(drop=True)
for a,b in zip(ins.itertuples(),outs.itertuples()):
    T.append(dict(t0=a.time,t1=b.time,dir=1 if a.type=='buy' else -1,vol=a.vol,ep=a.price,xp=b.price,net=b.profit+b.swap+b.comm))
T=pd.DataFrame(T); T=T[T.t1<=m.index[-1]].reset_index(drop=True)
# price alignment check
def bar_at(t): return m.index.searchsorted(t,side='right')-1
diff=[abs(m.open.iloc[bar_at(t)]-p) for t,p in zip(T.t0,T.ep)]
print('trades',len(T),'median |entry - M5 open|',np.median(diff))
H=m.high.values; L=m.low.values; idx=m.index
def sim(tg,dist,lock,giveback=None,gb_min=None):
    res=[]
    for t in T.itertuples():
        a=atr.iloc[atr.index.searchsorted(t.t0,side='right')-2]  # ATR H1 nen da dong, dong bang luc vao
        i0=bar_at(t.t0)+1; i1=bar_at(t.t1)  # cac nen sau nen vao, truoc nen thoat
        pk=0.0; sl=None; out=None
        for i in range(i0,i1):
            fav=(H[i]-t.ep) if t.dir>0 else (t.ep-L[i]); adv=(L[i]-t.ep) if t.dir>0 else (t.ep-H[i])
            # 1) SL tu nen truoc
            if sl is not None and adv<=sl: out=sl; break
            if giveback is not None and pk>=gb_min*a and adv< (1-giveback)*pk and adv>0: out=max(adv,0); break
            pk=max(pk,fav)
            if tg is not None and pk>=tg*a:
                new=max(lock*a, pk-dist*a if dist is not None else lock*a)
                new=max(new,0.0)   # khong bao gio dat o muc lo
                sl=new if sl is None else max(sl,new)
        r=(t.xp-t.ep)*t.dir if out is None else out
        res.append(dict(pnl=r*t.vol*100, peak=pk*t.vol*100))
    R=pd.DataFrame(res); R['t0']=T.t0; return R
def met(R,mask=None):
    x=R if mask is None else R[mask]; p=x.pnl; eq=p.cumsum(); dd=(eq.cummax().clip(lower=0)-eq).max()
    return dict(n=len(p),net=round(p.sum(),1),pf=round(p[p>0].sum()/-p[p<0].sum(),2),wr=round((p>0).mean(),3),dd=round(dd,1),keep=round(p.clip(lower=0).sum()/max(x.peak.sum(),1e-9),3))
cut=T.t0.iloc[len(T)//2]
rows=[]
cfgs=[('goc',None,None,0,None,None)]
for tg in (0.3,0.5,0.75,1.0): 
    for lk in (0,0.05,0.1): cfgs.append((f'BE{tg}_lock{lk}',tg,None,lk,None,None))
for tg in (0.3,0.5,0.7,1.0,1.5,2.0):
    for ds in (0.1,0.2,0.3,0.5): cfgs.append((f'trail{tg}/{ds}',tg,ds,0,None,None))
for gm in (0.5,1,2):
    for g in (0.3,0.5,0.7): cfgs.append((f'giveback{gm}ATR_{int(g*100)}%',None,None,0,1-g,gm))
for name,tg,ds,lk,gb,gm in cfgs:
    R=sim(tg,ds,lk,gb,gm)
    f=met(R); a=met(R,R.t0<cut); b=met(R,R.t0>=cut)
    rows.append(dict(cfg=name,**{k:f[k] for k in f},net_h1=a['net'],net_h2=b['net'],dd_h1=a['dd'],dd_h2=b['dd']))
df=pd.DataFrame(rows); df.to_csv('v19_grid.csv',index=False)
print('cut',cut); print(df.sort_values('net',ascending=False).to_string(index=False))
