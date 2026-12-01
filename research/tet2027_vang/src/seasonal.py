import pandas as pd, numpy as np, json
from scipy import stats
from tet_dates import TET
d=pd.read_csv('data/gc_daily.csv',index_col=0,parse_dates=True)[['open','high','low','close']].dropna()
d=d[d.close>0]
tr=pd.concat([d.high-d.low,(d.high-d.close.shift()).abs(),(d.low-d.close.shift()).abs()],axis=1).max(axis=1)
d['atr']=tr.rolling(14).mean()
rows=[]
for y,t in TET.items():
    if y<2005 or y>2026: continue
    tet=pd.Timestamp(t)
    for lab,start in [('dec1',pd.Timestamp(f'{y-1}-12-01')),('dec15',pd.Timestamp(f'{y-1}-12-15'))]:
        w=d[(d.index>=start)&(d.index<tet)]
        if len(w)<5: continue
        s=w.open.iloc[0]; e=w.close.iloc[-1]
        lo_i=w.low.idxmin(); lo=w.low.min()
        hi_after=w.loc[lo_i:].high.max()
        hi=w.high.max()
        rows.append(dict(year=y,start=lab,start_date=str(w.index[0].date()),tet=t,start_px=round(s,1),end_px=round(e,1),
            ret_pct=round((e/s-1)*100,2),mae_pct=round((lo/s-1)*100,2),low_date=str(lo_i.date()),
            mfe_pct=round((hi/s-1)*100,2),rally_from_low_pct=round((hi_after/lo-1)*100,2),
            atr_pct=round(w.atr.iloc[0]/s*100,2),days=len(w)))
r=pd.DataFrame(rows); r.to_csv('results/seasonal_by_year.csv',index=False)
out={}
for lab in ['dec1','dec15']:
    x=r[r.start==lab]
    # baseline: all same-length windows random start, all years
    n=int(x.days.median())
    lr=np.log(d.close).diff(n).dropna()*100
    base=(np.exp(lr/100)-1)*100
    t_=stats.ttest_1samp(x.ret_pct,0)
    # compare with unconditional mean of n-day returns over 2004-2026
    out[lab]=dict(n=len(x),pos=int((x.ret_pct>0).sum()),mean_ret=round(x.ret_pct.mean(),2),median_ret=round(x.ret_pct.median(),2),
      min_ret=round(x.ret_pct.min(),2),max_ret=round(x.ret_pct.max(),2),mean_mae=round(x.mae_pct.mean(),2),worst_mae=round(x.mae_pct.min(),2),
      median_mae=round(x.mae_pct.median(),2),mean_rally=round(x.rally_from_low_pct.mean(),2),median_rally=round(x.rally_from_low_pct.median(),2),
      t_p=round(t_.pvalue,4),window_days=n,uncond_mean=round(base[base.index>='2004'].mean(),2),uncond_pos=round((base[base.index>='2004']>0).mean()*100,1),
      binom_p_vs_uncond=round(stats.binomtest(int((x.ret_pct>0).sum()),len(x),(base[base.index>='2004']>0).mean()).pvalue,4))
    # low timing
    lowd=pd.to_datetime(x.low_date)
    out[lab]['low_month_counts']=lowd.dt.strftime('%m').value_counts().to_dict()
print(r[r.start=='dec1'].to_string()); print(json.dumps(out,indent=1))
json.dump(out,open('results/seasonal_summary.json','w'),indent=1)
