# -*- coding: utf-8 -*-
"""msgfmt.py - lop dinh dang tin Telegram dung chung (watchdog / zonewatch / ext_poller / zone_snapshot). 20/11/2026.
Chi DOC du lieu local, khong gui gi, khong doi chu ky / cua so day / cong push24h / diem / logic tin hieu.
Loi bat ky -> noi goi tu dung ve mau cu. Rollback: C:\\GrokWork\\rollback_tgformat2.ps1"""
import os, re, json, time, sys, datetime as dt, urllib.request

BASE = r"C:\GrokWork"
ENGINE_STATE = BASE + r"\engine_state.json"
FXA = BASE + r"\fxa_levels.json"
WALLS = BASE + r"\walls.txt"
ZONES = BASE + r"\zones.json"
LL_SNAP = BASE + r"\level_logger\data\snapshots.jsonl"
BIAS_FILE = BASE + r"\watch\bias.json"
BIAS_STATE = BASE + r"\watch\bias_state.json"
PLAN_FILE = BASE + r"\watch\plan.json"          # ke hoach truoc phien moi nhat (zone_snapshot ghi)
PLAN_STATE = BASE + r"\watch\plan_state.json"    # trang thai da bao / rearm
sys.path.insert(0, BASE + r"\engine")
try:
    import push24h_gate as G
except Exception:
    G = None

MAXD = 150.0          # bo muc xa hon 150 diem
CLUSTER = 2.0         # gop muc cach <=2 diem
SLB, SLMIN = 1.0, 3.0  # quy uoc engine: SL ngoai vung 1 diem, toi thieu 3 diem
DCA_MAX = 15.0        # DCA chi khi muc ke tiep nam trong 15 diem (engine sl_swing_max_pts)
STR_VN = {"strong": "mạnh", "medium": "tb", "weak": "yếu"}
GRP_NAME = {"OPT": "options", "PRF": "VWAP/profile", "FLOW": "dòng lệnh", "EXT": "kênh ngoài"}
COND_GRP = {"W": "OPT", "O": "OPT", "V": "PRF", "A": "FLOW", "D": "FLOW", "S": "FLOW", "B": "FLOW", "P": "FLOW"}
FLIP_COOL_MIN, FLIP_MAX_DAY = 60, 4

# ---------------- helpers ----------------
def jload(p, default=None):
    try:
        with open(p, encoding="utf-8-sig") as f: return json.load(f)
    except Exception: return default

def jsave(p, o):
    try:
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f: json.dump(o, f, ensure_ascii=False)
        os.replace(tmp, p)
    except Exception: pass

def pt(s):
    try: return dt.datetime.strptime(str(s)[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S")
    except Exception: return None

def g1(x):
    try: return "%g" % round(float(x), 1)
    except Exception: return "KHÔNG CÓ"

def age_txt(t, now):
    if not t: return "KHÔNG CÓ"
    h = (now - t).total_seconds() / 3600.0
    if h >= 24: return "%s %s, cũ %.0fh" % (t.strftime("%d/%m"), t.strftime("%H:%M"), h)
    if h >= 2: return "%s, cũ %.0fh" % (t.strftime("%H:%M"), h)
    return t.strftime("%H:%M")


# ---------------- OTL freshness rule (21/11/2026 upgrade #5) ----------------
# OTL (walls.txt) chi tinh vao diem/do manh/bias khi < max_age_h (mac dinh 3h); cu hon -> chi tham khao (fam "R").
# Tat/bat: C:\\GrokWork\\otl_fresh_rule.json {"enabled": true, "max_age_h": 3}. Loi bat ky -> hanh vi cu (tinh nhu truoc).
OTL_RULE = BASE + r"\otl_fresh_rule.json"
def otl_counts(walls_t, now):
    """-> (counts: bool, age_h|None). Khong co moc gio / loi / tat -> (True, None) = hanh vi cu."""
    try:
        j = jload(OTL_RULE, {}) or {}
        if not j.get("enabled", True) or walls_t is None: return True, None
        age = (now - walls_t).total_seconds() / 3600.0
        return age < float(j.get("max_age_h", 3.0)), round(age, 1)
    except Exception: return True, None

def _walls_time(hdr, wm):
    mm = re.search(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}) UTC\+7", hdr or "")
    if mm: return pt(mm.group(1) + ":00")
    try: return dt.datetime.fromtimestamp(wm) if wm else None
    except Exception: return None

def otl_gate(ws, hdr, wm, now):
    """Dung cho bias/watchdog: OTL cu -> tra walls rong (G.levels se chi dung zones + fxa)."""
    try:
        ok, age = otl_counts(_walls_time(hdr, wm), now)
        if not ok: return [], "", wm
    except Exception: pass
    return ws, hdr, wm

def fam_group(fam):
    return None if fam == "R" else ("PRF" if fam == "P" else "OPT")
def fam_groups(fams):
    return {g for g in (fam_group(f) for f in fams) if g}

# ---------------- basis (that) ----------------
_bcache = {"t": 0, "v": None}
def basis_real(eng=None):
    """XSD-8 28/11: basis = GC engine - XM MT5 GOLD.i# cung thoi diem, quote <=60s; khong co -> (None, None). OTL cfd-ohlcv bi cam (handoff brain2)."""
    if time.time() - _bcache["t"] < 15 and _bcache["v"] is not None: return _bcache["v"]
    try:
        import sys as _sx; _sx.path.insert(0, r"C:\GrokWork\roll"); import xm_basis as _xm
        v = _xm.gold(eng)
        if v[0] is not None: _bcache.update(t=time.time(), v=v); return v
    except Exception: pass
    _bcache["t"] = time.time(); _bcache["v"] = None
    return (None, None)

# ---------------- levels ----------------
def parse_walls(path=WALLS):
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

def collect_levels(eng, now):
    """-> (levels[(price, tag, fam)], meta). fam: P=profile engine, B=GC options, A=GLD-GEX."""
    L = []; meta = {"em": None, "reg_otl": None, "reg_wf": None}
    t = (eng or {}).get("today") or {}; pd = (eng or {}).get("prior_day") or {}
    for k, nm in (("vah", "VAH"), ("val", "VAL"), ("poc", "POC"), ("vwap", "VWAP")):
        if t.get(k) is not None: L.append((float(t[k]), nm, "P"))
    for k, nm in (("vah", "PD_VAH"), ("val", "PD_VAL"), ("poc", "PD_POC")):
        if pd.get(k) is not None: L.append((float(pd[k]), nm, "P"))
    meta["engine_t"] = pt((eng or {}).get("updated_local"))
    d = jload(FXA, {}) or {}; g = ((d.get("symbols") or {}).get("GC")) or {}; meta["fxa_t"] = pt(d.get("updated_local"))
    if g.get("ok"):
        for k, nm in (("put_wall", "Fxa put"), ("call_wall", "Fxa call"), ("gamma_flip", "Fxa flip"), ("max_pain", "Fxa maxpain")):
            if g.get(k) is not None: L.append((float(g[k]), nm, "B"))
    ws, hdr = parse_walls()
    try: mt = dt.datetime.fromtimestamp(os.path.getmtime(WALLS))
    except Exception: mt = None
    mm = re.search(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}) UTC\+7", hdr or ""); meta["walls_t"] = pt(mm.group(1) + ":00") if mm else mt
    _otl_ok, meta["otl_age_h"] = otl_counts(meta["walls_t"], now)
    if re.search(r"neg(ative)? gamma", hdr or "", re.I): meta["reg_otl"] = "âm"
    elif re.search(r"pos(itive)? gamma", hdr or "", re.I): meta["reg_otl"] = "dương"
    hi = lo = None
    for w in ws:
        ty, st, lab, v = w["type"], STR_VN.get(str(w["strength"]).lower(), w["strength"]), str(w["label"]), w["price"]
        if ty == "EM_HI": hi = v; continue
        if ty == "EM_LO": lo = v; continue
        if ty == "CALLWALL": nm = "OTL call wall " + st
        elif ty == "PUTWALL": nm = "OTL put wall " + st
        elif ty == "MAXPAIN": nm = "OTL maxpain " + st
        elif ty == "GAMMAFLIP": nm = "OTL flip " + st
        else: nm = "OTL %s %s" % ("+GEX" if "+GEX" in lab else ("-GEX" if "-GEX" in lab else "mức"), st)
        L.append((v, nm, "B" if _otl_ok else "R"))
    if hi and lo: meta["em"] = (lo, hi)
    meta["wf_t"] = None
    try:
        last = None
        for l in open(LL_SNAP, encoding="utf-8"):
            if '"kind": "A"' in l: last = json.loads(l)
        if last:
            m2 = re.match(r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)", str(last.get("asOf", "")))
            if m2: meta["wf_t"] = dt.datetime.strptime(m2.group(1), "%Y-%m-%d %H:%M:%S") + dt.timedelta(hours=7)
            meta["reg_wf"] = {"negative_gamma": "âm", "positive_gamma": "dương"}.get(last.get("regime"), last.get("regime"))
            for k, nm in (("put", "GLD put"), ("call", "GLD call"), ("flip", "GLD flip"), ("maxpain", "GLD maxpain")):
                if last.get(k) is not None: L.append((float(last[k]), nm, "A"))
    except Exception: pass
    return L, meta

