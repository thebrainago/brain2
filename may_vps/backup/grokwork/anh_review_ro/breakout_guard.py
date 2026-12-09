# breakout_guard.py - real account XAUUSDc OCO breakout, magic 20261210 only. Attach by path (no login).
# Anh's manual BUY (magic 0, ticket 2431060623) is never touched.
import MetaTrader5 as mt5, time, json, os, datetime as dt, subprocess
SYM="XAUUSDc"; MAGIC=20261210; COMMENT="bo_anh"
BUY_LOTS=0.05; BUY_ENTRY=3803.0; BUY_SL0=3795.0
SELL_LOTS=0.03; SELL_ENTRY=3772.0; SELL_SL0=3780.0
ARM=4.0; TRAIL=5.0; SL_LOG_STEP=0.5
EXPIRY=dt.datetime(2026,12,10,6,0,tzinfo=dt.timezone(dt.timedelta(hours=7))).timestamp()
PATH=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"
LOG=r"C:\GrokWork\common\breakout_guard.jsonl"; STATUS=r"C:\GrokWork\common\breakout_guard_status.txt"
STOP=r"C:\GrokWork\common\breakout_guard.stop"; PIDF=r"C:\GrokWork\common\breakout_guard.pid"
VN=dt.timezone(dt.timedelta(hours=7))
def now(): return dt.datetime.now(VN).strftime("%Y-%m-%d %H:%M:%S")
def log(ev,**k):
    with open(LOG,"a",encoding="utf-8") as f: f.write(json.dumps(dict(ts=now(),ev=ev,**k),ensure_ascii=False)+"\n")
def status(s):
    with open(STATUS,"w",encoding="utf-8") as f: f.write(f"{s} | last_check {now()} UTC+7\n")
def connect():
    if not mt5.initialize(path=PATH): return False
    a=mt5.account_info()
    return bool(a) and "trial" not in (a.server or "").lower()
def my_pos(): return [p for p in (mt5.positions_get(symbol=SYM) or []) if p.magic==MAGIC]
def my_ord(): return [o for o in (mt5.orders_get(symbol=SYM) or []) if o.magic==MAGIC]
def place(otype,lots,price,sl,side):
    req=dict(action=mt5.TRADE_ACTION_PENDING,symbol=SYM,volume=lots,type=otype,price=price,sl=sl,tp=0.0,
             deviation=50,magic=MAGIC,comment=COMMENT,type_time=mt5.ORDER_TIME_GTC)
    r=None
    for f in (mt5.ORDER_FILLING_RETURN,mt5.ORDER_FILLING_IOC,mt5.ORDER_FILLING_FOK):
        req["type_filling"]=f; r=mt5.order_send(req)
        if r is not None and r.retcode!=10030: break
    if r is None or r.retcode not in (mt5.TRADE_RETCODE_DONE,mt5.TRADE_RETCODE_PLACED):
        log("error",what="place",side=side,ret=getattr(r,"retcode",None),msg=getattr(r,"comment",None)); return None
    log("placed",side=side,ticket=r.order,price=price,sl=sl,lots=lots); return r.order
def delete(o,why):
    if o.magic!=MAGIC: return
    r=mt5.order_send(dict(action=mt5.TRADE_ACTION_REMOVE,order=o.ticket))
    ok=r is not None and r.retcode==mt5.TRADE_RETCODE_DONE
    log("oco_deleted" if why=="oco" else ("expired" if why=="expiry" else "pending_deleted"),ticket=o.ticket,type=o.type,price=o.price_open,ret=getattr(r,"retcode",None))
    if not ok: log("error",what="delete",ticket=o.ticket,ret=getattr(r,"retcode",None),msg=getattr(r,"comment",None))
def closed_info(ticket):
    try:
        dl=mt5.history_deals_get(position=ticket) or []
        outs=[d for d in dl if d.entry in (mt5.DEAL_ENTRY_OUT,mt5.DEAL_ENTRY_OUT_BY)]
        pnl=sum(d.profit+d.swap+d.commission+getattr(d,"fee",0.0) for d in dl)
        return (outs[-1].price if outs else None), round(pnl,2)
    except Exception as e: return None,None
