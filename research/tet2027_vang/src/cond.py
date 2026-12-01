import pandas as pd, numpy as np
from tet_dates import TET
d=pd.read_csv('data/gc_daily.csv',index_col=0,parse_dates=True)[['open','high','low','close']].dropna()
tr=pd.concat([d.high-d.low,(d.high-d.close.shift()).abs(),(d.low-d.close.shift()).abs()],axis=1).max(axis=1)
atr=tr.rolling(14).mean(); print('ATR14 now',round(atr.iloc[-1],1), 'pct',round(atr.iloc[-1]/d.close.iloc[-1]*100,2))
rv=np.log(d.close).diff().rolling(20).std()*np.sqrt(252)*100; print('RV20 now',round(rv.iloc[-1],1))
r=pd.read_csv('results/seasonal_by_year.csv'); r=r[r.start=='dec1'].copy()
pre=[];peak=[];rvs=[]
for y in r.year:
    s=pd.Timestamp(f'{y-1}-12-01'); w=d[d.index<s]
    pre.append(round((w.close.iloc[-1]/w.close.iloc[-64]-1)*100,2))
    peak.append(round((w.close.iloc[-1]/w.close.iloc[-252:].max()-1)*100,2))
    rvs.append(round(rv[rv.index<s].iloc[-1],1))
r['pre3m']=pre; r['from_1y_high']=peak; r['rv20']=rvs
print(r[['year','ret_pct','mae_pct','rally_from_low_pct','pre3m','from_1y_high','rv20']].to_string())
for name,m in [('pre3m<0',r.pre3m<0),('pre3m>=0',r.pre3m>=0),('>15% below 1y high',r.from_1y_high<-15),('<=15% below',r.from_1y_high>=-15)]:
    x=r[m]; print(name,len(x),'pos',(x.ret_pct>0).sum(),'mean',round(x.ret_pct.mean(),2),'median',round(x.ret_pct.median(),2),'mae mean',round(x.mae_pct.mean(),2),'worst',x.mae_pct.min())
r.to_csv('results/seasonal_dec1_conditioned.csv',index=False)
print('now pre3m',round((d.close.iloc[-1]/d.close.iloc[-64]-1)*100,2),'from 1y high',round((d.close.iloc[-1]/d.close.iloc[-252:].max()-1)*100,2))
