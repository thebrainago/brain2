import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
assert mt5.account_info().login==__REDACTED_ACCOUNT__
low=[2392087294,2392634457,2393313751,2393436827,2393436947]
mid=[2394049144,2394049153,2394051918,2394051964,2394105836,2394179126]
for ts,sl in [(low,3736.0),(mid,3739.0)]:
    for p in mt5.positions_get(symbol="XAUUSDc") or []:
        if p.ticket in ts:
            r=mt5.order_send({"action":mt5.TRADE_ACTION_SLTP,"position":p.ticket,"symbol":p.symbol,"sl":sl,"tp":p.tp})
            print(p.ticket,sl,r.retcode)
mt5.shutdown()

