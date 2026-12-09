# breakout_guard2.py - real account XAUUSDc news BUY-chase, magic 20261211 only. Attach by path (no login).
# Never touches magic 0 (Anh's manual positions).
import MetaTrader5 as mt5, time, json, os, datetime as dt, subprocess
import numpy as np
SYM="XAUUSDc"; MAGIC=20261211; COMMENT="bo_news"
LOTS=0.05; SPREAD_MAX=0.60; MAX_EXT=6.0; SL_DIST=6.0; ARM=4.0; BE_PLUS=0.3; TRAIL=7.0
HOLD_TICKS=2; WIDE_WAIT=600; MOD_GAP=2.0; LOOKBACK_H=3
VN=dt.timezone(dt.timedelta(hours=7))
RELEASE=dt.datetime(2026,12,10,2,0,tzinfo=VN).timestamp()
FREEZE=RELEASE-300
EXPIRY=dt.datetime(2026,12,10,4,0,tzinfo=VN).timestamp()
PATH=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"
D=r"C:\GrokWork\common"
LOG=D+r"\news_guard.jsonl"; STATUS=D+r"\news_guard_status.txt"; STOP=D+r"\news_guard.stop"
PIDF=D+r"\news_guard.pid"; STATE=D+r"\news_guard_state.json"
def now(): return dt.datetime.now(VN).strftime("%Y-%m-%d %H:%M:%S")
def log(ev,**k):
    with open(LOG,"a",encoding="utf-8") as f: f.write(json.dumps(dict(ts=now(),ev=ev,**k),ensure_ascii=False,default=float)+"\n")
def status(s):
    with open(STATUS,"w",encoding="utf-8") as f: f.write(f"{s} | last_check {now()} UTC+7\n")
def connect():
    if not mt5.initialize(path=PATH): return False
    a=mt5.account_info()
    return bool(a) and "trial" not in (a.server or "").lower()
def my_pos(): return [p for p in (mt5.positions_get(symbol=SYM) or []) if p.magic==MAGIC]
def load_state():
    try: return json.load(open(STATE))
    except Exception: return None
def save_state(s): json.dump(s,open(STATE,"w"))
def swing_high_m5():
    r=mt5.copy_rates_from_pos(SYM,mt5.TIMEFRAME_M5,0,40)
    if r is None or len(r)<6: return None
    h=r['high']
    for i in range(len(h)-3,1,-1):
        if h[i]>h[i-1] and h[i]>h[i-2] and h[i]>h[i+1] and h[i]>h[i+2]: return float(h[i])
    return None
def build_req(price,sl):
    return dict(action=mt5.TRADE_ACTION_DEAL,symbol=SYM,volume=LOTS,type=mt5.ORDER_TYPE_BUY,price=price,sl=sl,tp=0.0,
                deviation=30,magic=MAGIC,comment=COMMENT,type_time=mt5.ORDER_TIME_GTC)
def dry_run():
    t=mt5.symbol_info_tick(SYM); req=build_req(t.ask,round(t.ask-SL_DIST,3)); res=[]
    for f in (mt5.ORDER_FILLING_IOC,mt5.ORDER_FILLING_FOK):
        req["type_filling"]=f; r=mt5.order_check(req)
        res.append((f,getattr(r,"retcode",None),getattr(r,"comment",None)))
    log("dry_run_order_check",results=res,ask=t.ask,sl=req["sl"],lots=LOTS); return res
def send_buy(trigger):
    t=mt5.symbol_info_tick(SYM); sl=round(trigger-SL_DIST,3)
    if sl>=t.bid-0.05: log("error",what="sl_invalid",sl=sl,bid=t.bid); return None
    req=build_req(t.ask,sl); r=None
    for f in (mt5.ORDER_FILLING_IOC,mt5.ORDER_FILLING_FOK):
        req["type_filling"]=f; r=mt5.order_send(req)
        if r is not None and r.retcode not in (10030,10018,10013): break
    if r is None or r.retcode not in (mt5.TRADE_RETCODE_DONE,mt5.TRADE_RETCODE_PLACED):
        log("error",what="order_send",ret=getattr(r,"retcode",None),msg=getattr(r,"comment",None)); return None
    log("entry_sent",ticket=r.order,deal=r.deal,price=r.price,sl=sl,lots=LOTS,trigger=trigger,bid=t.bid,ask=t.ask,spread=round(t.ask-t.bid,3)); return r
