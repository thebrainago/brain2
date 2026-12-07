import MetaTrader5 as mt5, time, datetime, os, sys
DRY = len(sys.argv)>1 and sys.argv[1]=="dry"
BASE=r"C:\GrokWork\real_dca"; LOG=BASE+r"\log.txt"; STOP=BASE+r"\STOP"
SYM="XAUUSDc"; LOT=0.01; MAXTOTAL=0.15; MAGIC=20261203; END=datetime.datetime(2026,12,4,4,30)
def log(m):
    s=datetime.datetime.now().strftime("%m-%d %H:%M:%S ")+m
    print(s); open(LOG,"a",encoding="utf-8").write(s+"\n")
if not mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"): log("init fail"); sys.exit()
assert mt5.account_info().login==__REDACTED_ACCOUNT__
used=set(); last=None
def total_buy():
    return round(sum(p.volume for p in (mt5.positions_get(symbol=SYM) or []) if p.type==0),2)
def buy(tag,sl):
    global last
    t=mt5.symbol_info_tick(SYM)
    if DRY: log("DRY would buy "+tag+" ask %s sl %s"%(t.ask,sl)); return True
    for f in (mt5.ORDER_FILLING_IOC,mt5.ORDER_FILLING_FOK,mt5.ORDER_FILLING_RETURN):
        r=mt5.order_send({"action":mt5.TRADE_ACTION_DEAL,"symbol":SYM,"volume":LOT,"type":mt5.ORDER_TYPE_BUY,"price":t.ask,"sl":sl,"deviation":30,"magic":MAGIC,"comment":"dca_"+tag,"type_time":mt5.ORDER_TIME_GTC,"type_filling":f})
        if r and r.retcode==10009: log("BUY OK %s ask %s sl %s ticket %s"%(tag,t.ask,sl,r.order)); last=time.time(); return True
        log("try fill %s -> %s %s"%(f,getattr(r,"retcode",None),getattr(r,"comment",None)))
    return False
log("start dry=%s"%DRY)
while datetime.datetime.now()<END and not os.path.exists(STOP):
    try:
        t=mt5.symbol_info_tick(SYM); bid=t.bid
        m5=mt5.copy_rates_from_pos(SYM,mt5.TIMEFRAME_M5,1,2)   # closed bars
        h1=mt5.copy_rates_from_pos(SYM,mt5.TIMEFRAME_H1,1,3)
        c5=m5[-1]; bull=c5[4]>c5[1]
        ok_time = last is None or time.time()-last>1800
        if total_buy()+LOT>MAXTOTAL+1e-9: log("cap reached"); break
        if ok_time and "A" not in used and 3735<=bid<=3745 and c5[4]>=3735 and bull:
            if buy("A",3722.0): used.add("A")
        elif ok_time and "B" not in used and h1[-1][4]>3768 and 3760<=bid<=3770 and c5[4]>=3760 and bull:
            if buy("B",3750.0): used.add("B")
        if len(used)>=2: log("both used"); break
    except Exception as e: log("err "+str(e))
    if DRY: break
    time.sleep(20)
log("end"); mt5.shutdown()
