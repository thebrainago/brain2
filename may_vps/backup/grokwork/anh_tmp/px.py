import MetaTrader5 as mt5, datetime as dt, numpy as np
mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe", timeout=15000)
now = int(mt5.symbol_info_tick("XAUUSDm").time)
r = mt5.copy_rates_range("XAUUSDm", mt5.TIMEFRAME_M15, dt.datetime(2026,12,3,12,0), dt.datetime(2026,12,4,8,30))
f = lambda t: dt.datetime.fromtimestamp(t, dt.UTC).strftime("%m-%d %H:%M")
print("n", len(r))
# hourly summary UTC
import itertools
for h, grp in itertools.groupby(r, key=lambda x: int(x["time"])//3600):
    g = list(grp); print(f(g[0]["time"]), "O %.1f H %.1f L %.1f C %.1f" % (g[0]["open"], max(x["high"] for x in g), min(x["low"] for x in g), g[-1]["close"]))
d = mt5.copy_rates_from_pos("XAUUSDm", mt5.TIMEFRAME_D1, 0, 5)
for x in d: print("D1", f(x["time"]), x["open"], x["high"], x["low"], x["close"])
mt5.shutdown()
