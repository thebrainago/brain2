import MetaTrader5 as mt5
for p in (r"C:\Program Files\XM Global MT5\terminal64.exe", r"C:\Program Files\MetaTrader 5\terminal64.exe", r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"):
    ok = mt5.initialize(path=p, timeout=15000)
    a = mt5.account_info() if ok else None
    print(p, ok, (a.login, a.server, a.balance, a.equity, a.currency, a.margin_free, a.margin_level, a.leverage) if a else mt5.last_error())
    mt5.shutdown()
