import MetaTrader5 as mt5, datetime
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
a=mt5.account_info(); print(a.login,a.balance,a.equity)
for p in mt5.positions_get() or []:
    print("POS",p.symbol,"BUY" if p.type==0 else "SELL",p.volume,p.price_open,round(p.profit,2),datetime.datetime.fromtimestamp(p.time),"magic",p.magic,"comment",p.comment)
now=datetime.datetime.now()
for d in mt5.history_deals_get(now-datetime.timedelta(days=2),now+datetime.timedelta(days=1)) or []:
    print("DEAL",datetime.datetime.fromtimestamp(d.time),d.symbol,d.type,d.entry,d.volume,d.price,"magic",d.magic,"reason",d.reason,d.comment)
mt5.shutdown()
