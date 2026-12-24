import MetaTrader5 as mt5, datetime as dt
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
S="XAUUSDc"; mt5.symbol_select(S,True)
t=mt5.symbol_info_tick(S); si=mt5.symbol_info(S)
print("tick",t.bid,t.ask,dt.datetime.utcfromtimestamp(t.time),"trade_mode",si.trade_mode)
for p in mt5.positions_get() or []:
    print("pos",p.symbol,p.ticket,p.type,p.volume,p.price_open,p.sl,p.tp,p.magic,round(p.profit,2))
ai=mt5.account_info(); print("eq",ai.equity,"bal",ai.balance)
r=mt5.copy_rates_from_pos(S,mt5.TIMEFRAME_M15,0,40)
for x in r: print(dt.datetime.utcfromtimestamp(x['time']).strftime('%m-%d %H:%M'),x['open'],x['high'],x['low'],x['close'])
mt5.shutdown()
