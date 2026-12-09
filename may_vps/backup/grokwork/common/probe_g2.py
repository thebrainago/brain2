import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
ps=mt5.positions_get(symbol="XAUUSDc") or []
a=[p for p in ps if p.magic==0]; print("anh",len(a),round(sum(p.volume for p in a),2),"guard",len([p for p in ps if p.magic==20261211]))
t=mt5.symbol_info_tick("XAUUSDc"); print("bid",t.bid)
for v in (0.05,0.5):
  print(v,"+1 USC:",mt5.order_calc_profit(mt5.ORDER_TYPE_BUY,"XAUUSDc",v,t.ask,t.ask+1),"margin USC:",mt5.order_calc_margin(mt5.ORDER_TYPE_BUY,"XAUUSDc",v,t.ask))
s=mt5.symbol_info("XAUUSDc"); print("contract",s.trade_contract_size,"tickval",s.trade_tick_value,"ticksize",s.trade_tick_size)
