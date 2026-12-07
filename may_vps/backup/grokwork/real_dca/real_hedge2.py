# -*- coding: utf-8 -*-
r"""real_hedge2.py - quan ly SHORT hedge cho tai khoan REAL __REDACTED_ACCOUNT__ (XAUUSDc). Rule-based, khong token, khong Telegram.
Anh duyet 04/12/2026 15:05 (t495). Chi mo SELL 0.01-0.03 va chi sua SL cua lenh SELL magic 20261204. KHONG dong/sua lenh BUY.
Dung: tao file C:\GrokWork\real_dca\STOP_HEDGE2.   --dry: in quyet dinh hien tai.   --sim <YYYY-MM-DD HH:MM local> [h1_lvl m15_lvl]: replay nen."""
import MetaTrader5 as mt5, time, datetime as dt, os, sys, json, ctypes
BASE = r"C:\GrokWork\real_dca"; LOG = BASE + r"\hedge_log.txt"; STOP = BASE + r"\STOP_HEDGE2"; LOCK = BASE + r"\hedge2.lock"
STATE = BASE + r"\hedge2_state.json"
SYM = "XAUUSDc"; MAGIC = 20261204; COMMENT = "hedge_sell"; LOGIN = __REDACTED_ACCOUNT__
END = dt.datetime(2026, 12, 6, 4, 30)
LADDER = [0.01, 0.02, 0.02, 0.03]                                    # lot theo so lenh short dang mo; >=3 -> 0.03
ZONES = [(3646.0, 3653.0), (3665.0, 3680.0), (3688.0, 3698.0)]       # khang cu CFD
SUPPORTS = [3632.8, 3637.0, 3587.0, 3570.0]; SUP_ABOVE = 4.0
BRK_H1 = 3632.0; BRK_M15 = 3630.0
ADD_STEP = 12.0; BOUNCE = 10.0; ADD_GAP_S = 10 * 60
TRAIL_ARM = 12.0; TRAIL_W = 14.0; TRAIL_TIGHT_AT = 40.0; TRAIL_W2 = 12.0
REV_UP = 30.0
MIN_MARGIN_LVL = 2000.0; MIN_EQUITY = 1500.0; FLOW_MAX_S = 120
AV2 = r"C:\GrokWork\alerts_v2\state"; WATCH = r"C:\GrokWork\watch"; ENGINE = r"C:\GrokWork\engine_state.json"
FALLBACK = r"C:\GrokWork\common\fallback_state.json"; RITH = r"C:\GrokWork\watch\rithmic_watch_status.json"
MODE = "sim" if "--sim" in sys.argv else ("dry" if "--dry" in sys.argv else "live")
_ll = {}

def log(m, key=None, every=0):
    t = time.time()
    if key and every and t - _ll.get(key, 0) < every: return
    if key: _ll[key] = t
    s = dt.datetime.now().strftime("%m-%d %H:%M:%S ") + m
    print(s)
    if MODE == "live":
        try: open(LOG, "a", encoding="utf-8").write(s + "\n")
        except Exception: pass

def jl(p, d=None):
    try:
        with open(p, encoding="utf-8-sig") as f: return json.load(f)
    except Exception: return d

def jsave(p, o):
    try:
        tmp = p + ".tmp"; open(tmp, "w", encoding="utf-8").write(json.dumps(o)); os.replace(tmp, p)
    except Exception: pass

def age_s(ts):
    try: return (dt.datetime.now() - dt.datetime.strptime(str(ts)[:19], "%Y-%m-%d %H:%M:%S")).total_seconds()
    except Exception: return 1e9

def below_normal():
    try:
        k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    except Exception: pass

# ------------------------------------------------------------------ quy tac thuan (dung chung live + sim)
def ladder(n_open): return LADDER[min(n_open, len(LADDER) - 1)]

def breakdown(h1_close, m15_c2):
    """H1 vua dong < 3632 hoac 2 nen M15 vua dong lien tiep < 3630."""
    if h1_close is not None and h1_close < BRK_H1: return True, "H1 dong %.1f < %.0f" % (h1_close, BRK_H1)
    if m15_c2 and len(m15_c2) == 2 and all(c < BRK_M15 for c in m15_c2): return True, "2 M15 dong %.1f/%.1f < %.0f" % (m15_c2[0], m15_c2[1], BRK_M15)
    return False, "chua pha day"

