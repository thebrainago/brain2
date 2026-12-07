import pandas as pd, numpy as np
for a in ("XAU","US500"):
    c = pd.read_pickle(r"C:\GrokWork\he_2911\state\cfd_%s.pkl" % a)
    now = pd.Timestamp.now(tz="UTC")
    print(a, len(c), c.index[0], c.index[-1], "future bars:", int((c.index>now).sum()))
    d = c.index.to_series().diff().dt.total_seconds().div(60)
    print(d[d>30].to_string())
