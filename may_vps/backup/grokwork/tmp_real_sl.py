import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
a=mt5.account_info(); assert a.login==__REDACTED_ACCOUNT__
print("trade_allowed",mt5.terminal_info().trade_allowed, "acct trade_allowed", a.trade_allowed)
t=mt5.symbol_info_tick("XAUUSDc"); print("bid",t.bid)
SL=3695.0
tickets={2392087294,2392634457,2393313751,2393436827,2393436947}
if t.bid < SL+5 or not mt5.terminal_info().trade_allowed:
    print("ABORT"); mt5.shutdown(); raise SystemExit
for p in mt5.positions_get(symbol="XAUUSDc") or []:
    if p.ticket in tickets and p.price_open < SL:
        req={"action":mt5.TRADE_ACTION_SLTP,"position":p.ticket,"symbol":p.symbol,"sl":SL,"tp":p.tp}
        r=mt5.order_send(req)
        print(p.ticket,p.price_open,"->",r.retcode,r.comment)
print("--- after")
for p in mt5.positions_get(symbol="XAUUSDc") or []:
    print(p.ticket,p.price_open,"sl",p.sl,"profit",round(p.profit,1))
mt5.shutdown()
