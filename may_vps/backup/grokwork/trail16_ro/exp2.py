import MetaTrader5 as mt5, csv, os
OUT = r"C:\GrokWork\trail16_ro"
ok = mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe", timeout=20000)
a = mt5.account_info()
if not ok or a is None or a.trade_mode != 0: raise SystemExit("NOT_DEMO")
for s in ("XAUUSDm","US500m"):
    mt5.symbol_select(s, True)
    for tf,nm,n in ((mt5.TIMEFRAME_M1,"m1",25000),(mt5.TIMEFRAME_H1,"h1",3000)):
        r = mt5.copy_rates_from_pos(s, tf, 0, n)
        with open(os.path.join(OUT,"%s_%s.csv"%(nm,s)),"w",newline="") as f:
            w = csv.writer(f); w.writerow(["time","open","high","low","close","spread"])
            for x in (r if r is not None else []): w.writerow([int(x["time"]),x["open"],x["high"],x["low"],x["close"],int(x["spread"])])
        print(s, nm, 0 if r is None else len(r), mt5.last_error())
mt5.shutdown()
