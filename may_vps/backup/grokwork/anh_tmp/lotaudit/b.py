import pandas as pd, numpy as np
d=pd.read_csv(r"C:\GrokWork\anh_tmp\lotaudit\deals.csv"); d["t"]=pd.to_datetime(d.t)
d["pnl"]=d.profit+d.swap+d.comm
names={2026112901:"g2",2026112902:"x1",2026112903:"xs2",2026112904:"xs4",2026112905:"xs6",2026112906:"xs7",2026112907:"xs10",2026112908:"u13",2026112909:"u12",2026112910:"u2",2026112911:"up1",2026112912:"up2",20261219:"V19",20261220:"IBS_US",20261222:"IBS_XAU",20261230:"DOW",20261214:"EA13"}
d["sys"]=d.magic.map(names)
# deal magic for closing deals could be 0 (SL/TP)? map via position id
pm=d[d.entry==0].groupby("pos").agg(magic=("magic","first"),sym=("sym","first"),t0=("t","first"),vol=("vol","sum"))
c=d[d.entry==1].groupby("pos").agg(t1=("t","last"),pnl_c=("pnl","sum"))
sw=d[d.entry==0].groupby("pos").pnl.sum()
p=pm.join(c,how="left"); p["pnl"]=p.pnl_c.fillna(0)+sw.reindex(p.index).fillna(0); p["closed"]=p.t1.notna()
p["sys"]=p.magic.map(names)
rows=[]
for s,g in p.groupby("sys"):
    gc=g[g.closed]
    w=gc[gc.pnl>0].pnl.sum(); l=-gc[gc.pnl<0].pnl.sum()
    # equity-ish drawdown of closed pnl cumulative by close time
    cum=gc.sort_values("t1").pnl.cumsum(); dd=(cum.cummax()-cum).max() if len(cum) else 0
    rows.append(dict(sys=s,n_closed=len(gc),wr=round((gc.pnl>0).mean()*100,1) if len(gc) else None,pf=round(w/l,2) if l>0 else None,net=round(gc.pnl.sum(),0),dd_closed=round(dd,0),avg_lot=round(g.vol.mean(),2),open=int((~g.closed).sum())))
print(pd.DataFrame(rows).to_string(index=False))
print("range", d.t.min(), d.t.max())
# also by-day total pnl 
print(p[p.closed].groupby(p.t1.dt.strftime("%m-%d")).pnl.sum().round(0).to_string())
