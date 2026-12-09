# hedge_guard.py - real account XAUUSDc only. Attach by path (no login). No account number logged.
import MetaTrader5 as mt5, time, json, os, sys, datetime as dt
SYM="XAUUSDc"; MAGIC=20261209; COMMENT="hedge_anh"
LOTS=0.03; ENTRY=3742.0; SL0=3750.0
ARM=4.0; TRAIL=5.0
DEADLINE_UTC=dt.datetime(2026,12,9,18,30,tzinfo=dt.timezone.utc).timestamp()   # 01:30 VN 10/12
TARGET=5.0
PATH=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"
LOG=r"C:\GrokWork\common\hedge_guard.jsonl"; STATUS=r"C:\GrokWork\common\hedge_guard_status.txt"
STOP=r"C:\GrokWork\common\hedge_guard.stop"; PIDF=r"C:\GrokWork\anh_review_ro\hedge_guard.pid"
VN=dt.timezone(dt.timedelta(hours=7))
def now(): return dt.datetime.now(VN).strftime("%Y-%m-%d %H:%M:%S")
def log(ev,**k):
    k=dict(ts=now(),ev=ev,**k)
    with open(LOG,"a",encoding="utf-8") as f: f.write(json.dumps(k,ensure_ascii=False)+"\n")
def status(s):
    with open(STATUS,"w",encoding="utf-8") as f: f.write(f"{s} | last_check {now()} UTC+7\n")
def connect():
    if not mt5.initialize(path=PATH): return False
    a=mt5.account_info()
    return bool(a) and "trial" not in (a.server or "").lower()
def positions():
    return [p for p in (mt5.positions_get(symbol=SYM) or [])]
def hedge_pos(): return [p for p in positions() if p.magic==MAGIC]
def hedge_ord(): return [o for o in (mt5.orders_get(symbol=SYM) or []) if o.magic==MAGIC]
def basket_pnl(ps): return sum(p.profit+p.swap+getattr(p,"commission",0.0) for p in ps)
def sendfill(req):
    last=None
    for f in (mt5.ORDER_FILLING_IOC,mt5.ORDER_FILLING_FOK,mt5.ORDER_FILLING_RETURN):
        req["type_filling"]=f
        r=mt5.order_send(req)
        if r is None: last=None; continue
        last=r
        if r.retcode!=10030: return r
    return last
def close_all():
    ok=True
    for p in positions():
        t=mt5.symbol_info_tick(SYM)
        buy=(p.type==mt5.POSITION_TYPE_BUY)
        req=dict(action=mt5.TRADE_ACTION_DEAL,symbol=SYM,volume=p.volume,type=mt5.ORDER_TYPE_SELL if buy else mt5.ORDER_TYPE_BUY,
                 position=p.ticket,price=t.bid if buy else t.ask,deviation=50,magic=MAGIC,comment=COMMENT)
        r=sendfill(req)
        if r is None or r.retcode!=mt5.TRADE_RETCODE_DONE: ok=False; log("close_error",ticket=p.ticket,ret=getattr(r,"retcode",None),msg=getattr(r,"comment",None))
        else: log("closed_leg",ticket=p.ticket,price=r.price)
    return ok
def delete_pending():
    for o in (mt5.orders_get(symbol=SYM) or []):
        if o.magic==MAGIC:
            r=mt5.order_send(dict(action=mt5.TRADE_ACTION_REMOVE,order=o.ticket))
            log("pending_deleted",ticket=o.ticket,ret=getattr(r,"retcode",None))
