# -*- coding: utf-8 -*-
"""se_table.py - port NGUYEN VAN prep_v3.build (v3 feature table tren luoi M1 CFD) de dung cho bo phat tin hieu live.
Khac prep_v3 duy nhat: (1) nhan x/f/fa da nap san (khong doc parquet), (2) khong mirror, (3) bo cot profile (poc/vah/val -> NaN, xs1-xs10 khong dung),
(4) danh sach su kien tin tuc (EVENTS) doc tu events.json. Cua so ~22 ngay, bat dau o ranh gioi ngay NY (17:00 ET).
"""
import numpy as np, pandas as pd, json, os, warnings
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
EVENTS_DEFAULT = [('2026-06-05 12:30',30),('2026-06-17 18:00',60),('2026-07-02 12:30',30),('2026-07-29 18:00',60),('2026-08-07 12:30',30),('2026-09-04 12:30',30),('2026-09-16 18:00',60),('2026-10-02 12:30',30),('2026-10-28 18:00',60),('2026-11-06 13:30',30)]
def load_events():
    p = os.path.join(HERE, 'events.json')
    try:
        j = json.load(open(p, encoding='utf-8')); return [(e[0], int(e[1])) for e in j.get('events', [])] or EVENTS_DEFAULT
    except Exception:
        return EVENTS_DEFAULT
def sess_label(idx): return (idx.tz_convert('America/New_York')+pd.Timedelta(hours=6)).strftime('%Y%m%d')
def ema(s,n): return s.ewm(span=n,adjust=False).mean()
def adx(h,l,c,n=14):
    up=h.diff(); dn=-l.diff(); pdm=np.where((up>dn)&(up>0),up,0.); mdm=np.where((dn>up)&(dn>0),dn,0.)
    tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1); atr=tr.ewm(alpha=1/n,adjust=False).mean()
    pdi=100*pd.Series(pdm,index=h.index).ewm(alpha=1/n,adjust=False).mean()/atr; mdi=100*pd.Series(mdm,index=h.index).ewm(alpha=1/n,adjust=False).mean()/atr
    dx=100*(pdi-mdi).abs()/(pdi+mdi); return dx.ewm(alpha=1/n,adjust=False).mean(),atr
def window_start(end_ts, days=22):
    """17:00 ET (ranh gioi ngay NY cua nyday) cach end_ts >= days ngay."""
    ny = (end_ts - pd.Timedelta(days=days)).tz_convert('America/New_York')
    b = ny.normalize() + pd.Timedelta(hours=17)
    if b > ny: b -= pd.Timedelta(days=1)
    return b.tz_convert('UTC')
