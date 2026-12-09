import MetaTrader5 as m, datetime as dt, json, collections, csv
ok = m.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
print("init", ok)
ai = m.account_info()
print("bal", ai.balance, "eq", ai.equity, "srv", ai.server)
ps = m.positions_get() or ()
print("POSITIONS", len(ps))
for p in sorted(ps, key=lambda p:(p.magic,p.time)):
    print(p.magic, p.symbol, "BUY" if p.type==0 else "SELL", p.volume, dt.datetime.utcfromtimestamp(p.time).strftime("%m-%d %H:%M"), round(p.profit,2), p.comment)
fr = dt.datetime(2026,11,25); to = dt.datetime.now()+dt.timedelta(days=2)
ds = m.history_deals_get(fr, to) or ()
rows=[]
for d in ds:
    if d.type in (0,1) :
        rows.append(dict(t=dt.datetime.utcfromtimestamp(d.time).strftime("%Y-%m-%d %H:%M:%S"), ticket=d.ticket, pos=d.position_id, magic=d.magic, sym=d.symbol, side="B" if d.type==0 else "S", entry=d.entry, vol=d.volume, price=d.price, profit=d.profit, swap=d.swap, comm=d.commission, comment=d.comment))
with open(r"C:\GrokWork\anh_tmp\lotaudit\deals.csv","w",newline="") as f:
    w=csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("deals", len(rows))
m.shutdown()
