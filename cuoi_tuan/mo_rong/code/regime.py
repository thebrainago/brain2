# Bo loc che do (bien dong, ADX, VIX, Hurst, dollar, COT, lich) cho 2 he IBS dang chay: IBS vang i25-h3-MA50 va IBS US500 R6b
import sys, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/mr/code'); from lib import *; from extdata import vix, cot
FOMC=pd.to_datetime(pd.read_csv('/workspace/brain2-task/mr/ext/fomc_dates.csv').date)
def adx(h,l,c,n=14):
    up=np.r_[0,np.diff(h)]; dn=np.r_[0,-np.diff(l)]; pdm=np.where((up>dn)&(up>0),up,0); ndm=np.where((dn>up)&(dn>0),dn,0)
    tr=atr(h,l,c,1); a=pd.Series(tr).ewm(alpha=1/n).mean(); pdi=100*pd.Series(pdm).ewm(alpha=1/n).mean()/a; ndi=100*pd.Series(ndm).ewm(alpha=1/n).mean()/a
    return (100*(np.abs(pdi-ndi)/(pdi+ndi)).ewm(alpha=1/n).mean()).values
def base(sym):
    df=load(sym); o,h,l,c=[df[k].values for k in 'ohlc']; rg=h-l; ibs=np.where(rg>0,(c-l)/np.where(rg>0,rg,1),.5)
    up=np.r_[False,c[1:]>c[:-1]]; F=np.zeros(len(c),bool)
    if sym=='XAUUSDm': e=(ibs<0.25)&(c>sma(c,50)); mh=3
    else: e=ibs<0.2; mh=5
    return df,e,up,F,mh
def filters(df,sym):
    o,h,l,c=[df[k].values for k in 'ohlc']; idx=df.index; n=len(c); f={}
    v=atr(h,l,c,20)/c; vp=pd.Series(v).rolling(252,min_periods=120).rank(pct=True).values
    for q in (0.3,0.5,0.7): f[f'volpct<{q}']=vp<q; f[f'volpct>{q}']=vp>q
    A=adx(h,l,c)
    for t in (20,25): f[f'adx<{t}']=A<t; f[f'adx>{t}']=A>t
    V=vix().reindex(idx).ffill().values; Vm=pd.Series(V).rolling(20).mean().values
    for t in (15,20,25): f[f'vix<{t}']=V<t; f[f'vix>{t}']=V>t
    f['vix>ma20']=V>Vm; f['vix<ma20']=V<Vm
    r=np.diff(np.log(c),prepend=np.nan)
    # Hurst don gian: ty so phuong sai 10 ngay tren cua so 100
    vr=pd.Series(r).rolling(10).sum().rolling(100).var()/(10*pd.Series(r).rolling(100).var()); f['VR10<1']=(vr<1).values; f['VR10>1']=(vr>1).values
    eu=load('EURUSDm').c.reindex(idx).ffill().values; f['usd_yeu(EURUSD>SMA50)']=eu>sma(eu,50); f['usd_manh']=eu<sma(eu,50)
    if sym=='XAUUSDm':
        mm=cot()['XAU'].reindex(idx,method='ffill').values; mp=pd.Series(mm).rolling(156,min_periods=52).rank(pct=True).values
        for q in (0.3,0.5,0.7): f[f'cot_mm_pct<{q}']=mp<q; f[f'cot_mm_pct>{q}']=mp>q
        ag=load('XAGUSDm').c.reindex(idx).ffill().values; gsr=c/ag; z=(gsr-sma(gsr,60))/pd.Series(gsr).rolling(60).std().values
        f['gsr_z>0']=z>0; f['gsr_z<0']=z<0
    sp=load('US500m').c.reindex(idx).ffill().values; f['us500>sma50']=sp>sma(sp,50); f['us500<sma50']=sp<sma(sp,50)
    dow=idx.dayofweek.values
    for d in range(5): f[f'khong_vao_thu{d}']=dow!=d
    days=idx.normalize(); fo=np.isin(days,FOMC); f['khong_vao_truoc_FOMC']=~np.r_[fo[1:],False]
    return f
def run(sym):
    df,e,up,F,mh=base(sym); idx=df.index; rows=[]
    def ev(mask,name):
        pos=run_state(df.o.values,df.c.values,e&mask,F,up,F,mh,0.,df.c.values,df.l.values,df.h.values)
        pnl=pnl_from_pos(df,pos,sym); a,b=isoos(pnl,pos,idx); rows.append(dict(sym=sym,filt=name,**{'is_'+k:v for k,v in a.items()},**{'oos_'+k:v for k,v in b.items()}))
    ev(np.ones(len(e),bool),'BASE')
    for k,m in filters(df,sym).items(): ev(np.nan_to_num(m).astype(bool),k)
    R=pd.DataFrame(rows); b0=R.iloc[0]
    R['d_is_sr']=R.is_sr-b0.is_sr; R['d_oos_net']=R.oos_net-b0.oos_net; R['d_oos_dd']=R.oos_dd-b0.oos_dd
    return R
if __name__=='__main__':
    pd.set_option('display.width',250)
    for s in ('XAUUSDm','US500m'):
        R=run(s); R.to_csv(f'/workspace/brain2-task/mr/res/regime_{s}.csv',index=False)
        print(R.sort_values('d_is_sr',ascending=False).head(10)[['filt','is_net','is_sr','is_n','oos_net','oos_pf','oos_dd','oos_n','d_is_sr','d_oos_net','d_oos_dd']].round(2).to_string())
        print(R[R.filt=='BASE'][['is_net','is_sr','is_n','oos_net','oos_pf','oos_dd','oos_n']].round(2).to_string())
