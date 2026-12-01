# -*- coding: utf-8 -*-
"""idx_msgfmt.py - Telegram format + pre-session plan + VÀO VÙNG / PHÁ MỨC for US500/NAS100.
Separate copy of the gold v4 logic. Never writes gold paths. PHÁ MỨC guard (backfill / stale plan) included.
Every outbound message is prefixed with the CFD symbol on the first line.
Displayed prices are CFD only; if no real same-minute basis, prices show as KHÔNG CÓ.
"""
import os, re, json, time, csv, datetime as dt
import idx_basis

STR_VN = {"strong": "mạnh", "medium": "tb", "weak": "yếu"}
GRP_NAME = {"OPT": "options", "PRF": "VWAP/profile", "FLOW": "dòng lệnh", "EXT": "kênh ngoài"}
SESS_BOUNDS = ((6, 30), (14, 0), (19, 30))
CT_LINE = "⚠️ ngược xu hướng"

def jload(p, default=None):
    try:
        with open(p, encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return default

def jsave(p, o):
    try:
        os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(o, f, ensure_ascii=False)
        os.replace(tmp, p)
    except Exception:
        pass

def pt(s):
    try:
        return dt.datetime.strptime(str(s)[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S")
    except Exception:
        return None

def g1(x):
    try:
        return "%g" % round(float(x), 1)
    except Exception:
        return "KHÔNG CÓ"

def nopar(t):
    out = []
    for ln in str(t).split("\n"):
        if ln.strip().startswith("Chú thích"):
            continue
        for _ in range(3):
            ln = re.sub(r"\s*\(([^()]*)\)", lambda m: " · " + m.group(1).strip(), ln)
        out.append(ln.replace("( ", "").replace(" )", ""))
    return "\n".join(out)

def with_sym(cfg, text):
    if not text:
        return text
    head = cfg["cfd"]
    t = nopar(text)
    if t.startswith(head + "\n") or t == head:
        return t
    return head + "\n" + t

def shift_of(basis, bsrc):
    real = basis is not None and bsrc not in (None, "mặc định", "KHÔNG CÓ")
    return (float(basis) if real else 0.0), real

def px(x, sh, real):
    if not real or x is None:
        return "KHÔNG CÓ"
    return g1(x - sh)

def zpx(lo, hi, sh, real):
    if not real:
        return "KHÔNG CÓ"
    return g1(lo - sh) if (hi - lo) < 0.5 else "%s–%s" % (g1(lo - sh), g1(hi - sh))

def paths(cfg):
    d = cfg["watch_dir"]
    return dict(plan=os.path.join(d, "plan.json"), plan_state=os.path.join(d, "plan_state.json"),
                bias=os.path.join(d, "bias.json"), bias_state=os.path.join(d, "bias_state.json"),
                supp=os.path.join(d, "alerts_suppressed.jsonl"))

# ---------------- levels ----------------

def load_fxa(gcfg, cfg):
    """v1 first, then fxa_levels_v2.json if v1 missing/not ok/stale. Honor fxa_max_age_s."""
    key = cfg.get("fxa_key")
    paths = []
    for pth in (gcfg.get("idx_levels"),
                os.path.join(os.path.dirname(os.path.abspath(__file__)), "idx_levels.json"),
                gcfg.get("fxa_levels"), gcfg.get("fxa_levels_v2"),
                (gcfg.get("fxa_levels") or "").replace("fxa_levels.json", "fxa_levels_v2.json")):
        if pth and pth not in paths:
            paths.append(pth)
    max_age = float(gcfg.get("fxa_max_age_s", 1800))
    ranked = []
    for pth in paths:
        if not pth or not os.path.exists(pth):
            continue
        try:
            age = time.time() - os.path.getmtime(pth)
        except Exception:
            age = None
        d = jload(pth, {}) or {}
        g = ((d.get("symbols") or {}).get(key)) or {}
        if not isinstance(g, dict):
            g = {}
        walls = g.get("put_wall") is not None or g.get("call_wall") is not None
        if walls and not g.get("ok"):
            g = dict(g); g["ok"] = True
        ranked.append((d, g, age, pth))
    fresh = [r for r in ranked if r[1].get("ok") and r[2] is not None and r[2] <= max_age]
    if fresh:
        # prefer v1 path when both are fresh
        return fresh[0]
    return ranked[0] if ranked else ({}, {}, None, None)

def merge_eng(cfg, gcfg, core, gw=None):
    """Prefer a live Core / gateway quote over a stale Sierra engine_state (e.g. 21/11).
    Never reuse a stale prior_day profile — that would invent PD_VAH/POC from a dead session.
    """
    now = dt.datetime.now()
    q = None
    if gw is not None:
        try:
            q = gw.quote(cfg["code"])
        except Exception:
            q = None
    if core is not None and core.last_t is not None and (now - core.last_t).total_seconds() <= 180:
        today = (q or {}).get("today") or {}
        last_bars = (q or {}).get("last_bars_5m") or []
        return dict(
            source=(q or {}).get("source") or "core",
            last_price=core.last_p,
            last_tick_local=core.last_t.strftime("%Y-%m-%d %H:%M:%S"),
            updated_local=now.strftime("%Y-%m-%d %H:%M:%S"),
            today=today,
            prior_day={},
            last_bars_5m=last_bars,
            status="LIVE",
            fut_live=(core.last_p, core.last_t),
        )
    if q and q.get("last_price") is not None:
        return q
    eng = jload(cfg.get("engine_state"), {}) or {}
    lt = pt((eng or {}).get("last_tick_local") or (eng or {}).get("updated_local"))
    if lt is not None and (now - lt).total_seconds() <= 180:
        return eng
    # stale engine: do not pass its today/prior_day through
    if eng:
        return dict(source="engine_stale", last_price=None, last_tick_local=eng.get("last_tick_local"),
                    today={}, prior_day={}, last_bars_5m=[], status=eng.get("status") or "STALE_DATA")
    return {}

def collect_levels(cfg, gcfg, eng, now):

    L = []; meta = {"fxa_t": None, "ext_t": None, "engine_t": None}
    t = (eng or {}).get("today") or {}; pd = (eng or {}).get("prior_day") or {}
    for k, nm in (("vah", "VAH"), ("val", "VAL"), ("poc", "POC"), ("vwap", "VWAP")):
        if t.get(k) is not None:
            L.append((float(t[k]), nm, "P"))
    for k, nm in (("vah", "PD_VAH"), ("val", "PD_VAL"), ("poc", "PD_POC")):
        if pd.get(k) is not None:
            L.append((float(pd[k]), nm, "P"))
    meta["engine_t"] = pt((eng or {}).get("updated_local"))
    d, g, fxa_age, fxa_path = load_fxa(gcfg, cfg)
    meta["fxa_t"] = pt(str((d or {}).get("updated_local") or "").replace("T", " "))
    meta["fxa_age_s"] = fxa_age
    meta["fxa_path"] = fxa_path
    age_ok = fxa_age is not None and fxa_age <= float(gcfg.get("fxa_max_age_s", 1800))
    if g.get("ok") and age_ok:
        for k, nm in (("put_wall", "Fxa put"), ("call_wall", "Fxa call"), ("gamma_flip", "Fxa flip"), ("max_pain", "Fxa maxpain")):
            if g.get(k) is not None:
                L.append((float(g[k]), nm, "B"))
        meta["fxa_sym"] = g
        if g.get("gex_available"):
            pg, cg = g.get("put_wall_gex"), g.get("call_wall_gex")
            if pg is not None or cg is not None:
                meta["reg_fxa"] = "âm" if ((pg or 0) + (cg or 0)) < 0 else "dương"
    ext = jload(gcfg["ext_levels"], {}) or {}
    meta["ext_t"] = pt(ext.get("updated_local"))
    ft = ext.get("firmtape") or {}
    ftp = pt(ft.get("posted_ict"))
    meta["ft_t"] = ftp
    fresh_ft = bool(ftp) and (now - ftp).total_seconds() <= float(gcfg.get("ext_max_age_h", 3)) * 3600
    if fresh_ft:
        for row in ft.get("rows") or []:
            if str(row.get("sym", "")).upper() in [x.upper() for x in cfg.get("ext_keys", [])]:
                for k, nm in (("put", "FT put"), ("call", "FT call"), ("flip", "FT flip")):
                    if row.get(k) is not None:
                        L.append((float(row[k]), nm, "E"))
                if row.get("gex_sign") in ("pos", "neg"):
                    meta["reg_ft"] = "dương" if row["gex_sign"] == "pos" else "âm"
    return L, meta

def cluster(cfg, levels, price):
    maxd, clw = cfg["maxd"], cfg["cluster"]
    up = sorted([x for x in levels if x[0] > price and x[0] - price <= maxd], key=lambda x: x[0])
    dn = sorted([x for x in levels if x[0] <= price and price - x[0] <= maxd], key=lambda x: -x[0])
    def cl(lst):
        out = []
        for v, tag, fam in lst:
            if out and abs(v - out[-1]["v"]) <= clw:
                c = out[-1]; c["tags"].append(tag); c["fam"].add(fam); c["lo"] = min(c["lo"], v); c["hi"] = max(c["hi"], v)
            else:
                out.append({"v": v, "lo": v, "hi": v, "tags": [tag], "fam": {fam}})
        return out
    return cl(up), cl(dn)

def cap_tp(cfg, entry, sl, tp, side):
    """XSD-8 28/11: TP scalp = gan hon giua wall doi dien dau tien trong tam (tp) va 2R (cfg tp_r), giong BTC."""
    try:
        if entry is None or sl is None: return tp
        r = abs(float(entry) - float(sl)) * float(cfg.get("tp_r", 2.0))
        if r <= 0: return tp
        t2 = float(entry) + r if side in ("buy", "long") else float(entry) - r
        if tp is None: return round(t2, 2)
        return round(min(float(tp), t2), 2) if side in ("buy", "long") else round(max(float(tp), t2), 2)
    except Exception:
        return tp

def build_plan(cfg, price, up, dn):
    P = {}; SLB, SLMIN, DCA_MAX = cfg["slb"], cfg["slmin"], cfg["dca_max"]
    if dn:
        A = dn[0]; dca = dn[1] if len(dn) > 1 and (A["lo"] - dn[1]["hi"]) <= DCA_MAX else None
        low = (dca or A)["lo"]; top = A["hi"]
        P["buy"] = dict(c=A, dca=dca, sl=min(low - SLB, top - SLMIN), tp=[c["v"] for c in up[:2]], low=low)
        P["brk_dn_idx"] = 2 if dca else 1
        nxt = dn[P["brk_dn_idx"]] if len(dn) > P["brk_dn_idx"] else None
        P["brk_dn"] = dict(level=low, tp=cap_tp(cfg, low, low + SLMIN, (nxt["v"] if nxt else None), "short"), sl=low + SLMIN)   # XSD-8
    if up:
        B = up[0]; dca = up[1] if len(up) > 1 and (up[1]["lo"] - B["hi"]) <= DCA_MAX else None
        high = (dca or B)["hi"]; bot = B["lo"]
        P["sell"] = dict(c=B, dca=dca, sl=max(high + SLB, bot + SLMIN), tp=[c["v"] for c in dn[:2]], high=high)
        idx = 2 if dca else 1
        nxt = up[idx] if len(up) > idx else None
        P["brk_up"] = dict(level=high, tp=cap_tp(cfg, high, high - SLMIN, (nxt["v"] if nxt else None), "long"), sl=high - SLMIN)   # XSD-8
    return P

def fam_groups(fams):
    m = {"B": "OPT", "E": "EXT", "P": "PRF", "A": "EXT", "R": "EXT"}
    return {m.get(x, "PRF") for x in (fams or [])}

def strength(groups, flow_confirm_needed=True):
    g = set(groups)
    if len(g) >= 3 and "FLOW" in g: return "Mạnh"
    if len(g) >= 2 and "FLOW" in g: return "TB"
    return "Yếu"

def gnames(groups):
    order = "OPT PRF FLOW EXT".split()
    return " + ".join(GRP_NAME[x] for x in sorted(groups, key=lambda k: order.index(k) if k in order else 9)) or "KHÔNG CÓ"

def str_tag(lab, groups):
    return lab + (" · thiếu dòng lệnh" if (lab == "Yếu" and "FLOW" not in groups) else "")

def score5(groups, bias_aligned=False):
    g = set(groups); s = 0
    if "OPT" in g: s += 1
    if "PRF" in g: s += 1
    if "FLOW" in g: s += 1
    if "EXT" in g: s += 1
    if bias_aligned: s += 1
    nsrc = len([x for x in g if x in ("OPT", "PRF", "FLOW", "EXT")])
    return min(5, s), nsrc

def in_push_window(now, gcfg, score, is_wall_break, direction_ok=True):
    """24h only when score>=4 and direction matches a wall break; else 14:00-20:00 UTC+7."""
    if score >= 4 and is_wall_break and direction_ok:
        return True, "24h ≥4/5 phá tường"
    a, b = gcfg.get("push_window") or ["14:00", "20:00"]
    hm = now.strftime("%H:%M")
    ok = a <= hm < b
    return ok, ("cửa sổ %s–%s" % (a, b)) if ok else ("ngoài cửa sổ %s–%s, điểm %s/5" % (a, b, score))

# ---------------- options / bias ----------------
def options_state(cfg, gcfg, price, now, meta=None):
    meta = meta or {}
    S, L, neg = [], [], None
    age = meta.get("fxa_age_s")
    g = meta.get("fxa_sym") or {}
    if g and age is not None and age <= float(gcfg.get("fxa_max_age_s", 1800)):
        if g.get("put_wall"): S.append((float(g["put_wall"]), "fxa put"))
        if g.get("call_wall"): L.append((float(g["call_wall"]), "fxa call"))
        if meta.get("reg_fxa") == "âm": neg = True
        elif meta.get("reg_fxa") == "dương": neg = False
    if meta.get("reg_ft") == "âm": neg = True if neg is None else neg
    elif meta.get("reg_ft") == "dương" and neg is None: neg = False
    return S, L, neg

def opt_vote(cfg, price, S, L, neg):
    if price is None or S is None:
        return None, ""
    md = cfg.get("push_max_dist", 200.0)
    bs = [(lv, lb) for lv, lb in (S or []) if neg is True and price < lv and lv - price <= md]
    br = [(lv, lb) for lv, lb in (L or []) if price > lv and price - lv <= md]
    if bs and br: return 0, "options: vừa thủng đỡ vừa vượt cản"
    if bs: return -1, "thủng vùng đỡ options ~%s (gamma âm)" % g1(max(bs)[0])
    if br: return 1, "vượt vùng cản options ~%s" % g1(min(br)[0])
    return None, ""

def compute_bias(cfg, price, vwap, poc, bars5, now, S=None, L=None, neg=None):
    votes = {}; why = []
    if price is not None:
        sv = None if vwap is None else (1 if price > vwap else -1 if price < vwap else 0)
        sp = None if poc is None else (1 if price > poc else -1 if price < poc else 0)
        parts = [x for x in (sv, sp) if x is not None]
        if parts:
            if all(x == 1 for x in parts): votes["PRF"] = 1; why.append("giá trên " + ("VWAP+POC" if len(parts) == 2 else ("VWAP" if sv is not None else "POC")))
            elif all(x == -1 for x in parts): votes["PRF"] = -1; why.append("giá dưới " + ("VWAP+POC" if len(parts) == 2 else ("VWAP" if sv is not None else "POC")))
            else: votes["PRF"] = 0; why.append("VWAP và POC ngược nhau")
        v, w = opt_vote(cfg, price, S, L, neg)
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
        res.update(bias="TRUNG LẬP", conf="thấp", reason="KHÔNG CÓ đủ dữ liệu cùng hướng")
    elif conflict:
        res.update(bias="TRUNG LẬP", conf="thấp", reason=" ; ".join(why) or "tín hiệu ngược nhau")
    else:
        d = dirs[0]
        res.update(bias=("LONG" if d == 1 else "SHORT"),
                   conf=("cao" if (len(dirs) >= 2 and votes.get("OPT") == d) else "trung bình"),   # XSD-8 28/11: cao can options xac nhan doc lap, VWAP+POC + 2 nen M5 chi la trung binh
                   reason=" ; ".join(why) or "KHÔNG CÓ")
    return res

def closed_bars_from_engine(eng, now):
    raw = []
    for b in (eng or {}).get("last_bars_5m") or []:
        t = pt(b.get("t") or b.get("time") or b.get("bar"))
        if t is None: continue
        try:
            raw.append(dict(t=t, c=float(b.get("c") or b.get("close")), d=float(b.get("d") or b.get("delta") or 0),
                            vw=b.get("vw") or b.get("vwap")))
        except Exception:
            pass
    raw.sort(key=lambda x: x["t"])
    # keep only the last contiguous segment (drop bars before a >10 min hole)
    keep = []
    for b in raw:
        if keep and (b["t"] - keep[-1]["t"]).total_seconds() > 10 * 60:
            keep = []
        keep.append(b)
    if keep and (now - (keep[-1]["t"] + dt.timedelta(minutes=5))).total_seconds() > 30 * 60:
        return []
    return keep

def flow_dir_of(eng, now):
    bars = closed_bars_from_engine(eng, now)
    if len(bars) < 2: return None
    a, b = bars[-2], bars[-1]
    if a["d"] > 0 and b["d"] > 0: return "long"
    if a["d"] < 0 and b["d"] < 0: return "short"
    return None

def pick_star(cfg, price, up, dn, bias, fdir, only_side=None):
    cands = []
    if only_side in (None, "buy"):
        for c in dn[:3]:
            cands.append(("buy", c))
    if only_side in (None, "sell"):
        for c in up[:3]:
            cands.append(("sell", c))
    best = None; best_s = -1
    prefer = "buy" if bias == "LONG" or fdir == "long" else ("sell" if bias == "SHORT" or fdir == "short" else None)
    for side, c in cands:
        g = fam_groups(c["fam"]); s = len(g)
        if "OPT" in g: s += 2
        if prefer == side: s += 1
        if s > best_s:
            best_s = s; best = dict(side=side, c=c, conf=("cao" if s >= 3 else "tb" if s >= 2 else "thấp"), groups=g)
    if not best: return None
    c = best["c"]; allv = [x["v"] for x in up + dn]; SLB, SLMIN = cfg["slb"], cfg["slmin"]
    if best["side"] == "buy":
        best["sl"] = min(c["lo"] - SLB, c["hi"] - SLMIN); t = [v for v in allv if v > c["hi"] + SLMIN]; best["tp"] = min(t) if t else None
    else:
        best["sl"] = max(c["hi"] + SLB, c["lo"] + SLMIN); t = [v for v in allv if v < c["lo"] - SLMIN]; best["tp"] = max(t) if t else None
    best["tp"] = cap_tp(cfg, (c["lo"] + c["hi"]) / 2.0, best["sl"], best["tp"], best["side"])   # XSD-8
    return best

def zone_levels(cfg, c, side, up, dn):
    allv = [x["v"] for x in up + dn]; SLB, SLMIN = cfg["slb"], cfg["slmin"]
    if side == "buy":
        sl = min(c["lo"] - SLB, c["hi"] - SLMIN); t = [v for v in allv if v > c["hi"] + SLMIN]; tp = min(t) if t else None
    else:
        sl = max(c["hi"] + SLB, c["lo"] + SLMIN); t = [v for v in allv if v < c["lo"] - SLMIN]; tp = max(t) if t else None
    return sl, cap_tp(cfg, (c["lo"] + c["hi"]) / 2.0, sl, tp, side)   # XSD-8

def star_line(cfg, star, sh, real, tag="⭐", with_str=True):
    c = star["c"]; dl = "MUA" if star["side"] == "buy" else "BÁN"
    lab = strength(star.get("groups") or fam_groups(c["fam"]))
    extra = " · " + str_tag(lab, star.get("groups") or fam_groups(c["fam"])) if with_str else ""
    return "%s %s vào %s · SL %s · TP %s%s" % (tag, dl, zpx(c["lo"], c["hi"], sh, real),
                                               px(star.get("sl"), sh, real), px(star.get("tp"), sh, real), extra)

def early_zones(cfg, up, dn, star, price):
    used = set()
    if star:
        used.add((star["side"], round(star["c"]["lo"], 4), round(star["c"]["hi"], 4)))
    out = []
    for side, lst in (("buy", dn[1:4] if star and star["side"] == "buy" else dn[:3]),
                      ("sell", up[1:4] if star and star["side"] == "sell" else up[:3])):
        for c in lst:
            key = (side, round(c["lo"], 4), round(c["hi"], 4))
            if key in used: continue
            used.add(key); out.append((side, c))
    # cap 2 per side
    seen = {"buy": 0, "sell": 0}; kept = []
    for side, c in out:
        if seen[side] >= 2: continue
        seen[side] += 1; kept.append((side, c))
    return kept

def early_line(cfg, up, dn, star, sh, real, bias, price):
    def side(sd, nm, ctr):
        xs = [c for s, c in early_zones(cfg, up, dn, star, price) if s == sd]
        if not xs: return None
        return "%s %s%s" % (nm, " / ".join(zpx(c["lo"], c["hi"], sh, real) for c in xs), " ⚠️ ngược xu hướng" if ctr else "")
    parts = [p for p in (side("buy", "MUA", bias == "SHORT"), side("sell", "BÁN", bias == "LONG")) if p]
    return ("Vào sớm/DCA: " + " · ".join(parts)) if parts else None

def break_line(cfg, P, sh, real, bias):
    out = []
    if "brk_up" in P: out.append("Phá %s đuổi LONG%s" % (px(P["brk_up"]["level"], sh, real), " ⚠️ ngược xu hướng" if bias == "SHORT" else ""))
    if "brk_dn" in P: out.append("Thủng %s đuổi SHORT%s" % (px(P["brk_dn"]["level"], sh, real), " ⚠️ ngược xu hướng" if bias == "LONG" else ""))
    return " · ".join(out) if out else None

def plan_json(cfg, now, sess, price, bias, conf, star, up, dn, P):
    zs = []; n = 0
    def zrow(kind, side, c):
        nonlocal n; n += 1
        sl, tp = zone_levels(cfg, c, side, up, dn)
        return dict(id="Z%d" % n, kind=kind, side=side, lo=c["lo"], hi=c["hi"], sl=sl, tp=tp,
                    fam=sorted(c["fam"]), tags=sorted(set(c["tags"]))[:3])
    if star: zs.append(zrow("star", star["side"], star["c"]))
    for side, c in early_zones(cfg, up, dn, star, price):
        zs.append(zrow("dca", side, c))
    brk = []
    if "brk_up" in P:
        x = P["brk_up"]; cl = next((c for c in up if abs(c["hi"] - x["level"]) < 1e-6), None)
        brk.append(dict(id="B1", dir="long", level=x["level"], sl=x["sl"], tp=x["tp"], fam=sorted(cl["fam"]) if cl else []))
    if "brk_dn" in P:
        x = P["brk_dn"]; cl = next((c for c in dn if abs(c["lo"] - x["level"]) < 1e-6), None)
        brk.append(dict(id="B2", dir="short", level=x["level"], sl=x["sl"], tp=x["tp"], fam=sorted(cl["fam"]) if cl else []))
    return dict(ts=now.strftime("%Y-%m-%d %H:%M:%S"), session=sess, price_fut=price, symbol=cfg["code"], cfd=cfg["cfd"],
                bias=bias, conf=conf, zones=zs, breaks=brk, levels=sorted(round(x["v"], 2) for x in up + dn))

def counter_label(direction, bias):
    try:
        raw = bias.get("raw") if isinstance(bias, dict) else bias
        if raw in ("LONG", "SHORT") and ((raw == "LONG") != (direction == "long")):
            return CT_LINE
    except Exception:
        pass
    return None

def nobasis_line():
    return "KHÔNG CÓ basis CFD"

# ---------------- alerts ----------------
def _flow(bars, side_dir):
    return len(bars) >= 2 and all((b["d"] > 0) == (side_dir == "long") and b["d"] != 0 for b in bars[-2:])

def open_signal(cfg, direction, now):
    best = None
    ap, ep = cfg.get("engine_alerts"), cfg.get("engine_events")
    try:
        closed = set()
        try:
            for e in csv.DictReader(open(ep, encoding="utf-8-sig", newline="")):
                if str(e.get("final")) == "1": closed.add(e.get("trade_id"))
        except Exception:
            pass
        for r in csv.DictReader(open(ap, encoding="utf-8-sig", newline="")):
            aid = r.get("alert_id") or ""
            if r.get("add_status") in ("DUP", "ADD") or str(r.get("in_window")) != "1" or aid in closed:
                continue
            at = r.get("alert_type"); st = "C" if at == "C_BREAKOUT" else ("E" if at == "E_SCORE4" else None)
            if not st or (r.get("direction") or "").lower() != direction: continue
            try:
                if st == "E" and float(r.get("score") or 0) < 4: continue
            except Exception:
                continue
            t = pt(r.get("time_local")); age = (now - t).total_seconds() / 60 if t else None
            if t is None or age < 0 or age > 240: continue
            if best is None or t > best["t"]:
                best = dict(t=t, id=aid, set=st, score=r.get("score"), hm=aid[8:12] if len(aid) >= 12 else t.strftime("%H%M"))
    except Exception:
        pass
    return best

def zone_alert_text(cfg, plan_z, price, now, sh, real, bars2, bias, osig):
    dr = "long" if plan_z["side"] == "buy" else "short"; dl = "MUA" if dr == "long" else "BÁN"; emo = "🟩" if dr == "long" else "🟥"
    groups = fam_groups(plan_z["fam"])
    if _flow(bars2, dr): groups.add("FLOW")
    lab = strength(groups); star = plan_z["kind"] == "star"
    entry = zpx(plan_z["lo"], plan_z["hi"], sh, real); what = "Vào vùng ⭐ chính" if star else "Vào vùng DCA"
    L = []
    if osig:
        L.append("⚠️ CẬP NHẬT %s-%s · %s · %s %s · %s" % (osig["set"], osig["hm"], now.strftime("%H:%M"), what, dl, str_tag(lab, groups)))
        L.append("Thêm %s · SL %s · TP %s" % (entry, px(plan_z["sl"], sh, real), px(plan_z["tp"], sh, real)))
    else:
        L.append("📍 %s · %s %s · %s · %s" % (what.upper().replace("⭐ CHÍNH", "⭐ chính"), emo, dl, str_tag(lab, groups), now.strftime("%H:%M")))
        L.append("Vào %s · SL %s · TP %s" % (entry, px(plan_z["sl"], sh, real), px(plan_z["tp"], sh, real)))
    L.append("Nguồn: " + gnames(groups))
    sc, nsrc = score5(groups, counter_label(dr, bias) is None and (isinstance(bias, dict) and bias.get("raw") in ("LONG", "SHORT")))
    L.append("Điểm %s/5 · %s nguồn" % (sc, nsrc))
    ct = counter_label(dr, bias)
    if ct: L.append(ct)
    if not real: L.append(nobasis_line())
    return with_sym(cfg, "\n".join(L)), sc, nsrc, groups, dr

def break_alert_text(cfg, b, close_px, now, sh, real, bias, osig, levels=None):
    dr = b["dir"]; dl = "LONG" if dr == "long" else "SHORT"
    groups = fam_groups(b.get("fam", [])) | {"FLOW"}
    lab = strength(groups)
    lv = px(b["level"], sh, real)
    tp = b.get("tp")
    if levels:
        t = [v for v in levels if v > close_px + cfg["slmin"]] if dr == "long" else [v for v in levels if v < close_px - cfg["slmin"]]
        tp = (min(t) if dr == "long" else max(t)) if t else None
    elif tp is not None and ((dr == "long" and tp <= close_px) or (dr == "short" and tp >= close_px)):
        tp = None
    tp = cap_tp(cfg, close_px, b.get("sl"), tp, dr)   # XSD-8
    L = []
    if osig:
        L.append("⚠️ CẬP NHẬT %s-%s · %s · Phá %s đuổi %s · %s" % (osig["set"], osig["hm"], now.strftime("%H:%M"), lv, dl, str_tag(lab, groups)))
        L.append("Thêm %s · SL %s · TP %s" % (px(close_px, sh, real), px(b["sl"], sh, real), px(tp, sh, real)))
    else:
        L.append("⚡ PHÁ %s · đuổi %s · %s · %s" % (lv, dl, str_tag(lab, groups), now.strftime("%H:%M")))
        L.append("Vào %s · SL %s · TP %s" % (px(close_px, sh, real), px(b["sl"], sh, real), px(tp, sh, real)))
    L.append("Nguồn: " + gnames(groups))
    sc, nsrc = score5(groups, counter_label(dr, bias) is None)
    L.append("Điểm %s/5 · %s nguồn" % (sc, nsrc))
    ct = counter_label(dr, bias)
    if ct: L.append(ct)
    if not real: L.append(nobasis_line())
    return with_sym(cfg, "\n".join(L)), sc, nsrc, groups, dr

# ---- PHÁ MỨC guard (mirror gold breakfix 24/11; VÀO VÙNG unchanged) ----
def _next_boundary(t):
    c = [t.replace(hour=h, minute=m, second=0, microsecond=0) + dt.timedelta(days=d) for d in (0, 1) for h, m in SESS_BOUNDS]
    return min(x for x in c if x > t)

def brk_guard(cfg, gcfg, now, b, lb, plan, pts, live_since):
    max_h = float(gcfg.get("brk_plan_max_h", 8))
    if (now - pts).total_seconds() > max_h * 3600:
        return "plan_stale_age>%.0fh" % max_h, True
    if now >= _next_boundary(pts):
        return "plan_stale_session %s->qua moc phien %s" % (plan.get("session"), _next_boundary(pts).strftime("%d/%m %H:%M")), True
    if live_since is None or lb["t"] < live_since:
        return "backfill: bar %s truoc khi feed live lai %s" % (lb["t"].strftime("%H:%M"), live_since.strftime("%H:%M:%S") if live_since else "KHONG CO"), False
    far = max(cfg.get("brk_far_min", 10.0), 3 * abs(b["level"] - b["sl"])) if b.get("sl") is not None else cfg.get("brk_far_min", 10.0)
    dist = (lb["c"] - b["level"]) if b["dir"] == "long" else (b["level"] - lb["c"])
    if dist > far:
        return "far: gia da qua muc %.1f > %.1f diem" % (dist, far), True
    return None, False

def last_closed_bar(core, now):
    bars = [b for b in core.bars if b["t"] >= core.floor_t]
    cur = core.cur
    if cur is not None and now >= cur["t"] + dt.timedelta(minutes=5):
        b = dict(cur); b["vw"] = (core.pv / core.v) if core.v else b["c"]; bars = bars + [b]
    return bars[-2:]

def bias_now(cfg, gcfg, now, eng=None):
    p = paths(cfg)
    b = jload(p["bias"], {}) or {}
    return b

def bias_tick(cfg, gcfg, now, core, eng, dry=False):
    pth = paths(cfg)
    flow_ok = core.last_t is not None and (now - core.last_t).total_seconds() <= 90
    price = core.last_p if flow_ok else None
    bars = [b for b in core.bars if b["t"] >= core.floor_t]
    st = jload(pth["bias_state"], {}) or {}
    if price is None or not bars:
        if not dry:
            jsave(pth["bias"], dict(ts=now.strftime("%Y-%m-%d %H:%M:%S"), raw="KHÔNG CÓ", conf="thấp",
                                    reason="KHÔNG CÓ dữ liệu giá/dòng lệnh", held=st.get("held"), cfd=cfg["cfd"]))
        return None
    levels, meta = collect_levels(cfg, gcfg, eng, now)
    S, L, neg = options_state(cfg, gcfg, price, now, meta)
    tt = (eng or {}).get("today") or {}
    vwap = bars[-1].get("vw") if bars else tt.get("vwap")
    poc = tt.get("poc")
    b = compute_bias(cfg, price, vwap, poc, [dict(c=x["c"], d=x["d"], vw=x.get("vw"), t=x["t"]) for x in bars[-3:]], now, S, L, neg)
    rec = dict(ts=now.strftime("%Y-%m-%d %H:%M:%S"), raw=b["bias"], conf=b["conf"], reason=b["reason"],
               price=price, held=st.get("held"), votes={k: v for k, v in b["votes"].items()}, cfd=cfg["cfd"])
    if not dry:
        jsave(pth["bias"], rec)
    msg = None
    held = st.get("held"); new = b["bias"]
    if held is None:
        if new in ("LONG", "SHORT"):
            st["held"] = new; st["since"] = now.strftime("%Y-%m-%d %H:%M:%S")
        if not dry: jsave(pth["bias_state"], st)
        return None
    if new in ("LONG", "SHORT") and new != held:
        # require 2 closed M5 in the new direction
        if _flow(bars[-2:], "long" if new == "LONG" else "short"):
            bb, ss = idx_basis.basis_real(cfg["cfd"], eng, gcfg.get("basis_log"), fut_live=(eng or {}).get("fut_live"))
            sh, real = shift_of(bb, ss)
            levels, meta = collect_levels(cfg, gcfg, eng, now)
            up, dn = cluster(cfg, levels, price)
            star = pick_star(cfg, price, up, dn, new, flow_dir_of(eng, now), only_side=("buy" if new == "LONG" else "sell"))  # 24/11 fmt
            lines = ["🔄 BIAS ĐỔI: %s→%s · %s · %s" % (held, new, b["conf"], now.strftime("%H:%M")),
                     "Lý do: " + b["reason"],
                     "Nguồn: watchdog · VWAP/profile + options + dòng lệnh",
                     star_line(cfg, star, sh, real, "👉", False) if star else "👉 KHÔNG CÓ vùng vào trong tầm scalp"]
            if not real: lines.append(nobasis_line())
            msg = with_sym(cfg, "\n".join(lines))
            st["held"] = new; st["since"] = now.strftime("%Y-%m-%d %H:%M:%S")
            if not dry: jsave(pth["bias_state"], st)
    return msg

def plan_tick(cfg, gcfg, now, core, eng, emit, dry=False, feed=None):
    """emit(kind, direction, text, extra). Returns None. Includes PHÁ MỨC guard."""
    pth = paths(cfg)
    plan = jload(pth["plan"])
    if not plan: return
    pts = pt(plan.get("ts"))
    if not pts or (now - pts).total_seconds() > float(gcfg.get("plan_max_h", 13)) * 3600:
        return
    lt = core.last_t
    price = core.last_p if (lt is not None and (now - lt).total_seconds() <= 90) else None
    feed = feed if feed is not None else {}
    if price is not None:
        if feed.get("last_live") is None or (now - feed["last_live"]).total_seconds() > float(gcfg.get("brk_resume_gap_s", 600)):
            feed["live_since"] = now
        feed["last_live"] = now
    st = jload(pth["plan_state"], {}) or {}
    if st.get("plan_ts") != plan["ts"]:
        st = {"plan_ts": plan["ts"], "zones": {}, "brk": {}, "day": st.get("day", {}), "last_bar": None}
    day = now.strftime("%Y-%m-%d"); dayc = st.setdefault("day", {}); changed = False
    bb, ss = idx_basis.basis_real(cfg["cfd"], eng, gcfg.get("basis_log"), fut_live=(eng or {}).get("fut_live"))
    sh, real = shift_of(bb, ss)
    bias = bias_now(cfg, gcfg, now, eng)
    bars2 = last_closed_bar(core, now)
    maxday = int(gcfg.get("plan_max_day", 8))
    if price is not None:
        for z in plan.get("zones", []):
            s = st["zones"].setdefault(z["id"], {"armed": True, "left": False, "t": 0})
            inside = z["lo"] - cfg["touch_pts"] <= price <= z["hi"] + cfg["touch_pts"]
            dist = 0.0 if inside else min(abs(price - z["lo"]), abs(price - z["hi"]))
            if s["armed"]:
                if inside and dayc.get(day, 0) < maxday:
                    dr = "long" if z["side"] == "buy" else "short"
                    text, sc, nsrc, groups, _ = zone_alert_text(cfg, z, price, now, sh, real, bars2, bias, open_signal(cfg, dr, now))
                    ok_src = nsrc >= 2
                    win, why = in_push_window(now, gcfg, sc, is_wall_break=False, direction_ok=True)
                    extra = dict(zone=z["id"], zone_kind=z["kind"], price_fut=price, score=sc, nsrc=nsrc, would_send=bool(ok_src and win), gate=why if ok_src else "thiếu nguồn độc lập")
                    if ok_src and win:
                        emit("plan_zone", dr, text, extra)
                    else:
                        emit("plan_zone_skip", dr, text, extra)
                    s.update(armed=False, left=False, t=now.timestamp()); dayc[day] = dayc.get(day, 0) + 1; changed = True
            else:
                if dist > cfg["rearm_pts"] and not s.get("left"):
                    s["left"] = True; changed = True
                if s.get("left") and now.timestamp() - s.get("t", 0) >= cfg["rearm_min"] * 60:
                    s.update(armed=True, left=False); changed = True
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
                    if up_ok or dn_ok:
                        why, consume = brk_guard(cfg, gcfg, now, b, lb, plan, pts, feed.get("live_since"))
                        if why:
                            rec = dict(ts=now.strftime("%Y-%m-%d %H:%M:%S"), kind="plan_break", reason=why, id=b.get("id"),
                                       direction=b.get("dir"), level=b.get("level"), bar_t=lb["t"].strftime("%Y-%m-%d %H:%M"),
                                       close_fut=lb["c"], plan_ts=plan.get("ts"), plan_session=plan.get("session"), cfd=cfg["cfd"])
                            emit("plan_break_suppress", b.get("dir"), "SUPPRESS PHÁ MỨC: " + why, rec)
                            if consume: st["brk"][b["id"]] = "SUPP " + now.strftime("%H:%M")
                            continue
                    if (up_ok or dn_ok) and dayc.get(day, 0) < maxday:
                        text, sc, nsrc, groups, dr = break_alert_text(cfg, b, lb["c"], now, sh, real, bias, open_signal(cfg, b["dir"], now), plan.get("levels"))
                        has_wall = "OPT" in groups or "EXT" in groups
                        win, why = in_push_window(now, gcfg, sc, is_wall_break=has_wall, direction_ok=True)
                        extra = dict(level=b["level"], price_fut=lb["c"], score=sc, nsrc=nsrc, would_send=bool(nsrc >= 2 and win), gate=why if nsrc >= 2 else "thiếu nguồn độc lập")
                        if nsrc >= 2 and win:
                            emit("plan_break", b["dir"], text, extra)
                        else:
                            emit("plan_break_skip", b["dir"], text, extra)
                        st["brk"][b["id"]] = now.strftime("%H:%M"); dayc[day] = dayc.get(day, 0) + 1
    if changed and not dry:
        jsave(pth["plan_state"], st)

def render_session(cfg, gcfg, sess, title, now, eng):
    """-> (bias_text, plan_text|None, snap|None, plan|None)"""
    lt = pt((eng or {}).get("last_tick_local")); price = (eng or {}).get("last_price")
    if price is None or lt is None or (now - lt).total_seconds() > float(gcfg.get("tick_max_age_s", 600)):
        t = "🧭 BIAS TRƯỚC %s · %s\nKHÔNG CÓ: giá cũ, tick cuối %s, không lập kế hoạch" % (
            title, now.strftime("%H:%M"), lt.strftime("%H:%M:%S") if lt else "KHÔNG CÓ")
        return with_sym(cfg, t), None, None, None
    levels, meta = collect_levels(cfg, gcfg, eng, now)
    bb, bsrc = idx_basis.basis_real(cfg["cfd"], eng, gcfg.get("basis_log"), fut_live=(eng or {}).get("fut_live"))
    sh, real = shift_of(bb, bsrc)
    up, dn = cluster(cfg, levels, price)
    P = build_plan(cfg, price, up, dn)
    tt = eng.get("today") or {}
    bars = closed_bars_from_engine(eng, now)
    S, L, neg = options_state(cfg, gcfg, price, now, meta)
    b = compute_bias(cfg, price, tt.get("vwap"), tt.get("poc"), bars, now, S, L, neg)
    star = pick_star(cfg, price, up, dn, b["bias"], flow_dir_of(eng, now))
    price_txt = px(price, sh, real)
    bias_t = "🧭 BIAS TRƯỚC %s · %s · giá %s\n%s · tin cậy %s · %s" % (
        title, now.strftime("%H:%M"), price_txt, b["bias"], b["conf"], b["reason"])
    if not real:
        bias_t += "\n" + nobasis_line()
    else:
        try: bias_t += "\nGốc ES %s · basis %s · %s" % (round(float(price), 2), round(float(bb), 2), bsrc)
        except Exception: pass
    out = ["📊 KẾ HOẠCH %s · %s" % (title, now.strftime("%H:%M"))]
    out.append(star_line(cfg, star, sh, real) if star else "⭐ KHÔNG CÓ vùng vào trong tầm scalp")
    el = early_line(cfg, up, dn, star, sh, real, b["bias"], price)
    if el: out.append(el)
    bl = break_line(cfg, P, sh, real, b["bias"])
    if bl: out.append(bl)
    srcs = ["engine"]
    if meta.get("fxa_t"):
        h = (now - meta["fxa_t"]).total_seconds() / 3600.0 if meta["fxa_t"] else 99
        srcs.append("fxa" + (" cũ %.0fh" % h if h >= 0.5 else ""))
    if meta.get("ft_t"):
        h = (now - meta["ft_t"]).total_seconds() / 3600.0
        srcs.append("FirmTape" + (" cũ %.0fh" % h if h >= 3 else ""))
    out.append("Nguồn: " + " · ".join(srcs))
    if not real:
        out.append(nobasis_line())
    snap = {"t": now.strftime("%Y-%m-%d %H:%M:%S"), "session": sess, "cfd": cfg["cfd"], "fut": price,
            "bias": b["bias"], "conf": b["conf"], "basis": bb, "basis_src": bsrc, "real": real}
    plan = plan_json(cfg, now, sess, price, b["bias"], b["conf"], star, up, dn, P)
    return with_sym(cfg, bias_t), with_sym(cfg, "\n".join(out)), snap, plan
