import MetaTrader5 as mt5, collections, datetime as dt
ok = mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
a = mt5.account_info()
print("init", ok, "demo" if a and a.trade_mode==0 else "NOT_DEMO", a.server if a else None, round(a.balance,2) if a else None, round(a.equity,2) if a else None, a.currency if a else None)
if not a or a.trade_mode!=0: raise SystemExit
for p in mt5.positions_get() or []:
    print("POS", p.magic, p.symbol, "buy" if p.type==0 else "sell", p.volume, round(p.profit,2), dt.datetime.utcfromtimestamp(p.time))
for s in ["XAUUSDm","US500m","JP225m"]:
    i = mt5.symbol_info(s)
    print("SYM", s, None if i is None else (i.trade_mode, i.volume_min, i.volume_step, i.trade_tick_value, i.swap_long, i.swap_short, i.bid, i.currency_profit))
d = mt5.history_deals_get(dt.datetime(2026,8,1), dt.datetime(2026,12,8)) or []
c = collections.Counter(x.magic for x in d if x.entry==0)
print("MAGICS", sorted(c.items()))
print("HAS_20261230", c.get(20261230,0), "HAS_20261231", c.get(20261231,0))
mt5.shutdown()
