import MetaTrader5 as mt5, sys
mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
a=mt5.account_info()
if a.trade_mode!=0: print("not demo"); sys.exit(1)
p=mt5.positions_get() or []
print("positions",len(p))
for x in sorted(p,key=lambda x:x.ticket): print(x.symbol,x.volume,"ticket",x.ticket,"magic",x.magic,"type",x.type,"comment",x.comment,"sl",x.sl,"tp",x.tp)
print("pending",len(mt5.orders_get() or []))
mt5.shutdown()