def closed_info(ticket):
    try:
        dl=mt5.history_deals_get(position=ticket) or []
        outs=[d for d in dl if d.entry in (mt5.DEAL_ENTRY_OUT,mt5.DEAL_ENTRY_OUT_BY)]
        pnl=sum(d.profit+d.swap+d.commission+getattr(d,"fee",0.0) for d in dl)
        return (outs[-1].price if outs else None), round(pnl,2)
    except Exception: return None,None
def init_levels():
    st=load_state()
    if st: log("state_resumed",**{k:v for k,v in st.items()}); return st
    t=mt5.symbol_info_tick(SYM)
    start=time.time()
    ticks=mt5.copy_ticks_from(SYM,dt.datetime.fromtimestamp(start-LOOKBACK_H*3600),500000,mt5.COPY_TICKS_ALL)
    rh=float(np.max(ticks['bid'])) if ticks is not None and len(ticks) else t.bid
    rh=max(rh,t.bid); basis="range_high_3h"
    trig=rh+1.0
    if t.ask>=rh-1.0:
        sw=swing_high_m5()
        if sw is not None: trig=sw+1.0; basis="m5_swing_high"; log("far_above_range_use_swing",swing=sw,range_high=rh)
    floor=t.ask+2.0
    if trig<floor: log("floor_applied",trigger=trig,floor=floor); trig=floor
    st=dict(start=start,range_high=rh,trigger=round(trig,3),basis=basis,entered=False,rearm_used=False,ticket=None,startup_ask=t.ask)
    save_state(st); log("levels",range_high=rh,trigger=st["trigger"],sl0=round(st["trigger"]-SL_DIST,3),basis=basis,bid=t.bid,ask=t.ask,spread_max=SPREAD_MAX,frozen_at="01:55 UTC+7 10/12"); return st
