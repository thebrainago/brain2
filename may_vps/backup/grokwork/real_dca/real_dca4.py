import MetaTrader5 as mt5, time, datetime, os, sys
BASE=r"C:\GrokWork\real_dca"; LOG=BASE+r"\log.txt"; STOP=BASE+r"\STOP"
SYM="XAUUSDc"; LOT=0.01; MAXTOTAL=0.25; MAGIC=20261203; END=datetime.datetime(2026,12,5,4,30); MINEQ=2400
# slot: (tag, zone_lo, zone_hi, sl, max_n, h1_close_above)
SLOTS=[("PB2",3615,3650,0.0,2,None),("PB3",3560,3600,0.0,2,None),("B1",3772,3785,3762.0,2,3780),("B2",3822,3835,3810.0,2,3830)]
cnt={s[0]:0 for s in SLOTS}
def log(m):
    s=datetime.datetime.now().strftime("%m-%d %H:%M:%S ")+m
    print(s); open(LOG,"a",encoding="utf-8").write(s+"\n")
if not mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"): log("init fail"); sys.exit()
assert mt5.account_info().login==__REDACTED_ACCOUNT__
last=None
def total_buy(): return round(sum(p.volume for p in (mt5.positions_get(symbol=SYM) or []) if p.type==0),2)
def buy(tag,sl):
    global last
    t=mt5.symbol_info_tick(SYM)
    for f in (mt5.ORDER_FILLING_IOC,mt5.ORDER_FILLING_FOK,mt5.ORDER_FILLING_RETURN):
        r=mt5.order_send({"action":mt5.TRADE_ACTION_DEAL,"symbol":SYM,"volume":LOT,"type":mt5.ORDER_TYPE_BUY,"price":t.ask,"sl":0.0,"deviation":30,"magic":MAGIC,"comment":"dca_"+tag,"type_time":mt5.ORDER_TIME_GTC,"type_filling":f})
        if r and r.retcode==10009: log("BUY OK %s ask %s sl %s ticket %s"%(tag,t.ask,sl,r.order)); last=time.time(); return True
        log("try fill %s -> %s %s"%(f,getattr(r,"retcode",None),getattr(r,"comment",None)))
    return False
log("start v4 noSL cap %s"%MAXTOTAL)
while datetime.datetime.now()<END and not os.path.exists(STOP):
    try:
        if mt5.account_info().equity<MINEQ: time.sleep(60); continue
        if total_buy()+LOT>MAXTOTAL+1e-9: log("cap reached"); break
        bid=mt5.symbol_info_tick(SYM).bid
        c5=mt5.copy_rates_from_pos(SYM,mt5.TIMEFRAME_M5,1,2)[-1]; bull=c5[4]>c5[1]
        h1c=mt5.copy_rates_from_pos(SYM,mt5.TIMEFRAME_H1,1,1)[-1][4]
        if last is None or time.time()-last>1800:
            for tag,lo,hi,sl,mx,hc in SLOTS:
                if cnt[tag]>=mx: continue
                if hc is not None and h1c<=hc and not (mt5.symbol_info_tick(SYM).bid>hc+0): continue
                if lo<=bid<=hi and c5[4]>=lo and bull:
                    if buy(tag,sl): cnt[tag]+=1
                    break
        if all(cnt[s[0]]>=s[4] for s in SLOTS): log("all slots used"); break
    except Exception as e: log("err "+str(e))
    time.sleep(20)
log("end"); mt5.shutdown()


