import MetaTrader5 as mt5
assert mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
for p in (mt5.positions_get() or []): print("POS",p.ticket,p.symbol,"BUY" if p.type==0 else "SELL",p.volume,p.price_open,p.sl,p.magic)
for o in (mt5.orders_get() or []): print("ORD",o.ticket,o.symbol,o.type,o.volume_current,o.price_open,o.sl,o.tp,o.magic,o.comment)
t=mt5.symbol_info_tick("XAUUSDc"); print("bid/ask",t.bid,t.ask)
mt5.shutdown()
