import MetaTrader5 as mt5, datetime as dt, numpy as np
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe", timeout=15000)
U=dt.UTC
f=lambda t: dt.datetime.fromtimestamp(t,U)+dt.timedelta(hours=7)
d=mt5.copy_rates_from_pos("XAUUSDc", mt5.TIMEFRAME_D1, 0, 14)
print("D1 (local date) O H L C")
for x in d: print(f(x["time"]).strftime("%d/%m"), round(x["open"],1), round(x["high"],1), round(x["low"],1), round(x["close"],1))
tr=[max(d[i]["high"]-d[i]["low"], abs(d[i]["high"]-d[i-1]["close"]), abs(d[i]["low"]-d[i-1]["close"])) for i in range(1,len(d))]
print("ATR D1 (13)", round(np.mean(tr),1), "last 5 range avg", round(np.mean([x["high"]-x["low"] for x in d[-6:-1]]),1))
h=mt5.copy_rates_from_pos("XAUUSDc", mt5.TIMEFRAME_H1, 0, 120)
hi=np.array([x["high"] for x in h]); lo=np.array([x["low"] for x in h]); cl=np.array([x["close"] for x in h])
print("H1 last 12 (local):")
for x in h[-12:]: print(f(x["time"]).strftime("%d/%m %H:%M"), round(x["open"],1), round(x["high"],1), round(x["low"],1), round(x["close"],1))
# swing points on H1 (3 left/right)
sw=[]
for i in range(3,len(h)-3):
    if hi[i]==hi[i-3:i+4].max(): sw.append(("H",f(h[i]["time"]).strftime("%d/%m %H:%M"),round(hi[i],1)))
    if lo[i]==lo[i-3:i+4].min(): sw.append(("L",f(h[i]["time"]).strftime("%d/%m %H:%M"),round(lo[i],1)))
print("H1 swings (last 120h):", sw[-16:])
tk=mt5.symbol_info_tick("XAUUSDc"); print("bid", tk.bid, "ask", tk.ask)
# EMA20 H1 and 200
def ema(a,n):
    k=2/(n+1); e=a[0]
    for v in a[1:]: e=v*k+e*(1-k)
    return e
print("EMA20 H1", round(ema(cl,20),1), "EMA50 H1", round(ema(cl,50),1))
# VWAP-ish: typical price avg over today
mt5.shutdown()
