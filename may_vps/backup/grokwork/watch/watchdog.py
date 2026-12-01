# watchdog.py v1 - 20/11/2026 (UTC+7). Special-condition watcher + feed-gap alert for XAUUSD (GC).
# Read-only on data; sends Telegram through tg_route (feed-gap/stale -> system, watch/conflict -> XAU) with fallback to zonewatch.send; NO orders.
# Never prints/logs tokens. Alerts also appended to C:\GrokWork\watch\alerts.jsonl for later full analysis.
# Rollback: stop task XAU-Watchdog + Unregister-ScheduledTask XAU-Watchdog; delete C:\GrokWork\watch (see HANDOFF).
import os, sys, json, time, math, struct, gzip, glob, traceback, datetime as dt, collections
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\GrokWork\engine"); sys.path.insert(0, r"C:\GrokWork\zonewatch"); sys.path.insert(0, r"C:\GrokWork\common")
import push24h_gate as G
try:
    import msgfmt   # 20/11/2026 mau tin: nguon + do manh + bias (loi -> mau cu)
except Exception:
    msgfmt = None
try:
    import tg_route
except Exception:
    tg_route = None

try:   # XSD-3 24/11: hop dong GC dang hoat dong (C:\GrokWork\roll\gc_active.json); loi -> GCZ6 nhu cu
    import sys as _sys_ga; _sys_ga.path.insert(0, r"C:\GrokWork\roll"); import gc_active as _GA
except Exception:
    _GA = None
SCID = _GA.scid() if _GA else r"C:\GrokWork\feeds\GCG7.COMEX.scid"
LEVELS_JSONL = r"C:\GrokWork\data\fxa_levels_hist\levels.jsonl"   # VPS: khong co o E
FXA_HIST = _GA.hist_dir() if _GA else r"C:\GrokWork\data\fxa_hist\GCG7"
WALLS = r"C:\GrokWork\walls.txt"
ZONES = r"C:\GrokWork\zones.json"
ALERTS = os.path.join(HERE, "alerts.jsonl"); STATE = os.path.join(HERE, "state.json"); LOG = os.path.join(HERE, "watchdog.log")
STATUS = os.path.join(HERE, "status.json"); LOCKP = os.path.join(HERE, "watchdog.lock")
EPOCH = dt.datetime(1899, 12, 30); OFF = dt.timedelta(hours=7)
REC = struct.Struct("<qffffIIII")
CFG = dict(
    gap_min=10,            # feed stale / gap threshold (open-market minutes)
    stale_warn=True,       # one "feed lost" line per gap when stale > gap_min
    cool_key_min=60, cool_dir_min=30, min_gap_alert_min=10, max_per_day=10, need=2,
    wall_cross_min=90, vwap_sd=2.0, vwap_floor=12.0, vwap_bars=6,
    sum_z=1.8, abs_frac=0.10, abs_move_r=0.8, surge_z=2.5, brk_lookback=72, brk_hold_bars=3,
    print_min=20, print_sum=75, print_win_min=10, opt_shift_pts=20, opt_wall_pts=25, opt_win_min=30,
    send=True,
)
NY = ZoneInfo("America/New_York")
DRY = "--dry" in sys.argv   # dry: never sends, never writes state/alerts, prints instead

def log(m):
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 1_000_000: os.replace(LOG, LOG + ".1")
        with open(LOG, "a", encoding="utf-8") as f: f.write("%s %s\n" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), m))
    except Exception: pass

def market_open(t):
    """t naive local UTC+7. CME gold: closed 17:00-18:00 ET daily and Fri 17:00 ET -> Sun 18:00 ET."""
    e = (t - OFF).replace(tzinfo=dt.timezone.utc).astimezone(NY)
    wd, h = e.weekday(), e.hour
    if wd == 5: return False
    if wd == 4 and h >= 17: return False
    if wd == 6 and h < 18: return False
    if h == 17: return False
    return True

def open_minutes(a, b, cap=100000):
    n = 0; t = a.replace(second=0, microsecond=0) + dt.timedelta(minutes=1)
    while t < b and n < cap:
        if market_open(t): n += 1
        t += dt.timedelta(minutes=1)
    return n

