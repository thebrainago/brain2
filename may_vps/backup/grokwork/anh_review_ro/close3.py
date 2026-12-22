import MetaTrader5 as mt5, time, json, datetime as dt
LOG=r"C:\GrokWork\common\close3.jsonl"
def log(**k):
    k["ts"]=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"); open(LOG,"a").write(json.dumps(k)+"\n")
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
S="XAUUSDc"; T={2431489117,2431657766,2431825171}
t0=time.time(); last=mt5.symbol_info_tick(S).time; log(ev="start",last_tick=last)
while time.time()-t0<3*3600:
    tk=mt5.symbol_info_tick(S)
    if tk and tk.time>last+1800:
        sp=tk.ask-tk.bid; waited=time.time()-t0
        if sp<=0.8 or (waited>1200 and sp<=2.0):
            left=[p for p in (mt5.positions_get(symbol=S) or []) if p.ticket in T]
            if not left: log(ev="done"); break
            for p in left:
                r=mt5.order_send(dict(action=mt5.TRADE_ACTION_DEAL,symbol=S,volume=p.volume,type=mt5.ORDER_TYPE_SELL,position=p.ticket,price=tk.bid,deviation=50,magic=0,comment="close_anh",type_filling=mt5.ORDER_FILLING_IOC))
                log(ev="close",ticket=p.ticket,retcode=r.retcode if r else None,price=getattr(r,"price",None),profit_before=round(p.profit,2),bid=tk.bid,spread=round(sp,3))
            time.sleep(2); continue
    time.sleep(3)
log(ev="exit",left=[p.ticket for p in (mt5.positions_get(symbol=S) or []) if p.ticket in T])
mt5.shutdown()
