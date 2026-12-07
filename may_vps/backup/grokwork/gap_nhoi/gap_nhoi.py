# gap_nhoi.py - Anh duyet 07/12/2026 (t557u): gap len -> nhoi 0.01 moi +3 USD (toi da 3), trailing lenh BUY duong: lai 3 -> hoa von, sau do SL = Bid - 2.
import MetaTrader5 as mt5, time, os, json, datetime as dt
SYM = "XAUUSDc"; LOGIN = __REDACTED_ACCOUNT__; MAGIC = 20261207; CMT = "gap_nhoi"
EXE = r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"
D = r"C:\GrokWork\gap_nhoi"; LOG = D + r"\log.txt"; STF = D + r"\state.json"; STOPF = D + r"\STOP"
END = dt.datetime(2026, 12, 7, 23, 59)          # gio VPS = UTC+7
ADD_END = dt.datetime(2026, 12, 7, 12, 0)
LOT = 0.01; STEP = 3.0; MAX_ADD = 3; MIN_ML_AFTER = 300.0
BE_TRIG = 3.0; TRAIL = 2.0; MAX_SPREAD = 0.6; MIN_MOVE = 0.2
TRAIL_MAGICS = (0, MAGIC)
def log(m):
    with open(LOG, "a", encoding="utf-8") as f: f.write(dt.datetime.now().strftime("%m-%d %H:%M:%S ") + m + "\n")
def save(st): json.dump(st, open(STF, "w"))
st = json.load(open(STF)) if os.path.exists(STF) else {}
ok = mt5.initialize(path=EXE)
log("start gap_nhoi init=%s state=%s" % (ok, st))
lastlog = 0; last_add_t = 0; last_mod = {}
while dt.datetime.now() < END and not os.path.exists(STOPF):
    try:
        a = mt5.account_info()
        if a is None or a.login != LOGIN:
            time.sleep(10); mt5.initialize(path=EXE); continue
        tk = mt5.symbol_info_tick(SYM)
        if tk is None: time.sleep(5); continue
        bid, ask, spr = tk.bid, tk.ask, tk.ask - tk.bid
        if "fri_close" not in st:
            st["fri_close"] = bid; st["fri_time"] = tk.time; save(st)
            log("Fri close bid %.3f (tick %s server)" % (bid, dt.datetime.utcfromtimestamp(tk.time)))
        if tk.time <= st["fri_time"] + 6 * 3600:   # chua mo cua tuan moi
            if time.time() - lastlog > 1800:
                lastlog = time.time(); log("cho mo cua: bid %.3f equity %.0f" % (bid, a.equity))
            time.sleep(5); continue
        if "gap_up" not in st:
            st["open_bid"] = bid; st["open_ask"] = round(bid + min(spr, 0.3), 3); st["open_time"] = tk.time
            st["gap_up"] = bid > st["fri_close"]; st["n_add"] = 0; save(st)
            log("MO CUA: bid %.3f ask %.3f spread %.3f vs Fri %.3f -> gap %s (%+.2f)" % (bid, ask, spr, st["fri_close"], "LEN: cho phep nhoi" if st["gap_up"] else "XUONG/khong: khong nhoi", bid - st["fri_close"]))
        # --- nhoi ---
        if st["gap_up"] and st["n_add"] < MAX_ADD and dt.datetime.now() < ADD_END and spr <= MAX_SPREAD and time.time() - last_add_t > 10:
            lvl = st["open_ask"] + STEP * (st["n_add"] + 1)
            if ask >= lvl:
                mg = mt5.order_calc_margin(mt5.ORDER_TYPE_BUY, SYM, LOT, ask) or 0
                ml_after = a.equity / (a.margin + mg) * 100 if (a.margin + mg) > 0 else 1e9
                if ml_after < MIN_ML_AFTER or a.margin_free < mg * 2:
                    log("bo qua nhoi #%d: ML sau %.0f%%" % (st["n_add"] + 1, ml_after)); last_add_t = time.time()
                else:
                    r = mt5.order_send({"action": mt5.TRADE_ACTION_DEAL, "symbol": SYM, "volume": LOT, "type": mt5.ORDER_TYPE_BUY, "price": ask, "deviation": 30, "magic": MAGIC, "comment": CMT, "type_time": mt5.ORDER_TIME_GTC, "type_filling": mt5.ORDER_FILLING_IOC})
                    rc = r.retcode if r else None
                    log("NHOI #%d BUY %.2f @%.3f (muc %.3f) rc=%s ML sau %.0f%%" % (st["n_add"] + 1, LOT, ask, lvl, rc, ml_after))
                    last_add_t = time.time()
                    if rc == 10009: st["n_add"] += 1; save(st)
        # --- trailing ---
        if spr <= MAX_SPREAD:
            si = mt5.symbol_info(SYM); minD = max(si.trade_stops_level, si.trade_freeze_level) * si.point + 0.05
            for p in mt5.positions_get(symbol=SYM) or []:
                if p.type != 0 or p.magic not in TRAIL_MAGICS: continue
                if bid < p.price_open + BE_TRIG and (p.sl or 0) < p.price_open: continue
                new = round(max(p.price_open, bid - TRAIL), 3)
                cur = p.sl or 0
                if new < cur + MIN_MOVE or new > bid - minD: continue
                if time.time() - last_mod.get(p.ticket, 0) < 2: continue
                r = mt5.order_send({"action": mt5.TRADE_ACTION_SLTP, "position": p.ticket, "symbol": SYM, "sl": new, "tp": p.tp})
                last_mod[p.ticket] = time.time()
                rc = r.retcode if r else None
                log("SL %s entry %.3f: %.3f -> %.3f bid %.3f rc=%s" % (p.ticket, p.price_open, cur, new, bid, rc))
        if time.time() - lastlog > 900:
            lastlog = time.time()
            ps = [p for p in (mt5.positions_get(symbol=SYM) or []) if p.type == 0]
            log("tt: bid %.3f spr %.2f buy %.2f lot, SL: %s, nhoi %d, equity %.0f" % (bid, spr, sum(p.volume for p in ps), ",".join("%.1f" % p.sl for p in ps), st.get("n_add", 0), a.equity))
    except Exception as e:
        log("loi %s" % e); time.sleep(5)
    time.sleep(1)
log("end gap_nhoi (SL da dat van nam tren server)")
mt5.shutdown()

