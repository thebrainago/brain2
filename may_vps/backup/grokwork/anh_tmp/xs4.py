import MetaTrader5 as mt5, datetime as dt
mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe", timeout=15000)
U=dt.timezone.utc
r = mt5.copy_rates_range("XAUUSDm", mt5.TIMEFRAME_M1, dt.datetime(2026,12,3,13,8,tzinfo=U), dt.datetime(2026,12,3,15,0,tzinfo=U))
entry=3766.4; sl=entry+8; tp=entry-10
res=None
for x in r:
    if x["time"] < dt.datetime(2026,12,3,13,9,tzinfo=U).timestamp(): continue
    if x["time"] > dt.datetime(2026,12,3,14,39,tzinfo=U).timestamp(): break
    if x["high"]>=sl: res=("SL", x["time"]); break
    if x["low"]<=tp: res=("TP", x["time"]); break
print("xs4 SELL 20:08 local ->", res and (res[0], dt.datetime.fromtimestamp(res[1],U).strftime("%H:%M UTC")), "$ per pt at 0.08 lot = 8")
print("M1 at 13:08", [ (round(x["open"],1)) for x in r[:2]])
mt5.shutdown()
