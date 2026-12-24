import MetaTrader5 as mt5, datetime as dt
if not mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe", timeout=20000): raise SystemExit("init fail")
a=mt5.account_info()
if a is None or a.trade_mode!=0: raise SystemExit("NOT_DEMO")
for s in ("XAUUSDm","US500m"):
    for tf,nm,n in ((mt5.TIMEFRAME_M1,"M1",300000),(mt5.TIMEFRAME_M5,"M5",300000)):
        r=mt5.copy_rates_from_pos(s,tf,0,n)
        if r is None or len(r)==0: print(s,nm,"none",mt5.last_error()); continue
        print(s,nm,len(r),dt.datetime.utcfromtimestamp(int(r[0]["time"])),"..",dt.datetime.utcfromtimestamp(int(r[-1]["time"])))
    t=mt5.copy_ticks_from(s, dt.datetime(2026,11,1), 1, mt5.COPY_TICKS_ALL)
    print(s,"first tick since 2026-11-01:", None if t is None or len(t)==0 else dt.datetime.utcfromtimestamp(int(t[0]["time"])))
d=mt5.history_deals_get(dt.datetime(2026,1,1), dt.datetime.now()+dt.timedelta(days=1)) or []
d=[x for x in d if x.type<=1]
print("demo deals since 2026-01-01:", len(d), "first", dt.datetime.utcfromtimestamp(d[0].time) if d else None)
mt5.shutdown()
