# breakout_guard2.py v2 - real account XAUUSDc news BUY-chase, magic 20261211 only. Attach by path (no login).
# Fixed trigger 3801.5 (23:00 swing high ~3800.5). Never touches magic 0 (Anh's manual positions).
import MetaTrader5 as mt5, time, json, os, datetime as dt, subprocess
SYM="XAUUSDc"; MAGIC=20261211; COMMENT="bo_news"
LOTS=0.05; SPREAD_MAX=0.60; MAX_EXT=10.0; SL_DIST=6.0; ARM=4.0; BE_PLUS=0.3; TRAIL=7.0
BASE_TRIGGER=3801.5; TP_HARD=3898.0
HOLD_TICKS=2; MOD_GAP=2.0; PULLBACK_SEC=180; PB_MIN=1.0
VN=dt.timezone(dt.timedelta(hours=7))
RELEASE=dt.datetime(2026,12,10,2,0,tzinfo=VN).timestamp()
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
def build_req(price,sl):
    return dict(action=mt5.TRADE_ACTION_DEAL,symbol=SYM,volume=LOTS,type=mt5.ORDER_TYPE_BUY,price=price,sl=sl,tp=TP_HARD,
                deviation=30,magic=MAGIC,comment=COMMENT,type_time=mt5.ORDER_TIME_GTC)
def dry_run():
    t=mt5.symbol_info_tick(SYM)
    req=build_req(t.ask,round(t.ask-SL_DIST,3))  # same 6-pt SL distance, anchored at live price
    res=[]
    for f in (mt5.ORDER_FILLING_IOC,mt5.ORDER_FILLING_FOK):
        req["type_filling"]=f; r=mt5.order_check(req)
        res.append((f,getattr(r,"retcode",None),getattr(r,"comment",None)))
    log("dry_run_order_check",results=res,price=req["price"],sl=req["sl"],lots=LOTS,live_ask=t.ask,live_spread=round(t.ask-t.bid,3)); return res
def send_buy(trigger,sl_ref):
    t=mt5.symbol_info_tick(SYM); sl=round(sl_ref-SL_DIST,3)
    if sl>=t.bid-0.05: log("error",what="sl_invalid",sl=sl,bid=t.bid); return None
    req=build_req(t.ask,sl); r=None
    for f in (mt5.ORDER_FILLING_IOC,mt5.ORDER_FILLING_FOK):
        req["type_filling"]=f; r=mt5.order_send(req)
        if r is not None and r.retcode not in (10030,10018,10013): break
    if r is None or r.retcode not in (mt5.TRADE_RETCODE_DONE,mt5.TRADE_RETCODE_PLACED):
        log("error",what="order_send",ret=getattr(r,"retcode",None),msg=getattr(r,"comment",None)); return None
    log("entry_sent",ticket=r.order,deal=r.deal,price=r.price,sl=sl,lots=LOTS,trigger=trigger,bid=t.bid,ask=t.ask,spread=round(t.ask-t.bid,3)); return r
def deals_pnl(ticket):
    try:
        dl=mt5.history_deals_get(position=ticket) or []
        if not dl: return None,None,None
        outs=[d for d in dl if d.entry in (mt5.DEAL_ENTRY_OUT,mt5.DEAL_ENTRY_OUT_BY)]
        pnl=sum(d.profit+d.swap+d.commission+getattr(d,"fee",0.0) for d in dl)
        return (outs[-1].price if outs else None), round(pnl,2), (outs[-1].time if outs else None)
    except Exception: return None,None,None
def server_to_utc(ts):
    # MT5 deal time is server time (epoch-like). Estimate offset from latest tick.
    t=mt5.symbol_info_tick(SYM)
    off=round((t.time-time.time())/3600.0)*3600 if t else 0
    return ts-off
def init_state():
    st=load_state()
    if st and st.get("version")==2:
        log("state_resumed",**st); return st
    st=dict(version=2,trigger=BASE_TRIGGER,entries=0,max_entries=2,cur_ticket=None,cur_closed=False,loss_rearm_pending=False,
            second_armed=False,gap_mode=False,gap_rearm_used=False,pre02_high=None,phase="armed")
    save_state(st); log("levels_v2",trigger=BASE_TRIGGER,sl0=round(BASE_TRIGGER-SL_DIST,3),ext_cap=MAX_EXT,spread_max=SPREAD_MAX,lots=LOTS,entry_until="04:00 UTC+7 10/12",note="fixed trigger, no range refresh, no freeze"); return st
