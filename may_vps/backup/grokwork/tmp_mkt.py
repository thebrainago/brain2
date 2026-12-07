import MetaTrader5 as mt5, datetime
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
S="XAUUSDc"
t=mt5.symbol_info_tick(S); print("bid",t.bid, datetime.datetime.fromtimestamp(t.time))
h=mt5.copy_rates_from_pos(S,mt5.TIMEFRAME_H1,0,14)
for r in h: print(datetime.datetime.fromtimestamp(r[0]).strftime("%d %H:%M"),r[2],r[3],r[4])
d=mt5.copy_rates_from_pos(S,mt5.TIMEFRAME_D1,0,6)
for r in d: print("D",datetime.datetime.fromtimestamp(r[0]).strftime("%d"),r[2],r[3],r[4])
m=mt5.copy_rates_from_pos(S,mt5.TIMEFRAME_M15,0,4)
for r in m: print("M15",datetime.datetime.fromtimestamp(r[0]).strftime("%H:%M"),r[1],r[2],r[3],r[4])
