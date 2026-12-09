import MetaTrader5 as mt5, datetime as dt
ok = mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
print("init", ok)
a = mt5.account_info()
srv = a.server or ""
print("SERVER_IS_TRIAL", "trial" in srv.lower(), "trade_mode", a.trade_mode, "cur", a.currency, "lev", a.leverage)
if "trial" in srv.lower():
    mt5.shutdown(); raise SystemExit("not real")
print("ACC bal %.2f eq %.2f margin %.2f free %.2f level %.2f profit %.2f so_call %s so_so %s" % (a.balance,a.equity,a.margin,a.margin_free,a.margin_level,a.profit,a.margin_so_call,a.margin_so_so))
ps = mt5.positions_get() or []
agg={}
for p in ps:
    k=(p.symbol,"buy" if p.type==0 else "sell"); g=agg.setdefault(k,dict(n=0,v=0.0,pv=0.0,pl=0.0,sw=0.0,sl=0,tp=0))
    g["n"]+=1; g["v"]+=p.volume; g["pv"]+=p.price_open*p.volume; g["pl"]+=p.profit; g["sw"]+=p.swap
    g["sl"]+= 1 if p.sl>0 else 0; g["tp"]+= 1 if p.tp>0 else 0
for k,g in agg.items(): print("AGG",k,"n",g["n"],"vol",round(g["v"],2),"avg",round(g["pv"]/g["v"],3),"pnl",round(g["pl"],2),"swap",round(g["sw"],2),"with_SL",g["sl"],"with_TP",g["tp"])
for p in sorted(ps,key=lambda x:(x.symbol,x.type,x.price_open)):
    print("POS",p.symbol,"buy" if p.type==0 else "sell",p.volume,p.price_open,round(p.profit,2),"sl",p.sl,"tp",p.tp,"open",dt.datetime.utcfromtimestamp(p.time).strftime("%m/%d %H:%M"))
od = mt5.orders_get() or []
print("PENDING n",len(od))
for o in od: print("ORD",o.symbol,o.type,o.volume_current,o.price_open,o.sl,o.tp)
for n in ["XAUUSDc","US500c"]:
    s=mt5.symbol_info(n); t=mt5.symbol_info_tick(n)
    print("TICK",n,"bid",t.bid,"ask",t.ask,"time_srv",dt.datetime.utcfromtimestamp(t.time),"cs",s.trade_contract_size,"tickval",s.trade_tick_value,"ticksize",s.trade_tick_size,"spread",s.spread)
    for tf,nm,cnt in [(mt5.TIMEFRAME_H1,"H1",48),(mt5.TIMEFRAME_H4,"H4",30),(mt5.TIMEFRAME_D1,"D1",21)]:
        r=mt5.copy_rates_from_pos(n,tf,0,cnt)
        trs=[]
        for i in range(1,len(r)):
            trs.append(max(r[i]['high']-r[i]['low'],abs(r[i]['high']-r[i-1]['close']),abs(r[i-1]['close']-r[i]['low'])))
        atr14=sum(trs[-14:])/14
        last=r[-1]
        print(" ",nm,"last_bar_srv",dt.datetime.utcfromtimestamp(int(last['time'])),"O",last['open'],"H",last['high'],"L",last['low'],"C",last['close'],"ATR14",round(atr14,2))
        if nm=="H1":
            for b in r[-30:]:
                print("   H1",dt.datetime.utcfromtimestamp(int(b['time'])).strftime("%m/%d %H:%M"),b['open'],b['high'],b['low'],b['close'])
    d=mt5.copy_rates_from_pos(n,mt5.TIMEFRAME_D1,0,6)
    for b in d: print("   D1",dt.datetime.utcfromtimestamp(int(b['time'])).strftime("%m/%d"),b['open'],b['high'],b['low'],b['close'])
mt5.shutdown()
