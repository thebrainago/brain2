import MetaTrader5 as mt5, datetime as dt
assert mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
for p in (mt5.positions_get() or []):
    print(p.ticket,p.symbol,"BUY" if p.type==0 else "SELL",p.volume,p.price_open,p.sl,p.tp,p.magic,repr(p.comment),dt.datetime.fromtimestamp(p.time,dt.timezone(dt.timedelta(hours=7))),p.profit)
mt5.shutdown()
