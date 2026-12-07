import MetaTrader5 as mt5, datetime as dt, itertools
mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe", timeout=15000)
U = dt.timezone.utc
r = mt5.copy_rates_range("XAUUSDm", mt5.TIMEFRAME_M5, dt.datetime(2026,12,4,0,0,tzinfo=U), dt.datetime(2026,12,4,9,0,tzinfo=U))
f = lambda t: dt.datetime.fromtimestamp(t, U).strftime("%H:%M")
print("n", len(r), f(r[0]["time"]), f(r[-1]["time"]))
for h, grp in itertools.groupby(r, key=lambda x: int(x["time"])//3600):
    g = list(grp); hi=max(g, key=lambda x:x["high"]); lo=min(g, key=lambda x:x["low"])
    print("UTC", f(g[0]["time"]), "(local +7 = %s)" % ((dt.datetime.fromtimestamp(g[0]["time"],U)+dt.timedelta(hours=7)).strftime("%H:%M")), "O %.1f H %.1f(%s) L %.1f(%s) C %.1f" % (g[0]["open"], hi["high"], f(hi["time"]), lo["low"], f(lo["time"]), g[-1]["close"]))
# high of day and low
hi=max(r, key=lambda x:x["high"]); lo=min(r, key=lambda x:x["low"]); print("DAY high", hi["high"], f(hi["time"]), "low", lo["low"], f(lo["time"]))
# after 02:55 UTC
a=[x for x in r if x["time"]>=dt.datetime(2026,12,4,2,55,tzinfo=U).timestamp()]
print("after 02:55: first open %.1f low %.1f" % (a[0]["open"], min(x["low"] for x in a)))
mt5.shutdown()
