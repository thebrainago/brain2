# -*- coding: utf-8 -*-
r"""real_hedge1.py - hedge SELL co dieu kien cho tai khoan REAL __REDACTED_ACCOUNT__ (XAUUSDc). Rule-based, khong token, khong Telegram.
Anh duyet 04/12/2026 14:53 (t494): chi SELL hedge 0.01, khong SL/TP, khong tu dong dong bat ky lenh nao.
Dung: tao file C:\GrokWork\real_dca\STOP_HEDGE.  --dry: chi in quyet dinh, khong dat lenh."""
import MetaTrader5 as mt5, time, datetime, os, sys, json, ctypes
BASE = r"C:\GrokWork\real_dca"; LOG = BASE + r"\hedge_log.txt"; STOP = BASE + r"\STOP_HEDGE"; LOCK = BASE + r"\hedge.lock"
SYM = "XAUUSDc"; LOT = 0.01; MAX_HEDGE = 0.04; MAX_ENTRIES = 4; MAGIC = 20261204; COMMENT = "hedge_sell"
END = datetime.datetime(2026, 12, 5, 4, 30); GAP_S = 30 * 60
ZONES = [(3646.0, 3653.0), (3665.0, 3680.0), (3688.0, 3698.0)]       # khang cu CFD
SUPPORTS = [3632.8, 3637.0, 3587.0, 3570.0]; SUP_BUF = 8.0
REJ_BELOW = 8.0                                                      # 'vua bi tu choi': bid duoi day vung toi da 8 diem
MIN_MARGIN_LVL = 3000.0; MIN_EQUITY = 1500.0; FLOW_MAX_S = 120; HEDGE_BUY_RATIO = 1.0 / 3.0
AV2 = r"C:\GrokWork\alerts_v2\state"; WATCH = r"C:\GrokWork\watch"; ENGINE = r"C:\GrokWork\engine_state.json"
FALLBACK = r"C:\GrokWork\common\fallback_state.json"; RITH = r"C:\GrokWork\watch\rithmic_watch_status.json"
DRY = "--dry" in sys.argv
_last_log = {}

def log(m, key=None, every=0):
    t = time.time()
    if key and every and t - _last_log.get(key, 0) < every: return
    if key: _last_log[key] = t
    s = datetime.datetime.now().strftime("%m-%d %H:%M:%S ") + m
    print(s)
    if not DRY:
        try: open(LOG, "a", encoding="utf-8").write(s + "\n")
        except Exception: pass

def jl(p):
    try:
        with open(p, encoding="utf-8-sig") as f: return json.load(f)
    except Exception: return None

def age_s(ts):
    try: return (datetime.datetime.now() - datetime.datetime.strptime(str(ts)[:19], "%Y-%m-%d %H:%M:%S")).total_seconds()
    except Exception: return 1e9

def below_normal():
    try:
        k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    except Exception: pass

def bias_checks():
    """-> (ok, ly_do). Can: av2 held SHORT (da xac nhan) + watchdog held SHORT + engine confluence short > long."""
    sm = jl(AV2 + r"\sm_XAU.json") or {}; bx = jl(AV2 + r"\bias_XAU.json") or {}
    if str(sm.get("held")).upper() != "SHORT": return False, "av2 chua xac nhan SHORT (held=%s raw=%s)" % (sm.get("held"), sm.get("last_raw"))
    if str(bx.get("held")).upper() != "SHORT" or not bx.get("fresh") or age_s(bx.get("ts")) > 180: return False, "bias_XAU av2 khong SHORT/khong fresh"
    wb = jl(WATCH + r"\bias.json") or {}
    if str(wb.get("held")).upper() != "SHORT" or age_s(wb.get("ts")) > 180: return False, "watchdog khong SHORT (held=%s)" % wb.get("held")
    en = jl(ENGINE) or {}; cf = en.get("confluence") or {}
    sc_s = float((cf.get("short") or {}).get("score") or 0); sc_l = float((cf.get("long") or {}).get("score") or 0)
    if not sc_s > sc_l: return False, "engine khong nghieng SHORT (short %s vs long %s)" % (sc_s, sc_l)
    return True, "ok"

def flow_checks():
    r = jl(RITH) or {}; fa = (r.get("flow_age_s") or {}).get("GC")
    if fa is None or age_s(r.get("t")) > 180 or float(fa) > FLOW_MAX_S: return False, "flow GC khong tuoi (age=%s)" % fa
    en = jl(ENGINE) or {}
    if age_s(en.get("updated_local")) > FLOW_MAX_S or float(en.get("data_age_sec") or 1e9) > FLOW_MAX_S: return False, "engine_state cu"
    fb = jl(FALLBACK) or {}
    for k, v in fb.items():
        if k.upper() in ("XAU", "GC", "XAUUSD") and isinstance(v, dict) and v.get("on"): return False, "che do du phong dang BAT (%s)" % k
    return True, "ok"

def zone_checks(bid):
    for s in SUPPORTS:
        if abs(bid - s) <= SUP_BUF or (s < bid <= s + SUP_BUF): return False, "bid %.1f trong %.0f diem cua ho tro %.1f" % (bid, SUP_BUF, s)
    r5 = mt5.copy_rates_from_pos(SYM, mt5.TIMEFRAME_M5, 1, 3)
    if r5 is None or len(r5) < 3: return False, "khong co nen M5"
    c = r5[-1]; o_, cl, hi = float(c["open"]), float(c["close"]), float(c["high"])
    if not cl < o_: return False, "nen M5 vua dong khong giam (o %.1f c %.1f)" % (o_, cl)
    hmax = max(float(x["high"]) for x in r5)
    for lo, hi_z in ZONES:
        inside = lo <= bid <= hi_z
        rejected = hmax >= lo and lo - REJ_BELOW <= bid < lo
        if (inside or rejected) and cl < hi_z:
            return True, "bid %.1f %s vung %.0f-%.0f, M5 giam (o %.1f c %.1f)" % (bid, "trong" if inside else "vua bi tu choi o", lo, hi_z, o_, cl)
    return False, "bid %.1f ngoai vung khang cu %s" % (bid, ZONES)

