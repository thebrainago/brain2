import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
t = mt5.symbol_info_tick("XAUUSDc"); print("bid", t.bid)
ps = mt5.positions_get(symbol="XAUUSDc") or []
for p in sorted(ps, key=lambda x: x.price_open): print(p.ticket, round(p.price_open,1), "sl", p.sl, "pl", round(p.profit,1))
a = mt5.account_info(); print("eq", a.equity, "bal", a.balance, "ml", round(a.margin_level), "lots", round(sum(p.volume for p in ps),2), "sumpl", round(sum(p.profit for p in ps),1))
rs = mt5.copy_rates_from_pos("XAUUSDc", mt5.TIMEFRAME_H1, 0, 6); print([ (round(float(r["low"]),1), round(float(r["high"]),1)) for r in rs])
