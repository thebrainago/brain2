import MetaTrader5 as mt5, datetime as dt
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
S="XAUUSDc"
for tf,n,name in [(mt5.TIMEFRAME_H4,30,"H4"),(mt5.TIMEFRAME_H1,24,"H1"),(mt5.TIMEFRAME_D1,10,"D1")]:
    r=mt5.copy_rates_from_pos(S,tf,0,n)
    print(name, "hi",max(r['high']),"lo",min(r['low']))
    for x in r[-8:]: print(name,(dt.datetime.utcfromtimestamp(x['time'])+dt.timedelta(hours=7)).strftime('%m-%d %H:%M'),x['open'],x['high'],x['low'],x['close'])
mt5.shutdown()
