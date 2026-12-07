# real_trend.py - trailing SL cho lenh MUA dang lai + mua duoi (chase) khi trend tang. Anh duyet 04/12 20:32.
import MetaTrader5 as mt5, time, os, json, datetime as dt
SYM = "XAUUSDc"; LOGIN = __REDACTED_ACCOUNT__; MAGIC = 20261205
EXE = r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"
D = r"C:\GrokWork\real_dca"; LOG = D + r"\trend_log.txt"; STOPF = D + r"\STOP_TREND"
END = dt.datetime(2026, 12, 6, 4, 30)
LOT = 0.01; MAXTOTAL = 0.03; CHASE_MAX = 8; GAP_S = 15 * 60; STEP = 10.0
TRAIL_GAP = 14.0; LOCK_MIN = 5.0      # SL = dinh - 25, chi khi SL >= entry + 5
CHASE_ABOVE = 3700.0; CHASE_TOP = 3830.0
PB_LO = 3706.0; PB_HI = 3716.0; PB_MAX = 2
MIN_EQ = 2400.0; MIN_ML = 2000.0
st = {}
def log(m):
    open(LOG, "a", encoding="utf-8").write(dt.datetime.now().strftime("%m-%d %H:%M:%S ") + m + "\n")
mt5.initialize(path=EXE)
log("start trend: trail dinh-%.0f (khoa >= entry+%.0f), chase 0.01 x%d, tren %.0f, cach 15p, +%.0f/lenh, cap %.2f" % (TRAIL_GAP, LOCK_MIN, CHASE_MAX, CHASE_ABOVE, STEP, MAXTOTAL))
peak = {}
last_t = 0; last_px = None; n_chase = 0; lastlog = 0
while dt.datetime.now() < END and not os.path.exists(STOPF):
    try:
        a = mt5.account_info()
        if a is None or a.login != LOGIN: time.sleep(10); continue
        tk = mt5.symbol_info_tick(SYM); bid, ask = tk.bid, tk.ask
        ps = mt5.positions_get(symbol=SYM) or []
        buys = [p for p in ps if p.type == 0]
        for p in buys:
            k = p.ticket; peak[k] = max(peak.get(k, bid), bid)
            sl = round(peak[k] - TRAIL_GAP, 2)
            if sl >= p.price_open + LOCK_MIN and sl > (p.sl or 0) + 0.5 and sl < bid - 1:
                r = mt5.order_send({"action": mt5.TRADE_ACTION_SLTP, "position": p.ticket, "symbol": SYM, "sl": sl, "tp": p.tp})
                log("trail %s entry %.1f dinh %.1f SL %.2f rc=%s" % (p.ticket, p.price_open, peak[k], sl, r.retcode if r else None))
        tot = round(sum(p.volume for p in buys), 2)
        mine = [p for p in buys if p.magic == MAGIC]
        if mine: n_chase = len(mine); last_px = max(p.price_open for p in mine); last_t = max(last_t, max(p.time for p in mine))
        ok = a.equity >= MIN_EQ and (a.margin == 0 or a.margin_level >= MIN_ML) and tot + LOT <= MAXTOTAL + 1e-9 and n_chase < CHASE_MAX
        if ok and CHASE_ABOVE <= bid <= CHASE_TOP and time.time() - last_t >= GAP_S:
            r5 = mt5.copy_rates_from_pos(SYM, mt5.TIMEFRAME_M5, 1, 2)
            if r5 is not None and len(r5) == 2:
                c1, o1 = float(r5[-1]["close"]), float(r5[-1]["open"]); c0 = float(r5[-2]["close"])
                strong = c1 > CHASE_ABOVE and c1 > o1 and c1 >= c0 - 1
                nextok = last_px is None or bid >= last_px + STEP
                if strong and nextok:
                    r = mt5.order_send({"action": mt5.TRADE_ACTION_DEAL, "symbol": SYM, "volume": LOT, "type": mt5.ORDER_TYPE_BUY, "price": ask, "deviation": 30, "magic": MAGIC, "comment": "chase_buy", "type_time": mt5.ORDER_TIME_GTC, "type_filling": mt5.ORDER_FILLING_IOC})
                    log("CHASE BUY %.2f @%.2f rc=%s (M5 dong %.1f > %.0f, tong buy %.2f -> %.2f)" % (LOT, ask, r.retcode if r else None, c1, CHASE_ABOVE, tot, tot + LOT))
                    if r and r.retcode == 10009: last_t = time.time(); last_px = ask; n_chase += 1
        if ok and PB_LO <= bid <= PB_HI and time.time() - last_t >= GAP_S and st.get("pb_n", 0) < PB_MAX:
            r5 = mt5.copy_rates_from_pos(SYM, mt5.TIMEFRAME_M5, 1, 1)
            if r5 is not None and len(r5) == 1 and float(r5[-1]["close"]) > float(r5[-1]["open"]) and float(r5[-1]["low"]) >= PB_LO - 2:
                r = mt5.order_send({"action": mt5.TRADE_ACTION_DEAL, "symbol": SYM, "volume": LOT, "type": mt5.ORDER_TYPE_BUY, "price": ask, "deviation": 30, "magic": MAGIC, "comment": "pullback_buy", "type_time": mt5.ORDER_TIME_GTC, "type_filling": mt5.ORDER_FILLING_IOC})
                log("PULLBACK BUY %.2f @%.2f rc=%s (lui ve %.0f-%.0f, M5 tang giu day, tong buy %.2f)" % (LOT, ask, r.retcode if r else None, PB_LO, PB_HI, tot))
                if r and r.retcode == 10009: last_t = time.time(); st["pb_n"] = st.get("pb_n", 0) + 1
        if time.time() - lastlog > 900:
            lastlog = time.time(); log("cho: bid %.1f buy %.2f chase %d equity %.0f" % (bid, tot, n_chase, a.equity))
    except Exception as e:
        log("loi %s" % e)
    time.sleep(10)
log("end trend")




