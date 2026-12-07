# -*- coding: utf-8 -*-
"""fallback_mode.py (VPS 04/12/2026) - CHE DO DU PHONG khi feed Rithmic (GC/ES) mat.
Khi flow GC/ES cu hon 10 phut luc thi truong mo: bao cao sang / lenh "1" / ke hoach phien dung NEN MT5 (demo Exness, CHI DOC)
thay vi "KHONG CO du lieu". Tu thoat khi feed hoi (flow < 2 phut). Khong dat/sua/dong lenh, khong gui Telegram (chi tra ve chuoi).
Bat/tat: tao file C:\\GrokWork\\common\\FALLBACK_OFF = TAT han che do du phong (xoa file = bat lai). Mac dinh BAT.
Doc nen MT5 trong tien trinh con (python.exe, ~3 s, cache 45 s) de khong dung MetaTrader5 ben trong cac daemon dang chay.
Thu: python fallback_mode.py --dry [XAU|US500]   (ep che do du phong, in mau tin, khong gui gi)"""
import os, sys, json, time, re, subprocess, datetime as dt

COMMON = r"C:\GrokWork\common"
STATE_DIR = os.environ.get("FALLBACK_STATE_DIR", COMMON)
OFF_FLAG = os.path.join(COMMON, "FALLBACK_OFF")
LOG = os.path.join(STATE_DIR, "fallback_mode.log")
CACHE = os.path.join(STATE_DIR, "fallback_cache.json")
MODE_ST = os.path.join(STATE_DIR, "fallback_state.json")
SENT_ST = os.path.join(STATE_DIR, "fallback_sent.json")
QUOTES = r"C:\GrokWork\idx_alerts\mt5_quotes.json"
RW_STATUS = r"C:\GrokWork\watch\rithmic_watch_status.json"
BASIS_LOG = r"C:\GrokWork\idx_alerts\cfd_basis_log.jsonl"
PLAN = {"XAU": r"C:\GrokWork\watch\plan.json", "US500": r"C:\GrokWork\idx_alerts\watch\ES\plan.json"}
EXE = r"C:\Program Files\MetaTrader 5\terminal64.exe"      # terminal DEMO Exness (khong phai real)
DEMO_LOGIN = __REDACTED__
PY = r"C:\Program Files\Python312\python.exe"
SYM = {"XAU": "XAUUSDm", "US500": "US500m"}
FUT = {"XAU": "GC", "US500": "ES"}
NAME = {"XAU": "VÀNG", "US500": "SP500"}
SESS = {"asia": "phiên Á", "eu": "phiên Âu", "us": "phiên Mỹ"}
STALE_ON_S = 600      # flow cu hon 10 phut -> vao che do du phong
STALE_OFF_S = 120     # flow moi hon 2 phut -> thoat
CACHE_TTL = 45
DEDUP_S = 25 * 60
MINW = {"XAU": 1.0, "US500": 1.5}
ROUND = {"XAU": 50.0, "US500": 25.0}
WARN = "⚠️ Dữ liệu dự phòng · không có order flow, độ tin cậy thấp"

def now(): return dt.datetime.now()
def jload(p, d=None):
    try:
        with open(p, encoding="utf-8-sig") as f: return json.load(f)
    except Exception: return d
def jsave(p, o):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(o, f, ensure_ascii=False)
    for i in range(5):
        try: os.replace(tmp, p); return
        except PermissionError: time.sleep(0.1 * (i + 1))
def log(m):
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 300000: os.replace(LOG, LOG + ".1")
        with open(LOG, "a", encoding="utf-8") as f: f.write("%s %s\n" % (now().strftime("%Y-%m-%d %H:%M:%S"), m))
    except Exception: pass
def pt(s):
    try: return dt.datetime.strptime(str(s)[:19], "%Y-%m-%d %H:%M:%S")
    except Exception: return None
def canon(sym):
    return "US500" if str(sym or "").upper() in ("US500", "ES", "SPX", "SP500", "US500M") else "XAU"
def r0(x): return str(int(round(float(x))))
def rng(lo, hi):
    a, b = r0(min(lo, hi)), r0(max(lo, hi))
    return a if a == b else a + "–" + b

