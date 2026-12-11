# DOW US500: mua thu Hai 00:05 gio server (nen M5 dau tien tu 00:05), giu 24h. Sinh lai lenh tu luat tren HistData SPXUSD M5 (01/2024-10/2026), quan ly tren M5.
import pandas as pd, numpy as np
m=pd.read_csv('/workspace/du_lieu_fx/hd28/spxusd_m5_den202610.csv',parse_dates=['time']).set_index('time')
h1=m.resample('1h').agg({'open':'first','high':'max','low':'min','close':'last'}).dropna()
tr=pd.concat([h1.high-h1.low,(h1.high-h1.close.shift()).abs(),(h1.low-h1.close.shift()).abs()],axis=1).max(axis=1); atr=tr.ewm(alpha=1/14,adjust=False).mean()
idx=m.index; O=m.open.values; H=m.high.values; L=m.low.values; SP=0.40
T=[]
for day in pd.date_range(idx[0].normalize(),idx[-1].normalize(),freq='W-MON'):
    i0=idx.searchsorted(day+pd.Timedelta(minutes=5))
    if i0>=len(idx) or idx[i0]-day>pd.Timedelta(hours=6): continue
    i1=idx.searchsorted(idx[i0]+pd.Timedelta(hours=24))
    if i1>=len(idx): break
    T.append(dict(t0=idx[i0],i0=i0,i1=i1,ep=O[i0]+SP,xp=O[i1],units=10000/O[i0]))
T=pd.DataFrame(T); print('lenh',len(T),T.t0.min(),T.t0.max())
def sim(tg,dist,lock,gb=None,gm=None):
    out=[]
    for t in T.itertuples():
        a=atr.iloc[atr.index.searchsorted(t.t0,side='right')-2]
        pk=0.0; sl=None; ex=None
        for i in range(t.i0+1,t.i1):
            fav=H[i]-t.ep; adv=L[i]-t.ep
            if sl is not None and adv<=sl: ex=sl; break
            if gb is not None and pk>=gm*a and adv<(1-gb)*pk and adv>0: ex=adv; break
            pk=max(pk,fav)
            if tg is not None and pk>=tg*a:
                new=max(lock*a,(pk-dist*a) if dist is not None else lock*a,0.0); sl=new if sl is None else max(sl,new)
        r=(t.xp-t.ep) if ex is None else ex
        out.append(dict(pnl=r*t.units,peak=pk*t.units))
    R=pd.DataFrame(out); R['t0']=T.t0.values; return R
def met(R):
    p=R.pnl; eq=p.cumsum(); dd=(eq.cummax().clip(lower=0)-eq).max(); gl=-p[p<0].sum()
    return dict(n=len(p),net=round(p.sum(),1),pf=round(p[p>0].sum()/gl,2) if gl>0 else 99,wr=round((p>0).mean(),3),dd=round(dd,1),keep=round(p.clip(lower=0).sum()/max(R.peak.sum(),1e-9),3))
cut=T.t0.iloc[len(T)//2]; rows=[]
cfgs=[('goc',None,None,0,None,None)]+[(f'BE{g}_lock{k}',g,None,k,None,None) for g in (0.3,0.5,0.75,1.0) for k in (0,0.05,0.1)]
cfgs+=[(f'trail{g}/{d}',g,d,0,None,None) for g in (0.3,0.5,0.7,1.0,1.5,2.0) for d in (0.1,0.2,0.3,0.5)]
cfgs+=[(f'giveback{gm}ATR_{int(g*100)}%',None,None,0,1-g,gm) for gm in (0.5,1,2) for g in (0.3,0.5,0.7)]
for name,g,d,k,gb,gm in cfgs:
    R=sim(g,d,k,gb,gm); f=met(R); a=met(R[R.t0<cut]); b=met(R[R.t0>=cut])
    rows.append(dict(cfg=name,**f,net_h1=a['net'],net_h2=b['net'],dd_h1=a['dd'],dd_h2=b['dd']))
df=pd.DataFrame(rows); df.to_csv('dow_grid.csv',index=False); print('cut',cut)
g=df.iloc[0]; print(df.sort_values('net',ascending=False).head(10).to_string(index=False))
w=df[(df.net_h1>g.net_h1)&(df.net_h2>g.net_h2)]; print('thang goc ca 2 nua:'); print(w.to_string(index=False))