def main():
    if os.path.exists(PIDF):
        try:
            pid=int(open(PIDF).read().strip())
            out=subprocess.run(["tasklist","/FI",f"PID eq {pid}"],capture_output=True,text=True).stdout
            if str(pid) in out and pid!=os.getpid(): print("already running",pid); return
        except Exception: pass
    open(PIDF,"w").write(str(os.getpid())); status("starting")
    while not connect():
        status("connect_retry"); time.sleep(5)
        if os.path.exists(STOP): return
    log("news",event="FOMC rate decision + SEP",time_utc7="2026-12-10 02:00",time_utc="2026-12-09 19:00",presser_utc7="02:30",note="CPI Nov is 10/12 20:30 UTC+7 (not tonight)")
    dry_run()
    st=init_levels()
    trig=st["trigger"]; rh=st["range_high"]; entered=st["entered"]; ticket=st["ticket"]
    entry=None; best=None; last_mod=0; last_status=0; last_err=0
    hold=0; last_tms=0; wide_since=None; wide_high=None; last_ext_log=0; fails=0; frozen_logged=False; last_sl=None
    while True:
        if os.path.exists(STOP): log("stopped_by_file"); status("STOPPED by file (position left as is)"); break
        try:
            ti=mt5.terminal_info()
            if not ti or not ti.connected or not mt5.account_info():
                if not connect(): status("reconnect_retry"); time.sleep(5); continue
            t=mt5.symbol_info_tick(SYM)
            if t is None: time.sleep(1); continue
            nowt=time.time(); spread=t.ask-t.bid
            ps=my_pos()
            if entered or ps:
                if ps and not entered:
                    entered=True; ticket=ps[0].ticket; st.update(entered=True,ticket=ticket); save_state(st)
                if ps:
                    p=ps[0]; ticket=p.ticket
                    if entry is None: entry=p.price_open; best=max(t.bid,entry); last_sl=p.sl; log("filled",ticket=ticket,price=entry,sl=p.sl,lots=p.volume)
                    best=max(best,t.bid)
                    if best-entry>=ARM and nowt-last_mod>=MOD_GAP:
                        cand=round(max(entry+BE_PLUS,best-TRAIL),3)
                        if cand>(p.sl or 0)+1e-9 and cand<t.bid-0.05:
                            r=mt5.order_send(dict(action=mt5.TRADE_ACTION_SLTP,symbol=SYM,position=ticket,sl=cand,tp=p.tp)); last_mod=nowt
                            if r is not None and r.retcode==mt5.TRADE_RETCODE_DONE: log("sl_moved",ticket=ticket,old=p.sl,new=cand,best=round(best,3))
                            else: log("error",what="sltp",ret=getattr(r,"retcode",None),msg=getattr(r,"comment",None),want=cand)
                    if nowt-last_status>=60:
                        status(f"running FILLED entry={entry} sl={p.sl} best={best:.3f} pnl={p.profit:.2f} bid={t.bid}"); last_status=nowt
                else:
                    cp,pnl=closed_info(ticket); log("closed",ticket=ticket,close_price=cp,pnl=pnl,bid=t.bid)
                    status(f"DONE position closed close={cp} pnl={pnl}"); break
                time.sleep(0.5); continue
            # not entered yet
            if nowt>=EXPIRY: log("expired"); status("EXPIRED no entry by 04:00 UTC+7"); break
            if nowt<FREEZE:
                if t.bid>rh:
                    rh=t.bid; new=max(rh+1.0,st["startup_ask"]+2.0) if st["basis"]=="range_high_3h" else trig
                    if new>trig: trig=round(new,3); st.update(range_high=rh,trigger=trig); save_state(st)
            elif not frozen_logged:
                frozen_logged=True; st.update(range_high=rh,trigger=trig); save_state(st)
                log("frozen",range_high=rh,trigger=trig,sl0=round(trig-SL_DIST,3),bid=t.bid)
            if t.time_msc!=last_tms:
                last_tms=t.time_msc
                hold=hold+1 if t.bid>=trig else 0
            if t.bid>=trig and wide_since is not None: wide_high=max(wide_high,t.bid)
            if hold>=HOLD_TICKS:
                if t.bid>trig+MAX_EXT:
                    if nowt-last_ext_log>60: log("skip_too_extended",bid=t.bid,trigger=trig); last_ext_log=nowt
                elif spread>SPREAD_MAX:
                    if wide_since is None: wide_since=nowt; wide_high=t.bid; log("spread_wide_wait",spread=round(spread,3),bid=t.bid,trigger=trig)
                else:
                    r=send_buy(trig)
                    if r is not None:
                        entered=True; st.update(entered=True); save_state(st); wide_since=None
                        continue
                    fails+=1
                    if fails>=5: status("FAILED order_send x5, no entry"); log("fatal_no_entry"); break
                    time.sleep(3)
            if wide_since is not None and nowt-wide_since>WIDE_WAIT:
                if not st["rearm_used"]:
                    old=trig; trig=round(max(wide_high,t.bid)+1.0,3); st.update(trigger=trig,rearm_used=True); save_state(st); hold=0
                    log("rearmed",old=old,new=trig,sl0=round(trig-SL_DIST,3))
                wide_since=None
            if nowt-last_status>=60:
                status(f"running ARMED trigger={trig} range_high={rh:.3f} bid={t.bid} spread={spread:.2f} frozen={nowt>=FREEZE}"); last_status=nowt
        except Exception as e:
            if time.time()-last_err>60: log("error",msg=str(e)[:200]); last_err=time.time()
        time.sleep(0.25)
    mt5.shutdown()
if __name__=="__main__":
    try: main()
    except Exception as e:
        log("error",what="fatal",msg=str(e)[:200]); status("FATAL "+str(e)[:100])