# ---------------------------------------------------------------- phat hien feed mat
def market_open(t=None):
    t = t or now()
    st = jload(RW_STATUS, {}) or {}
    tt = pt(st.get("t"))
    if tt and abs((t - tt).total_seconds()) <= 900 and "market_open" in st: return bool(st["market_open"])
    wd = t.weekday()
    if wd == 6: return False
    if wd == 5: return t.hour < 5
    if wd == 0 and t.hour < 6: return False
    return not (5 <= t.hour < 6)

def flow_age(asset, t=None):
    """Tuoi (giay) cua flow GC/ES. Uu tien rithmic_watch_status.json, thieu -> gio tick futures cuoi trong mt5_quotes.json."""
    t = t or now(); age = None
    st = jload(RW_STATUS, {}) or {}; tt = pt(st.get("t"))
    if tt and 0 <= (t - tt).total_seconds() <= 900:
        fa = (st.get("flow_age_s") or {}).get(FUT[asset])
        if fa is not None: age = float(fa) + (t - tt).total_seconds()
    if age is None:
        q = jload(QUOTES, {}) or {}
        ft = pt(((q.get("basis") or {}).get(asset) or {}).get("fut_t"))
        if ft: age = (t - ft).total_seconds()
    return age

def active(asset, force=False):
    """True = dang o che do du phong cho asset. Co hysteresis (vao >10 phut, ra khi <2 phut)."""
    asset = canon(asset)
    if force or os.environ.get("FALLBACK_FORCE") == "1": return True
    if os.path.exists(OFF_FLAG): return False
    t = now()
    if not market_open(t): return False
    age = flow_age(asset, t)
    if age is None: return False
    stt = jload(MODE_ST, {}) or {}; was = bool((stt.get(asset) or {}).get("on"))
    on = (age > STALE_ON_S) or (was and age > STALE_OFF_S)
    if on != was:
        stt[asset] = {"on": on, "ts": t.strftime("%Y-%m-%d %H:%M:%S"), "flow_age_s": int(age)}
        try: jsave(MODE_ST, stt)
        except Exception: pass
        log("%s che do du phong %s (flow %s s)" % (asset, "BAT" if on else "TAT", int(age)))
    return on

# ---------------------------------------------------------------- doc nen MT5 (tien trinh con, chi doc)
def _fetch_child(asset):
    """Chay trong tien trinh con: noi terminal demo da chay san, doc nen, in JSON. Khong login, khong gui lenh."""
    import MetaTrader5 as mt5
    out = {"ok": False}
    if not mt5.initialize(path=EXE, timeout=15000): out["err"] = "initialize"; return out
    try:
        a = mt5.account_info()
        if a is None or a.login != DEMO_LOGIN or a.trade_mode != 0: out["err"] = "khong phai demo"; return out
        s = SYM[asset]; tk = mt5.symbol_info_tick(s)
        if tk is None: out["err"] = "khong co tick"; return out
        off = 0
        if abs(tk.time - time.time() - round((tk.time - time.time()) / 3600.0) * 3600) < 600:
            off = int(round((tk.time - time.time()) / 3600.0))
        def get(tf, n):
            x = mt5.copy_rates_from_pos(s, tf, 0, n)
            return [] if x is None else [[int(b["time"]), float(b["open"]), float(b["high"]), float(b["low"]), float(b["close"])] for b in x]
        out.update(ok=True, server_off_h=off, bid=tk.bid, ask=tk.ask, tick_time=int(tk.time),
                   d1=get(mt5.TIMEFRAME_D1, 8), h1=get(mt5.TIMEFRAME_H1, 150), m15=get(mt5.TIMEFRAME_M15, 400), m5=get(mt5.TIMEFRAME_M5, 80))
        return out
    finally:
        mt5.shutdown()

