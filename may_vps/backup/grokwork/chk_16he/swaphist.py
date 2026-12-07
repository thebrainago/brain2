import MetaTrader5 as mt5, datetime as dt, collections, json
mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
a=mt5.account_info(); assert a.trade_mode==0
d=mt5.history_deals_get(dt.datetime(2026,6,1),dt.datetime(2026,12,8)) or []
sw=collections.defaultdict(float); n=collections.Counter(); lots=collections.defaultdict(float); first={}
for x in d:
    if x.entry==0: n[x.magic]+=1; lots[x.magic]+=x.volume
    sw[x.magic]+=x.swap
    first.setdefault(x.magic,x.time)
days=(max(x.time for x in d)-min(x.time for x in d))/86400 if d else 0
print("days",round(days,1),"bal",round(a.balance,2))
for m in sorted(sw): print(m, n[m], round(lots[m],2), round(sw[m],2))
mt5.shutdown()
