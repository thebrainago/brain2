import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
t = mt5.symbol_info_tick("XAUUSDc"); print("bid", t.bid)
for p in mt5.positions_get(symbol="XAUUSDc") or []:
    if p.type == 1: print("SELL", p.ticket, p.volume, p.price_open, "sl", p.sl, "profit", round(p.profit,1))
print("buys", round(sum(p.volume for p in (mt5.positions_get(symbol="XAUUSDc") or []) if p.type==0),2))
a = mt5.account_info(); print("eq", a.equity, "bal", a.balance)
