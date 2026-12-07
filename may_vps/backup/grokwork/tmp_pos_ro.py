import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
t = mt5.symbol_info_tick("XAUUSDc"); print("bid", t.bid)
ps = mt5.positions_get(symbol="XAUUSDc") or []
for p in ps: print(p.ticket, "BUY" if p.type==0 else "SELL", p.volume, round(p.price_open,1), "sl", p.sl, "pl", round(p.profit,1))
