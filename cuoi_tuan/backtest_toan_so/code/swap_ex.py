# swap Exness that cho 12 r5L tu deals tho (gio UTC), so voi swap XM da nam trong deals -> dieu chinh PnL ngay (lot sim m=1)
import sys, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/pl/backtest_gop_2911'); import gop_2911 as G
sys.path.insert(0,'/workspace/brain2-task/pl/backtest_portfolio_layer'); import pl_prep as PP
SWL={'XAU':-46.92,'US500':-1.578}; TRI={'XAU':2,'US500':4}
def adj_daily():
    rows={}
    for k in G.SYS:
        a=G.asset(k); d=G.load_deals(k).sort_values('t'); f,l0,l=G.SYS[k]; m=PP.DEMO_LOT[k]/l0
        sg=np.where((d.dir=='in')&(d.type=='buy'),d.vol,np.where((d.dir=='out')&(d.type=='sell'),-d.vol,0.0))
        lv=pd.Series(np.cumsum(sg),index=d.t)
        days=pd.date_range(d.t.min().normalize(), d.t.max().normalize())
        ex={}
        for D in days:
            if D.dayofweek>=5: continue
            mid=D+pd.Timedelta(days=1); v=lv[lv.index<mid]; v=float(v.iloc[-1]) if len(v) else 0.0
            if v>1e-9: ex[D]=v*m*SWL[a]*(3 if D.dayofweek==TRI[a] else 1)
        ex=pd.Series(ex,dtype=float)
        o=d[d.dir=='out']; xm=(o.swap*m).groupby(o.t.dt.normalize()).sum()
        rows[k]=ex.reindex(ex.index.union(xm.index)).fillna(0)-xm.reindex(ex.index.union(xm.index)).fillna(0)
        rows[k+'_ex']=ex; rows[k+'_xm']=xm
    return rows
if __name__=='__main__':
    r=adj_daily()
    for k in G.SYS: print(k,'Exness',round(r[k+'_ex'].sum(),1),'XM',round(r[k+'_xm'].sum(),1),'adj',round(r[k].sum(),1))