def m1_high_since(t0):
    r=mt5.copy_rates_range(SYM,mt5.TIMEFRAME_M1,int(t0)-60,int(time.time())+60)
    if r is None or len(r)==0: return None
    return float(max(x['high'] for x in r))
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
    dr=dry_run()
    if not any(x[1]==0 for x in dr):
        log("error",what="dry_run_failed",results=dr); status("ABORT dry run order_check failed"); return
    st=init_state()
    S=lambda k: st.get(k)
    entry=None; best=None; last_mod=0; last_status=0; last_err=0
    hold=0; last_tms=0; fails=0; wide_logged=0; ext_logged=0
    pb_start=None; pb_low=None; spike=None; gap_time=None
    while True:
        if os.path.exists(STOP): log("stopped_by_file"); status("STOPPED by file (position left as is)"); break
        try:
            ti=mt5.terminal_info()
            if not ti or not ti.connected or not mt5.account_info():
                if not connect(): status("reconnect_retry"); time.sleep(5); continue
            t=mt5.symbol_info_tick(SYM)
            if t is None: time.sleep(1); continue
            nowt=time.time(); spread=t.ask-t.bid
            if nowt<RELEASE:
                ph=st.get("pre02_high"); 
                if ph is None or t.bid>ph: st["pre02_high"]=t.bid; save_state(st)
            ps=my_pos()
            # ---- manage open guard position
            if ps:
                p=ps[0]
                if st.get("cur_ticket")!=p.ticket:
                    st.update(cur_ticket=p.ticket,cur_closed=False)
                    if st["entries"]==0 or st.get("last_counted_ticket")!=p.ticket:
                        st["entries"]=st["entries"]+1; st["last_counted_ticket"]=p.ticket
                    save_state(st)
                if entry is None: entry=p.price_open; best=max(t.bid,entry); log("filled",ticket=p.ticket,price=entry,sl=p.sl,lots=p.volume,entry_no=st["entries"])
                best=max(best,t.bid)
                if best-entry>=ARM and nowt-last_mod>=MOD_GAP:
                    cand=round(max(entry+BE_PLUS,best-TRAIL),3)
                    if cand>(p.sl or 0)+1e-9 and cand<t.bid-0.05 and p.magic==MAGIC:
                        r=mt5.order_send(dict(action=mt5.TRADE_ACTION_SLTP,symbol=SYM,position=p.ticket,sl=cand,tp=p.tp)); last_mod=nowt
                        if r is not None and r.retcode==mt5.TRADE_RETCODE_DONE: log("sl_moved",ticket=p.ticket,old=p.sl,new=cand,best=round(best,3))
                        else: log("error",what="sltp",ret=getattr(r,"retcode",None),msg=getattr(r,"comment",None),want=cand)
                if nowt-last_status>=60:
                    status(f"running FILLED #{st['entries']} entry={entry} sl={p.sl} best={best:.3f} pnl={p.profit:.2f} bid={t.bid}"); last_status=nowt
                if p.magic==MAGIC and abs((p.tp or 0)-TP_HARD)>1e-6 and nowt-last_mod>=MOD_GAP:
                    r=mt5.order_send(dict(action=mt5.TRADE_ACTION_SLTP,symbol=SYM,position=p.ticket,sl=p.sl,tp=TP_HARD)); last_mod=nowt
                    log("tp_set",ticket=p.ticket,tp=TP_HARD,ret=getattr(r,"retcode",None))
                time.sleep(0.5); continue
            # ---- guard position just closed?
            if st.get("cur_ticket") and not st.get("cur_closed"):
                cp,pnl,ct=deals_pnl(st["cur_ticket"])
                close_utc=server_to_utc(ct) if ct else nowt
                st["cur_closed"]=True
                log("closed",ticket=st["cur_ticket"],close_price=cp,pnl=pnl,entry_no=st["entries"])
                entry=None; best=None
                if pnl is None:
                    st["cur_closed"]=False; time.sleep(2); continue
                if st["entries"]==1 and pnl<0 and close_utc<RELEASE:
                    st["loss_rearm_pending"]=True; save_state(st)
                    log("reentry_pending_after_0200",reason="first entry lost before 02:00")
                else:
                    save_state(st); status(f"DONE position closed close={cp} pnl={pnl} (entries={st['entries']})"); break
            # ---- sent but position not yet visible / closed instantly: resolve via history
            if st.get("pending_send_time") and not st.get("cur_ticket"):
                dl=[d for d in (mt5.history_deals_get(dt.datetime.fromtimestamp(st["pending_send_time"]-3600),dt.datetime.now()+dt.timedelta(hours=24)) or []) if d.magic==MAGIC and d.entry==mt5.DEAL_ENTRY_IN]
                if dl:
                    st.update(cur_ticket=dl[-1].position_id,cur_closed=False,pending_send_time=None,entries=st["entries"]+1,last_counted_ticket=dl[-1].position_id); save_state(st)
                    log("entry_found_in_history",ticket=dl[-1].position_id); continue
                if time.time()-st["pending_send_time"]<20:
                    time.sleep(1); continue
                st["pending_send_time"]=None; save_state(st)
            # ---- waiting to arm second entry
            if st.get("loss_rearm_pending"):
                if nowt>=EXPIRY: status("EXPIRED no 2nd entry"); break
                if nowt<RELEASE:
                    if nowt-last_status>=60:
                        status(f"running WAIT re-entry after 02:00 (1st lost) pre02_high={st.get('pre02_high')} bid={t.bid}"); last_status=nowt
                    time.sleep(1); continue
                nt=round(max(BASE_TRIGGER,(st.get("pre02_high") or BASE_TRIGGER)+1.0),3)
                st.update(trigger=nt,loss_rearm_pending=False,second_armed=True,gap_mode=False); save_state(st)
                log("second_entry_armed",trigger=nt,sl0=round(nt-SL_DIST,3),pre02_high=st.get("pre02_high")); hold=0
            # ---- armed, waiting for trigger
            if st["entries"]>=st["max_entries"]:
                status(f"DONE max entries reached ({st['entries']})"); break
            if nowt>=EXPIRY:
                log("expired"); status(f"EXPIRED no entry by 04:00 UTC+7 (entries={st['entries']})"); break
            trig=st["trigger"]
            if t.time_msc!=last_tms:
                last_tms=t.time_msc
                hold=hold+1 if t.bid>=trig else 0
            # gap detection / pullback re-arm (once)
            if st.get("gap_mode") and t.bid<=trig+MAX_EXT:
                st["gap_mode"]=False; save_state(st); log("gap_mode_cleared_back_in_band",bid=t.bid,trigger=trig)
            if st.get("gap_mode"):
                spike=max(spike if spike is not None else t.bid,t.bid)
                if t.bid<BASE_TRIGGER:
                    pb_start=None; pb_low=None
                elif t.bid<=spike-PB_MIN:
                    if pb_start is None: pb_start=nowt; pb_low=t.bid
                    elif nowt-pb_start>=PULLBACK_SEC:
                        mh=m1_high_since(gap_time) or spike
                        nt=round(mh+1.0,3)
                        old=trig; trig=nt
                        st.update(trigger=nt,gap_mode=False,gap_rearm_used=True); save_state(st)
                        log("gap_rearm",old_trigger=old,new_trigger=nt,m1_high=mh,spike=spike,sl0=round(nt-SL_DIST,3)); hold=0
                else:
                    pb_start=None
            do_entry=False
            if hold>=HOLD_TICKS and not st.get("gap_mode"):
                if t.bid>trig+MAX_EXT:
                    if not st.get("gap_rearm_used"):
                        st["gap_mode"]=True; save_state(st); gap_time=nowt; spike=t.bid; pb_start=None
                        log("gap_beyond_cap_wait_pullback",bid=t.bid,trigger=trig,cap=trig+MAX_EXT)
                    elif nowt-ext_logged>60:
                        log("skip_too_extended_gap_rearm_already_used",bid=t.bid,trigger=trig); ext_logged=nowt
                elif spread>SPREAD_MAX:
                    if nowt-wide_logged>60: log("spread_wide_wait",spread=round(spread,3),bid=t.bid,trigger=trig); wide_logged=nowt
                else:
                    do_entry=True
            if do_entry:
                sl_ref=trig
                st["pending_send_time"]=time.time(); save_state(st)
                r=send_buy(trig,sl_ref)
                if r is not None:
                    time.sleep(1); continue
                st["pending_send_time"]=None; save_state(st)
                fails+=1
                if fails>=5: status("FAILED order_send x5, no entry"); log("fatal_no_entry"); break
                time.sleep(3)
            if nowt-last_status>=60:
                mode="GAP_WAIT_PULLBACK" if st.get("gap_mode") else ("ARMED2" if st.get("second_armed") else "ARMED")
                status(f"running {mode} trigger={trig} sl0={round(trig-SL_DIST,3)} bid={t.bid} spread={spread:.2f} entries={st['entries']}"); last_status=nowt
        except Exception as e:
            if time.time()-last_err>60: log("error",msg=str(e)[:200]); last_err=time.time()
        time.sleep(0.25)
    mt5.shutdown()
if __name__=="__main__":
    try: main()
    except Exception as e:
        log("error",what="fatal",msg=str(e)[:200]); status("FATAL "+str(e)[:100])





