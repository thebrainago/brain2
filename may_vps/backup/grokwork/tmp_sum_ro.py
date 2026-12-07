import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
a=mt5.account_info(); t=mt5.symbol_info_tick("XAUUSDc")
ps=mt5.positions_get(symbol="XAUUSDc") or []
b=[p for p in ps if p.type==0]; s=[p for p in ps if p.type==1]
print("bid",t.bid,"eq",a.equity,"bal",a.balance,"prof",round(a.profit,1),"ml",round(a.margin_level))
print("buy",round(sum(p.volume for p in b),2),"sell",round(sum(p.volume for p in s),2))
w=[p for p in b if p.sl>0]; n=[p for p in b if p.sl==0]
print("co SL",len(w),"vol",round(sum(p.volume for p in w),2),"min SL",min([p.sl for p in w],default=0),"pnl",round(sum(p.profit for p in w),1))
print("khong SL",len(n),"vol",round(sum(p.volume for p in n),2),"pnl",round(sum(p.profit for p in n),1),"gia vao min/max",min([p.price_open for p in n],default=0),max([p.price_open for p in n],default=0))
