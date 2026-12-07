import MetaTrader5 as mt5, datetime as dt
EXE = r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"; SYM="XAUUSDc"
print("init", mt5.initialize(path=EXE))
a = mt5.account_info(); ti = mt5.terminal_info()
print("login_ok", a.login == __REDACTED_ACCOUNT__, "server", a.server, "cur", a.currency, "bal", a.balance, "eq", a.equity, "margin", a.margin, "ml", a.margin_level, "lev", a.leverage, "trade_allowed acct", a.trade_allowed, "expert", a.trade_expert)
print("terminal path", ti.path, "connected", ti.connected, "algo", ti.trade_allowed)
s = mt5.symbol_info(SYM); print("sym", s.name, "digits", s.digits, "stops", s.trade_stops_level, "freeze", s.trade_freeze_level, "point", s.point, "contract", s.trade_contract_size, "vmin", s.volume_min, "mode", s.trade_mode, "filling", s.filling_mode)
t = mt5.symbol_info_tick(SYM); print("tick", t.bid, t.ask, dt.datetime.utcfromtimestamp(t.time))
r = mt5.copy_rates_from_pos(SYM, mt5.TIMEFRAME_M1, 0, 3)
for x in r: print("m1", dt.datetime.utcfromtimestamp(int(x["time"])), x["open"], x["close"])
for p in mt5.positions_get() or []:
    print("pos", p.symbol, "type", p.type, "vol", p.volume, "open", p.price_open, "sl", p.sl, "tp", p.tp, "magic", p.magic, "profit", p.profit, "cmt", p.comment)
print("orders", mt5.orders_total())
m = mt5.order_calc_margin(mt5.ORDER_TYPE_BUY, SYM, 0.01, t.ask); print("margin 0.01", m)
mt5.shutdown()