BRK_NEAR = 2.0
def breakdown_entry_ok(bid, last_camp_low):
    if bid > BRK_H1 + BRK_NEAR: return False, "bid %.1f da hoi tren muc pha %.0f+%.0f" % (bid, BRK_H1, BRK_NEAR)
    if last_camp_low is not None and bid >= last_camp_low: return False, "bid %.1f chua thung day dot truoc %.1f" % (bid, last_camp_low)
    return True, "ok"

def near_support(bid):
    for s in SUPPORTS:
        if s <= bid <= s + SUP_ABOVE: return s
    return None

def zone_reject(bid, m5_3):
    """m5_3: 3 nen M5 da dong [(o,h,l,c)]. Bid trong vung hoac vua bi tu choi (<=8 diem duoi day vung), nen cuoi giam & duoi dinh vung."""
    if not m5_3: return False, "khong co M5"
    o, h, l, c = m5_3[-1]
    if not c < o: return False, "M5 vua dong khong giam"
    hmax = max(x[1] for x in m5_3)
    for lo, hi in ZONES:
        if (lo <= bid <= hi or (hmax >= lo and lo - 8 <= bid < lo)) and c < hi:
            return True, "tu choi vung %.0f-%.0f (bid %.1f, M5 o %.1f c %.1f)" % (lo, hi, bid, o, c)
    return False, "ngoai vung khang cu"

def add_signal(bid, last_px, low_since, bounce_hi, m5_last):
    if bid <= last_px - ADD_STEP and bid <= low_since + 0.5:
        return True, "day moi %.1f thap hon lenh truoc %.1f >= %.0f diem" % (bid, last_px, ADD_STEP)
    if False and bounce_hi - low_since >= BOUNCE and m5_last and m5_last[3] < m5_last[0] and m5_last[3] < bounce_hi - 2 and bid < bounce_hi - 2:
        near = abs(bounce_hi - last_px) <= 3 or any(lo - 3 <= bounce_hi <= hi + 3 for lo, hi in ZONES)
        if near: return True, "hoi %.1f diem len %.1f bi tu choi duoi khang cu" % (bounce_hi - low_since, bounce_hi)
    return False, "chua co diem them"

def trail_sl(entry, lowest, cur_sl):
    gain = entry - lowest
    if gain < TRAIL_ARM: return None
    sl = round(lowest + (TRAIL_W2 if gain >= TRAIL_TIGHT_AT else TRAIL_W), 2)
    if cur_sl and sl >= cur_sl - 0.05: return None     # chi ha xuong
    return sl

def reversal(bid, avg_entry, h1_last):
    """bid >= TB short + 30 VA H1 vua dong tang tren khang cu gan nhat (dinh vung dau tien >= TB short)."""
    if h1_last is None or bid < avg_entry + REV_UP: return False
    o, h, l, c = h1_last
    highs = sorted(hi for lo, hi in ZONES if hi >= avg_entry)
    res = highs[0] if highs else avg_entry + REV_UP
    return c > o and c > res

def lot_fit(lot, short_all, buy):
    room = round(buy - short_all, 2)
    lot = min(lot, room)
    return round(lot, 2) if lot >= 0.01 - 1e-9 else 0.0

# ------------------------------------------------------------------ du lieu live
def bias_short_confirmed():
    sm = jl(AV2 + r"\sm_XAU.json", {}) or {}; bx = jl(AV2 + r"\bias_XAU.json", {}) or {}
    if str(sm.get("held")).upper() != "SHORT": return False, "av2 chua xac nhan SHORT (held=%s raw=%s)" % (sm.get("held"), sm.get("last_raw"))
    if str(bx.get("held")).upper() != "SHORT" or not bx.get("fresh") or age_s(bx.get("ts")) > 180: return False, "bias_XAU khong SHORT/fresh"
    wb = jl(WATCH + r"\bias.json", {}) or {}
    if str(wb.get("held")).upper() != "SHORT" or age_s(wb.get("ts")) > 180: return False, "watchdog khong SHORT"
    return True, "av2+watchdog SHORT"

def av2_long_since():
    sm = jl(AV2 + r"\sm_XAU.json", {}) or {}
    if str(sm.get("held")).upper() == "LONG":
        try: return float(sm.get("since"))
        except Exception: return None
    return None

def flow_ok():
    r = jl(RITH, {}) or {}; fa = (r.get("flow_age_s") or {}).get("GC")
    if fa is None or age_s(r.get("t")) > 180 or float(fa) > FLOW_MAX_S: return False, "flow GC khong tuoi (%s)" % fa
    en = jl(ENGINE, {}) or {}
    if age_s(en.get("updated_local")) > FLOW_MAX_S: return False, "engine_state cu"
    for k, v in (jl(FALLBACK, {}) or {}).items():
        if k.upper() in ("XAU", "GC", "XAUUSD") and isinstance(v, dict) and v.get("on"): return False, "du phong dang bat"
    return True, "flow ok"