def cluster(levels, price):
    up = sorted([x for x in levels if x[0] > price and x[0] - price <= MAXD], key=lambda x: x[0])
    dn = sorted([x for x in levels if x[0] <= price and price - x[0] <= MAXD], key=lambda x: -x[0])
    def cl(lst):
        out = []
        for v, tag, fam in lst:
            if out and abs(v - out[-1]["v"]) <= CLUSTER:
                c = out[-1]; c["tags"].append(tag); c["fam"].add(fam); c["lo"] = min(c["lo"], v); c["hi"] = max(c["hi"], v)
            else: out.append({"v": v, "lo": v, "hi": v, "tags": [tag], "fam": {fam}})
        return out
    return cl(up), cl(dn)

def build_plan(price, up, dn):
    P = {}
    def zone(c): return (c["lo"], c["hi"])
    # MUA
    if dn:
        A = dn[0]; dca = dn[1] if len(dn) > 1 and (A["lo"] - dn[1]["hi"]) <= DCA_MAX else None
        low = (dca or A)["lo"]; top = A["hi"]
        P["buy"] = dict(c=A, dca=dca, sl=min(low - SLB, top - SLMIN), tp=[c["v"] for c in up[:2]], low=low)
        P["brk_dn_idx"] = 2 if dca else 1
        nxt = dn[P["brk_dn_idx"]] if len(dn) > P["brk_dn_idx"] else None
        P["brk_dn"] = dict(level=low, tp=(nxt["v"] if nxt else None), sl=low + SLMIN)
    # BAN
    if up:
        B = up[0]; dca = up[1] if len(up) > 1 and (up[1]["lo"] - B["hi"]) <= DCA_MAX else None
        high = (dca or B)["hi"]; bot = B["lo"]
        P["sell"] = dict(c=B, dca=dca, sl=max(high + SLB, bot + SLMIN), tp=[c["v"] for c in dn[:2]], high=high)
        idx = 2 if dca else 1
        nxt = up[idx] if len(up) > idx else None
        P["brk_up"] = dict(level=high, tp=(nxt["v"] if nxt else None), sl=high - SLMIN)
    return P

# ---------------- bias ----------------
def opt_vote(price, S, L, neg):
    """Giong cong push24h: neg gamma + gia duoi muc do (put wall/-GEX/BREAK_LO) -> short; gia tren muc can (call wall/BREAK_HI) -> long."""
    if price is None or S is None: return None, ""
    md = G.MAX_DIST if G else 200.0
    bs = [(lv, lb) for lv, lb in S if neg is True and price < lv and lv - price <= md]
    br = [(lv, lb) for lv, lb in L if price > lv and price - lv <= md]
    if bs and br: return 0, "options: vừa thủng đỡ vừa vượt cản"
    if bs: return -1, "thủng vùng đỡ options ~%s (gamma âm)" % g1(max(bs)[0])
    if br: return 1, "vượt vùng cản options ~%s" % g1(min(br)[0])
    return None, ""

def options_state(price, now):
    if G is None: return None, None, None
    ws, hdr = parse_walls()
    try: wm = os.path.getmtime(WALLS)
    except Exception: wm = None
    ws, hdr, wm = otl_gate(ws, hdr, wm, now)
    zones = jload(ZONES); fx = jload(FXA)
    try: fm = os.path.getmtime(FXA); age = time.time() - fm
    except Exception: age = None
    gc = ((fx or {}).get("symbols") or {}).get("GC")
    return G.levels(now, ws, hdr, wm, zones, gc, age)