def account_checks(a):
    if a.equity < MIN_EQUITY: return False, "equity %.0f < %.0f" % (a.equity, MIN_EQUITY)
    if a.margin > 0 and a.margin_level < MIN_MARGIN_LVL: return False, "margin level %.0f%% < %.0f%%" % (a.margin_level, MIN_MARGIN_LVL)
    return True, "ok"

def limits(now_ts):
    ps = mt5.positions_get(symbol=SYM) or []
    buy = round(sum(p.volume for p in ps if p.type == 0), 2)
    sell_all = round(sum(p.volume for p in ps if p.type == 1), 2)
    hedge_open = round(sum(p.volume for p in ps if p.type == 1 and p.magic == MAGIC), 2)
    d0 = datetime.datetime.now() - datetime.timedelta(hours=36)
    deals = mt5.history_deals_get(d0, datetime.datetime.now() + datetime.timedelta(days=1)) or []
    ent = [d for d in deals if d.magic == MAGIC and d.entry == 0 and d.type == 1]
    last = max([d.time for d in ent] + [p.time for p in ps if p.magic == MAGIC] + [0])
    return buy, sell_all, hedge_open, len(ent), last

def decide(a):
    """-> (entrar?, ly_do). Moi dieu kien deu phai dung."""
    buy, sell_all, hedge_open, n_ent, last = limits(time.time())
    if hedge_open + LOT > MAX_HEDGE + 1e-9: return False, "cap hedge %.2f+%.2f > %.2f" % (hedge_open, LOT, MAX_HEDGE), True
    if n_ent >= MAX_ENTRIES: return False, "da vao %d lenh hedge (cap %d)" % (n_ent, MAX_ENTRIES), True
    if sell_all + LOT > buy * HEDGE_BUY_RATIO + 1e-9: return False, "sell %.2f+%.2f > 1/3 buy %.2f" % (sell_all, LOT, buy), False
    if last and time.time() - last < GAP_S: return False, "chua du 30 phut tu lenh hedge truoc (%d phut)" % ((time.time() - last) / 60), False
    for fn, arg in ((account_checks, a), (bias_checks, None), (flow_checks, None)):
        ok, why = fn(arg) if arg is not None else fn()
        if not ok: return False, why, False
    tk = mt5.symbol_info_tick(SYM)
    if tk is None: return False, "khong co tick", False
    ok, why = zone_checks(tk.bid)
    if not ok: return False, why, False
    return True, why, False

def sell(why):
    t = mt5.symbol_info_tick(SYM)
    for f in (mt5.ORDER_FILLING_IOC, mt5.ORDER_FILLING_FOK, mt5.ORDER_FILLING_RETURN):
        r = mt5.order_send({"action": mt5.TRADE_ACTION_DEAL, "symbol": SYM, "volume": LOT, "type": mt5.ORDER_TYPE_SELL, "price": t.bid,
                            "sl": 0.0, "tp": 0.0, "deviation": 30, "magic": MAGIC, "comment": COMMENT, "type_time": mt5.ORDER_TIME_GTC, "type_filling": f})
        if r and r.retcode == 10009:
            log("SELL OK hedge 0.01 @ %s ticket %s | %s" % (t.bid, r.order, why)); return True
        log("try fill %s -> %s %s" % (f, getattr(r, "retcode", None), getattr(r, "comment", None)))
    return False

def main():
    below_normal()
    if not DRY:
        import msvcrt
        lf = open(LOCK, "a+")
        try: msvcrt.locking(lf.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError: print("da co real_hedge1 khac"); return
    if not mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"): log("init fail"); return
    if mt5.account_info().login != __REDACTED_ACCOUNT__: log("sai tai khoan"); return
    if DRY:
        a = mt5.account_info(); ok, why, final = decide(a)
        print("DRY: se %s | %s" % ("SELL 0.01" if ok else "KHONG vao", why))
        b, s, h, n, l = limits(time.time()); print("buy %.2f sell_all %.2f hedge_open %.2f entries %d | equity %.0f margin_lvl %.0f%%" % (b, s, h, n, a.equity, a.margin_level))
        for nm, fn in (("bias", bias_checks), ("flow", flow_checks), ("account", lambda: account_checks(a))): print("  %s: %s" % (nm, fn()))
        tk = mt5.symbol_info_tick(SYM); print("  zone: %s" % (zone_checks(tk.bid),)); mt5.shutdown(); return
    log("start hedge1 cap %.2f/%d lenh, ratio 1/3 buy, margin>=%.0f%%, equity>=%.0f, END %s" % (MAX_HEDGE, MAX_ENTRIES, MIN_MARGIN_LVL, MIN_EQUITY, END))
    while datetime.datetime.now() < END and not os.path.exists(STOP):
        try:
            a = mt5.account_info()
            if a is None or a.login != __REDACTED_ACCOUNT__: time.sleep(30); continue
            ok, why, final = decide(a)
            if ok:
                if sell(why): time.sleep(60)
            else:
                if final: log("dung: " + why); break
                log("cho: " + why, key=why[:18], every=900)
        except Exception as e: log("err " + str(e)[:200], key="err", every=300)
        time.sleep(15)
    log("end"); mt5.shutdown()

if __name__ == "__main__":
    main()