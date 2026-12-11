import numpy as np, pandas as pd
def wilder_atr(h,l,c,n=14):
    pc=np.r_[c[0],c[:-1]]; tr=np.maximum(h-l,np.maximum(abs(h-pc),abs(l-pc)))
    a=np.full(len(tr),np.nan); 
    if len(tr)>n:
        a[n]=tr[1:n+1].mean()
        for i in range(n+1,len(tr)): a[i]=(a[i-1]*(n-1)+tr[i])/n
    return a
def h1_from(df):  # df index datetime, columns open high low close
    return df.resample('1h').agg({'open':'first','high':'max','low':'min','close':'last'}).dropna()
def atr_at(h1,times):  # ATR of last COMPLETED H1 bar before each time
    a=pd.Series(wilder_atr(h1.high.values,h1.low.values,h1.close.values),index=h1.index)
    pos=np.searchsorted(h1.index.values,np.array(times,dtype='datetime64[ns]'),side='right')-2  # bar containing t is pos-1; previous completed pos-2
    pos=np.clip(pos,0,len(a)-1); return a.values[pos]
def pair_deals(path):
    d=pd.read_csv(path); d['t']=pd.to_datetime(d.time,format='%Y.%m.%d %H:%M:%S'); P=[]; cur=None
    for _,r in d.iterrows():
        if r.dir=='in': cur=r
        elif cur is not None:
            P.append(dict(tin=cur.t,tout=r.t,dir=1 if cur.type=='buy' else -1,vol=cur.vol,pin=cur.price,pout=r.price,net=r.profit+r.swap+r.comm)); cur=None
    return pd.DataFrame(P)
def load_gold_bars():
    m5=pd.read_csv('/workspace/du_lieu_fx/xauusd_m5_histdata_server.csv',parse_dates=['time']).set_index('time')[['open','high','low','close']]
    m1=pd.read_csv('/workspace/sp500_sys/GOLD_i_M1.csv',parse_dates=['time']).set_index('time')
    sp=m1['spread'].median()
    m1=m1[['open','high','low','close']]
    cut=m1.index[0]
    b=pd.concat([m5[m5.index<cut],m1]); b=b[~b.index.duplicated()]
    return b,m5,m1
def load_us500_h1():
    h=pd.read_csv('/workspace/us500bt/US500Cash_H1.csv',parse_dates=['time']).set_index('time')[['open','high','low','close']]
    return h
