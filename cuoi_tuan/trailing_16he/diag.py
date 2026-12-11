import pandas as pd, numpy as np
N={2026112901:"g2",2026112902:"x1",2026112903:"xs2",2026112904:"xs4",2026112905:"xs6",2026112906:"xs7",2026112907:"xs10",2026112908:"u13",2026112909:"u12",2026112910:"u2",2026112911:"up1",2026112912:"up2",20261219:"V19",20261220:"IBS_US500",20261222:"IBS_vang",20261230:"DOW",0:"tay"}
d=pd.read_csv('deals.csv'); P=pd.read_csv('positions.csv')
m1={s:pd.read_csv(f'm1_{s}.csv').set_index('time') for s in ('XAUUSDm','US500m')}
h1={s:pd.read_csv(f'h1_{s}.csv') for s in ('XAUUSDm','US500m')}
def atr(s,t):
    h=h1[s]; tr=np.maximum(h.high-h.low,np.maximum(abs(h.high-h.close.shift()),abs(h.low-h.close.shift())))
    a=tr.rolling(14).mean(); i=np.searchsorted(h.time.values,t)-1; return a.iloc[max(i,0)]
PV={'XAUUSDm':100,'US500m':1}
rows=[]
ins=d[d.entry==0]; outs=d[d.entry==1]
for _,r in ins.iterrows():
    if r.time<1796601600: continue   # 2026-12-07 00:00 UTC
    s=r.sym; side=1 if r.type==0 else -1
    o=outs[outs.pos==r.pos]
    if len(o): tx=o.time.max(); res=(o.profit+o.swap+o.comm).sum(); px=o.price.iloc[-1]; st='dong'; rs=int(o.reason.iloc[-1])
    else:
        p=P[P.ticket==r.pos]; tx=int(m1[s].index.max())+60; res=float(p.profit.sum()+p.swap.sum()) if len(p) else np.nan; px=float(p.cur.iloc[0]) if len(p) else np.nan; st='DANG MO'; rs=-1
    b=m1[s].loc[(r.time//60)*60+60:tx]
    if side>0: mfe=(b.high.max()-r.price) if len(b) else 0; 
    else: mfe=(r.price-(b.low+b.spread*(0.001 if s=='XAUUSDm' else 0.01)).min()) if len(b) else 0
    A=atr(s,r.time)
    rows.append(dict(he=N.get(r.magic,str(r.magic)),pos=r.pos,sym=s,side='BUY' if side>0 else 'SELL',vol=r.vol,tin=pd.to_datetime(r.time,unit='s')+pd.Timedelta(hours=7),
      tout=pd.to_datetime(tx,unit='s')+pd.Timedelta(hours=7) if st=='dong' else 'mo',pin=r.price,mfe_pts=round(mfe,2),mfe_atr=round(mfe/A,2),mfe_usd=round(mfe*r.vol*PV[s],1),ket_qua=round(res,1),reason=rs,comment=r.comment))
R=pd.DataFrame(rows); R.to_csv('/workspace/trail16/week_mfe.csv',index=False)
bad=R[(R.mfe_usd>=30)&(R.ket_qua<0)].sort_values('mfe_usd',ascending=False)
pd.set_option('display.width',250); pd.set_option('display.max_rows',200)
print(bad.to_string())
print(R.groupby('he').agg(n=('pos','size'),kq=('ket_qua','sum'),mfe=('mfe_usd','sum')).round(0))
print('give back trades (mfe>=1ATR):'); g=R[R.mfe_atr>=1]; print(g.groupby('he').agg(n=('pos','size'),kq=('ket_qua','sum'),mfe=('mfe_usd','sum')).round(0))
