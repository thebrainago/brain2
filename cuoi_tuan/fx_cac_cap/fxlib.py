import glob, numpy as np, pandas as pd, sys
sys.path.insert(0,'/workspace/brain2-task/fx')
from numba import njit
DATA='/workspace/brain2-task/exness/data'
OOS0=pd.Timestamp('2025-09-01',tz='UTC'); END=pd.Timestamp('2026-12-01',tz='UTC')
def load(sym):
    fs=sorted(glob.glob(f'{DATA}/{sym}_20*_m1.parquet'))
    D=pd.concat([pd.read_parquet(f) for f in fs]); D.index=pd.DatetimeIndex(D.index).tz_localize('UTC')
    D=D[~D.index.duplicated()].sort_index(); return D
def ema(s,n): return s.ewm(span=n,adjust=False).mean()
def adx(h,l,c,n=14):
    up=h.diff(); dn=-l.diff(); pdm=np.where((up>dn)&(up>0),up,0.); mdm=np.where((dn>up)&(dn>0),dn,0.)
    tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1); atr=tr.ewm(alpha=1/n,adjust=False).mean()
    pdi=100*pd.Series(pdm,index=h.index).ewm(alpha=1/n,adjust=False).mean()/atr; mdi=100*pd.Series(mdm,index=h.index).ewm(alpha=1/n,adjust=False).mean()/atr
    dx=100*(pdi-mdi).abs()/(pdi+mdi); return dx.ewm(alpha=1/n,adjust=False).mean(),atr
def features(X):
    D=X.rename(columns={'o':'open','h':'high','l':'low','c':'close'}).copy(); idx=D.index
    agg={'open':'first','high':'max','low':'min','close':'last'}
    m5=D[['open','high','low','close']].resample('5min').agg(agg).dropna()
    tr=pd.concat([m5.high-m5.low,(m5.high-m5.close.shift()).abs(),(m5.low-m5.close.shift()).abs()],axis=1).max(axis=1)
    m5['atr5']=tr.ewm(alpha=1/14,adjust=False).mean(); s=m5[['atr5']].shift(1); s.index=s.index+pd.Timedelta(minutes=5); D=D.join(s.reindex(idx,method='ffill'))
    h1=D[['open','high','low','close']].resample('1h').agg(agg).dropna()
    h1['ema55']=ema(h1.close,55); h1['adx'],h1['atrh1']=adx(h1.high,h1.low,h1.close); h1['ema55_side']=np.sign(h1.close-h1.ema55)
    s=h1[['adx','atrh1','ema55_side']].shift(1); s.index=s.index+pd.Timedelta(hours=1); D=D.join(s.reindex(idx,method='ffill'))
    nyd=pd.Series((idx.tz_convert('America/New_York')+pd.Timedelta(hours=7)).strftime('%Y-%m-%d'),index=idx); D['nyday']=nyd.values
    D['dH']=D.high.groupby(D.nyday).cummax().shift(1); D['dL']=D.low.groupby(D.nyday).cummin().shift(1)
    ldn=idx.tz_convert('Europe/London'); t=ldn.hour*60+ldn.minute; inw=pd.Series((t>=480)&(t<510),index=idx); key=pd.Series(ldn.strftime('%Y%m%d'),index=idx)
    D['lnor_hi']=D.high.where(inw).groupby(key).transform('max').where(pd.Series(t>=510,index=idx)); D['lnor_lo']=D.low.where(inw).groupby(key).transform('min').where(pd.Series(t>=510,index=idx))
    D['hour']=idx.hour; D['dow']=idx.day_of_week; D['rollover']=nyd.ne(nyd.shift()).values
    at=idx.tz_convert('Europe/Athens'); D['fl']=(((at.dayofweek==4)&(at.hour>=21))*2).astype(np.int64)
    return D
def cross(c): c=np.asarray(c,bool); return c&~np.r_[False,c[:-1]]
@njit(cache=True)
def cool(s,n=10):
    out=np.zeros_like(s); last=-10**9
    for i in range(len(s)):
        if s[i]!=0 and i-last>=n: out[i]=s[i]; last=i
    return out
def sig_raw(D):
    C=D.close.values;H=D.high.values;L=D.low.values; side=np.nan_to_num(D.ema55_side.values); lh=D.lnor_hi.values; ll=D.lnor_lo.values
    dH=D.dH.values; dL=D.dL.values
    mk=lambda up,dn: cool(cross(up).astype(np.int64)-cross(dn).astype(np.int64))
    fade=lambda hi,lo: cool(-cross(hi).astype(np.int64)+cross(lo).astype(np.int64))
    with np.errstate(invalid='ignore'):
        return {'lnor_break_trend':mk((C>lh)&(side>0),(C<ll)&(side<0)),
                'day_ext_fail_px':fade((H>dH)&(C<dH),(L<dL)&(C>dL))}
def filt(D,s,adxm,sess):
    a=np.nan_to_num(D.adx.values); h=D.hour.values; s=s.astype(float).copy()
    if adxm=='gt20': s=np.where(a>20,s,0)
    if sess=='ldny': s=np.where((h>=7)&(h<20),s,0)
    elif sess=='ny': s=np.where((h>=13)&(h<20),s,0)
    return s.astype(np.int64)