def fetch(asset):
    c = jload(CACHE, {}) or {}; e = c.get(asset) or {}
    if e.get("ts") and time.time() - float(e["ts"]) <= CACHE_TTL and (e.get("data") or {}).get("ok"): return e["data"]
    q = jload(QUOTES, {}) or {}; qt = pt(q.get("ts"))
    if not (q.get("connected") and qt and (now() - qt).total_seconds() <= 60 and ((q.get("quotes") or {}).get(asset) or {}).get("ok")):
        log("%s khong co gia CFD tuoi -> bo qua" % asset); return None   # tranh khoi dong terminal khi demo khong chay
    try:
        p = subprocess.run([PY if os.path.exists(PY) else sys.executable, os.path.abspath(__file__), "--fetch", asset],
                           capture_output=True, timeout=45, creationflags=0x08000000)
        data = json.loads(p.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
    except Exception as ex:
        log("%s fetch loi %s" % (asset, str(ex)[:120])); return None
    if not data.get("ok"): log("%s fetch khong ok %s" % (asset, data.get("err"))); return None
    c[asset] = {"ts": time.time(), "data": data}
    try: jsave(CACHE, c)
    except Exception: pass
    return data

# ---------------------------------------------------------------- phan tich
def ema(v, n):
    k = 2.0 / (n + 1); e = v[0]
    for x in v[1:]: e = x * k + e * (1 - k)
    return e

def atr(bars, n=14):
    tr = []
    for i in range(1, len(bars)):
        h, l, pc = bars[i][2], bars[i][3], bars[i - 1][4]
        tr.append(max(h - l, abs(h - pc), abs(l - pc)))
    tr = tr[-n:]
    return sum(tr) / len(tr) if tr else None

def vn(ts, off):   # epoch gio server -> gio VN (UTC+7), naive
    return dt.datetime.fromtimestamp(ts - off * 3600, dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(hours=7)

def sess_of(t):
    hm = t.hour * 60 + t.minute
    if 390 <= hm < 840: return "asia"
    if 840 <= hm < 1170: return "eu"
    return "us"

def sess_key(t):
    s = sess_of(t); d = t.date()
    if s == "us" and t.hour < 6 + 1 and (t.hour * 60 + t.minute) < 390: d = d - dt.timedelta(days=1)
    return (d.isoformat(), s)

def pivots(bars, k):
    hi, lo = [], []
    for i in range(k, len(bars) - k):
        w = bars[i - k:i + k + 1]
        if bars[i][2] >= max(b[2] for b in w): hi.append(bars[i][2])
        if bars[i][3] <= min(b[3] for b in w): lo.append(bars[i][3])
    return hi, lo

def analyse(asset, d, t=None):
    t = t or now(); off = d.get("server_off_h", 0)
    h1, m15, d1, m5 = d["h1"], d["m15"], d["d1"], d["m5"]
    if len(h1) < 30 or len(m15) < 60 or len(d1) < 2: return None
    px = (d["bid"] + d["ask"]) / 2.0
    a = atr(h1[:-1] if len(h1) > 15 else h1)
    if not a or a <= 0: return None
    # ngay: nen D1 cuoi = hom nay (gio server)
    today, prev = d1[-1], d1[-2]
    dnow = vn(today[0], off).date()
    prev_lbl = "hôm qua" if (dnow - vn(prev[0], off).date()).days == 1 else "phiên trước"
    # phien (gio VN)
    keys = {}
    for b in m15:
        k = sess_key(vn(b[0], off)); e = keys.setdefault(k, [b[2], b[3], 0]); e[0] = max(e[0], b[2]); e[1] = min(e[1], b[3]); e[2] += 1
    order = sorted(keys.keys(), key=lambda k: (k[0], {"asia": 0, "eu": 1, "us": 2}[k[1]]))
    ck = sess_key(t); cur = keys.get(ck); prv = None
    if ck in order:
        i = order.index(ck)
        if i > 0: prv = (order[i - 1], keys[order[i - 1]])
    # muc gia ung vien: (gia, trong so)
    L = [(today[2], 3), (today[3], 3), (prev[2], 3), (prev[3], 3)]
    for x in d1[-6:-2]: L += [(x[2], 1), (x[3], 1)]
    if cur and cur[2] >= 4: L += [(cur[0], 2), (cur[1], 2)]
    if prv: L += [(prv[1][0], 2), (prv[1][1], 2)]
    ph, pl = pivots(h1[:-1], 2); L += [(x, 2) for x in ph + pl]
    ph, pl = pivots(m15[:-1], 3); L += [(x, 1) for x in ph + pl]
    step = ROUND[asset]; base = int((px - 5 * a) // step) * step
    x = base
    while x <= px + 5 * a:
        L.append((x, 1)); x += step
    L.sort(key=lambda z: z[0]); cl = []
    for p_, w_ in L:
        if cl and p_ - cl[-1]["hi"] <= 0.2 * a and p_ - cl[-1]["lo"] <= 0.5 * a:
            c = cl[-1]; c["sum"] += p_ * w_; c["w"] += w_; c["hi"] = p_; c["n"] += 1
        else: cl.append({"lo": p_, "hi": p_, "sum": p_ * w_, "w": w_, "n": 1})
    for c in cl: c["c"] = c["sum"] / c["w"]
    # xu huong ngan han
    cl1 = [b[4] for b in h1]; cl15 = [b[4] for b in m15]
    s = 0
    s += 1 if ema(cl1[-60:], 8) > ema(cl1[-60:], 21) else -1
    mv = cl1[-1] - cl1[-5]; s += 1 if mv > 0.5 * a else (-1 if mv < -0.5 * a else 0)
    s += 1 if px > ema(cl15[-120:], 50) else -1
    trend = "up" if s >= 2 else ("down" if s <= -2 else "flat")
    return dict(px=px, atr=a, clusters=cl, trend=trend, today=(today[3], today[2]), prev=(prev[3], prev[2]), prev_lbl=prev_lbl,
                cur=(ck[1], cur[1], cur[0]) if cur and cur[2] >= 4 else None, last_h1_close=h1[-1][4])

def pick(an, asset, side):
    """Vung gan nhat phia tren (sell) / duoi (buy) gia. -> dict(lo,hi,c,sl,tp) hoac None"""
    px, a = an["px"], an["atr"]; cl = an["clusters"]; mw = MINW[asset]
    if side == "sell": cand = sorted([c for c in cl if c["c"] >= px - 0.1 * a], key=lambda c: c["c"])
    else: cand = sorted([c for c in cl if c["c"] <= px + 0.1 * a], key=lambda c: -c["c"])
    cand = [c for c in cand if abs(c["c"] - px) <= 5 * a and abs(c["c"] - px) >= 0.4 * a]
    if not cand: return None
    good = [c for c in cand if c["w"] >= 3 and abs(c["c"] - px) <= 3.5 * a]
    c = (good or cand)[0]
    w = min(max(0.1 * a, mw), 0.3 * a)
    lo, hi = c["c"] - w, c["c"] + w
    buf = max(0.3 * a, 2 * mw)
    opp = [o for o in cl if (o["c"] < lo - 0.8 * a if side == "sell" else o["c"] > hi + 0.8 * a) and o["w"] >= 2]
    if side == "sell":
        tp = max([o["c"] for o in opp if o["c"] < lo - 0.8 * a] or [lo - 1.2 * a]); sl = hi + buf
    else:
        tp = min([o["c"] for o in opp if o["c"] > hi + 0.8 * a] or [hi + 1.2 * a]); sl = lo - buf
    return dict(lo=lo, hi=hi, c=c["c"], sl=sl, tp=tp, w=c["w"])

def near_levels(an, side, k=2):
    px, a = an["px"], an["atr"]
    if side == "down":
        c = sorted([x for x in an["clusters"] if x["c"] < px - 0.2 * a and x["w"] >= 2], key=lambda x: -x["c"])
    else:
        c = sorted([x for x in an["clusters"] if x["c"] > px + 0.2 * a and x["w"] >= 2], key=lambda x: x["c"])
    out = []
    for x in c:
        if abs(x["c"] - px) > 6 * a: break
        if out and abs(x["c"] - out[-1]) < 0.5 * a: continue
        out.append(x["c"])
        if len(out) >= k: break
    return out

def old_walls(asset, an, t):
    """Muc tuong/max pain/gamma luu gan nhat (chi tham khao), doi sang gia CFD bang basis cuoi. -> (dong, tuoi gio) hoac None"""
    try:
        p = jload(PLAN[asset], {}) or {}; pt_ = pt(p.get("ts"))
        if not pt_ or (t - pt_).total_seconds() > 36 * 3600: return None
        basis = None
        with open(BASIS_LOG, "rb") as f:
            f.seek(0, 2); sz = f.tell(); f.seek(max(0, sz - 30000)); lines = f.read().decode("utf-8", "replace").splitlines()
        for ln in reversed(lines):
            try: j = json.loads(ln)
            except Exception: continue
            if j.get("asset") == asset and j.get("basis") is not None:
                bt = pt(j.get("ts"))
                if bt and (t - bt).total_seconds() <= 36 * 3600: basis = float(j["basis"])
                break
        if basis is None: return None
        lv = []
        for z in p.get("zones") or []:
            if re.search(r"call|put|wall|maxpain|flip|gamma", " ".join(z.get("tags") or []), re.I):
                lv.append(((float(z["lo"]) + float(z["hi"])) / 2.0) - basis)
        lv = sorted(set(round(x) for x in lv if abs(x - an["px"]) <= 3 * an["atr"]), key=lambda x: abs(x - an["px"]))[:2]
        if not lv: return None
        hrs = max(1, int(round((t - pt_).total_seconds() / 3600.0)))
        return "Tường cũ %d giờ trước, chỉ để tham khảo: %s" % (hrs, " · ".join(str(x) for x in sorted(lv))), hrs
    except Exception:
        return None

def build_text(asset, an, label, t):
    a = an["atr"]; px = an["px"]; tr = an["trend"]
    sell = pick(an, asset, "sell"); buy = pick(an, asset, "buy")
    tw = {"up": " · ngắn hạn TĂNG", "down": " · ngắn hạn GIẢM", "flat": " · chưa rõ hướng"}[tr]
    L = ["📊 %s · %s%s · giá %s%s" % (NAME[asset], (label + " · ") if label else "", t.strftime("%H:%M"), r0(px), tw)]
    def zl(side, z):
        return "%s %s %s · SL %s · TP %s" % ("🟥" if side == "sell" else "🟩", "BÁN" if side == "sell" else "MUA", rng(z["lo"], z["hi"]), r0(z["sl"]), r0(z["tp"]))
    def inzone(z): return z and (z["lo"] - 0.1 * a) <= px <= (z["hi"] + 0.1 * a)
    if tr == "down":
        if sell: L.append(zl("sell", sell))
        sup = near_levels(an, "down")
        if sup: L.append("Hỗ trợ gần " + " · ".join(r0(x) for x in sup))
    elif tr == "up":
        if buy: L.append(zl("buy", buy))
        res = near_levels(an, "up")
        if res: L.append("Kháng cự gần " + " · ".join(r0(x) for x in res))
    else:
        if sell: L.append(zl("sell", sell))
        if buy: L.append(zl("buy", buy))
    rl = "Hôm nay %s · %s %s" % (rng(*an["today"]), an["prev_lbl"], rng(*an["prev"]))
    if an["cur"]: rl += " · %s %s" % (SESS[an["cur"][0]], rng(an["cur"][1], an["cur"][2]))
    L.append(rl)
    ow = old_walls(asset, an, t)
    if ow: L.append(ow[0])
    # hanh dong
    if tr == "down":
        if sell and inzone(sell): adv = "👉 Giá đang ở vùng bán %s: chờ nến M5 đóng giảm rồi BÁN, SL %s" % (rng(sell["lo"], sell["hi"]), r0(sell["sl"]))
        elif sell: adv = "👉 Ưu tiên BÁN khi giá hồi lên %s; không MUA bắt đáy, chỉ mua lại khi nến H1 đóng trên %s" % (rng(sell["lo"], sell["hi"]), r0(sell["sl"]))
        else: adv = "👉 Giá đang yếu, chưa có vùng hồi rõ: đứng ngoài, không MUA bắt đáy"
    elif tr == "up":
        if buy and inzone(buy): adv = "👉 Giá đang ở vùng mua %s: chờ nến M5 đóng tăng rồi MUA, SL %s" % (rng(buy["lo"], buy["hi"]), r0(buy["sl"]))
        elif buy: adv = "👉 Ưu tiên MUA khi giá lùi về %s; không BÁN đuổi, chỉ bán khi nến H1 đóng dưới %s" % (rng(buy["lo"], buy["hi"]), r0(buy["sl"]))
        else: adv = "👉 Giá đang mạnh, chưa có vùng lùi rõ: đứng ngoài, không BÁN đuổi"
    else:
        if sell and buy: adv = "👉 Chưa rõ hướng: chỉ BÁN ở %s hoặc MUA ở %s, vào nửa lot; vượt SL thì đứng ngoài" % (rng(sell["lo"], sell["hi"]), rng(buy["lo"], buy["hi"]))
        elif sell: adv = "👉 Chưa rõ hướng: chỉ BÁN ở %s, vào nửa lot; vượt %s thì đứng ngoài" % (rng(sell["lo"], sell["hi"]), r0(sell["sl"]))
        elif buy: adv = "👉 Chưa rõ hướng: chỉ MUA ở %s, vào nửa lot; thủng %s thì đứng ngoài" % (rng(buy["lo"], buy["hi"]), r0(buy["sl"]))
        else: adv = "👉 Chưa rõ hướng, chưa có vùng đẹp: đứng ngoài"
    L.append("")
    L.append(adv)
    L.append(WARN)
    return "\n".join(L)

def text(asset, label=None, force=False, t=None):
    """Tin du phong cho asset, hoac None neu khong o che do du phong / khong co du lieu nen (-> noi goi dung ban cu)."""
    asset = canon(asset)
    try:
        if not active(asset, force): return None
        d = fetch(asset)
        if not d: return None
        t = t or now(); an = analyse(asset, d, t)
        if not an: log("%s khong du nen de phan tich" % asset); return None
        if label is None: label = SESS[sess_of(t)]
        return build_text(asset, an, label, t)
    except Exception as ex:
        import traceback; log("%s text loi %s" % (asset, traceback.format_exc()[-300:])); return None

# ---------------------------------------------------------------- hook cho alert_fmt (ke hoach phien)
SESS_HDR = re.compile(r"BIAS TRƯỚC PHIÊN|KẾ HOẠCH PHIÊN|VÙNG TRƯỚC PHIÊN")
def intercept_session(sym, orig, kind):
    """Goi dau alert_fmt.render. Tin ke hoach/bias truoc phien (khong phai v2): neu dang du phong -> thay bang tin du phong
    (moi phien chi 1 tin, tin con lai bi chan). -> dict res hoac None (khong can thiep)."""
    try:
        o = "" if orig is None else str(orig)
        if str(kind).startswith("v2") or not SESS_HDR.search("\n".join(o.splitlines()[:3]).upper()): return None
        a = canon(sym)
        if not active(a): return None
        stt = jload(SENT_ST, {}) or {}; last = pt(stt.get(a)); t = now()
        res = dict(action="send", family="session_plan", sym=a, dir=None, kind=kind, fallback=True)
        if last and (t - last).total_seconds() < DEDUP_S:
            res.update(action="block", reason="fallback: tin vùng dự phòng đã gửi trong phiên này", text=o); return res
        txt = text(a)
        if not txt: return None
        stt[a] = t.strftime("%Y-%m-%d %H:%M:%S"); jsave(SENT_ST, stt)
        res["text"] = txt; log("%s thay tin ke hoach phien bang tin du phong" % a)
        return res
    except Exception:
        return None

if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--fetch":
        try: print(json.dumps(_fetch_child(canon(sys.argv[2]))))
        except Exception as ex: print(json.dumps({"ok": False, "err": type(ex).__name__}))
    elif "--dry" in sys.argv:
        try: sys.stdout.reconfigure(encoding="utf-8")
        except Exception: pass
        for a in ([canon(sys.argv[-1])] if len(sys.argv) > 2 else ["XAU", "US500"]):
            print("flow_age_s=%s market_open=%s active=%s" % (flow_age(a), market_open(), active(a)))
            print(text(a, force=True) or "(khong co du lieu)"); print("=" * 20)