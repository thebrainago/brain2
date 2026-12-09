import pandas as pd
d=pd.read_csv(r"C:\GrokWork\anh_tmp\lotaudit\deals.csv")
d["t"]=pd.to_datetime(d.t)
o=d[d.entry==0].copy()
o["day"]=o.t.dt.strftime("%m-%d")
print(o.groupby(["magic","day"]).vol.agg(lambda s: sorted(set(round(x,2) for x in s))).unstack(level=0).to_string() if False else "")
for mg,g in o.groupby("magic"):
    print(mg, g.sym.iloc[0], "n=",len(g))
    print("   ", "; ".join("%s:%s"%(k, sorted(set(round(x,2) for x in v.vol))) for k,v in g.groupby("day")))
