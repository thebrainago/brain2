import MetaTrader5 as mt5, datetime as dt, json
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe", timeout=15000)
a=mt5.account_info()
print("login", a.login, "bal", a.balance, "eq", a.equity, "margin", a.margin, "free", a.margin_free, "lvl", a.margin_level, "profit", a.profit, "credit", a.credit, a.currency, "so_mode", a.margin_so_mode, "so_call", a.margin_so_call, "so_so", a.margin_so_so, "lev", a.leverage)
si=mt5.symbol_info("XAUUSDc")
print("sym", si.name, "contract", si.trade_contract_size, "vmin", si.volume_min, "vstep", si.volume_step, "vmax", si.volume_max, "digits", si.digits, "stops", si.trade_stops_level, "swap_l", si.swap_long, "bid", si.bid, "ask", si.ask)
ps=mt5.positions_get(symbol="XAUUSDc") or []
tot=0
print("n", len(ps))
for p in sorted(ps,key=lambda x:x.time):
    tot+=p.volume
    print(dt.datetime.fromtimestamp(p.time,dt.UTC).strftime("%m-%d %H:%M"), "BUY" if p.type==0 else "SELL", p.volume, p.price_open, "sl", p.sl, "tp", p.tp, "pl", round(p.profit,2), "swap", p.swap, p.comment)
vol=sum(p.volume for p in ps); avg=sum(p.volume*p.price_open for p in ps)/vol
print("vol", vol, "avg entry", round(avg,3), "float", round(sum(p.profit for p in ps),2), "swap", sum(p.swap for p in ps))
print("orders", mt5.orders_total())
# margin per lot
m = mt5.order_calc_margin(mt5.ORDER_TYPE_BUY, "XAUUSDc", 0.01, si.ask)
print("margin 0.01 lot", m)
# deals last 2 days (deposits)
deals = mt5.history_deals_get(dt.datetime(2026,11,25,tzinfo=dt.UTC), dt.datetime(2026,12,6,tzinfo=dt.UTC)) or []
for d in deals:
    if d.type not in (0,1): print("BALANCE-DEAL", dt.datetime.fromtimestamp(d.time,dt.UTC).strftime("%m-%d %H:%M"), d.type, d.profit, d.comment[:30])
print("n deals", len(deals), "last", [ (dt.datetime.fromtimestamp(d.time,dt.UTC).strftime("%m-%d %H:%M"), d.type, d.entry, d.volume, d.price) for d in deals[-3:]])
mt5.shutdown()
