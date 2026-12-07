import time, datetime as dt
import MetaTrader5 as mt5
EXE = r"C:\Program Files\MetaTrader 5\terminal64.exe"
assert mt5.initialize(path=EXE, timeout=20000), mt5.last_error()
a = mt5.account_info(); print("acct trade_mode", a.trade_mode, "login_ok", a.login == __REDACTED_ACCOUNT__, a.server)
ti = mt5.terminal_info(); print("connected", ti.connected, "maxbars", ti.maxbars)
now = time.time(); print("utc now", dt.datetime.utcfromtimestamp(now))
for s in ("XAUUSDm", "US500m"):
    t = mt5.symbol_info_tick(s)
    print(s, "tick", t.bid, t.ask, dt.datetime.utcfromtimestamp(t.time), "tick.time-now h=%.2f" % ((t.time-now)/3600))
    r = mt5.copy_rates_from_pos(s, mt5.TIMEFRAME_M1, 0, 3)
    for x in r: print("  bar", dt.datetime.utcfromtimestamp(int(x["time"])), x["close"])
    r = mt5.copy_rates_from_pos(s, mt5.TIMEFRAME_M1, 0, 1440*3)
    print("  n", len(r), "first", dt.datetime.utcfromtimestamp(int(r[0]["time"])), "last", dt.datetime.utcfromtimestamp(int(r[-1]["time"])))
    # gaps
    import numpy as np
    d = np.diff(r["time"]); big = np.where(d > 3600)[0]
    for i in big: print("  gap", dt.datetime.utcfromtimestamp(int(r["time"][i])), "->", dt.datetime.utcfromtimestamp(int(r["time"][i+1])))
mt5.shutdown()
