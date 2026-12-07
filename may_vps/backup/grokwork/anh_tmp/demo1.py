import MetaTrader5 as mt5, datetime as dt, collections
mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe", timeout=15000)
print("positions", mt5.positions_total(), "orders", mt5.orders_total())
for p in (mt5.positions_get() or []): print("POS", p)
t0 = dt.datetime(2026,11,28); t1 = dt.datetime.now()+dt.timedelta(days=1)
deals = mt5.history_deals_get(t0, t1) or []
print("deals total", len(deals))
tz = lambda ts: (dt.datetime.utcfromtimestamp(ts)+dt.timedelta(hours=0))
tk = mt5.symbol_info_tick("XAUUSDm"); print("tick", tk, "server offset s", (tk.time - int(dt.datetime.now(dt.timezone.utc).timestamp())))
# per day summary
byday = collections.OrderedDict()
for d in deals:
    if d.type > 1: continue
    day = dt.datetime.utcfromtimestamp(d.time).strftime("%Y-%m-%d")
    byday.setdefault(day, []).append(d)
for day, ds in byday.items():
    ent = [d for d in ds if d.entry==0]; ex=[d for d in ds if d.entry==1]
    print(day, "entries", len(ent), "buy", sum(1 for d in ent if d.type==0), "sell", sum(1 for d in ent if d.type==1), "exits", len(ex), "pnl", round(sum(d.profit+d.commission+d.swap for d in ex),2))
print("--- deals from 2026-12-03 00:00 (server time) ---")
for d in deals:
    if d.type>1 or d.time < dt.datetime(2026,12,3,0,0).timestamp()-0: continue
    print(dt.datetime.utcfromtimestamp(d.time).strftime("%m-%d %H:%M:%S"), "BUY" if d.type==0 else "SELL", "IN" if d.entry==0 else "OUT", d.volume, d.price, d.symbol, "magic", d.magic, "pos", d.position_id, "pnl", round(d.profit,2), d.comment)
mt5.shutdown()
