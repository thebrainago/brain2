import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
t=mt5.symbol_info_tick("XAUUSDc")
for p in mt5.positions_get(symbol="XAUUSDc") or []:
    if p.type==0 and p.sl==0 and 3752 < t.bid-3:
        r=mt5.order_send({"action":mt5.TRADE_ACTION_SLTP,"position":p.ticket,"symbol":p.symbol,"sl":3752.0,"tp":p.tp})
        print(p.ticket,p.price_open,r.retcode)