def compute_bias(price, vwap, poc, bars5, now, S=None, L=None, neg=None):
    """bars5: cac nen M5 DA DONG, cu->moi, moi nen dict(c, d, vw|None). Chi dung du lieu that; xung dot -> TRUNG LAP."""
    votes = {}; why = []
    if price is not None:
        sv = None if vwap is None else (1 if price > vwap else -1 if price < vwap else 0)
        sp = None if poc is None else (1 if price > poc else -1 if price < poc else 0)
        parts = [x for x in (sv, sp) if x is not None]
        if parts:
            if all(x == 1 for x in parts): votes["PRF"] = 1; why.append("giá trên " + ("VWAP+POC" if len(parts) == 2 else ("VWAP" if sv is not None else "POC")))
            elif all(x == -1 for x in parts): votes["PRF"] = -1; why.append("giá dưới " + ("VWAP+POC" if len(parts) == 2 else ("VWAP" if sv is not None else "POC")))
            else: votes["PRF"] = 0; why.append("VWAP và POC ngược nhau")
        v, w = opt_vote(price, S, L, neg)
        if v is not None: votes["OPT"] = v; why.append(w)
        if len(bars5) >= 2:
            l2 = bars5[-2:]
            ok_up = all(b["d"] > 0 and b["c"] > (b.get("vw") or vwap or b["c"] - 1) for b in l2)
            ok_dn = all(b["d"] < 0 and b["c"] < (b.get("vw") or vwap or b["c"] + 1) for b in l2)
            if ok_up: votes["FLOW"] = 1; why.append("2 nến M5 liên tiếp đóng trên VWAP, delta mua")
            elif ok_dn: votes["FLOW"] = -1; why.append("2 nến M5 liên tiếp đóng dưới VWAP, delta bán")
    dirs = [v for v in votes.values() if v in (1, -1)]
    conflict = (0 in votes.values()) or (1 in dirs and -1 in dirs)
    res = dict(votes=votes, why=why)
    if not votes or not dirs:
        res.update(bias="TRUNG LẬP", conf="thấp", reason="KHÔNG CÓ đủ dữ liệu cùng hướng"); return res
    if conflict:
        nm = {1: "long", -1: "short", 0: "mâu thuẫn"}
        res.update(bias="TRUNG LẬP", conf="thấp", reason="xung đột: " + ", ".join("%s %s" % (GRP_NAME[k], nm[v]) for k, v in votes.items() if v is not None)); return res
    d = dirs[0]; flow_ok = votes.get("FLOW") == d
    res.update(bias="LONG" if d == 1 else "SHORT", conf=("TB" if (len(dirs) >= 2 and flow_ok) else "thấp"), reason="; ".join(why))
    res["need"] = None if res["conf"] == "TB" else "TB cần ≥2 nhóm nguồn + xác nhận dòng lệnh"
    return res

def closed_bars_from_engine(eng, now):
    out = []
    for b in (eng.get("last_bars_5m") or []):
        t = pt(b.get("t"))
        if t and t + dt.timedelta(minutes=5) <= now and b.get("delta") is not None:
            out.append(dict(c=float(b["c"]), d=float(b["delta"]), vw=None, t=t))
    return out

def bias_now(now=None):
    """Bias hien tai cho tin khac: doc bias.json do watchdog ghi (<=300s) hoac tinh lai tu engine_state."""
    now = now or dt.datetime.now()
    j = jload(BIAS_FILE)
    t = pt((j or {}).get("ts"))
    if j and t and (now - t).total_seconds() <= 300: return j
    try:
        eng = jload(ENGINE_STATE, {}) or {}; tt = eng.get("today") or {}
        up_t = pt(eng.get("last_tick_local"))
        if not up_t or (now - up_t).total_seconds() > 300: return None
        price = eng.get("last_price"); S, L, neg = options_state(price, now)
        b = compute_bias(price, tt.get("vwap"), tt.get("poc"), closed_bars_from_engine(eng, now), now, S, L, neg)
        return dict(ts=now.strftime("%Y-%m-%d %H:%M:%S"), raw=b["bias"], conf=b["conf"], reason=b["reason"], price=price, src="engine_state")
    except Exception: return None

def counter_label(direction, bias):
    """direction: long/short/MUA/BÁN/BREAK-above/below normalized by caller to 'long'|'short'."""
    try:
        if not bias or direction not in ("long", "short"): return None
        raw = bias.get("raw")
        if raw in ("LONG", "SHORT") and ((raw == "LONG") != (direction == "long")):
            return "⚠️ NGƯỢC XU HƯỚNG (bias %s, tin cậy %s) — giảm size, TP nhanh" % (raw, bias.get("conf", "thấp"))
    except Exception: pass
    return None

# ---------------- v3: ngan gon, chi gia CFD, khong ngoac, khong chu thich ----------------
EARLY_RANGE = 60.0   # vao som/DCA chi liet ke vung cach gia <= 60 diem
SCALP_RANGE = 40.0   # vung vao chinh phai cach gia <= 40 diem (neu khong co vung nao -> lay tat ca trong 150)
CT_LINE = "⚠️ NGƯỢC XU HƯỚNG · giảm size, TP nhanh"

def nopar(t):
    """Luoi an toan: bo ngoac, bo dong 'Chu thich'."""
    out = []
    for ln in str(t).split("\n"):
        if ln.strip().startswith("Chú thích"): continue
        for _ in range(3): ln = re.sub(r"\s*\(([^()]*)\)", lambda m: " · " + m.group(1).strip(), ln)
        out.append(ln.replace("( ", "").replace(" )", ""))
    return "\n".join(out)

def shift_of(basis, bsrc):
    real = basis is not None and bsrc not in (None, "mặc định", "KHÔNG CÓ")
    return (float(basis) if real else 0.0), real

NOBASIS = "KHÔNG CÓ basis CFD · giá GC"

def zpx(lo, hi, sh=0.0):
    return g1(lo - sh) if (hi - lo) < 0.5 else "%s–%s" % (g1(lo - sh), g1(hi - sh))

def counter_label(direction, bias):
    try:
        if not bias or direction not in ("long", "short"): return None
        raw = bias.get("raw")
        if raw in ("LONG", "SHORT") and ((raw == "LONG") != (direction == "long")): return CT_LINE
    except Exception: pass
    return None

# ---------------- strength ----------------
def strength(groups, flow_confirm_needed=True):
    g = set(groups)
    if len(g) >= 3 and "FLOW" in g: return "Mạnh"
    if len(g) >= 2 and "FLOW" in g: return "TB"
    return "Yếu"

def gnames(groups):
    return " + ".join(GRP_NAME[x] for x in sorted(groups, key=lambda k: "OPT PRF FLOW EXT".split().index(k))) or "KHÔNG CÓ"

def str_tag(lab, groups):
    return lab + (" · thiếu dòng lệnh" if (lab == "Yếu" and "FLOW" not in groups) else "")

# ---------------- watchdog messages ----------------
def watch_msg(direction, conds, ctx, now, basis, bsrc, opt, bias=None):
    sh, real = shift_of(basis, bsrc)
    f = lambda x: "%g" % round(x - sh, 1)
    p = ctx.get("price"); r = ctx.get("r") or 5.0
    groups = {COND_GRP.get(k, "FLOW") for k in conds}
    lab = strength(groups)
    ic = "🟥 CANH SHORT" if direction == "short" else "🟩 CANH LONG"
    L = ["%s %s · %s · %s" % (ic, f(p) if p else "KHÔNG CÓ", str_tag(lab, groups), now.strftime("%H:%M")),
         "Nguồn: watchdog · " + gnames(groups),
         "Khớp: " + "; ".join(conds.values())]
    ct = counter_label(direction, bias or bias_now(now))
    if ct: L.append(ct)
    if p and ctx.get("hi30") is not None:
        if direction == "short":
            A = max(ctx["hi30"], p + r); z0 = p + 0.5 * (A - p)
            L.append("Chờ hồi %s–%s bị từ chối rồi short · SL %s · hoặc M5 đóng dưới %s kèm bán" % (f(z0), f(A), f(A + 3), f(ctx["lo30"] - 0.5)))
        else:
            A = min(ctx["lo30"], p - r); z0 = p - 0.5 * (p - A)
            L.append("Chờ lùi %s–%s giữ được rồi long · SL %s · hoặc M5 đóng trên %s kèm mua" % (f(z0), f(A), f(A - 3), f(ctx["hi30"] + 0.5)))
    else:
        L.append("Chờ M5 xác nhận tại vùng")
    if not ctx.get("flow_ok"): L.append("Dòng lệnh KHÔNG CÓ, chỉ dựa trên options")
    if not real: L.append(NOBASIS)
    return nopar("\n".join(L))