def bars(tf, n):
    r = mt5.copy_rates_from_pos(SYM, tf, 1, n)   # chi nen da dong
    return [(float(x["open"]), float(x["high"]), float(x["low"]), float(x["close"]), int(x["time"])) for x in r] if r is not None else []

def ema(vals, n):
    k = 2.0 / (n + 1); e = vals[0]
    for v in vals[1:]: e = v * k + e * (1 - k)
    return e

def bottom_check(h1, since_long):
    """H1 nhan chim tang hoac dong tren EMA20 sau day thap hon, va av2 LONG xac nhan sau day do."""
    if len(h1) < 26 or since_long is None: return None
    prev, last = h1[-2], h1[-1]
    recent_low = min(x[2] for x in h1[-3:]); older_low = min(x[2] for x in h1[-24:-3])
    if not recent_low < older_low: return None
    low_bar_t = [x[4] for x in h1[-3:] if x[2] == recent_low][0]
    if since_long < low_bar_t: return None
    engulf = last[3] > last[0] and prev[3] < prev[0] and last[3] >= prev[0] and last[0] <= prev[3]
    above = last[3] > ema([x[3] for x in h1[-60:]] if len(h1) >= 60 else [x[3] for x in h1], 20)
    if engulf or above: return "H1 %s sau day %.1f, av2 LONG" % ("nhan chim tang" if engulf else "dong tren EMA20", recent_low)
    return None

def send_sell(lot, why):
    assert 0.01 - 1e-9 <= lot <= 0.03 + 1e-9
    t = mt5.symbol_info_tick(SYM)
    for f in (mt5.ORDER_FILLING_IOC, mt5.ORDER_FILLING_FOK, mt5.ORDER_FILLING_RETURN):
        r = mt5.order_send({"action": mt5.TRADE_ACTION_DEAL, "symbol": SYM, "volume": float(lot), "type": mt5.ORDER_TYPE_SELL, "price": t.bid,
                            "sl": 0.0, "tp": 0.0, "deviation": 30, "magic": MAGIC, "comment": COMMENT, "type_time": mt5.ORDER_TIME_GTC, "type_filling": f})
        if r and r.retcode == 10009:
            log("SELL OK hedge %.2f @ %s ticket %s | %s" % (lot, t.bid, r.order, why)); return t.bid
        log("try fill %s -> %s %s" % (f, getattr(r, "retcode", None), getattr(r, "comment", None)))
    return None

def set_sl(p, sl, why):
    if p.type != 1 or p.magic != MAGIC: return False      # chi lenh SELL cua script
    r = mt5.order_send({"action": mt5.TRADE_ACTION_SLTP, "symbol": SYM, "position": int(p.ticket), "sl": float(sl), "tp": float(p.tp or 0.0), "magic": MAGIC})
    ok = r is not None and r.retcode == 10009
    log("SL trail ticket %s -> %.2f %s | %s" % (p.ticket, sl, "OK" if ok else "LOI %s %s" % (getattr(r, "retcode", None), getattr(r, "comment", None)), why))
    return ok

