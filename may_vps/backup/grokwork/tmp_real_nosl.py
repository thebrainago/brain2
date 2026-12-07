import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
assert mt5.account_info().login==__REDACTED_ACCOUNT__
n=0
for p in mt5.positions_get(symbol="XAUUSDc") or []:
    if p.sl!=0:
        r=mt5.order_send({"action":mt5.TRADE_ACTION_SLTP,"position":p.ticket,"symbol":p.symbol,"sl":0.0,"tp":p.tp}); n+=1
        print(p.ticket,r.retcode)
left=[p.ticket for p in mt5.positions_get(symbol="XAUUSDc") if p.sl!=0]
a=mt5.account_info(); print("removed",n,"left",left,"pos",len(mt5.positions_get(symbol="XAUUSDc")),"eq",a.equity,"bid",mt5.symbol_info_tick("XAUUSDc").bid)