def conflict_msg(cs, cl, now):
    return nopar("\n".join(["⏸ ĐỨNG NGOÀI · hai chiều xung đột · %s" % now.strftime("%H:%M"),
        "Nguồn: watchdog", "Short: " + "; ".join(cs.values()), "Long: " + "; ".join(cl.values())]))

def sys_tag(text):
    return nopar(text) + "\nNguồn: watchdog"

# ---------------- zonewatch message ----------------
def zone_msg(z, price, ctx, b, bsrc, when):
    now = when if isinstance(when, dt.datetime) else dt.datetime.now()
    sh, real = shift_of(b, bsrc)
    f = lambda x: g1(x - sh) if x is not None else "—"
    side = z["side"]
    if side == "BREAK":
        dr = "short" if z.get("break_dir") == "below" else "long"; rng = ("dưới %s" if dr == "short" else "trên %s") % f(z["level"]); emo, lab = "⚡", "PHÁ " + ("XUỐNG" if dr == "short" else "LÊN")
        lo = hi = z["level"]
    else:
        dr = "long" if side == "MUA" else "short"; lo, hi = z["lo"], z["hi"]; rng = zpx(lo, hi, sh); emo, lab = ("🟩", "MUA") if side == "MUA" else ("🟥", "BÁN")
    eng = jload(ENGINE_STATE, {}) or {}
    levels, meta = collect_levels(eng, now)
    near = [(tag, fam) for v, tag, fam in levels if lo - 3.0 <= v <= hi + 3.0]
    groups = {fam_group(fam) for tag, fam in near if fam_group(fam)}
    bars = closed_bars_from_engine(eng, now)
    if bars:
        d = bars[-1]["d"]
        if (dr == "long" and d > 0) or (dr == "short" and d < 0): groups.add("FLOW")
    lab_s = strength(groups)
    L = ["📍 CHẠM VÙNG · %s %s %s · %s · %s" % (emo, lab, rng, str_tag(lab_s, groups), now.strftime("%H:%M"))]
    L.append("Nguồn: zonewatch %s · %s" % (z.get("id", ""), gnames(groups)))
    plan = []
    if z.get("sl") is not None: plan.append("SL " + f(z["sl"]))
    tps = [f(t) for t in (z.get("tp1"), z.get("tp2")) if t is not None]
    if tps: plan.append("TP " + " / ".join(tps))
    if plan: L.append(" · ".join(plan))
    ct = counter_label(dr, bias_now(now))
    if ct: L.append(ct)
    if not real: L.append(NOBASIS)
    return nopar("\n".join(L))

# ---------------- external channel (ext_poller) ----------------
def ext_decorate(text, ev, an, posted_hm):
    src = ev.get("source") or "KHÔNG CÓ"; direction = ev.get("direction"); kind = ev.get("kind"); f = ev.get("fields") or {}
    groups = {"EXT"}
    align = (an or {}).get("align") or ""
    if align.startswith("cùng hướng"): groups.add("OPT")
    now = dt.datetime.now(); eng = jload(ENGINE_STATE, {}) or {}
    bars = closed_bars_from_engine(eng, now)
    if bars and direction in ("long", "short"):
        d = bars[-1]["d"]
        if (direction == "long" and d > 0) or (direction == "short" and d < 0): groups.add("FLOW")
    lab = strength(groups)
    if direction not in ("long", "short"): lab = "Yếu"
    an = an or {}; bas = an.get("basis") if an.get("cfd") is not None else None
    sh = float(bas) if bas is not None else 0.0
    dtag = {"long": " · MUA", "short": " · BÁN"}.get(direction, "")
    L = ["📡 Kênh ngoài %s%s · %s · %s" % (src, dtag, str_tag(lab, groups), posted_hm), "Nguồn: " + gnames(groups)]
    if kind == "big_trade":
        side = "mua" if f.get("side") == "buy" else "bán"; d = "Lệnh %s lớn %s lot" % (side, f.get("lots"))
        if f.get("gc") is not None: d += " quanh %s" % g1(float(f["gc"]) - sh)
        L.append(d)
    elif kind == "unusual_volume": L.append("Khối lượng vàng bất thường")
    elif kind == "fast_move": L.append("Giá vàng %s mạnh trong %s phút" % ("tăng" if (f.get("move") or 0) > 0 else "giảm", f.get("minutes") or "?"))
    elif kind == "daily_map":
        bits = []
        if f.get("short_below") is not None: bits.append("short nếu H1 đóng dưới %s" % g1(f["short_below"]))
        if f.get("long_above") is not None: bits.append("long nếu H1 đóng trên %s" % g1(f["long_above"]))
        L.append("Bản đồ phiên: " + (" · ".join(bits) if bits else "KHÔNG CÓ mức"))
    elif kind == "numbered_signal": L.append("Tín hiệu thử %s" % ("short" if direction == "short" else "long"))
    elif kind == "gamma_event": L.append("US500/NAS100: biến động options")
    elif kind in ("big_limit", "stops"): L.append("Vàng: %s trên sổ lệnh" % ("lệnh chờ lớn" if kind == "big_limit" else "cháy dừng"))
    else: L.append(re.sub(r"\s+", " ", (text.split("\n") + ["", ""])[1])[:80])
    if bas is not None and an.get("cfd") is not None: L.append("Giá %s" % g1(an["cfd"]))
    elif an.get("gc") is not None: L.append(NOBASIS)
    ct = counter_label(direction, bias_now(now)) if direction in ("long", "short") else None
    if not ct and "ngược hướng" in align: ct = CT_LINE
    if ct: L.append(ct)
    return nopar("\n".join(L))


# ---------------- pick one star zone (pre-session / bias flip) ----------------
def flow_dir_of(eng, now):
    bars = closed_bars_from_engine(eng, now)
    if len(bars) >= 2:
        l2 = bars[-2:]
        if all(b["d"] > 0 for b in l2): return 1
        if all(b["d"] < 0 for b in l2): return -1
    return 0

