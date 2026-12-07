import MetaTrader5 as mt5, datetime
ok = mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
print("init", ok, mt5.last_error())
a = mt5.account_info()
print("acct", a.login, a.balance, a.equity, a.margin, a.margin_level, a.currency)
for p in mt5.positions_get() or []:
    print(p.symbol, "BUY" if p.type==0 else "SELL", p.volume, p.price_open, p.price_current, round(p.profit,2), p.sl, p.tp, datetime.datetime.fromtimestamp(p.time))
t = mt5.symbol_info_tick("XAUUSDc"); print("tick", t.bid, t.ask if t else None)
import numpy as np
r = mt5.copy_rates_from_pos("XAUUSDc", mt5.TIMEFRAME_H1, 0, 200)
h=[x[2] for x in r]; l=[x[3] for x in r]; c=[x[4] for x in r]
tr=[max(h[i]-l[i],abs(h[i]-c[i-1]),abs(l[i]-c[i-1])) for i in range(1,len(r))]
print("ATR14 H1", sum(tr[-14:])/14)
r2 = mt5.copy_rates_from_pos("XAUUSDc", mt5.TIMEFRAME_D1, 0, 15)
print("D1 closes", [x[4] for x in r2][-8:], "ATR D1", sum(max(r2[i][2]-r2[i][3],abs(r2[i][2]-r2[i-1][4]),abs(r2[i][3]-r2[i-1][4])) for i in range(1,15))/14)
print("H1 last 24 hi/lo", max(h[-24:]), min(l[-24:]))
mt5.shutdown()
