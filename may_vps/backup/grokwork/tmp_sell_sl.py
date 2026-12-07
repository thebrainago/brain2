import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
for p in mt5.positions_get(symbol="XAUUSDc") or []:
    if p.type == 1 and p.sl == 0:
        r = mt5.order_send({"action": mt5.TRADE_ACTION_SLTP, "position": p.ticket, "symbol": "XAUUSDc", "sl": 3662.0, "tp": p.tp})
        print(p.ticket, r.retcode, r.comment)