def build_table(x, f, fa, events=None, tick=0.01):
    """x: CFD M1 (UTC index; open high low close spread tick_volume). f: futures minute feats (da chon hop dong). fa: aux (ES). -> D"""
    events = events or load_events()
    f=f.copy(); f['d1']=f.bv-f.sv
    lab=sess_label(f.index); f['sess']=lab; g=f.groupby('sess')
    f['cvd']=g.d1.cumsum(); f['vwap']=g.pq.cumsum()/g.vol.cumsum()
    idx=x.index; F=pd.DataFrame(index=idx)
    def fl(col,expr=None):
        return (f[col] if expr is None else expr).reindex(idx).fillna(0)
    F['d1']=fl('d1'); F['vol']=fl('vol'); F['n']=fl('n')
    for i in (1,2,3): F[f'g{i}']=(f[f'b{i}v']-f[f's{i}v']).reindex(idx).fillna(0)
    F['swn']=(f.swb_q-f.sws_q).reindex(idx).fillna(0)
    F['imb']=(f.bimb-f.simb).reindex(idx).fillna(0); F['stk']=(f.bstk-f.sstk).reindex(idx).fillna(0)
    F['ask_hi']=f.ask_at_hi.reindex(idx).fillna(0); F['bid_lo']=f.bid_at_lo.reindex(idx).fillna(0)
    for c in ['o','h','l','c','cvd','vwap']: F['f_'+c]=f[c].reindex(idx).ffill(limit=30)
    F['fut_ok']=f['c'].reindex(idx).notna().rolling(30,min_periods=1).sum()>=5
    D=x.join(F)
    fa=fa.copy(); fa['d1']=fa.bv-fa.sv
    D['a_c']=fa.c.reindex(idx).ffill(limit=30); D['a_d1']=fa.d1.reindex(idx).fillna(0); D['a_vol']=fa.vol.reindex(idx).fillna(0)
    D['a_ok']=fa['c'].reindex(idx).notna().rolling(30,min_periods=1).sum()>=5
    m5=D[['open','high','low','close']].resample('5min').agg({'open':'first','high':'max','low':'min','close':'last'}).dropna()
    tr=pd.concat([m5.high-m5.low,(m5.high-m5.close.shift()).abs(),(m5.low-m5.close.shift()).abs()],axis=1).max(axis=1)
    m5['atr5']=tr.ewm(alpha=1/14,adjust=False).mean(); m5['ema20']=ema(m5.close,20); m5['ema200']=ema(m5.close,200)
    m5s=m5[['atr5','ema20','ema200']].shift(1); m5s.index=m5s.index+pd.Timedelta(minutes=5); D=D.join(m5s.reindex(idx,method='ffill'))
    h1=D[['open','high','low','close']].resample('1h').agg({'open':'first','high':'max','low':'min','close':'last'}).dropna()
    h1['ema55']=ema(h1.close,55); h1['adx'],h1['atrh1']=adx(h1.high,h1.low,h1.close); h1['ema55_slope']=np.sign(h1.ema55-h1.ema55.shift(3)); h1['ema55_side']=np.sign(h1.close-h1.ema55)
    h1s=h1[['ema55','adx','atrh1','ema55_slope','ema55_side']].shift(1); h1s.index=h1s.index+pd.Timedelta(hours=1); D=D.join(h1s.reindex(idx,method='ffill'))
    D['basis']=(D.f_c-D.close).rolling(60,min_periods=10).median()
    D['vwap_cfd']=D.f_vwap-D.basis; D['vwap_dev']=(D.close-D.vwap_cfd)/D.atr5
    dev=(D.f_c-D.f_vwap); sess=pd.Series(sess_label(idx),index=idx)
    s1=dev.groupby(sess).cumsum(); cnt=dev.groupby(sess).cumcount()+1; s2=(dev**2).groupby(sess).cumsum()
    D['vwap_sd']=np.sqrt(np.maximum(s2/cnt-(s1/cnt)**2,0)); D['vwap_z']=dev/D.vwap_sd.replace(0,np.nan)
    z=lambda s,n=1440: s/s.rolling(n,min_periods=300).std()
    for w in (5,15,30,60):
        D[f'd{w}']=D.d1.rolling(w).sum(); D[f'd{w}z']=z(D[f'd{w}'])
        D[f'v{w}']=D.vol.rolling(w).sum(); D[f'vr{w}']=D[f'v{w}']/D[f'v{w}'].rolling(1440,min_periods=300).mean()
        D[f'fr{w}']=(D.f_c-D.f_c.shift(w))/D.atr5
        D[f'cr{w}']=(D.close-D.close.shift(w))/D.atr5
    for i in (1,2,3):
        for w in (15,30,60): D[f'g{i}_{w}']=D[f'g{i}'].rolling(w).sum(); D[f'g{i}_{w}z']=z(D[f'g{i}_{w}'])
    for w in (15,30): D[f'sw{w}']=D.swn.rolling(w).sum(); D[f'sw{w}z']=z(D[f'sw{w}'])
    for w in (5,15,30): D[f'imb{w}']=D.imb.rolling(w).sum(); D[f'stk{w}']=D.stk.rolling(w).sum(); D[f'imb{w}z']=z(D[f'imb{w}'])
    D['cvd30']=D.f_cvd.diff(30); D['cvd60']=D.f_cvd.diff(60); D['fpx30']=D.f_c.diff(30)
    for w in (15,30,60):
        D[f'fhi{w}']=D.f_c.rolling(w).max(); D[f'flo{w}']=D.f_c.rolling(w).min(); D[f'chi{w}']=D.f_cvd.rolling(w).max(); D[f'clo{w}']=D.f_cvd.rolling(w).min()
        D[f'hi{w}']=D.high.rolling(w).max().shift(1); D[f'lo{w}']=D.low.rolling(w).min().shift(1)
    D['cvd_sd']=D.d1.rolling(1440,min_periods=300).std()
    for w in (5,15,30):
        D[f'ar{w}']=(D.a_c-D.a_c.shift(w)); D[f'ar{w}z']=D[f'ar{w}']/D[f'ar{w}'].rolling(1440,min_periods=300).std()
        D[f'fz{w}']=(D.f_c-D.f_c.shift(w)); D[f'fz{w}z']=D[f'fz{w}']/D[f'fz{w}'].rolling(1440,min_periods=300).std()
        D[f'ad{w}']=D.a_d1.rolling(w).sum(); D[f'ad{w}z']=D[f'ad{w}']/D[f'ad{w}'].rolling(1440,min_periods=300).std()
    nyd=pd.Series((idx.tz_convert('America/New_York')+pd.Timedelta(hours=7)).strftime('%Y-%m-%d'),index=idx); D['nyday']=nyd.values
    dd=D.groupby('nyday').agg(H=('high','max'),L=('low','min'),C=('close','last')); dd['ibs']=(dd.C-dd.L)/(dd.H-dd.L)
    D['pdH']=D.nyday.map(dd.H.shift(1)); D['pdL']=D.nyday.map(dd.L.shift(1)); D['pdC']=D.nyday.map(dd.C.shift(1)); D['ibs_prev']=D.nyday.map(dd.ibs.shift(1))
    D['dH']=D.high.groupby(D.nyday).cummax().shift(1); D['dL']=D.low.groupby(D.nyday).cummin().shift(1)
    ny=idx.tz_convert('America/New_York'); ldn=idx.tz_convert('Europe/London')
    def orng(local,h0,m0,h1_,m1_,name):
        t=local.hour*60+local.minute; inw=(t>=h0*60+m0)&(t<h1_*60+m1_)
        s=pd.Series(inw,index=idx); hh=D.high.where(s); ll=D.low.where(s); key=pd.Series(local.strftime('%Y%m%d'),index=idx)
        H=hh.groupby(key).transform('max'); L=ll.groupby(key).transform('min')
        done=pd.Series(t>=h1_*60+m1_,index=idx)
        D[name+'_hi']=H.where(done); D[name+'_lo']=L.where(done)
    orng(ny,9,30,10,0,'nyor'); orng(ny,9,30,10,30,'nyib'); orng(ny,8,20,8,50,'cxor'); orng(ldn,8,0,8,30,'lnor')
    t=idx.hour*60+idx.minute; inw=pd.Series(t<420,index=idx); key=pd.Series(idx.strftime('%Y%m%d'),index=idx)
    H=D.high.where(inw).groupby(key).transform('max'); L=D.low.where(inw).groupby(key).transform('min'); done=pd.Series(t>=420,index=idx); D['as_hi']=H.where(done); D['as_lo']=L.where(done)
    for nm in ('poc_p','vah_p','val_p'): D[nm]=np.nan   # profile: khong dung cho xs1-xs10
    D['hour']=idx.hour; D['minute']=idx.minute; D['dow']=idx.day_of_week; D['ny_t']=ny.hour*60+ny.minute
    D['rollover']=nyd.ne(nyd.shift()).values; D['spread_px']=D.spread*tick
    nb=np.zeros(len(D),bool)
    for tt,w in events:
        tt=pd.Timestamp(tt,tz='UTC'); nb|=(idx>=tt-pd.Timedelta(minutes=w))&(idx<=tt+pd.Timedelta(minutes=w))
    D['news']=nb
    D['month']=idx.strftime('%Y-%m')
    return D
