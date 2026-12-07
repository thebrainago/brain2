import MetaTrader5 as mt5, datetime
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
a=mt5.account_info(); print("acct",a.login,a.balance,a.equity,a.margin_level)
ti=mt5.terminal_info(); print("trade_allowed",ti.trade_allowed)
si=mt5.symbol_info("XAUUSDc"); print("stops_level",si.trade_stops_level,"point",si.point,"freeze",si.trade_freeze_level)
t=mt5.symbol_info_tick("XAUUSDc"); print("bid",t.bid,"ask",t.ask)
for p in mt5.positions_get() or []:
    print("POS",p.ticket,p.volume,p.price_open,round(p.profit,1),"sl",p.sl)
r=mt5.copy_rates_from_pos("XAUUSDc",mt5.TIMEFRAME_H1,0,30)
for x in r[-12:]: print(datetime.datetime.fromtimestamp(x[0]).strftime("%d %H:%M"),x[2],x[3],x[4])
m=mt5.copy_rates_from_pos("XAUUSDc",mt5.TIMEFRAME_M15,0,32)
print("M15 low last 8h",min(x[3] for x in m), "high", max(x[2] for x in m))
mt5.shutdown()