def main():
    if os.path.exists(PIDF):
        try:
            pid=int(open(PIDF).read().strip())
            out=subprocess.run(["tasklist","/FI",f"PID eq {pid}"],capture_output=True,text=True).stdout
            if str(pid) in out and pid!=os.getpid(): print("already running",pid); return
        except Exception: pass
    open(PIDF,"w").write(str(os.getpid()))
    status("starting")
    while not connect():
        status("connect_retry"); time.sleep(5)
        if os.path.exists(STOP): return
    # preflight: place if nothing of ours exists
    if not my_pos() and not my_ord():
        t=mt5.symbol_info_tick(SYM)
        if t is None or BUY_ENTRY-t.ask<3 or t.bid-SELL_ENTRY<3:
            log("error",what="preflight_distance",bid=getattr(t,"bid",None),ask=getattr(t,"ask",None)); status("ABORT price too close to levels"); return
        place(mt5.ORDER_TYPE_BUY_STOP,BUY_LOTS,BUY_ENTRY,BUY_SL0,"buy")
        place(mt5.ORDER_TYPE_SELL_STOP,SELL_LOTS,SELL_ENTRY,SELL_SL0,"sell")
    filled=False; pos_ticket=None; is_buy=None; entry=None; best=None; had_pos=False
    logged_sl=None; last_err=0
    while True:
        if os.path.exists(STOP): log("stopped_by_file"); status("STOPPED by file (orders/positions left as is)"); break
        try:
            ti=mt5.terminal_info()
            if not ti or not ti.connected or not mt5.account_info():
                if not connect(): status("reconnect_retry"); time.sleep(5); continue
            t=mt5.symbol_info_tick(SYM)
            if t is None: time.sleep(2); continue
            ps=my_pos(); os_=my_ord()
            if ps and not filled:
                p=ps[0]; filled=True; had_pos=True; pos_ticket=p.ticket
                is_buy=(p.type==mt5.POSITION_TYPE_BUY); entry=p.price_open
                best=t.bid if is_buy else t.ask; logged_sl=p.sl
                log("filled",side="buy" if is_buy else "sell",ticket=p.ticket,price=entry,sl=p.sl,lots=p.volume)
                for o in os_: delete(o,"oco")
                os_=[]
            if filled and ps:
                p=ps[0]
                if is_buy: best=max(best,t.bid)
                else: best=min(best,t.ask)
                cur=p.sl; new=None
                fav=(best-entry) if is_buy else (entry-best)
                if fav>=ARM:
                    cand=max(entry,best-TRAIL) if is_buy else min(entry,best+TRAIL)
                    cand=round(cand,3)
                    if is_buy and (cur==0 or cand>cur+1e-9): new=cand
                    if (not is_buy) and (cur==0 or cand<cur-1e-9): new=cand
                if new is not None and p.magic==MAGIC:
                    r=mt5.order_send(dict(action=mt5.TRADE_ACTION_SLTP,symbol=SYM,position=p.ticket,sl=new,tp=p.tp))
                    if r is not None and r.retcode==mt5.TRADE_RETCODE_DONE:
                        if logged_sl is None or abs(new-logged_sl)>=SL_LOG_STEP-1e-9:
                            log("sl_moved",ticket=p.ticket,old=cur,new=new,best=round(best,3)); logged_sl=new
                    else: log("error",what="sltp",ret=getattr(r,"retcode",None),msg=getattr(r,"comment",None),want=new)
                status(f"running FILLED {'buy' if is_buy else 'sell'} entry={entry} sl={p.sl} best={best:.3f} pnl={p.profit:.1f} bid={t.bid}")
            elif filled and not ps:
                cp,pnl=closed_info(pos_ticket)
                log("closed",ticket=pos_ticket,side="buy" if is_buy else "sell",close_price=cp,pnl=pnl,bid=t.bid)
                for o in my_ord(): delete(o,"after_close")
                status(f"DONE position closed close={cp} pnl={pnl}"); break
            else:
                if time.time()>=EXPIRY and not ps:
                    for o in os_: delete(o,"expiry")
                    status("DONE expired 06:00 - pending deleted"); break
                if not os_:
                    log("error",what="no_orders_no_position"); status("DONE nothing of ours left"); break
                status(f"running pending={[(o.ticket,o.price_open) for o in os_]} bid={t.bid} ask={t.ask}")
        except Exception as e:
            if time.time()-last_err>60: log("error",msg=str(e)[:200]); last_err=time.time()
        time.sleep(2)
    mt5.shutdown()
if __name__=="__main__":
    try: main()
    except Exception as e:
        log("error",what="fatal",msg=str(e)[:200]); status("FATAL "+str(e)[:100])
