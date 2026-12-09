import MetaTrader5 as mt5, datetime as dt
VN=dt.timezone(dt.timedelta(hours=7))
assert mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
a=mt5.account_info(); print("trial","trial" in (a.server or "").lower())
S="XAUUSDc"
for p in (mt5.positions_get() or []): print("POS",p.ticket,p.symbol,p.volume,p.price_open,p.sl,p.magic)
for o in (mt5.orders_get() or []): print("ORD",o.ticket,o.symbol,o.type,o.volume_current,o.price_open,o.magic)
t=mt5.symbol_info_tick(S); print("bid/ask",t.bid,t.ask)
r=mt5.copy_rates_from_pos(S,mt5.TIMEFRAME_M15,0,40)
for x in r:
    print(dt.datetime.fromtimestamp(x[0],dt.timezone.utc).astimezone(VN).strftime("%m-%d %H:%M"),x[2],x[3])
mt5.shutdown()
