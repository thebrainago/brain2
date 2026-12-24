import MetaTrader5 as mt5, datetime as dt
mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe", timeout=20000)
a=mt5.account_info()
if a is None or a.trade_mode!=0: raise SystemExit("NOT_DEMO")
for s in ("XAUUSDm","US500m"):
    for tf,nm in ((mt5.TIMEFRAME_M1,"M1"),(mt5.TIMEFRAME_M5,"M5")):
        got=None
        for n in (99000,50000,20000,14000):
            r=mt5.copy_rates_from_pos(s,tf,0,n)
            if r is not None and len(r): got=(n,len(r),dt.datetime.utcfromtimestamp(int(r[0]["time"])),dt.datetime.utcfromtimestamp(int(r[-1]["time"]))); break
        print(s,nm,got)
    for y in (2025,2026):
        t=mt5.copy_ticks_from(s, dt.datetime(y,1,1), 1, mt5.COPY_TICKS_ALL)
        print(s,"first tick since",y, None if t is None or len(t)==0 else dt.datetime.utcfromtimestamp(int(t[0]["time"])))
mt5.shutdown()
