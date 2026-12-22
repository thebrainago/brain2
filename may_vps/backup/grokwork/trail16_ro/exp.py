# READ-ONLY export for trailing research 11/12/2026 (no orders, no config changes)
import MetaTrader5 as mt5, datetime as dt, csv, os, time
OUT = r"C:\GrokWork\trail16_ro"
ok = mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe", timeout=20000)
a = mt5.account_info()
if not ok or a is None or a.trade_mode != 0:
    print("NOT_DEMO_OR_FAIL"); mt5.shutdown(); raise SystemExit
print("demo ok", a.server, round(a.balance,2), round(a.equity,2))
tk = mt5.symbol_info_tick("XAUUSDm"); print("srv_offset_s", tk.time - int(time.time()))
t0 = dt.datetime(2026,11,25); t1 = dt.datetime.now() + dt.timedelta(days=2)
D = mt5.history_deals_get(t0, t1) or []
with open(os.path.join(OUT,"deals.csv"),"w",newline="") as f:
    w = csv.writer(f); w.writerow(["ticket","order","pos","time","type","entry","magic","reason","vol","price","profit","swap","comm","sym","comment"])
    for d in D:
        if d.type > 1: continue
        w.writerow([d.ticket,d.order,d.position_id,d.time,d.type,d.entry,d.magic,d.reason,d.volume,d.price,d.profit,d.swap,d.commission,d.symbol,d.comment])
O = mt5.history_orders_get(t0, t1) or []
with open(os.path.join(OUT,"orders.csv"),"w",newline="") as f:
    w = csv.writer(f); w.writerow(["ticket","pos","tsetup","tdone","type","magic","reason","vol","po","sl","tp","state","sym","comment"])
    for o in O: w.writerow([o.ticket,o.position_id,o.time_setup,o.time_done,o.type,o.magic,o.reason,o.volume_initial,o.price_open,o.sl,o.tp,o.state,o.symbol,o.comment])
P = mt5.positions_get() or []
with open(os.path.join(OUT,"positions.csv"),"w",newline="") as f:
    w = csv.writer(f); w.writerow(["ticket","time","type","magic","vol","po","sl","tp","cur","profit","swap","sym","comment"])
    for p in P: w.writerow([p.ticket,p.time,p.type,p.magic,p.volume,p.price_open,p.sl,p.tp,p.price_current,p.profit,p.swap,p.symbol,p.comment])
for s in ("XAUUSDm","US500m"):
    r = mt5.copy_rates_range(s, mt5.TIMEFRAME_M1, dt.datetime(2026,11,24), t1)
    with open(os.path.join(OUT,"m1_%s.csv"%s),"w",newline="") as f:
        w = csv.writer(f); w.writerow(["time","open","high","low","close","spread"])
        for x in (r if r is not None else []): w.writerow([int(x["time"]),x["open"],x["high"],x["low"],x["close"],int(x["spread"])])
    print(s, "m1", 0 if r is None else len(r))
    i = mt5.symbol_info(s); print(s, "point", i.point, "swapL", i.swap_long, "swapS", i.swap_short, "spread", i.spread)
print("deals", len(D), "orders", len(O), "pos", len(P))
mt5.shutdown()
