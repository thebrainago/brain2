import MetaTrader5 as mt5, datetime, collections
ok = mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
print("init", ok)
a = mt5.account_info(); print(a.login, a.balance, a.equity)
ps = mt5.positions_get() or []
print("open", len(ps), [(p.symbol,p.volume,p.type) for p in ps])
now = datetime.datetime.now()
for d in range(0,6):
    day = (now - datetime.timedelta(days=d)).replace(hour=0,minute=0,second=0)
    deals = mt5.history_deals_get(day, day+datetime.timedelta(days=1)) or []
    ins = [x for x in deals if x.entry==0 and x.type in (0,1)]
    outs = [x for x in deals if x.entry==1]
    c = collections.Counter(x.symbol for x in ins)
    print(day.date(), "vao", len(ins), dict(c), "ra", len(outs), "pnl", round(sum(x.profit for x in outs),1))
mt5.shutdown()
