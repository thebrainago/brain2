import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
t=mt5.terminal_info(); a=mt5.account_info()
print("demo", a.trade_mode==0, "algo", t.trade_allowed, "conn", t.connected, "pos", mt5.positions_total())
i=mt5.symbol_info("US500m"); print("DOW lot est", int(5642/(i.ask*i.trade_contract_size)/i.volume_step)*i.volume_step if i.ask else None)
mt5.shutdown()