# ------------------------------------------------------------------ vong live
def step(st, dry=False):
    a = mt5.account_info()
    if a is None or a.login != LOGIN: return "khong doc duoc tai khoan"
    tk = mt5.symbol_info_tick(SYM); bid, ask = tk.bid, tk.ask
    ps = mt5.positions_get(symbol=SYM) or []
    buy = round(sum(p.volume for p in ps if p.type == 0), 2); short_all = round(sum(p.volume for p in ps if p.type == 1), 2)
    mine = [p for p in ps if p.type == 1 and p.magic == MAGIC]
    lows = st.setdefault("low", {})
    for k in list(lows):
        if int(k) not in [p.ticket for p in mine]: lows.pop(k)
    notes = []
    # 1) trailing tung lenh
    for p in mine:
        k = str(p.ticket); lows[k] = min(lows.get(k, p.price_open), bid)
        sl = trail_sl(p.price_open, lows[k], p.sl)
        if sl is not None and sl > ask + 0.3:
            notes.append("trail %s -> %.2f" % (p.ticket, sl))
            if not dry: set_sl(p, sl, "low %.2f entry %.2f" % (lows[k], p.price_open))
    if mine: st["camp_low"] = min(st.get("camp_low") or bid, bid)
    elif st.get("camp_low"):
        st["last_camp_low"] = st.pop("camp_low"); st["last_camp_t"] = time.time()
    if st.get("last_camp_t") and time.time() - st["last_camp_t"] > 12 * 3600: st.pop("last_camp_low", None); st.pop("last_camp_t", None)
    if not mine: st["rev"] = False
    # 2) dao chieu -> SL ve gan gia cho moi short
    if mine:
        vol = sum(p.volume for p in mine); avg = sum(p.volume * p.price_open for p in mine) / vol
        h1 = bars(mt5.TIMEFRAME_H1, 2)
        if reversal(bid, avg, h1[-1][:4] if h1 else None):
            st["rev"] = True
            for p in mine:
                sl = round(max(p.price_open + 2.0, ask + 3.0), 2)
                if not p.sl or sl < p.sl - 0.05:
                    notes.append("dao chieu SL %s -> %.2f" % (p.ticket, sl))
                    if not dry: set_sl(p, sl, "dao chieu: bid %.1f >= TB short %.1f + 30, H1 tang" % (bid, avg))
    # 3) day / bottom signal (chi log)
    h1b = bars(mt5.TIMEFRAME_H1, 80)
    if h1b and st.get("bottom_bar") != h1b[-1][4]:
        b = bottom_check(h1b, av2_long_since())
        if b:
            st["bottom_bar"] = h1b[-1][4]; notes.append("BOTTOM_SIGNAL? " + b)
            if not dry: log("BOTTOM_SIGNAL? %s | bid %.1f (chi bao, khong dat lenh buy)" % (b, bid))
    # 4) vao / them short
    if a.equity < MIN_EQUITY: return "; ".join(notes + ["cho: equity %.0f < %.0f" % (a.equity, MIN_EQUITY)])
    if a.margin > 0 and a.margin_level < MIN_MARGIN_LVL: return "; ".join(notes + ["cho: margin level %.0f%% < %.0f%%" % (a.margin_level, MIN_MARGIN_LVL)])
    if st.get("rev"): return "; ".join(notes + ["cho: dang o che do dao chieu, khong them short"])
    fok, fwhy = flow_ok()
    if not fok: return "; ".join(notes + ["cho: " + fwhy])
    lot = lot_fit(ladder(len(mine)), short_all, buy)
    if lot <= 0: return "; ".join(notes + ["cho: tong short %.2f da bang tong buy %.2f" % (short_all, buy)])
    m5 = bars(mt5.TIMEFRAME_M5, 3); m15 = bars(mt5.TIMEFRAME_M15, 2); h1 = bars(mt5.TIMEFRAME_H1, 1)
    news_brk = False
    if not mine:
        bk, bwhy = breakdown(h1[-1][3] if h1 else None, [x[3] for x in m15])
        import datetime as _dt
        _n = _dt.datetime.now(); _hm = _n.hour * 60 + _n.minute
        if not bk and 20 * 60 + 28 <= _hm <= 22 * 60 + 30 and m5 and m5[-1][3] < 3629.0 and (m5[-1][1] - m5[-1][2]) >= 5.0:
            bk, bwhy = True, "TIN 20:30 M5 dong %.1f < 3629, bien do %.1f" % (m5[-1][3], m5[-1][1] - m5[-1][2]); news_brk = True
        go, why = (True, "pha day: " + bwhy) if bk else (False, bwhy)
        if bk:
            eo, ew = breakdown_entry_ok(bid, st.get("last_camp_low"))
            if not eo: bk = False; bwhy = bwhy + " nhung " + ew
        if not bk:
            s = near_support(bid)
            if s is not None: return "; ".join(notes + ["cho: bid %.1f trong %.0f diem tren ho tro %.1f" % (bid, SUP_ABOVE, s)])
            return "; ".join(notes + ["cho: chi sell khi pha day (Anh 04/12 18:56) - " + bwhy])
            bo, bw = bias_short_confirmed()
            if not bo: return "; ".join(notes + ["cho: " + bw + " / " + bwhy])
            zo, zw = zone_reject(bid, [x[:4] for x in m5])
            if not zo: return "; ".join(notes + ["cho: bias SHORT nhung " + zw])
            go, why = True, bw + ", " + zw
    else:
        last = max(mine, key=lambda p: p.time)
        if time.time() - st.get("last_t", 0) < ADD_GAP_S:
            return "; ".join(notes + ["cho: chua du 10 phut tu lenh truoc"])
        if st.get("last_ticket") != last.ticket:
            st.update(last_ticket=last.ticket, last_px=last.price_open, low_since=min(bid, last.price_open), bounce_hi=bid)
        if bid < st["low_since"]: st["low_since"] = bid; st["bounce_hi"] = bid
        else: st["bounce_hi"] = max(st["bounce_hi"], bid)
        go, why = add_signal(bid, st["last_px"], st["low_since"], st["bounce_hi"], m5[-1][:4] if m5 else None)
        if not go: return "; ".join(notes + ["cho them: " + why + " (lenh truoc %.1f, day %.1f, hoi %.1f)" % (st["last_px"], st["low_since"], st["bounce_hi"])])
    if dry: return "; ".join(notes + ["SE SELL %.2f @ %.2f | %s" % (lot, bid, why)])
    if news_brk and not mine: lot = max(lot, lot_fit(0.02, short_all, buy))
    px = send_sell(lot, why + " | short %.2f->%.2f / buy %.2f" % (short_all, short_all + lot, buy))
    if px:
        st["last_t"] = time.time(); st["last_ticket"] = None
    return "; ".join(notes + ["vao %.2f" % lot if px else "dat lenh loi"])