class Core:
    def __init__(s, cfg=CFG):
        s.c = cfg; s.bars = []; s.cur = None; s.sid = None; s.pv = s.v = s.pv2 = 0.0
        s.prints = collections.deque(); s.last_t = None; s.last_p = None; s.sess_t0 = None; s.floor_t = dt.datetime(2000, 1, 1)
    def tick(s, t, p, v, d):
        """returns gap event (a, b, pa, pb) when the market-open silence before this tick exceeded gap_min."""
        ev = None
        if s.last_t is not None and (t - s.last_t).total_seconds() > s.c["gap_min"] * 60:
            if open_minutes(s.last_t, t) >= s.c["gap_min"]:
                ev = (s.last_t, t, s.last_p, p); s.floor_t = t.replace(second=0, microsecond=0); s.prints.clear()
        bs = t.replace(minute=t.minute // 5 * 5, second=0, microsecond=0)
        if s.cur is not None and s.cur["t"] != bs: s._close()
        if s.cur is None: s.cur = dict(t=bs, o=p, h=p, l=p, c=p, v=0.0, d=0.0)
        k = s.cur; k["h"] = max(k["h"], p); k["l"] = min(k["l"], p); k["c"] = p; k["v"] += v; k["d"] += d
        sid = (t - dt.timedelta(hours=6)).date()
        if sid != s.sid: s.sid = sid; s.pv = s.v = s.pv2 = 0.0; s.sess_t0 = t
        s.pv += p * v; s.v += v; s.pv2 += p * p * v
        if v >= s.c["print_min"]:
            s.prints.append((t, p, v, 1 if d > 0 else -1))
        while s.prints and (t - s.prints[0][0]).total_seconds() > 1800: s.prints.popleft()
        s.last_t = t; s.last_p = p
        return ev
    def _close(s):
        b = dict(s.cur); vw = s.pv / s.v if s.v else b["c"]
        b["vw"] = vw; b["sd"] = math.sqrt(max(s.pv2 / s.v - vw * vw, 0)) if s.v else 0; b["sid"] = s.sid
        s.bars.append(b)
        if len(s.bars) > 800: del s.bars[:200]
        s.cur = None
    def flush_to(s, now):
        if s.cur is not None and now >= s.cur["t"] + dt.timedelta(minutes=5): s._close()

def _lab_level(x, basis):
    return "%g" % (round(x - basis, 1))

def conditions(core, now, opt, basis=0.0):
    """-> {'short': {name: label}, 'long': {...}}, ctx. opt: dict(S,L,neg,hist,spots). Labels hold no raw indicator values."""
    c = core.c; out = {"short": {}, "long": {}}; ctx = {}
    core.flush_to(now)
    bars = [b for b in core.bars if b["t"] >= core.floor_t]   # only bars after the last feed gap
    flow_ok = core.last_t is not None and (now - core.last_t).total_seconds() <= 180 and len(bars) >= 8 and (now - bars[-1]["t"]).total_seconds() <= 900
    ctx["flow_ok"] = flow_ok
    P = core.last_p if flow_ok else None
    # ---- W: wall break (fresh cross within wall_cross_min) in negative gamma (short) / above call wall or BREAK_HI (long)
    S, L, neg = opt["S"], opt["L"], opt["neg"]
    if flow_ok:
        series = [b["c"] for b in bars if b["t"] >= now - dt.timedelta(minutes=c["wall_cross_min"])]; cur = P
        if series: series_prev = series
        ok_series = True
    else:
        sp = [(ts, v) for ts, v in opt["spots"] if ts >= now - dt.timedelta(minutes=c["wall_cross_min"]) and ts <= now]
        ok_series = bool(sp) and (now - sp[-1][0]).total_seconds() <= 900
        series_prev = [v for _, v in sp[:-1]]; cur = sp[-1][1] if sp else None
        series = series_prev
    if ok_series and cur is not None and series:
        if neg is True:
            hits = [(lv, lb) for lv, lb in S if cur < lv and (not flow_ok or bars[-1]["c"] < lv) and any(x >= lv for x in series) and (lv - cur) <= G.MAX_DIST]
            if hits:
                lv, lb = max(hits)  # highest broken level
                out["short"]["W"] = "thủng vùng đỡ options ~%s" % _lab_level(lv, basis)
        hits = [(lv, lb) for lv, lb in L if cur > lv and (not flow_ok or bars[-1]["c"] > lv) and any(x <= lv for x in series) and (cur - lv) <= G.MAX_DIST]
        if hits:
            lv, lb = min(hits)
            out["long"]["W"] = "vượt vùng cản options ~%s" % _lab_level(lv, basis)
    ctx["price"] = cur if cur is not None else core.last_p
    # ---- O: options level shift (max pain / walls moved >= x in 30-60 min)
    h = opt["hist"]
    if h and (now - h[-1][0]).total_seconds() <= 1200:
        nowv = h[-1]
        then = [x for x in h if c["opt_win_min"] * 60 <= (nowv[0] - x[0]).total_seconds() <= 90 * 60]
        if then:
            th = then[-1]; sig = 0
            if nowv[1] is not None and th[1] is not None:
                dm = nowv[1] - th[1]
                if dm <= -c["opt_shift_pts"]: sig -= 1
                elif dm >= c["opt_shift_pts"]: sig += 1
            for i in (2, 3):
                if nowv[i] is not None and th[i] is not None:
                    dw = nowv[i] - th[i]
                    if dw <= -c["opt_wall_pts"]: sig -= 1
                    elif dw >= c["opt_wall_pts"]: sig += 1
            if sig < 0: out["short"]["O"] = "mức options dịch xuống"
            elif sig > 0: out["long"]["O"] = "mức options dịch lên"
    if not flow_ok:
        return out, ctx
    last = bars[-1]; r = sum(b["h"] - b["l"] for b in bars[-12:]) / min(12, len(bars)); ctx["r"] = r
    ctx["hi30"] = max(b["h"] for b in bars[-6:]); ctx["lo30"] = min(b["l"] for b in bars[-6:])
    # ---- V: far from session VWAP and not reclaiming
    sess_min = (now - core.sess_t0).total_seconds() / 60 if core.sess_t0 else 0
    if sess_min >= 30 and last["sid"] == core.sid and last["sd"] > 0:
        rec = [b for b in bars[-c["vwap_bars"]:] if b["sid"] == core.sid]
        if len(rec) >= c["vwap_bars"]:
            far = max(c["vwap_sd"] * last["sd"], c["vwap_floor"])
            if last["vw"] - last["c"] >= far and all(b["h"] < b["vw"] for b in rec): out["short"]["V"] = "giá dưới VWAP xa, chưa hồi lại"
            if last["c"] - last["vw"] >= far and all(b["l"] > b["vw"] for b in rec): out["long"]["V"] = "giá trên VWAP xa, chưa quay lại"
    # ---- A: absorption (3 or 6 bars)
    for n in (3, 6):
        w = bars[-n:]; vol = sum(b["v"] for b in w)
        if vol <= 0: continue
        fr = sum(b["d"] for b in w) / vol; mv = w[-1]["c"] - w[0]["o"]
        if fr >= c["abs_frac"] and mv <= -c["abs_move_r"] * r: out["short"]["A"] = "mua mạnh nhưng giá vẫn tụt (bị hấp thụ)"
        if fr <= -c["abs_frac"] and mv >= c["abs_move_r"] * r: out["long"]["A"] = "bán mạnh nhưng giá vẫn lên (bị hấp thụ)"
    # ---- D: delta surge on one of the last 3 bars, bar moving the same way
    hist = bars[-49:-1]
    if len(hist) >= 12:
        mu = sum(b["d"] for b in hist) / len(hist); sdv = math.sqrt(sum((b["d"] - mu) ** 2 for b in hist) / len(hist)) or 1.0
        for b in bars[-3:]:
            z = (b["d"] - mu) / sdv; body = b["c"] - b["o"]
            if z <= -c["surge_z"] and body <= -0.5 * r: out["short"]["D"] = "bán dồn dập"
            if z >= c["surge_z"] and body >= 0.5 * r: out["long"]["D"] = "mua dồn dập"
    # ---- S: persistent 30-min delta pressure (6-bar delta sum z-score) with price moving the same way
    if len(bars) >= 30:
        ds = [b["d"] for b in bars]; sums = [sum(ds[i - 5:i + 1]) for i in range(5, len(ds) - 1)][-60:]
        if len(sums) >= 18:
            mu6 = sum(sums) / len(sums); sd6 = math.sqrt(sum((x - mu6) ** 2 for x in sums) / len(sums)) or 1.0
            s6 = sum(ds[-6:]); z6 = (s6 - mu6) / sd6; mv6 = bars[-1]["c"] - bars[-6]["o"]
            if z6 <= -c["sum_z"] and mv6 <= -1.5 * r: out["short"]["S"] = "bán áp đảo dai dẳng"
            if z6 >= c["sum_z"] and mv6 >= 1.5 * r: out["long"]["S"] = "mua áp đảo dai dẳng"
    # ---- B: M5 close beyond 6h extreme with delta (within last brk_hold_bars bars)
    if len(bars) >= 14:
        for i in range(1, c["brk_hold_bars"] + 1):
            if len(bars) < i + 12: break
            b = bars[-i]; prev = bars[-i - c["brk_lookback"]:-i]
            if not prev: continue
            if b["c"] < min(x["l"] for x in prev) and b["d"] < 0: out["short"]["B"] = "M5 đóng thủng đáy gần nhất kèm bán"
            if b["c"] > max(x["h"] for x in prev) and b["d"] > 0: out["long"]["B"] = "M5 đóng vượt đỉnh gần nhất kèm mua"
    # ---- P: big prints cluster (last print_win_min)
    cut = now - dt.timedelta(minutes=c["print_win_min"])
    sells = sum(v for t, p, v, sd in core.prints if t >= cut and sd < 0); buys = sum(v for t, p, v, sd in core.prints if t >= cut and sd > 0)
    if sells >= c["print_sum"] and sells > 1.5 * buys: out["short"]["P"] = "cụm lệnh bán lớn"
    if buys >= c["print_sum"] and buys > 1.5 * sells: out["long"]["P"] = "cụm lệnh mua lớn"
    return out, ctx

def fmt_alert_orig(direction, conds, ctx, now, basis, bsrc, opt):
    p = ctx.get("price"); r = ctx.get("r") or 5.0
    cfd = basis is not None and bsrc != "mặc định"
    b = basis if cfd else 0.0
    f = lambda x: "%g" % round(x - b, 1)
    unit = "XAUUSD" if cfd else "GC (basis realtime KHÔNG CÓ)"
    ic = "🟥 CANH SHORT" if direction == "short" else "🟩 CANH LONG"
    lines = ["%s — %s ~%s" % (ic, unit, f(p) if p else "KHÔNG CÓ"),
             "🕒 %s UTC+7" % now.strftime("%H:%M") + (" | basis GC−CFD %+.1f (%s)" % (basis, bsrc) if cfd else ""),
             "Khớp %d dấu hiệu: " % len(conds) + "; ".join(conds.values())]
    if p and ctx.get("hi30") is not None:
        if direction == "short":
            A = max(ctx["hi30"], p + r); z0 = p + 0.5 * (A - p)
            lines.append("👉 Không đuổi sell. Chờ hồi %s–%s bị từ chối (M5) rồi short, SL trên %s; hoặc short khi M5 đóng dưới %s kèm bán. Không mua bắt đáy." % (f(z0), f(A), f(A + 3), f(ctx["lo30"] - 0.5)))
        else:
            A = min(ctx["lo30"], p - r); z0 = p - 0.5 * (p - A)
            lines.append("👉 Không đuổi buy. Chờ nhịp lùi %s–%s giữ được (M5) rồi long, SL dưới %s; hoặc long khi M5 đóng trên %s kèm mua. Không short bắt đỉnh." % (f(z0), f(A), f(A - 3), f(ctx["hi30"] + 0.5)))
    else:
        lines.append("👉 Chỉ canh %s, chờ M5 xác nhận tại vùng; không trung bình giá." % direction)
    if not ctx.get("flow_ok"): lines.append("ℹ️ Dữ liệu dòng tiền KHÔNG CÓ (feed GC mất) — chỉ dựa trên options.")
    return "\n".join(lines)

def fmt_conflict_orig(cs, cl, now):
    return "⏸ ĐỨNG NGOÀI — %s\n🕒 %s UTC+7\nShort: %s\nLong: %s\n👉 Hai chiều xung đột, chưa vào lệnh; chờ M5 rõ hướng." % ("tín hiệu hai chiều cùng mạnh", now.strftime("%H:%M"), "; ".join(cs.values()), "; ".join(cl.values()))

def fmt_alert(direction, conds, ctx, now, basis, bsrc, opt):
    try:
        if msgfmt is not None:
            t = msgfmt.watch_msg(direction, conds, ctx, now, basis, bsrc, opt)
            if t and len(t) > 20: return t
    except Exception: log("msgfmt.watch_msg: " + traceback.format_exc()[-300:])
    return fmt_alert_orig(direction, conds, ctx, now, basis, bsrc, opt)

def fmt_conflict(cs, cl, now):
    try:
        if msgfmt is not None:
            t = msgfmt.conflict_msg(cs, cl, now)
            if t and len(t) > 20: return t
    except Exception: log("msgfmt.conflict_msg: " + traceback.format_exc()[-300:])
    return fmt_conflict_orig(cs, cl, now)

class Decider:
    def __init__(s, st, cfg=CFG): s.st = st; s.c = cfg
    def decide(s, now, cn):
        """-> list of (kind, direction, key, conds). Applies per-key / per-direction cooldown + day cap. Updates state."""
        st = s.st; c = s.c; ep = now.timestamp(); keys = st.setdefault("keys", {}); dl = st.setdefault("dirlast", {}); day = st.setdefault("day", {})
        dkey = now.strftime("%Y-%m-%d")
        outs = []
        both = len(cn["short"]) >= c["need"] and len(cn["long"]) >= c["need"]
        if both:
            key = "CONFLICT|" + ",".join(sorted(cn["short"])) + "|" + ",".join(sorted(cn["long"]))
            if ep - keys.get(key, 0) >= c["cool_key_min"] * 60 and ep - st.get("lastany", 0) >= c["min_gap_alert_min"] * 60:
                keys[key] = ep; st["lastany"] = ep; outs.append(("conflict", None, key, None))
            return outs
        for d in ("short", "long"):
            cs = cn[d]
            if len(cs) < c["need"]: continue
            key = d + "|" + ",".join(sorted(cs)); n = len(cs)
            if ep - keys.get(key, 0) < c["cool_key_min"] * 60: continue
            last = dl.get(d)
            if last and ep - last[0] < c["cool_dir_min"] * 60 and n < last[1] + 2: continue
            if ep - st.get("lastany", 0) < c["min_gap_alert_min"] * 60: continue
            if day.get(dkey, 0) >= c["max_per_day"]: continue
            keys[key] = ep; dl[d] = [ep, n]; st["lastany"] = ep; day[dkey] = day.get(dkey, 0) + 1
            outs.append(("watch", d, key, cs))
        for k in [k for k, v in keys.items() if ep - v > 86400]: del keys[k]
        return outs

# ---------------- options context ----------------
def _jload(p):
    try:
        with open(p, encoding="utf-8-sig") as f: return json.load(f)
    except Exception: return None

def parse_walls(path):
    ws = []; hdr = ""
    try:
        for line in open(path, encoding="utf-8", errors="replace"):
            line = line.strip()
            if not line: continue
            if line.startswith("#"): hdr = hdr or line.lstrip("# "); continue
            p = [x.strip() for x in line.split(",")]
            try: ws.append({"type": p[0].upper(), "price": float(p[1]), "strength": p[2] if len(p) > 2 else "", "label": ",".join(p[3:])})
            except Exception: pass
    except Exception: pass
    return ws, hdr

def snap_row(j):
    g = (j.get("symbols") or {}).get("GC") or {}; sp = (j.get("spots") or {}).get("GC")
    ts = j.get("ts") or j.get("updated_local")
    try: ts = dt.datetime.fromisoformat(str(ts)[:19])
    except Exception: return None
    return ts, g.get("max_pain"), g.get("put_wall"), g.get("call_wall"), sp, g

def build_opt(now, snaps, walls, hdr, wmtime, zones):
    """snaps: list of snap_row tuples sorted by ts (those <= now)."""
    snaps = [x for x in snaps if x[0] <= now][-14:]
    gc = snaps[-1][5] if snaps else None
    age = (now - snaps[-1][0]).total_seconds() if snaps else None
    try:
        if msgfmt is not None: walls, hdr, wmtime = msgfmt.otl_gate(walls, hdr, wmtime, now)
    except Exception: pass
    S, L, neg = G.levels(now, walls, hdr, wmtime, zones, gc, age)
    hist = [(x[0], x[1], x[2], x[3], x[4]) for x in snaps if x[1] is not None or x[2] is not None]
    spots = [(x[0], x[4]) for x in snaps if x[4] is not None]
    return dict(S=S, L=L, neg=neg, hist=hist, spots=spots)

def load_snaps_tail(n=16):
    try:
        sz = os.path.getsize(LEVELS_JSONL)
        with open(LEVELS_JSONL, "rb") as f:
            f.seek(max(0, sz - 400000)); lines = f.read().decode("utf-8", "replace").splitlines()
        rows = []
        for l in lines[-n:]:
            try: r = snap_row(json.loads(l))
            except Exception: r = None
            if r: rows.append(r)
        return rows
    except Exception: return []

# ---------------- gap backfill from fxa_hist ----------------
def gap_backfill(a, b):
    """-> dict(hi, lo, n, cover) or None. a,b naive local."""
    hi = lo = None; n = 0; mins = set()
    for fn in sorted(glob.glob(os.path.join(FXA_HIST, "2026*.trades.jsonl.gz"))):
        try:
            for i, x in enumerate(gzip.open(fn, "rt")):
                if i == 0: continue
                r = json.loads(x); t = EPOCH.replace(year=1970, month=1, day=1) + dt.timedelta(microseconds=r[5]) + OFF
                if a <= t <= b:
                    p = float(r[1]); hi = p if hi is None else max(hi, p); lo = p if lo is None else min(lo, p); n += 1; mins.add(t.replace(second=0, microsecond=0))
        except Exception: continue
    if not n: return None
    om = open_minutes(a, b); return dict(hi=hi, lo=lo, n=n, cover=(len(mins) / om if om else 1.0))

def fmt_gap(a, b, pa, pb, bf, basis, bsrc):
    cfd = basis is not None and bsrc != "mặc định"; bb = basis if cfd else 0.0
    f = lambda x: "%g" % round(x - bb, 1)
    mins = int((b - a).total_seconds() // 60); dur = "%dh%02dp" % (mins // 60, mins % 60) if mins >= 60 else "%dp" % mins
    s = "⚠️ MÙ DỮ LIỆU: từ %s đến %s (%s), giá %s→%s%s" % (a.strftime("%d/%m %H:%M"), b.strftime("%H:%M"), dur, f(pa), f(pb), "" if cfd else " (GC)")
    if bf and bf["cover"] >= 0.5: s += "; trong lúc mù: đáy %s, đỉnh %s" % (f(bf["lo"]), f(bf["hi"]))
    else: s += "; diễn biến trong lúc mù: KHÔNG CÓ (HistSync chưa có dữ liệu)"
    return s + "\n👉 Đã bỏ lỡ nhịp này; xem lại bối cảnh trước khi vào lệnh."

# ---------------- live ----------------
class Live:
    def __init__(s):
        s.core = Core(); s.st = _jload(STATE) or {}; s.dec = Decider(s.st); s.fpos = None; s.snaps = []; s.snm = None
        s.walls_m = None; s.walls = []; s.hdr = ""; s.zones = None; s.zm = None; s.last_eval = 0; s.pending_gaps = []
        s.first_run = not os.path.exists(STATE); s.zw = None
    def zwmod(s):
        if s.zw is None:
            import zonewatch as z; s.zw = z
        return s.zw
    def save(s):
        if DRY: return
        try:
            tmp = STATE + ".tmp"; json.dump(s.st, open(tmp, "w", encoding="utf-8")); os.replace(tmp, STATE)
        except Exception: log("save state: " + traceback.format_exc())
    def emit(s, kind, direction, text, extra):
        try:
            if msgfmt is not None and kind in ("feed_gap", "feed_stale", "feed_gap_detail"): text = msgfmt.sys_tag(text)
        except Exception: pass
        rec = dict(ts=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), kind=kind, direction=direction, text=text, **extra)
        ok = None
        if DRY:
            print("[DRY]", kind, direction, text.replace("\n", " / ")); return
        if CFG["send"]:
            try:
                if tg_route is not None:
                    dest = "system" if kind in ("feed_gap", "feed_stale", "feed_gap_detail") else "XAU"
                    knd = "health" if dest == "system" else (kind or "alert")
                    ok, info = tg_route.send(dest, text, kind=knd)
                else:
                    ok, info = s.zwmod().send(text)
                rec["sent"] = bool(ok)
                if not ok: rec["send_error"] = str(info)[:120]
            except Exception as e: rec["sent"] = False; rec["send_error"] = type(e).__name__
        else: rec["sent"] = False
        try:
            with open(ALERTS, "a", encoding="utf-8") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        except Exception: pass
        log("%s %s sent=%s | %s" % (kind, direction, rec.get("sent"), text.replace("\n", " / ")))
    def basis(s):
        try: return s.zwmod().basis()
        except Exception: return None, "KHÔNG CÓ"
    def read_new(s, seed=False):
        size = os.path.getsize(SCID); n = (size - 56) // 40
        if s.fpos is None:
            start = max(0, n - 150000)
            s.fpos = start
        recs = n - s.fpos
        if recs <= 0: return []
        evs = []
        with open(SCID, "rb") as f:
            f.seek(56 + s.fpos * 40); buf = f.read(recs * 40)
        s.fpos += len(buf) // 40
        for i in range(0, len(buf) - 39, 40):
            t, o, h, l, c, nt, v, bv, av = REC.unpack_from(buf, i)
            if c <= 0 or v <= 0: continue
            tl = EPOCH + dt.timedelta(microseconds=t) + OFF
            if tl > dt.datetime.now() + dt.timedelta(minutes=5): continue
            ev = s.core.tick(tl, c / 10.0, float(v), float(av) - float(bv))
            if ev: evs.append(ev)
        return evs
    def refresh_ctx(s):
        try:
            m = os.path.getmtime(LEVELS_JSONL)
            if m != s.snm: s.snaps = load_snaps_tail(); s.snm = m
        except Exception: pass
        try:
            m = os.path.getmtime(WALLS)
            if m != s.walls_m: s.walls, s.hdr = parse_walls(WALLS); s.walls_m = m
        except Exception: s.walls = []; s.walls_m = None
        try:
            m = os.path.getmtime(ZONES)
            if m != s.zm: s.zones = _jload(ZONES); s.zm = m
        except Exception: pass
    def handle_gap(s, a, b, pa, pb):
        bf = gap_backfill(a, b); bas, src = s.basis()
        s.emit("feed_gap", None, fmt_gap(a, b, pa, pb, bf, bas, src), dict(gap_from=str(a), gap_to=str(b), price_from=pa, price_to=pb, backfill=bool(bf and bf["cover"] >= 0.5)))
        s.st["gap_seen_end"] = b.timestamp(); s.st.pop("stale_since", None)
        if not (bf and bf["cover"] >= 0.5): s.pending_gaps.append((a, b, pa, pb, time.time()))
    def cycle(s, boot=False):
        now = dt.datetime.now()
        evs = s.read_new()
        gse = s.st.get("gap_seen_end")
        if gse is None and s.first_run:
            gse = now.timestamp(); s.st["gap_seen_end"] = gse   # first ever run: ignore historic gaps, never alert on old data
        for a, b, pa, pb in evs:
            if b.timestamp() > (gse or 0): s.handle_gap(a, b, pa, pb)
        lt = s.core.last_t
        if lt is not None:
            s.st["last_tick"] = lt.isoformat(); s.st["last_price"] = s.core.last_p
        # stale warning (once per gap)
        if lt is not None and CFG["stale_warn"] and market_open(now) and (now - lt).total_seconds() > CFG["gap_min"] * 60 and open_minutes(lt, now) >= CFG["gap_min"]:
            if s.st.get("stale_since") != lt.isoformat():
                if not (s.first_run and "stale_since" not in s.st and False):
                    bas, src = s.basis(); cfd = bas is not None and src != "mặc định"
                    mins = int((now - lt).total_seconds() // 60)
                    s.emit("feed_stale", None, "⚠️ Feed GC mất từ %s (đã %s) — hệ thống đang mù, kiểm tra Sierra/Rithmic; giá cuối %g%s." % (lt.strftime("%d/%m %H:%M"), ("%dh%02dp" % (mins // 60, mins % 60)) if mins >= 60 else "%dp" % mins, round(s.core.last_p - (bas if cfd else 0), 1), "" if cfd else " (GC)"), dict(last_tick=str(lt)))
                s.st["stale_since"] = lt.isoformat()
        # follow-up for gaps without backfill (HistSync exports appear later)
        for g in list(s.pending_gaps):
            if time.time() - g[4] > 3 * 3600: s.pending_gaps.remove(g); continue
            if time.time() - g[4] > 600 and int(time.time()) % 300 < 20:
                bf = gap_backfill(g[0], g[1])
                if bf and bf["cover"] >= 0.5:
                    bas, src = s.basis(); cfd = bas is not None and src != "mặc định"; bb = bas if cfd else 0
                    s.emit("feed_gap_detail", None, "ℹ️ Bổ sung khoảng mù %s–%s: đáy %g, đỉnh %g%s." % (g[0].strftime("%H:%M"), g[1].strftime("%H:%M"), round(bf["lo"] - bb, 1), round(bf["hi"] - bb, 1), "" if cfd else " (GC)"), dict(gap_from=str(g[0]), gap_to=str(g[1])))
                    s.pending_gaps.remove(g)
        if time.time() - s.last_eval >= 60:
            s.last_eval = time.time(); s.refresh_ctx()
            opt = build_opt(now, s.snaps, s.walls, s.hdr, s.walls_m, s.zones)
            cn, ctx = conditions(s.core, now, opt)
            try:
                if msgfmt is not None: msgfmt.bias_tick(now, s.core, opt, cn, ctx, s, DRY)
            except Exception: log("msgfmt.bias_tick: " + traceback.format_exc()[-300:])
            baseline = s.first_run and not s.st.get("baselined")
            outs = s.dec.decide(now, cn)
            if baseline:       # first ever start: arm cooldowns silently, do not alert on pre-existing state
                s.st["baselined"] = True; log("baseline armed: %s" % [o[2] for o in outs]); outs = []
            for kind, d, key, cs in outs:
                if kind == "conflict": s.emit("conflict", None, fmt_conflict(cn["short"], cn["long"], now), dict(key=key, price_gc=ctx.get("price")))
                else:
                    bas, src = s.basis(); s.emit("watch", d, fmt_alert(d, cs, ctx, now, bas, src, opt), dict(key=key, conditions=list(cs), price_gc=ctx.get("price"), basis=bas, basis_src=src, hi30=ctx.get("hi30"), lo30=ctx.get("lo30")))
            try:
                json.dump(dict(ts=now.isoformat(timespec="seconds"), pid=os.getpid(), last_tick=str(s.core.last_t), price=s.core.last_p, flow_ok=ctx.get("flow_ok"), short=list(cn["short"]), long=list(cn["long"]), bars=len(s.core.bars), day_alerts=s.st.get("day", {})), open(STATUS, "w"))
            except Exception: pass
        try:
            if msgfmt is not None: msgfmt.plan_tick(now, s.core, s, DRY)
        except Exception: log("msgfmt.plan_tick: " + traceback.format_exc()[-300:])
        s.save()

def main():
    import msvcrt, ctypes
    try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception: pass
    if DRY and "--once" in sys.argv:
        lv = Live(); lv.first_run = True; lv.cycle(); lv.last_eval = 0; lv.cycle()
        print("dry cycle ok; last_tick", lv.core.last_t, "price", lv.core.last_p, "bars", len(lv.core.bars)); 
        o = build_opt(dt.datetime.now(), lv.snaps, lv.walls, lv.hdr, lv.walls_m, lv.zones); cn, ctx = conditions(lv.core, dt.datetime.now(), o)
        print("conditions short=%s long=%s flow_ok=%s" % (cn["short"], cn["long"], ctx.get("flow_ok"))); return 0
    lockf = open(LOCKP, "w")
    try: msvcrt.locking(lockf.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError: log("another instance running; exit"); return 0
    log("watchdog v1 start pid=%d send=%s dry=%s" % (os.getpid(), CFG["send"], DRY))
    lv = Live()
    once = "--once" in sys.argv
    while True:
        t0 = time.time()
        try: lv.cycle()
        except Exception: log(traceback.format_exc())
        if once: break
        time.sleep(max(1, 15 - (time.time() - t0)))

if __name__ == "__main__":
    sys.exit(main() or 0)