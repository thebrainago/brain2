import MetaTrader5 as mt5, collections
mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
assert mt5.account_info().trade_mode==0
p=mt5.positions_get() or []
print("positions",len(p),dict(collections.Counter(x.magic for x in p)))
print("orders",len(mt5.orders_get() or []))
mt5.shutdown()
