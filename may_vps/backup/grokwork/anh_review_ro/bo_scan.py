import MetaTrader5 as mt5, datetime as dt
PATH=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"
assert mt5.initialize(path=PATH)
a=mt5.account_info(); print("server_trial", "trial" in (a.server or "").lower())
S="XAUUSDc"
print("pos",[(p.ticket,p.magic,p.volume) for p in (mt5.positions_get(symbol=S) or [])])
print("allpos",len(mt5.positions_get() or []),"allord",[(o.ticket,o.symbol,o.magic) for o in (mt5.orders_get() or [])])
t=mt5.symbol_info_tick(S); print("bid/ask",t.bid,t.ask)
i=mt5.symbol_info(S); print("stops",i.trade_stops_level,"freeze",i.trade_freeze_level,"digits",i.digits,"fill",i.filling_mode,"minlot",i.volume_min,i.volume_step)
for nm,tf,n in (("H4",mt5.TIMEFRAME_H4,30),("H1",mt5.TIMEFRAME_H1,120)):
    r=mt5.copy_rates_from_pos(S,tf,0,n)
    print(nm)
    for x in r[-(30 if nm=="H4" else 48):]:
        print(dt.datetime.fromtimestamp(x[0],dt.timezone.utc).astimezone(dt.timezone(dt.timedelta(hours=7))).strftime("%m-%d %H:%M"),x[1],x[2],x[3],x[4])
r=mt5.copy_rates_from_pos(S,mt5.TIMEFRAME_M15,0,96)
print("M15 last 96: hi",max(x[2] for x in r),"lo",min(x[3] for x in r))
for x in r[-24:]:
    print(dt.datetime.fromtimestamp(x[0],dt.timezone.utc).astimezone(dt.timezone(dt.timedelta(hours=7))).strftime("%m-%d %H:%M"),x[1],x[2],x[3],x[4])
mt5.shutdown()