def live():
    below_normal()
    import msvcrt
    lf = open(LOCK, "a+")
    try: msvcrt.locking(lf.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError: print("da co real_hedge2 khac"); return
    if not mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"): log("init fail"); return
    if mt5.account_info().login != LOGIN: log("sai tai khoan"); return
    st = jl(STATE, {}) or {}
    log("start hedge2: lot %s, tong short <= tong buy, them sau day moi -%.0f hoac hoi %.0f bi tu choi (>=10p), trail %.0f/%.0f (tu %.0f diem, chat %.0f tu %.0f), margin>=%.0f%%, equity>=%.0f, END %s"
        % (LADDER, ADD_STEP, BOUNCE, TRAIL_W, TRAIL_W2, TRAIL_ARM, TRAIL_W2, TRAIL_TIGHT_AT, MIN_MARGIN_LVL, MIN_EQUITY, END))
    while dt.datetime.now() < END and not os.path.exists(STOP):
        try:
            msg = step(st); jsave(STATE, st)
            if msg.startswith("cho"): log(msg, key=msg[:22], every=900)
        except Exception as e: log("err " + repr(e)[:200], key="err", every=300)
        time.sleep(10)
    log("end hedge2"); mt5.shutdown()

# ------------------------------------------------------------------ sim tren nen M5
def sim(start_local, h1_lvl=None, m15_lvl=None, buy_vol=0.12, end_local=None):
    global BRK_H1, BRK_M15
    if h1_lvl: BRK_H1 = h1_lvl
    if m15_lvl: BRK_M15 = m15_lvl
    mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
    U = dt.timezone.utc
    t0 = start_local - dt.timedelta(hours=7); t1 = (end_local - dt.timedelta(hours=7)) if end_local else dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    r = mt5.copy_rates_range(SYM, mt5.TIMEFRAME_M5, t0.replace(tzinfo=U) - dt.timedelta(hours=3), t1.replace(tzinfo=U))
    mt5.shutdown()
    B = [(int(x["time"]), float(x["open"]), float(x["high"]), float(x["low"]), float(x["close"])) for x in r]
    L = lambda t: (dt.datetime.fromtimestamp(t, U) + dt.timedelta(hours=7)).strftime("%d/%m %H:%M")
    def agg(upto_end, sec):
        g = {}
        for t, o, h, l, c in B:
            if t + 300 > upto_end: break
            k = t // sec * sec
            if k + sec > upto_end: continue
            if k not in g: g[k] = [o, h, l, c]
            else: g[k][1] = max(g[k][1], h); g[k][2] = min(g[k][2], l); g[k][3] = c
        return [(v[0], v[1], v[2], v[3], k) for k, v in sorted(g.items())]
    shorts = []; closed = []; st = {}; rev = False; last_t = -1e18; camp_low = None; last_camp_low = None
    print("SIM tu %s, pha day H1<%.1f / 2xM15<%.1f, buy %.2f; (a) bias khong tai hien -> chi dung (b)" % (L(int(t0.replace(tzinfo=U).timestamp())), BRK_H1, BRK_M15, buy_vol))
    for i, (t, o, h, l, c) in enumerate(B):
        if t < t0.replace(tzinfo=U).timestamp(): continue
        end = t + 300
        for s in list(shorts):                       # bi quan: xet dinh truoc
            if s["sl"] and h >= s["sl"]:
                pnl = (s["e"] - s["sl"]) * s["lot"] * 100; closed.append((s, s["sl"], pnl, L(t))); shorts.remove(s)
                print("  %s SL %.2f dong %.2f lot vao %.1f -> %+.0f USC" % (L(t), s["sl"], s["lot"], s["e"], pnl))
        for s in shorts:
            s["low"] = min(s["low"], l); ns = trail_sl(s["e"], s["low"], s["sl"])
            if ns is not None and ns > c + 0.5: s["sl"] = ns
        if shorts: camp_low = min(camp_low or l, l)
        elif camp_low is not None: last_camp_low, camp_low = camp_low, None
        if not shorts: rev = False
        h1c = agg(end, 3600); m15c = agg(end, 900); m5c = [(x[1], x[2], x[3], x[4]) for x in B[max(0, i - 2):i + 1]]
        if shorts:
            vol = sum(s["lot"] for s in shorts); avg = sum(s["lot"] * s["e"] for s in shorts) / vol
            if reversal(c, avg, h1c[-1][:4] if h1c else None) and not rev:
                rev = True
                for s in shorts:
                    s["sl"] = max(s["e"] + 2, c + 3) if not s["sl"] else min(s["sl"], max(s["e"] + 2, c + 3))
                print("  %s DAO CHIEU -> SL moi short ~%.1f" % (L(t), c + 3))
        if rev: continue
        short_all = round(sum(s["lot"] for s in shorts), 2)
        lot = lot_fit(ladder(len(shorts)), short_all, buy_vol)
        if lot <= 0: continue
        if not shorts:
            bk, why = breakdown(h1c[-1][3] if h1c else None, [x[3] for x in m15c[-2:]])
            if not bk: continue
            if not breakdown_entry_ok(c, last_camp_low)[0]: continue
            st = {}
        else:
            if end - last_t < ADD_GAP_S: continue
            last = shorts[-1]
            if st.get("tk") != id(last): st = dict(tk=id(last), px=last["e"], lo=min(l, last["e"]), bh=c)
            if l < st["lo"]: st["lo"] = l; st["bh"] = c
            else: st["bh"] = max(st["bh"], h)
            ok, why = add_signal(c, st["px"], st["lo"], st["bh"], m5c[-1])
            if not ok: continue
        s = dict(e=c, lot=lot, low=c, sl=0.0, t=L(t)); shorts.append(s); last_t = end
        print("  %s SELL %.2f @ %.1f | %s (tong short %.2f)" % (L(end - 300 + 300), lot, c, why, short_all + lot))
    last_c = B[-1][4] if B else 0
    fl = sum((s["e"] - last_c) * s["lot"] * 100 for s in shorts)
    print("KET QUA: %d lenh, da dong %d (%+.0f USC), con mo %d (tha noi %+.0f USC @ %.1f), tong %+.0f USC" %
          (len(closed) + len(shorts), len(closed), sum(x[2] for x in closed), len(shorts), fl, last_c, sum(x[2] for x in closed) + fl))

if __name__ == "__main__":
    if MODE == "sim":
        i = sys.argv.index("--sim"); s = dt.datetime.strptime(sys.argv[i + 1] + " " + sys.argv[i + 2], "%Y-%m-%d %H:%M")
        rest = [float(x) for x in sys.argv[i + 3:i + 5]] if len(sys.argv) > i + 4 else [None, None]
        e = None
        if "--end" in sys.argv: j = sys.argv.index("--end"); e = dt.datetime.strptime(sys.argv[j + 1] + " " + sys.argv[j + 2], "%Y-%m-%d %H:%M")
        sim(s, rest[0], rest[1], end_local=e)
    elif MODE == "dry":
        mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
        a = mt5.account_info(); assert a.login == LOGIN
        ps = mt5.positions_get(symbol=SYM) or []
        print("TK: bal %.1f eq %.1f margin lvl %.0f%% | buy %.2f short %.2f (hedge %d lenh) | bid %.2f" % (a.balance, a.equity, a.margin_level,
              sum(p.volume for p in ps if p.type == 0), sum(p.volume for p in ps if p.type == 1), len([p for p in ps if p.magic == MAGIC]), mt5.symbol_info_tick(SYM).bid))
        print("DRY:", step(jl(STATE, {}) or {}, dry=True)); print("bias:", bias_short_confirmed(), "flow:", flow_ok())
        mt5.shutdown()
    else:
        live()