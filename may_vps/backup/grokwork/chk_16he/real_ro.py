import MetaTrader5 as mt5, json
ok = mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
print("init", ok)
a = mt5.account_info()
print("ACC mode", a.trade_mode, "currency", a.currency, "leverage", a.leverage, "margin_mode", a.margin_mode, "stopout_mode", a.margin_so_mode, "so_call", a.margin_so_call, "so_so", a.margin_so_so)
print("ACC balance", a.balance, "equity", a.equity, "margin", a.margin, "free", a.margin_free, "level", a.margin_level)
ps = mt5.positions_get() or []
print("POS n", len(ps))
agg = {}
for p in ps:
    k=(p.symbol,"buy" if p.type==0 else "sell"); agg.setdefault(k,[0,0.0,0.0,set()]); agg[k][0]+=1; agg[k][1]+=p.volume; agg[k][2]+=p.profit; agg[k][3].add(p.magic)
for k,v in agg.items(): print("POSAGG", k, v[0], round(v[1],2), round(v[2],2), sorted(v[3]))
syms = mt5.symbols_get()
vis = [s for s in syms if s.visible]
print("TOTAL symbols", len(syms), "visible", len(vis))
rows=[]
for s in syms:
    if s.name.endswith("c") or True:
        pass
print("LIST_START")
for s in sorted(syms, key=lambda x:x.name):
    if s.name.endswith("c") and s.trade_mode!=0:
        tick = mt5.symbol_info_tick(s.name)
        print("SYM", s.name, "cs", s.trade_contract_size, "min", s.volume_min, "step", s.volume_step, "max", s.volume_max, "sl", s.swap_long, "ss", s.swap_short, "swapmode", s.swap_mode, "roll3", s.swap_rollover3days, "spread", s.spread, "digits", s.digits, "tickval", s.trade_tick_value, "ticksize", s.trade_tick_size, "calc", s.trade_calc_mode, "curP", s.currency_profit, "tm", s.trade_mode)
for n in ["XAUUSDc","US500c"]:
    s=mt5.symbol_info(n); t=mt5.symbol_info_tick(n)
    m1=mt5.order_calc_margin(mt5.ORDER_TYPE_BUY,n,s.volume_min,t.ask) if t and t.ask else None
    m2=mt5.order_calc_margin(mt5.ORDER_TYPE_BUY,n,1.0,t.ask) if t and t.ask else None
    print("DETAIL", n, "ask", t.ask if t else None, "margin_min", m1, "margin_1lot", m2, "margin_init", s.margin_initial, "margin_maint", s.margin_maintenance)
mt5.shutdown()