def pick_star(price, up, dn, bias, fdir, only_side=None):
    """Chon 1 vung vao co xac suat cao nhat: nhieu nguon doc lap trung nhat (profile / options GC / options GLD + dong lenh cung chieu),
    trong tam scalp (<=40 diem), cung chieu bias (bias trung lap -> ca 2 chieu); hoa -> gan gia nhat."""
    cands = [("buy", c) for c in dn[:4]] + [("sell", c) for c in up[:4]]
    pool = []
    for side, c in cands:
        if only_side and side != only_side: continue
        if bias == "LONG" and side != "buy": continue
        if bias == "SHORT" and side != "sell": continue
        mid = (c["lo"] + c["hi"]) / 2.0
        dist = 0.0 if c["lo"] <= price <= c["hi"] else min(abs(c["lo"] - price), abs(c["hi"] - price))
        flow = (fdir == 1 and side == "buy") or (fdir == -1 and side == "sell")
        groups = fam_groups(c["fam"]) | ({"FLOW"} if flow else set())
        conf = len([x for x in c["fam"] if x != "R"]) + (1 if flow else 0)
        pool.append(dict(side=side, c=c, dist=dist, groups=groups, conf=conf, lab=strength(groups), flow=flow))
    near = [x for x in pool if x["dist"] <= SCALP_RANGE] or pool
    if not near: return None
    best = sorted(near, key=lambda x: (-x["conf"], x["dist"]))[0]
    c = best["c"]; allv = [x["v"] for x in up + dn if x is not c]
    if best["side"] == "buy":
        best["sl"] = min(c["lo"] - SLB, c["hi"] - SLMIN); t = [v for v in allv if v > c["hi"] + SLMIN]; best["tp"] = min(t) if t else None
    else:
        best["sl"] = max(c["hi"] + SLB, c["lo"] + SLMIN); t = [v for v in allv if v < c["lo"] - SLMIN]; best["tp"] = max(t) if t else None
    best["why"] = "%d nguồn: %s" % (best["conf"], ", ".join(sorted(set(c["tags"]))[:3]) + (" + dòng lệnh" if best["flow"] else ""))
    return best

def star_line(star, sh, tag="⭐", with_str=True):
    c = star["c"]; side = "MUA" if star["side"] == "buy" else "BÁN"
    return "%s %s vào %s · SL %s · TP %s · %s" % (tag, side, zpx(c["lo"], c["hi"], sh), g1(star["sl"] - sh), g1(star["tp"] - sh) if star["tp"] is not None else "KHÔNG CÓ", str_tag(star["lab"], star["groups"])) if with_str else "%s %s vào %s · SL %s · TP %s" % (tag, side, zpx(c["lo"], c["hi"], sh), g1(star["sl"] - sh), g1(star["tp"] - sh) if star["tp"] is not None else "KHÔNG CÓ")

def zone_levels(c, side, up, dn):
    """SL ngoai vung 1 diem (toi thieu 3), TP = muc that ke tiep (khong gioi han)."""
    allv = [x["v"] for x in up + dn if x is not c]
    if side == "buy":
        sl = min(c["lo"] - SLB, c["hi"] - SLMIN); t = [v for v in allv if v > c["hi"] + SLMIN]; tp = min(t) if t else None
    else:
        sl = max(c["hi"] + SLB, c["lo"] + SLMIN); t = [v for v in allv if v < c["lo"] - SLMIN]; tp = max(t) if t else None
    return sl, tp

def early_zones(up, dn, star, price):
    out = []
    for side, lst in (("buy", dn), ("sell", up)):
        xs = [c for c in lst if not (star and c is star["c"]) and min(abs(c["lo"] - price), abs(c["hi"] - price)) <= EARLY_RANGE][:2]
        out += [(side, c) for c in xs]
    return out

def early_line(up, dn, star, sh, bias, price):
    def side(sd, nm, ctr):
        xs = [c for s_, c in early_zones(up, dn, star, price) if s_ == sd]
        if not xs: return None
        return "%s %s%s" % (nm, " / ".join(zpx(c["lo"], c["hi"], sh) for c in xs), " ⚠️ ngược xu hướng" if ctr else "")
    parts = [side("buy", "MUA", bias == "SHORT"), side("sell", "BÁN", bias == "LONG")]
    parts = [p for p in parts if p]
    return ("Vào sớm/DCA: " + " · ".join(parts)) if parts else None

def plan_json(now, sess, price, bias, conf, star, up, dn, P):
    """Luu ke hoach (gia GC goc) de watchdog bao VAO VUNG / PHA MUC."""
    zs = []; n = 0
    def zrow(kind, side, c, lab=None):
        nonlocal n; n += 1
        sl, tp = zone_levels(c, side, up, dn)
        return dict(id="Z%d" % n, kind=kind, side=side, lo=c["lo"], hi=c["hi"], sl=sl, tp=tp, fam=sorted(c["fam"]), tags=sorted(set(c["tags"]))[:3])
    if star: zs.append(zrow("star", star["side"], star["c"]))
    for side, c in early_zones(up, dn, star, price): zs.append(zrow("dca", side, c))
    brk = []
    if "brk_up" in P:
        x = P["brk_up"]; cl = next((c for c in up if abs(c["hi"] - x["level"]) < 1e-6), None)
        brk.append(dict(id="B1", dir="long", level=x["level"], sl=x["sl"], tp=x["tp"], fam=sorted(cl["fam"]) if cl else []))
    if "brk_dn" in P:
        x = P["brk_dn"]; cl = next((c for c in dn if abs(c["lo"] - x["level"]) < 1e-6), None)
        brk.append(dict(id="B2", dir="short", level=x["level"], sl=x["sl"], tp=x["tp"], fam=sorted(cl["fam"]) if cl else []))
    return dict(ts=now.strftime("%Y-%m-%d %H:%M:%S"), session=sess, price_gc=price, bias=bias, conf=conf, zones=zs, breaks=brk, levels=sorted(round(x["v"], 2) for x in up + dn))

def break_line(P, sh, bias):
    out = []
    if "brk_up" in P: out.append("Phá %s đuổi LONG%s" % (g1(P["brk_up"]["level"] - sh), " ⚠️ ngược xu hướng" if bias == "SHORT" else ""))
    if "brk_dn" in P: out.append("Thủng %s đuổi SHORT%s" % (g1(P["brk_dn"]["level"] - sh), " ⚠️ ngược xu hướng" if bias == "LONG" else ""))
    return " · ".join(out) if out else None

