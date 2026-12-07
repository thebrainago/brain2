import MetaTrader5 as mt5,sys
ok=mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
a=mt5.account_info(); print('init',ok,'mode',a.trade_mode,'realacct',a.login==__REDACTED_ACCOUNT__,'bal',round(a.balance))
print('tickets',sorted((p.ticket,p.symbol,p.volume,p.magic) for p in mt5.positions_get()))
mt5.shutdown()