def main():
    if os.path.exists(PIDF):
        try:
            pid=int(open(PIDF).read().strip()); 
            import subprocess
            out=subprocess.run(["tasklist","/FI",f"PID eq {pid}"],capture_output=True,text=True).stdout
            if str(pid) in out and pid!=os.getpid(): print("already running",pid); return
        except Exception: pass
    open(PIDF,"w").write(str(os.getpid()))
    if os.path.exists(STOP): os.remove(STOP)
    status("starting")
    # preflight
    while not connect():
        status("connect_retry"); time.sleep(5)
        if os.path.exists(STOP): return
    bp=[p for p in positions() if p.magic!=MAGIC]
    buys=[p for p in bp if p.type==mt5.POSITION_TYPE_BUY and abs(p.volume-0.01)<1e-9]
    if not hedge_pos() and not hedge_ord():
        avg=sum(p.price_open for p in buys)/len(buys) if buys else 0
        if len(buys)!=10 or not (3780<avg<3796):
            log("abort_preflight",buys=len(buys),avg=round(avg,2)); status("ABORT preflight mismatch"); return
        t=mt5.symbol_info_tick(SYM)
        if t.bid<=ENTRY:
            log("abort_bid_below_entry",bid=t.bid); status("ABORT bid below entry"); return
        req=dict(action=mt5.TRADE_ACTION_PENDING,symbol=SYM,volume=LOTS,type=mt5.ORDER_TYPE_SELL_STOP,price=ENTRY,sl=SL0,tp=0.0,
                 deviation=50,magic=MAGIC,comment=COMMENT,type_time=mt5.ORDER_TIME_GTC)
        r=None
        for f in (mt5.ORDER_FILLING_RETURN,mt5.ORDER_FILLING_IOC,mt5.ORDER_FILLING_FOK):
            req["type_filling"]=f; r=mt5.order_send(req)
            if r is not None and r.retcode!=10030: break
        if r is None or r.retcode not in (mt5.TRADE_RETCODE_DONE,mt5.TRADE_RETCODE_PLACED):
            log("place_error",ret=getattr(r,"retcode",None),msg=getattr(r,"comment",None)); status("ABORT place error"); return
        log("placed",ticket=r.order,price=ENTRY,sl=SL0,lots=LOTS)
    status("running")
    best_ask=None; filled_logged=False; closed_logged=False; basket_done=False; had_pos=False
    last_err=0
    while True:
        if os.path.exists(STOP): log("stopped_by_file"); status("STOPPED by file"); break
        try:
            if not mt5.terminal_info() or not mt5.terminal_info().connected or not mt5.account_info():
                if not connect(): status("reconnect_retry"); time.sleep(5); continue
            t=mt5.symbol_info_tick(SYM)
            if t is None: time.sleep(3); continue
            allp=positions()
            # basket close
            if not basket_done and time.time()<DEADLINE_UTC and allp:
                pnl=basket_pnl(allp)
                if pnl>=TARGET:
                    log("basket_trigger",pnl=round(pnl,2),n=len(allp),bid=t.bid)
                    delete_pending()
                    for _ in range(5):
                        close_all()
                        if not positions(): break
                        time.sleep(1)
                    log("basket_closed",left=len(positions()),bid=mt5.symbol_info_tick(SYM).bid)
                    basket_done=True
                    if not positions():
                        delete_pending(); status("DONE basket closed"); break
            hp=hedge_pos()
            if hp:
                p=hp[0]; had_pos=True
                if not filled_logged: log("filled",ticket=p.ticket,price=p.price_open,sl=p.sl); filled_logged=True; best_ask=t.ask
                best_ask=min(best_ask,t.ask) if best_ask is not None else t.ask
                entry=p.price_open; cur=p.sl
                new=None
                if entry-best_ask>=ARM:
                    cand=min(entry,best_ask+TRAIL)  # first step: breakeven, then lowest ask+5 (tighter)
                    # breakeven floor: once armed, SL never above entry
                    if best_ask+TRAIL<entry: cand=best_ask+TRAIL
                    else: cand=entry
                    cand=round(cand,3)
                    if cur==0 or cand<cur-1e-9: new=cand
                if new is not None and new>t.ask:
                    r=mt5.order_send(dict(action=mt5.TRADE_ACTION_SLTP,symbol=SYM,position=p.ticket,sl=new,tp=p.tp,magic=MAGIC))
                    if r is not None and r.retcode==mt5.TRADE_RETCODE_DONE: log("sl_moved",ticket=p.ticket,old=cur,new=new,best_ask=best_ask)
                    else: log("sl_error",ret=getattr(r,"retcode",None),msg=getattr(r,"comment",None),want=new)
                status(f"running hedge_open entry={entry} sl={p.sl} best_ask={best_ask} basket={basket_pnl(allp):.1f}")
            else:
                if had_pos and not closed_logged:
                    log("hedge_closed",bid=t.bid,ask=t.ask); closed_logged=True
                    try:
                        dl=mt5.history_deals_get(dt.datetime.now(dt.timezone.utc)-dt.timedelta(days=1),dt.datetime.now(dt.timezone.utc)+dt.timedelta(hours=1))
                        for d in (dl or []):
                            if d.magic==MAGIC and d.entry==mt5.DEAL_ENTRY_OUT: log("hedge_deal",price=d.price,profit=d.profit,swap=d.swap,comm=d.commission)
                    except Exception as e: pass
                status(f"running pending={len(hedge_ord())} hedge_flat={had_pos} basket={basket_pnl(allp):.1f} bid={t.bid}")
        except Exception as e:
            if time.time()-last_err>60: log("error",msg=str(e)[:200]); last_err=time.time()
        time.sleep(2.5)
    mt5.shutdown()
if __name__=="__main__":
    try: main()
    except Exception as e:
        log("fatal",msg=str(e)[:200]); status("FATAL "+str(e)[:100])