# ---------------- bias-change (watchdog loop) ----------------
def bias_tick(now, core, opt, cn, ctx, live, dry=False):
    """Goi trong vong 60s cua watchdog (khong them chu ky). Ghi bias.json; day 🔄 khi bias doi va giu (2 nen M5 dong lien tiep, delta cung chieu)."""
    flow_ok = bool(ctx.get("flow_ok")); st = jload(BIAS_STATE, {}) or {}
    bars = [b for b in core.bars if b["t"] >= core.floor_t]
    eng = jload(ENGINE_STATE, {}) or {}; tt = eng.get("today") or {}
    upd = pt(eng.get("updated_local")); poc = tt.get("poc") if (upd and (now - upd).total_seconds() <= 180) else None
    price = ctx.get("price") if flow_ok else None
    vwap = bars[-1].get("vw") if bars else None
    if price is None or not bars:
        if not dry: jsave(BIAS_FILE, dict(ts=now.strftime("%Y-%m-%d %H:%M:%S"), raw="KHÔNG CÓ", conf="thấp", reason="KHÔNG CÓ dữ liệu giá/dòng lệnh GC", held=st.get("held")))
        return
    b = compute_bias(price, vwap, poc, [dict(c=x["c"], d=x["d"], vw=x.get("vw"), t=x["t"]) for x in bars[-3:]], now, opt.get("S"), opt.get("L"), opt.get("neg"))
    if not dry: jsave(BIAS_FILE, dict(ts=now.strftime("%Y-%m-%d %H:%M:%S"), raw=b["bias"], conf=b["conf"], reason=b["reason"], price=price, held=st.get("held"), votes={k: v for k, v in b["votes"].items()}))
    if dry: return
    held = st.get("held"); new = b["bias"]; day = now.strftime("%Y-%m-%d")
    if held is None:
        if new in ("LONG", "SHORT"): st["held"] = new; st["since"] = now.strftime("%Y-%m-%d %H:%M:%S")
        jsave(BIAS_STATE, st); return
    if new in ("LONG", "SHORT") and new != held:
        lb = bars[-1]; sgn = 1 if new == "LONG" else -1
        ok = lb["d"] * sgn > 0 and ((lb["c"] > (lb.get("vw") or lb["c"] - 1)) if sgn == 1 else (lb["c"] < (lb.get("vw") or lb["c"] + 1)))
        cand = st.get("cand") or {}
        if cand.get("dir") != new: cand = {"dir": new, "bars": []}
        tkey = lb["t"].strftime("%Y-%m-%d %H:%M")
        if ok and tkey not in cand["bars"]: cand["bars"].append(tkey)
        st["cand"] = cand
        if len(cand["bars"]) >= 2:
            ep = now.timestamp(); dayc = st.get("day_count") or {}
            if ep - st.get("last_push", 0) >= FLIP_COOL_MIN * 60 and dayc.get(day, 0) < FLIP_MAX_DAY:
                txt = bias_msg(held, b, now, price, live, eng)
                live.emit("bias", new.lower(), txt, dict(old=held, new=new, conf=b["conf"], reason=b["reason"], price_gc=price))
                st["held"] = new; st["since"] = now.strftime("%Y-%m-%d %H:%M:%S"); st["last_push"] = ep; dayc[day] = dayc.get(day, 0) + 1; st["day_count"] = dayc; st["cand"] = {}
    else:
        st["cand"] = {}
    jsave(BIAS_STATE, st)


def bias_msg(old, b, now, price, live, eng, sample=False):
    bas = None; src = None
    try:
        bb, ss = live.basis() if live else basis_real(eng)
        if bb is not None and ss not in (None, "mặc định", "KHÔNG CÓ"): bas, src = bb, ss
    except Exception: pass
    sh = bas if bas is not None else 0.0
    new = b["bias"]; dirn = 1 if new == "LONG" else -1
    levels, meta = collect_levels(eng, now); up, dn = cluster(levels, price)
    star = pick_star(price, up, dn, new, flow_dir_of(eng, now), only_side=("buy" if new == "LONG" else "sell"))
    vs = b.get("votes") or {}
    names = [GRP_NAME[k] for k in ("PRF", "OPT", "FLOW") if vs.get(k) == dirn]
    L = ["🔄 BIAS ĐỔI: %s→%s · %s · %s" % (old, new, b["conf"], now.strftime("%H:%M")),
         "Lý do: " + b["reason"],
         "Nguồn: watchdog · " + (" + ".join(names) if names else "VWAP/profile + options + dòng lệnh"),
         star_line(star, sh, "👉", False) if star else "👉 KHÔNG CÓ vùng vào trong tầm scalp"]
    if bas is None: L.append(NOBASIS)
    return nopar("\n".join(L))


# ---------------- v4: VAO VUNG / PHA MUC (chay trong vong 15s cua watchdog, khong them chu ky) ----------------
TOUCH_PTS, REARM_PTS, REARM_MIN, PLAN_MAX_H, PLAN_MAX_DAY = 2.0, 8.0, 30, 13.0, 8
BRK_MAX_DAY = 4   # XSD-7 24/11: PHA MUC co cap rieng (khong chung PLAN_MAX_DAY=8 voi VAO VUNG); them 1 lan / muc / phien
ALERTS_LIVE = r"C:\GrokWork\watch\alerts.jsonl"
_pc = {"m": None, "v": None}

def load_plan():
    try:
        m = os.path.getmtime(PLAN_FILE)
        if _pc["m"] != m: _pc["v"] = jload(PLAN_FILE); _pc["m"] = m
        return _pc["v"]
    except Exception: return None

def open_signal(direction, now):
    """Lenh C/E cung chieu dang mo (khong DUP/ADD, in_window=1, chua co su kien final, <=240 phut). -> dict hoac None."""
    import csv
    best = None
    for ap, ep in ((BASE + r"\engine_alerts.csv", BASE + r"\engine_trade_events.csv"), (BASE + r"\shadow_v13\GC\engine_alerts.csv", BASE + r"\shadow_v13\GC\engine_trade_events.csv")):
        try:
            closed = set()
            try:
                for e in csv.DictReader(open(ep, encoding="utf-8-sig", newline="")):
                    if str(e.get("final")) == "1": closed.add(e.get("trade_id"))
            except Exception: pass
            for r in csv.DictReader(open(ap, encoding="utf-8-sig", newline="")):
                aid = r.get("alert_id") or ""
                if r.get("add_status") in ("DUP", "ADD") or str(r.get("in_window")) != "1" or aid in closed: continue
                at = r.get("alert_type"); st = "C" if at == "C_BREAKOUT" else ("E" if at == "E_SCORE4" else None)
                if not st or (r.get("direction") or "").lower() != direction: continue
                try:
                    if st == "E" and float(r.get("score") or 0) < 4: continue
                except Exception: continue
                t = pt(r.get("time_local")); age = (now - t).total_seconds() / 60 if t else None
                if t is None or age < 0 or age > 240: continue
                if best is None or t > best["t"]: best = dict(t=t, id=aid, set=st, score=r.get("score"), hm=aid[8:12] if len(aid) >= 12 else t.strftime("%H%M"))
        except Exception: pass
    return best

def last_closed_bar(core, now):
    bars = [b for b in core.bars if b["t"] >= core.floor_t]
    cur = core.cur
    if cur is not None and now >= cur["t"] + dt.timedelta(minutes=5):
        b = dict(cur); b["vw"] = (core.pv / core.v) if core.v else b["c"]; bars = bars + [b]
    return bars[-2:]

