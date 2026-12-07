import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
a=mt5.account_info(); t=mt5.terminal_info()
print("login_mode", a.trade_mode, "server", a.server, "algo", t.trade_allowed, "conn", t.connected)
found=0
for p in mt5.positions_get() or []:
    if p.magic==20261214 or "EA13" in (p.comment or ""):
        found+=1
        print("EA13_POS", p.magic, p.symbol, p.volume, p.profit, p.comment)
print("EA13_POS_COUNT", found)
print("ALL_POS")
for p in mt5.positions_get() or []:
    print(p.magic, p.symbol, "buy" if p.type==0 else "sell", p.volume, round(p.profit,2))
mt5.shutdown()
