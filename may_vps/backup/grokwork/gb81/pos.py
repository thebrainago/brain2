
import MetaTrader5 as m
ok = m.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
a = m.account_info(); ti = m.terminal_info()
print("init", ok, "demo_mode", a.trade_mode, "login_is_demo", a.login == __REDACTED_ACCOUNT__, "server", a.server, "balance", a.balance, "equity", a.equity)
assert a.login == __REDACTED_ACCOUNT__ and a.trade_mode == 0
for p in m.positions_get() or ():
    print(p.ticket, p.symbol, "BUY" if p.type==0 else "SELL", p.volume, p.price_open, round(p.profit,2), p.magic, p.comment, "sl", p.sl, "tp", p.tp)
m.shutdown()