def _flow(bars, side_dir):
    return len(bars) >= 2 and all((b["d"] > 0) == (side_dir == "long") and b["d"] != 0 for b in bars[-2:])

def _plan_head_update(osig, now, what, dirlabel, lab):
    return "⚠️ CẬP NHẬT %s-%s · %s · %s %s · %s" % (osig["set"], osig["hm"], now.strftime("%H:%M"), what, dirlabel, lab)

def zone_alert_text(plan_z, price_gc, now, sh, real, bars2, bias, osig):
    dr = "long" if plan_z["side"] == "buy" else "short"; dl = "MUA" if dr == "long" else "BÁN"; emo = "🟩" if dr == "long" else "🟥"
    groups = fam_groups(plan_z["fam"])
    if _flow(bars2, dr): groups.add("FLOW")
    lab = strength(groups); star = plan_z["kind"] == "star"
    f = lambda x: g1(x - sh) if x is not None else "KHÔNG CÓ mức kế"
    entry = zpx(plan_z["lo"], plan_z["hi"], sh); what = "Vào vùng ⭐ chính" if star else "Vào vùng DCA"
    L = []
    if osig:
        L.append(_plan_head_update(osig, now, what, dl, str_tag(lab, groups)))
        L.append("Thêm %s · SL %s · TP %s" % (entry, f(plan_z["sl"]), f(plan_z["tp"])))
    else:
        L.append("📍 %s · %s %s · %s · %s" % (what.upper().replace("⭐ CHÍNH", "⭐ chính"), emo, dl, str_tag(lab, groups), now.strftime("%H:%M")))
        L.append("Vào %s · SL %s · TP %s" % (entry, f(plan_z["sl"]), f(plan_z["tp"])))
    L.append("Nguồn: " + gnames(groups))
    ct = counter_label(dr, bias)
    if ct: L.append(ct)
    if not real: L.append(NOBASIS)
    return nopar("\n".join(L))

def break_alert_text(b, close_gc, now, sh, real, bias, osig, levels=None):
    dr = b["dir"]; dl = "LONG" if dr == "long" else "SHORT"
    groups = fam_groups(b.get("fam", [])) | {"FLOW"}
    lab = strength(groups)
    f = lambda x: g1(x - sh) if x is not None else "KHÔNG CÓ mức kế"
    lv = g1(b["level"] - sh)
    # TP = muc that ke tiep CON PHIA TRUOC gia vao (muc da bi gia vuot qua thi bo)
    tp = b.get("tp")
    if levels:
        t = [v for v in levels if v > close_gc + SLMIN] if dr == "long" else [v for v in levels if v < close_gc - SLMIN]
        tp = (min(t) if dr == "long" else max(t)) if t else None
    elif tp is not None and ((dr == "long" and tp <= close_gc) or (dr == "short" and tp >= close_gc)): tp = None
    L = []
    if osig:
        L.append(_plan_head_update(osig, now, "Phá %s đuổi" % lv, dl, str_tag(lab, groups)))
        L.append("Thêm %s · SL %s · TP %s" % (g1(close_gc - sh), f(b["sl"]), f(tp)))
    else:
        L.append("⚡ PHÁ %s · đuổi %s · %s · %s" % (lv, dl, str_tag(lab, groups), now.strftime("%H:%M")))
        L.append("Vào %s · SL %s · TP %s" % (g1(close_gc - sh), f(b["sl"]), f(tp)))
    L.append("Nguồn: " + gnames(groups))
    ct = counter_label(dr, bias)
    if ct: L.append(ct)
    if not real: L.append(NOBASIS)
    return nopar("\n".join(L))

# ---- breakfix 24/11: chan PHA MUC khi nap bu / plan cu / gia da di xa muc (user duyet 24/11 09:21). VAO VUNG KHONG doi.
BRK_RESUME_GAP_S = 600      # feed mat >10 phut roi co lai = "resume" (sau sleep/khoi dong/mat feed)
BRK_PLAN_MAX_H = 8.0        # plan qua 8h: khong bao PHA MUC
BRK_FAR_MIN = 10.0          # gia dong cua da qua muc > max(10, 3 x khoang SL ke hoach) -> pha da xay ra tu truoc, khong duoi
SESS_BOUNDS = ((6, 30), (14, 0), (19, 30))
SUPP_FILE = BASE + r"\watch\alerts_suppressed.jsonl"
_feed = {"last_live": None, "live_since": None}

def _next_boundary(t):
    c = [t.replace(hour=h, minute=m, second=0, microsecond=0) + dt.timedelta(days=d) for d in (0, 1) for h, m in SESS_BOUNDS]
    return min(x for x in c if x > t)

def _cap_suppress(now, reason, plan, dry, extra):
    """XSD-7: ghi moi lan bi chan vi cap vao alerts_suppressed.jsonl."""
    rec = dict(ts=now.strftime("%Y-%m-%d %H:%M:%S"), reason=reason, plan_ts=plan.get("ts"), plan_session=plan.get("session")); rec.update(extra)
    if dry: print("[DRY plan CAP]", json.dumps(rec, ensure_ascii=False)); return
    try:
        with open(SUPP_FILE, "a", encoding="utf-8") as fh: fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception: pass

def _brk_seed(day):
    """So tin PHA MUC da gui hom nay (tu alerts.jsonl) khi chua co dem rieng."""
    n = 0
    try:
        for ln in open(ALERTS_LIVE, encoding="utf-8"):
            if '"plan_break"' in ln and ln.startswith('{"ts": "' + day):
                try:
                    o = json.loads(ln)
                    if o.get("kind") == "plan_break" and o.get("sent"): n += 1
                except Exception: pass
    except Exception: pass
    return n

def _brk_suppress(now, reason, b, lb, plan, dry, extra=None):
    rec = dict(ts=now.strftime("%Y-%m-%d %H:%M:%S"), kind="plan_break", reason=reason, id=b.get("id"), direction=b.get("dir"),
               level=b.get("level"), sl=b.get("sl"), bar_t=lb["t"].strftime("%Y-%m-%d %H:%M") if lb else None, close_gc=lb["c"] if lb else None,
               plan_ts=plan.get("ts"), plan_session=plan.get("session"))
    if extra: rec.update(extra)
    if dry: print("[DRY plan SUPPRESS]", json.dumps(rec, ensure_ascii=False)); return
    try:
        with open(SUPP_FILE, "a", encoding="utf-8") as fh: fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception: pass

