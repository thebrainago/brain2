# IBS vang (IBS<0,25 nen D1 truoc, Close>SMA50, thoat mo cua khi Close>Close truoc hoac giu 3 ngay) - sinh lenh tu D1 dung tu M5, quan ly tren M5
import pandas as pd, numpy as np
m=pd.read_csv('/workspace/du_lieu_fx/hd28/xauusd_m5_histdata_ny7_den202610.csv',parse_dates=['time']).set_index('time')
m=m[m.index.dayofweek<5]
D=m.resample('1D').agg({'open':'first','high':'max','low':'min','close':'last'}).dropna()
h1=m.resample('1h').agg({'open':'first','high':'max','low':'min','close':'last'}).dropna()
tr=pd.concat([h1.high-h1.low,(h1.high-h1.close.shift()).abs(),(h1.low-h1.close.shift()).abs()],axis=1).max(axis=1); atr=tr.ewm(alpha=1/14,adjust=False).mean()
o,h,l,c=D.open.values,D.high.values,D.low.values,D.close.values; ma=pd.Series(c).rolling(50).mean().values
SP=0.20; VOL=0.1; T=[]; pos=None
for i in range(51,len(D)):
    if pos:
        pos['held']+=1
        if c[i-1]>c[i-2] or pos['held']>=3:
            T.append(dict(t0=pos['t0'],t1=D.index[i],ep=pos['ep'],xp=o[i])); pos=None
    if pos is None:
        rg=h[i-1]-l[i-1]
        if rg>0 and (c[i-1]-l[i-1])/rg<0.25 and c[i-1]>ma[i-1]:
            pos=dict(t0=D.index[i],ep=o[i]+SP,held=0)
T=pd.DataFrame(T); print('lenh',len(T),T.t0.min(),T.t1.max())
H=m.high.values; L=m.low.values; idx=m.index
def sim(tg,dist,lock,gb=None,gm=None):
    out=[]
    for t in T.itertuples():
        a=atr.iloc[atr.index.searchsorted(t.t0)-1]
        i0=idx.searchsorted(t.t0); i1=idx.searchsorted(t.t1)
        pk=0.0; sl=None; ex=None
        for i in range(i0,i1):
            fav=H[i]-t.ep; adv=L[i]-t.ep
            if sl is not None and adv<=sl: ex=sl; break
            if gb is not None and pk>=gm*a and adv<(1-gb)*pk and adv>0: ex=adv; break
            pk=max(pk,fav)
            if tg is not None and pk>=tg*a:
                new=max(lock*a,(pk-dist*a) if dist is not None else lock*a,0.0); sl=new if sl is None else max(sl,new)
        r=(t.xp-t.ep) if ex is None else ex
        out.append(dict(pnl=r*VOL*100,peak=pk*VOL*100))
    R=pd.DataFrame(out); R['t0']=T.t0.values; return R
def met(R):
    p=R.pnl; eq=p.cumsum(); dd=(eq.cummax().clip(lower=0)-eq).max()
    return dict(n=len(p),net=round(p.sum(),1),pf=round(p[p>0].sum()/-p[p<0].sum(),2),wr=round((p>0).mean(),3),dd=round(dd,1),keep=round(p.clip(lower=0).sum()/max(R.peak.sum(),1e-9),3))
cut=T.t0.iloc[len(T)//2]; rows=[]
cfgs=[('goc',None,None,0,None,None)]+[(f'BE{g}_lock{k}',g,None,k,None,None) for g in (0.3,0.5,0.75,1.0) for k in (0,0.05,0.1)]
cfgs+=[(f'trail{g}/{d}',g,d,0,None,None) for g in (0.3,0.5,0.7,1.0,1.5,2.0) for d in (0.1,0.2,0.3,0.5)]
cfgs+=[(f'giveback{gm}ATR_{int(g*100)}%',None,None,0,1-g,gm) for gm in (0.5,1,2) for g in (0.3,0.5,0.7)]
for name,g,d,k,gb,gm in cfgs:
    R=sim(g,d,k,gb,gm); f=met(R); a=met(R[R.t0<cut]); b=met(R[R.t0>=cut])
    rows.append(dict(cfg=name,**f,net_h1=a['net'],net_h2=b['net'],dd_h1=a['dd'],dd_h2=b['dd']))
df=pd.DataFrame(rows); df.to_csv('ibsvang_grid.csv',index=False); print('cut',cut)
g=df.iloc[0]; print(df.sort_values('net',ascending=False).head(12).to_string(index=False))
print('thang goc ca 2 nua:',df[(df.net_h1>g.net_h1)&(df.net_h2>g.net_h2)].cfg.tolist())