def brk_guard(now, b, lb, plan, pts):
    """-> (reason|None, consume). None = cho phep bao. consume=True: danh dau muc da xu ly (khong bao lai trong plan nay)."""
    if (now - pts).total_seconds() > BRK_PLAN_MAX_H * 3600: return "plan_stale_age>%.0fh" % BRK_PLAN_MAX_H, True
    if now >= _next_boundary(pts): return "plan_stale_session %s->qua moc phien %s" % (plan.get("session"), _next_boundary(pts).strftime("%d/%m %H:%M")), True
    ls = _feed.get("live_since")
    if ls is None or lb["t"] < ls: return "backfill: bar %s truoc khi feed live lai %s" % (lb["t"].strftime("%H:%M"), ls.strftime("%H:%M:%S") if ls else "KHONG CO"), False
    far = max(BRK_FAR_MIN, 3 * abs(b["level"] - b["sl"])) if b.get("sl") is not None else BRK_FAR_MIN
    dist = (lb["c"] - b["level"]) if b["dir"] == "long" else (b["level"] - lb["c"])
    if dist > far: return "far: gia da qua muc %.1f > %.1f diem" % (dist, far), True
    return None, False

def plan_tick(now, core, live, dry=False):
    plan = load_plan()
    if not plan: return
    pts = pt(plan.get("ts"))
    if not pts or (now - pts).total_seconds() > PLAN_MAX_H * 3600: return
    lt = core.last_t; price = core.last_p if (lt is not None and (now - lt).total_seconds() <= 90) else None
    if price is not None:   # breakfix: theo doi luc feed live lai
        if _feed["last_live"] is None or (now - _feed["last_live"]).total_seconds() > BRK_RESUME_GAP_S: _feed["live_since"] = now
        _feed["last_live"] = now
    st = jload(PLAN_STATE, {}) or {}
    if st.get("plan_ts") != plan["ts"]: st = {"plan_ts": plan["ts"], "zones": {}, "brk": {}, "day": st.get("day", {}), "last_bar": None,
                                          "brkday": st.get("brkday", {}), "brklv": st.get("brklv", {}), "capl": st.get("capl", {})}
    day = now.strftime("%Y-%m-%d"); dayc = st.setdefault("day", {}); changed = False
    brkday = st.setdefault("brkday", {}); brklv = st.setdefault("brklv", {}); capl = st.setdefault("capl", {})   # XSD-7 cap rieng PHA MUC
    if day not in brkday: brkday.clear(); brkday[day] = _brk_seed(day); changed = True
    for k in [k for k in capl if k[:10] != day]: del capl[k]; changed = True
    for k in [k for k in brklv if k[:10] < (now - dt.timedelta(days=2)).strftime("%Y-%m-%d")]: del brklv[k]; changed = True
    bb = None; ss = None
    try: bb, ss = live.basis()
    except Exception: pass
    sh, real = shift_of(bb, ss); bias = bias_now(now); bars2 = last_closed_bar(core, now)
    def go(kind, direction, text, extra):
        if dry: print("[DRY plan]", kind, text.replace("\n", " / ")); return
        live.emit(kind, direction, text, extra)
    if price is not None:
        for z in plan.get("zones", []):
            s = st["zones"].setdefault(z["id"], {"armed": True, "left": False, "t": 0})
            inside = z["lo"] - TOUCH_PTS <= price <= z["hi"] + TOUCH_PTS
            dist = 0.0 if inside else min(abs(price - z["lo"]), abs(price - z["hi"]))
            if s["armed"]:
                if inside and dayc.get(day, 0) < PLAN_MAX_DAY:
                    dr = "long" if z["side"] == "buy" else "short"
                    go("plan_zone", dr, zone_alert_text(z, price, now, sh, real, bars2, bias, open_signal(dr, now)), dict(zone=z["id"], zone_kind=z["kind"], price_gc=price))
                    s.update(armed=False, left=False, t=now.timestamp()); dayc[day] = dayc.get(day, 0) + 1; changed = True
                elif inside and (day + "|Z|" + z["id"]) not in capl:   # XSD-7: log chan vi cap (1 lan / vung / ngay), hanh vi VAO VUNG giu nguyen
                    capl[day + "|Z|" + z["id"]] = now.strftime("%H:%M"); changed = True
                    _cap_suppress(now, "cap_zone: da %d/%d tin VAO VUNG hom nay" % (dayc.get(day, 0), PLAN_MAX_DAY), plan, dry,
                                  dict(kind="plan_zone", zone=z["id"], zone_kind=z["kind"], side=z["side"], price_gc=price))
            else:
                if dist > REARM_PTS and not s.get("left"): s["left"] = True; changed = True
                if s.get("left") and now.timestamp() - s.get("t", 0) >= REARM_MIN * 60: s.update(armed=True, left=False); changed = True
    if bars2:
        lb = bars2[-1]; tk = lb["t"].strftime("%Y-%m-%d %H:%M")
        if st.get("last_bar") != tk:
            st["last_bar"] = tk; changed = True
            fresh_bar = (now - (lb["t"] + dt.timedelta(minutes=5))).total_seconds() <= 600 and lb["t"] + dt.timedelta(minutes=5) > pts
            if fresh_bar:
                for b in plan.get("breaks", []):
                    if st["brk"].get(b["id"]): continue
                    up_ok = b["dir"] == "long" and lb["c"] > b["level"] and lb["d"] > 0 and (price is None or price > b["level"])
                    dn_ok = b["dir"] == "short" and lb["c"] < b["level"] and lb["d"] < 0 and (price is None or price < b["level"])
                    if up_ok or dn_ok:   # breakfix guard
                        why, consume = brk_guard(now, b, lb, plan, pts)
                        if why:
                            _brk_suppress(now, why, b, lb, plan, dry, dict(price_gc=price))
                            if consume: st["brk"][b["id"]] = "SUPP " + now.strftime("%H:%M")
                            continue
                    if up_ok or dn_ok:   # XSD-7: cap rieng PHA MUC, khong tinh vao PLAN_MAX_DAY cua VAO VUNG
                        lvk = "%s|%s|%s|%.1f" % (str(plan.get("ts"))[:10], plan.get("session"), b["dir"], float(b["level"]))
                        if lvk in brklv or brkday.get(day, 0) >= BRK_MAX_DAY:
                            why = ("cap_brk_level: muc %.1f da bao phien %s luc %s" % (b["level"], plan.get("session"), brklv[lvk])) if lvk in brklv else ("cap_brk_day: da %d/%d tin PHA MUC hom nay" % (brkday.get(day, 0), BRK_MAX_DAY))
                            _brk_suppress(now, why, b, lb, plan, dry, dict(price_gc=price))
                            st["brk"][b["id"]] = "CAP " + now.strftime("%H:%M"); continue
                        go("plan_break", b["dir"], break_alert_text(b, lb["c"], now, sh, real, bias, open_signal(b["dir"], now), plan.get("levels")), dict(level=b["level"], price_gc=lb["c"]))
                        st["brk"][b["id"]] = now.strftime("%H:%M"); brkday[day] = brkday.get(day, 0) + 1; brklv[lvk] = now.strftime("%H:%M")
    if changed and not dry: jsave(PLAN_STATE, st)
