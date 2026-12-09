# -*- coding: utf-8 -*-
"""short_msg.py (VPS 01/12/2026, lenh anh 08:46): MOI tin ra kenh user phai NGAN, chi co vung gia CFD + viec nen lam, tieng Viet de hieu.
Vi du:
  📊 VÀNG · phiên Á · 08:45 · giá 3612
  🟥 BÁN 3623–3625 · SL 3626 · TP 3612
  🟩 MUA 3601 · MUA thêm 3589
  👉 Ưu tiên bán ở 3623–3625; vượt 3625 thì đứng ngoài
Khong ma lenh, khong dong may 🤖, khong liet ke nguon, khong thuat ngu, khong ngoac don.
Ban day du cu (co dong may cho EA/demo) ghi vao C:\\GrokWork\\common\\tg_full.jsonl, KHONG gui Telegram."""
import os, re, json, datetime as dt
try:   # 07/12/2026: TP/SL theo loai tin (C:\GrokWork\common\tpsl_rules.json); loi -> nhu cu
    import tpsl_cfg as TPC
except Exception:
    TPC = None

NAME = {"XAU": "VÀNG", "US500": "SP500"}
SESS = {"asia": "phiên Á", "eu": "phiên Âu", "us": "phiên Mỹ"}
QUOTES = r"C:\GrokWork\idx_alerts\mt5_quotes.json"
PLAN = {"XAU": r"C:\GrokWork\watch\plan.json", "US500": r"C:\GrokWork\idx_alerts\watch\ES\plan.json"}
FULL_LOG = r"C:\GrokWork\common\tg_full.jsonl"
NUM = r"\d{3,5}(?:[.,]\d+)?"

def _j(p):
    try:
        with open(p, encoding="utf-8-sig") as f: return json.load(f)
    except Exception: return None

def canon(sym):
    s = str(sym or "").upper()
    return "US500" if s in ("US500", "ES", "SPX", "SP500", "US500M") else "XAU"

def quote(sym, max_age=60):
    """-> (gia CFD, basis futures-CFD) tu Exness, cu qua max_age -> (None, None)"""
    d = _j(QUOTES) or {}; a = canon(sym)
    q = (d.get("quotes") or {}).get(a) or {}; b = (d.get("basis") or {}).get(a) or {}
    def fresh(t):
        try: return (dt.datetime.now() - dt.datetime.strptime(str(t)[:19], "%Y-%m-%d %H:%M:%S")).total_seconds() <= max_age
        except Exception: return False
    px = q.get("px") if q.get("ok") and fresh(q.get("t")) else None
    bs = b.get("basis") if b.get("ok") and fresh(b.get("t")) else None
    return px, bs

def r(x):
    return str(int(round(float(x))))

def r1(x):
    """1 so le cho SL/TP da chinh theo tpsl_rules (SL hep, lam tron so nguyen sai qua nhieu)."""
    s_ = "%.1f" % float(x)
    return s_[:-2] if s_.endswith(".0") else s_

def rng(lo, hi):
    a, b = r(min(lo, hi)), r(max(lo, hi))
    return a if a == b else a + "–" + b

def _b(t):
    """1 dong trong truoc dong 👉, toi da 6 dong co chu."""
    t = re.sub(r"\n+👉", "\n\n👉", str(t))
    return t

def word(side): return "BÁN" if side in ("sell", "short", "BÁN") else "MUA"
def icon(side): return "🟥" if word(side) == "BÁN" else "🟩"

def log_full(sym, family, full, short):
    try:
        with open(FULL_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "sym": canon(sym), "family": family,
                                "full": full, "short": short}, ensure_ascii=False) + "\n")
    except Exception: pass

def no_cfd(sym, hm, what="vùng"):
    return _b("📊 %s · %s\nKHÔNG CÓ giá CFD Exness lúc này\n👉 Đứng ngoài, chưa vào lệnh theo %s" % (NAME[canon(sym)], hm, what))

MERGE_PTS = {"XAU": 3.5, "US500": 3.5}   # gop vung cung phia cach nhau khoang 3 gia
ENG = {"XAU": r"C:\GrokWork\engine_state.json", "US500": r"C:\GrokWork\engine_ES\engine_state.json"}

def eng_levels(sym):
    """Muc cau truc trong ngay tu engine (gia futures): cao/thap, VWAP, POC, VAH/VAL hom nay va hom truoc."""
    e = _j(ENG[canon(sym)]) or {}; out = []
    for k in ("today", "prior_day"):
        d = e.get(k) or {}
        for f in ("high", "low", "poc", "vah", "val", "vwap"):
            try:
                if d.get(f) is not None: out.append(float(d[f]))
            except Exception: pass
    return out
FAR_PTS = {"XAU": 25.0, "US500": 25.0}   # vung uu tien xa hon muc nay -> bo uu tien
TP_MAX_R = 4.0                          # TP xa hon 4 lan SL -> hien muc gan hon

def _risk(g):
    m = (g["lo"] + g["hi"]) / 2.0
    if g.get("sl") is None: return None
    return max(0.5, (g["sl"] - m) if g["side"] == "sell" else (m - g["sl"]))

def near_tp(side, lo, hi, sl, tp, levels, max_r=TP_MAX_R):
    """TP hien = muc doi dien gan nhat co y nghia (>= 1 lan SL) hoac TP1 engine, lay cai gan hon.
    Chi trinh bay - so cua engine giu nguyen trong tg_full.jsonl."""
    m = (lo + hi) / 2.0
    risk = None if sl is None else max(0.5, (sl - m) if side == "sell" else (m - sl))
    if risk is None: return tp
    if side == "sell": c = [x for x in levels if x <= lo - risk]
    else: c = [x for x in levels if x >= hi + risk]
    if tp is not None and ((side == "sell" and tp < m) or (side == "buy" and tp > m)): c.append(tp)
    if not c: return tp
    best = min(c, key=lambda x: abs(x - m))
    if abs(best - m) > max_r * risk:   # khong co muc nao trong 4R -> muc tieu 2R
        best = m - 2 * risk if side == "sell" else m + 2 * risk
    return best

def groups(plan, b, P, sides=("sell", "buy"), sym="XAU"):
    """Vung CFD da gop: cung phia, mep cach nhau <= MERGE_PTS -> 1 dai; SL = SL ngoai cung."""
    mg = MERGE_PTS.get(canon(sym), 3.0); out = []
    for side in sides:
        zs = []
        for z in plan.get("zones") or []:
            if z.get("side") != side: continue
            g = dict(side=side, lo=z["lo"] - b, hi=z["hi"] - b, sl=None if z.get("sl") is None else z["sl"] - b,
                     tp=None if z.get("tp") is None else z["tp"] - b, star=z.get("kind") == "star")
            mid = (g["lo"] + g["hi"]) / 2.0
            if not g["star"] and ((side == "buy" and mid >= P) or (side == "sell" and mid <= P)): continue
            zs.append(g)
        zs.sort(key=lambda g: g["lo"]); cur = None
        for g in zs:
            if cur and g["lo"] - cur["hi"] <= mg:
                cur["lo"] = min(cur["lo"], g["lo"]); cur["hi"] = max(cur["hi"], g["hi"]); cur["star"] = cur["star"] or g["star"]
                if g["sl"] is not None:
                    cur["sl"] = g["sl"] if cur["sl"] is None else (max(cur["sl"], g["sl"]) if side == "sell" else min(cur["sl"], g["sl"]))
                cur["tps"].append(g["tp"])
            else:
                cur = dict(g, tps=[g["tp"]]); out.append(cur)
    lv = sorted(set([x - b for x in (plan.get("levels") or []) + eng_levels(sym)] + [x["level"] - b for x in (plan.get("breaks") or []) if x.get("level") is not None]
                    + [(g["lo"] + g["hi"]) / 2.0 for g in out]))
    for g in out:
        tps = [t for t in g.pop("tps") if t is not None]
        if g["side"] == "sell": tps = [t for t in tps if t < g["lo"]]
        else: tps = [t for t in tps if t > g["hi"]]
        tp1 = (max(tps) if g["side"] == "sell" else min(tps)) if tps else None
        opp = [x for x in lv if not (g["lo"] - 0.01 <= x <= g["hi"] + 0.01)]
        g["tp"] = near_tp(g["side"], g["lo"], g["hi"], g["sl"], tp1, opp)
        if canon(sym) == "US500" and TPC is not None and g.get("sl") is not None:
            try:
                adj = TPC.adjust("US500_session_plan", g["side"], g["lo"], g["hi"], g["sl"])
                if adj: g["sl"], g["tp"] = adj; g["rule"] = True
            except Exception: pass
    return out

def _zl(g):
    t = "%s %s %s" % (icon(g["side"]), word(g["side"]), rng(g["lo"], g["hi"]))
    f_ = r1 if g.get("rule") else r
    if g.get("sl") is not None: t += " · SL " + f_(g["sl"])
    if g.get("tp") is not None: t += " · TP " + f_(g["tp"])
    return t

def zone_lines(plan, b, P, sides=("sell", "buy"), star=True, max_z=3, sym="XAU"):
    """-> (lines, nhom_uu_tien|None, tat_ca_nhom). Moi dong 1 vung, toi da 2 dong moi phia, 3 dong tong."""
    G = groups(plan, b, P, sides, sym)
    st = next((g for g in G if g["star"]), None) if star else None
    if st is not None:   # vung sao qua xa gia hien tai -> khong de lam vung uu tien, lay vung gan nhat
        rk = _risk(st) or 3.0; d = abs((st["lo"] + st["hi"]) / 2.0 - P)
        if d > max(8 * rk, FAR_PTS.get(canon(sym), 25.0)):
            st["star"] = False; sd = st["side"]
            near = sorted(G, key=lambda g: (g["side"] != sd, abs((g["lo"] + g["hi"]) / 2.0 - P)))   # uu tien cung phia voi vung sao
            ok_ = [g for g in near if abs((g["lo"] + g["hi"]) / 2.0 - P) <= max(8 * (_risk(g) or 3.0), FAR_PTS.get(canon(sym), 25.0))]
            st = ok_[0] if ok_ else None   # cung phia truoc, khong co thi vung gan nhat con lai
    rest = sorted([g for g in G if g is not st], key=lambda g: abs((g["lo"] + g["hi"]) / 2.0 - P))
    pick = [st] if st else []
    for g in rest:
        if len(pick) >= max_z: break
        if sum(1 for x in pick if x["side"] == g["side"]) >= 2: continue
        if abs((g["lo"] + g["hi"]) / 2.0 - P) > max(8 * (_risk(g) or 3.0), FAR_PTS.get(canon(sym), 25.0)): continue
        pick.append(g)
    pick_s = sorted(pick, key=lambda g: -g["hi"])   # gia cao truoc
    return [_zl(g) for g in pick_s], st, pick

def advice(plan, b, st, G=None):
    if not st: return "👉 Chưa có vùng đẹp, chờ giá về các vùng trên rồi mới tính"
    G = G or [st]; brk = plan.get("breaks") or []; w = word(st["side"]).lower(); z = rng(st["lo"], st["hi"])
    same = [g for g in G if g["side"] == st["side"]]
    if st["side"] == "sell":
        outer = max([g["sl"] for g in same if g.get("sl") is not None] + [g["hi"] for g in same])
        lv = [x["level"] - b for x in brk if x.get("dir") == "long" and x.get("level") is not None]
        inv = max([outer] + [x for x in lv if x > outer])
        tail = "vượt %s thì đứng ngoài" % r(inv)
    else:
        outer = min([g["sl"] for g in same if g.get("sl") is not None] + [g["lo"] for g in same])
        lv = [x["level"] - b for x in brk if x.get("dir") == "short" and x.get("level") is not None]
        inv = min([outer] + [x for x in lv if x < outer])
        tail = "thủng %s thì đứng ngoài" % r(inv)
    return "👉 Ưu tiên %s ở %s; %s" % (w, z, tail)

AV2_STATE = r"C:\GrokWork\alerts_v2\state"
MACRO_DIR = r"C:\GrokWork\macro_filter"
MACRO_MAX_H = 36

def _n(x):
    return str(int(round(float(x))))

def macro_line(sym):
    """1 dong vi mo ngan tu macro_filter latest.json (HANDOFF 07): huong vi mo + bien do hom nay + buoc DCA.
    Chi thong tin - khong doi vung, khong chan gi. Du lieu cu hon 36h / MACRO_OFF / loi -> ''."""
    try:
        if os.path.exists(os.path.join(MACRO_DIR, "MACRO_OFF")): return ""
        d = MACRO_DIR
        try:
            with open(os.path.join(MACRO_DIR, "out_dir.txt"), encoding="utf-8-sig") as f: d = f.read().strip() or MACRO_DIR
        except Exception: pass
        j = _j(os.path.join(d, "latest.json"))
        if not j: return ""
        t = dt.datetime.strptime(str(j.get("fetched_utc7"))[:19], "%Y-%m-%d %H:%M:%S")
        if (dt.datetime.now() - t).total_seconds() > MACRO_MAX_H * 3600: return ""
        if canon(sym) == "XAU":
            sc = j.get("gold_score") or 0
            lean = "nghiêng MUA" if sc > 0 else ("nghiêng BÁN" if sc < 0 else "trung tính")
            parts = ["Vĩ mô ngày " + lean]
            g = j.get("gvz")
            if g is not None:
                lab = "cao" if g >= 25 else ("thường" if g >= 15 else "thấp")
                parts.append("biên độ %s GVZ %s" % (lab, _n(g)))
            if j.get("edr"): parts.append("ngày chạy khoảng %s giá" % _n(j["edr"]))
            dg = j.get("dca_gold") or {}
            if dg.get("step") is not None:
                a, b = _n(dg["step"]), _n(dg.get("step_hi") or dg["step"])
                parts.append("bước DCA khoảng %s" % (a if a == b else a + "–" + b))
        else:
            sc = j.get("spx_weekly_score") or 0
            lean = "tuần nghiêng MUA" if sc > 0 else ("tuần nghiêng BÁN" if sc < 0 else "tuần trung tính")
            parts = ["Vĩ mô " + lean]
            v = j.get("vix"); fl = j.get("vol_flags") or {}
            if v is not None:
                hi = v >= 20 or fl.get("vix_backwardation") or fl.get("gex_negative")
                lo = v < 15 and not fl.get("vix_backwardation") and not fl.get("gex_negative")
                parts.append("VIX %s biên độ %s" % (_n(v), "cao" if hi else ("thấp" if lo else "thường")))
            ds = j.get("dca_spx") or {}
            if ds.get("step") is not None: parts.append("bước DCA khoảng %s" % _n(ds["step"]))
        return " · ".join(parts)
    except Exception:
        return ""

def bias_word(sym, plan=None):
    """Huong dang giu cua vong bias v2 (cung nguon voi tin doi huong); khong co -> bias cua ke hoach."""
    s = _j(AV2_STATE + "\\sm_%s.json" % canon(sym)) or {}
    h = str(s.get("held") or "").upper()
    if not h and plan: h = str(plan.get("bias") or "").upper()
    if h in ("LONG", "TĂNG"): return "ngắn hạn TĂNG"
    if h in ("SHORT", "GIẢM"): return "ngắn hạn GIẢM"
    if h in ("NEUTRAL", "TRUNG LẬP"): return "chưa rõ hướng"
    return ""

def plan_text(sym, plan, label=None, now=None):
    """Tin vung theo phien / tra loi '1'. plan = dict nhu watch\\plan.json, gia futures."""
    a = canon(sym); now = now or dt.datetime.now(); hm = now.strftime("%H:%M")
    px, b = quote(a)
    if px is None or b is None or not plan: return no_cfd(a, hm)
    lab = label or SESS.get(plan.get("session"), "")
    bw = bias_word(a, plan)
    L = ["📊 %s · %s%s · giá %s%s" % (NAME[a], (lab + " · ") if lab else "", hm, r(px), (" · " + bw) if bw else "")]
    zl, st, G = zone_lines(plan, b, px, sym=a); L += zl[:3]
    ml = macro_line(a)
    if ml: L.append(ml)
    L.append(advice(plan, b, st, G))
    return _b("\n".join(L))

def fresh_plan(sym, max_min=15):
    p = _j(PLAN[canon(sym)])
    try:
        if p and (dt.datetime.now() - dt.datetime.strptime(p["ts"][:19], "%Y-%m-%d %H:%M:%S")).total_seconds() <= max_min * 60: return p
    except Exception: pass
    return None

def flip_text(sym, text, direction):
    a = canon(sym); hm = dt.datetime.now().strftime("%H:%M"); px, b = quote(a)
    t = str(text or "").upper()
    neutral = direction not in ("long", "short")
    if px is None or b is None: return no_cfd(a, hm, "tin đổi hướng")
    if neutral:
        return _b("🔄 %s · %s · giá %s\nHướng chưa rõ\n👉 Đứng ngoài, chờ tin vùng tiếp theo" % (NAME[a], hm, r(px)))
    side = "sell" if direction == "short" else "buy"
    L = ["🔄 %s · đổi hướng sang %s · %s · giá %s" % (NAME[a], "GIẢM" if side == "sell" else "TĂNG", hm, r(px))]
    plan = _j(PLAN[a]); st = None
    if TPC is not None and not TPC.flip_levels(): plan = None   # 07/12: tin doi huong khong kem muc vao rieng
    if plan:
        zl, st, _G = zone_lines(plan, b, px, sides=(side,), sym=a); L += zl[:2]
        if not st and zl:
            g0 = sorted(_G, key=lambda g: abs((g["lo"] + g["hi"]) / 2.0 - px))[0]; st = dict(lo=g0["lo"], hi=g0["hi"])
    z = (rng(st["lo"], st["hi"]) if st and "lo" in st else (st or {}).get("z"))
    if side == "sell":
        L.append("👉 Ưu tiên BÁN khi giá hồi lên %s; không MUA ngược" % z if z else "👉 Chỉ tìm lệnh BÁN, không MUA ngược")
    else:
        L.append("👉 Ưu tiên MUA khi giá lùi về %s; không BÁN ngược" % z if z else "👉 Chỉ tìm lệnh MUA, không BÁN ngược")
    return _b("\n".join(L))

def clean(text, max_lines=5):
    out = []
    for ln in str(text or "").splitlines():
        s = ln.strip()
        if not s or s.startswith("🤖") or s.startswith("🔎") or re.match(r"^[A-Z_]+\|", s) or s.count("|") >= 2: continue
        if re.match(r"^(Nguồn|Tay:|Gốc |Basis|Bias|Lý do|Điểm \d|Độ mạnh|⚠️ NGƯỢC)", s): continue
        s = re.sub(r"\b(\d{3,5})[.,]\d+\b", lambda m: str(int(round(float(m.group(0).replace(",", "."))))), s)
        s = re.sub(r"\bLONG\b", "MUA", s); s = re.sub(r"\bSHORT\b", "BÁN", s)
        s = re.sub(r"\bXAU\b", "VÀNG", s); s = re.sub(r"\bUS500\b", "SP500", s)
        s = re.sub(r"\s*·\s*Độ mạnh.*$", "", s)
        if s in ("XAU", "US500", "NAS100"): continue
        s = re.sub(r"^v\d+\.\d+\s*\|\s*", "", s)
        s = re.sub(r"\b[XSN]\d{4}-\d{2}\b\s*", "", s)
        s = re.sub(r"\s*\(([^()]*)\)", lambda m: " · " + m.group(1), s).replace("(", "").replace(")", "")
        s = re.sub(r"\s*·\s*(·\s*)+", " · ", s).strip(" ·")
        out.append(s)
    return "\n".join(out[:max_lines])

REASON = [(r"CALLWALL|PUTWALL|[Tt]ường|wall", "chạm tường"), (r"GAMMA|[Ff]lip", "chạm mức lật gamma"), (r"MAXPAIN|[Mm]ax ?pain", "về mức max pain"),
          (r"\bPOC\b", "chạm vùng khớp nhiều"), (r"\bVWAP\b", "chạm VWAP"), (r"\bVAL\b", "chạm đáy vùng giá trị"), (r"\bVAH\b", "chạm đỉnh vùng giá trị"),
          (r"DELTA_DIV|[Pp]hân kỳ", "lực mua bán đảo chiều"), (r"IB_BREAK|[Pp]há biên|IB\b", "phá biên giờ đầu"),
          (r"[Pp]há|BREAK", "phá mức"), (r"SWEEP|[Qq]uét", "quét đỉnh đáy rồi quay lại"), (r"E_SCORE|SCORE", "đủ điểm tín hiệu engine")]

def reason_line(body, lo, hi):
    mb = re.search(r"phá\s+(" + NUM + ")", body)
    if mb: return "Lý do: phá %s + nến M5 đóng ngoài mức" % r(mb.group(1).replace(",", "."))
    mt = re.search(r"thủng\s+(" + NUM + ")", body)
    if mt: return "Lý do: thủng %s + nến M5 đóng ngoài mức" % r(mt.group(1).replace(",", "."))
    for rx, txt in REASON:
        if re.search(rx, body):
            if txt.startswith("chạm") or txt.startswith("về"): txt = "%s %s" % (txt, rng(lo, hi))
            return "Lý do: %s + nến M5 xác nhận" % txt
    return "Lý do: giá vào vùng đã báo %s + nến M5 xác nhận" % rng(lo, hi)

def signal_text(sym, text, family, direction=None, single=False):
    """Tin VAO LENH / cham vung / pha muc: hanh dong, vung vao, SL, TP1/TP2, 1 dong ly do, 👉. Gia trong text da la CFD."""
    a = canon(sym); hm = dt.datetime.now().strftime("%H:%M"); body = str(text or "")
    if "KHÔNG CÓ giá CFD" in body: return no_cfd(a, hm, "tin này")
    d = direction
    if d not in ("long", "short"):
        if re.search(r"\bBÁN\b|SHORT", body): d = "short"
        elif re.search(r"\bMUA\b|LONG", body): d = "long"
    m_e = re.search(r"Vào(?: thêm)?\s+(" + NUM + r")(?:\s*[–-]\s*(" + NUM + "))?", body)
    m_sl = re.search(r"SL\s+(" + NUM + ")", body); m_tp = re.search(r"TP1?\s+(" + NUM + ")", body)
    m_tp2 = re.search(r"TP2\s+(" + NUM + ")", body)
    if not m_e or d not in ("long", "short"):
        c = clean(body, 4)
        return c if c else body
    px, _ = quote(a); side = "sell" if d == "short" else "buy"
    f = lambda m: float(m.group(1).replace(",", "."))
    lo = float(m_e.group(1).replace(",", ".")); hi = float((m_e.group(2) or m_e.group(1)).replace(",", "."))
    sl = f(m_sl) if m_sl else None; tp_e = f(m_tp) if m_tp else None; tp2 = f(m_tp2) if m_tp2 else None
    tp1 = tp_e
    if single: tp2 = None   # 07/12: 1 TP duy nhat theo tpsl_rules (dung muc so lenh quan ly)
    if tp_e is not None and sl is not None and not single:
        try:
            p_ = fresh_plan(a, 240); _, b_ = quote(a)
            if p_ and b_ is not None:
                lv = [x - b_ for x in (p_.get("levels") or []) + eng_levels(a)] + [(z["lo"] + z["hi"]) / 2.0 - b_ for z in p_.get("zones") or []]
                lv = [x for x in lv if not (lo - 0.01 <= x <= hi + 0.01)]
                tp1 = near_tp(side, lo, hi, sl, tp_e, lv)
        except Exception: pass
    if not single and tp2 is None and tp_e is not None and tp1 is not None and abs(tp_e - tp1) >= 0.5: tp2 = tp_e
    f_ = r1 if single else r
    kind = {"zone": "VÀO VÙNG", "watch": "VÀO VÙNG", "break": "PHÁ MỨC", "add": "VÀO THÊM", "pre_dca": "SẮP TỚI VÙNG", "event": "TIN TỨC"}.get(family, "VÀO LỆNH")
    L = ["⚡ %s · %s %s · %s%s" % (NAME[a], kind, word(side), hm, (" · giá " + r(px)) if px else "")]
    L.append("%s %s %s%s" % (icon(side), word(side), rng(lo, hi), (" · SL " + f_(sl)) if sl is not None else ""))
    if tp1 is not None: L.append("🎯 %s %s%s" % ("TP" if single else "TP1", f_(tp1), (" · TP2 " + r(tp2)) if tp2 is not None else ""))
    L.append(reason_line(body, lo, hi))
    L.append("👉 %s quanh %s khi nến M5 xác nhận%s" % (word(side).capitalize(), rng(lo, hi), ("; sai thì cắt ở " + f_(sl)) if sl is not None else ""))
    return _b("\n".join(L))

def watch_text(sym, text, direction=None):
    """Tin CANH (chua phai lenh): vung CFD cho gia lui/hoi ve + SL + 👉 cho xac nhan, khong duoi. None neu khong doc duoc."""
    a = canon(sym); hm = dt.datetime.now().strftime("%H:%M"); t = str(text or ""); px, _ = quote(a)
    if "KHÔNG CÓ giá CFD" in t: return no_cfd(a, hm, "tin canh")
    d = direction if direction in ("long", "short") else ("short" if re.search(r"\bBÁN\b|SHORT", t) else ("long" if re.search(r"\bMUA\b|LONG", t) else None))
    m = re.search(r"chờ\s+(?:lùi|hồi|về|giá)?\s*(?:về|lên)?\s*(" + NUM + r")(?:\s*[–-]\s*(" + NUM + "))?", t)
    if not m or d is None: return None
    lo = float(m.group(1).replace(",", ".")); hi = float((m.group(2) or m.group(1)).replace(",", "."))
    ms = re.search(r"SL\s+(" + NUM + ")", t); sl = (" · SL " + r(ms.group(1).replace(",", "."))) if ms else ""
    gp = (" · giá " + r(px)) if px else ""
    if d == "long":
        return _b("🟢 %s · canh MUA · %s%s\n🟩 MUA khi lùi về %s giữ được%s\n👉 Chờ giá lùi vào vùng, nến M5 xác nhận rồi mua; không đuổi giá" % (NAME[a], hm, gp, rng(lo, hi), sl))
    return _b("🔴 %s · canh BÁN · %s%s\n🟥 BÁN khi hồi lên %s không vượt được%s\n👉 Chờ giá hồi vào vùng, nến M5 xác nhận rồi bán; không đuổi giá" % (NAME[a], hm, gp, rng(lo, hi), sl))

def follow_text(sym, text):
    """Tin quan ly lenh cua av2 (DOI SL / DONG / CANH BAO / GIU / HUY) -> 1 dong tieu de + 👉 viec lam. None = khong gui."""
    a = canon(sym); hm = dt.datetime.now().strftime("%H:%M"); t = str(text or ""); px, _ = quote(a)
    side = "BÁN" if re.search(r"\bBÁN\b", t) else ("MUA" if re.search(r"\bMUA\b", t) else "")
    gp = (" · giá " + r(px)) if px else ""
    def num(rx):
        m = re.search(rx, t); return r(m.group(1).replace(",", ".")) if m else None
    mR = re.search(r"·\s*([+-]\d+(?:\.\d)?R)\b", t); rr = (" · " + mR.group(1)) if (mR and TPC is not None and TPC.cfg().get("enabled")) else ""   # 07/12: luon kem R khi dong lenh
    if "DỜI SL" in t:
        nsl = num(r"SL\s+" + NUM + r"\s*→\s*(" + NUM + ")"); tp = num(r"TP giữ\s+(" + NUM + ")")
        L = ["🔄 %s · lệnh %s đang lãi%s · %s%s" % (NAME[a], side, rr, hm, gp),
             "👉 Dời SL về %s hòa vốn%s; muốn khóa lãi thì chốt một nửa" % (nsl or "giá vào", (", giữ TP " + tp) if tp else "")]
    elif "chạm TP" in t:
        L = ["✅ %s · lệnh %s chạm TP %s%s · %s%s" % (NAME[a], side, num(r"chạm TP\s+(" + NUM + ")") or "", rr, hm, gp), "👉 Chốt lời, đóng lệnh"]
    elif "chạm SL" in t and "hòa vốn" in t:
        L = ["⚪ %s · lệnh %s về hòa vốn %s%s · %s%s" % (NAME[a], side, num(r"chạm SL\s+(" + NUM + ")") or "", rr or " · 0R", hm, gp), "👉 Đóng lệnh hòa vốn"]
    elif "chạm SL" in t:
        L = ["❌ %s · lệnh %s chạm SL %s%s · %s%s" % (NAME[a], side, num(r"chạm SL\s+(" + NUM + ")") or "", rr, hm, gp), "👉 Đóng lệnh, không vào lại vùng này ngay"]
    elif "hết thời gian" in t or "cắt sớm" in t:
        L = ["⏱ %s · lệnh %s hết thời gian chờ%s · %s%s" % (NAME[a], side, rr, hm, gp), "👉 Chưa lãi thì đóng; đang lãi thì dời SL về hòa vốn"]
    elif "CẢNH BÁO" in t:
        L = ["⚠️ %s · lệnh %s: lực ngược chiều · %s%s" % (NAME[a], side, hm, gp),
             "👉 Giữ SL %s, không vào thêm, có thể chốt một phần" % (num(r"giữ SL\s+(" + NUM + ")") or "cũ")]
    elif "HỦY" in t:
        z = num(r"bỏ vùng\s+(" + NUM + ")")
        L = ["⚪ %s · bỏ vùng %s%s · %s" % (NAME[a], side, (" " + z) if z else "", hm), "👉 Không vào vùng này nữa"]
    else:
        return None   # GIU va loai khac: chi ghi file
    return "\n".join(L)

def shorten(res, orig_text=""):
    """Hook cuoi alert_fmt.render. Khong gui -> giu nguyen. Moi loi -> giu ban cu da lam sach."""
    if not isinstance(res, dict) or res.get("action") != "send": return res
    sym = canon(res.get("sym")); fam = str(res.get("family") or ""); kind = str(res.get("kind") or ""); full = str(res.get("text") or "")
    U = full.upper()
    H = U.splitlines()[0] if U else ""   # chi xet dong dau, khong ap cho tin v2
    if fam not in ("session_plan", "session_bias") and not kind.startswith("v2"):
        if "KẾ HOẠCH" in H or "VÙNG TRƯỚC" in H: fam = "session_plan"
        elif "BIAS TRƯỚC" in H: fam = "session_bias"
    try:
        if fam == "session_bias":
            if fresh_plan(sym):   # gop vao tin vung, khong gui rieng
                res["action"] = "block"; res["reason"] = "short_msg: bias gop vao tin vung"; new = None
            else: new = clean(full, 3)
        elif fam == "session_plan":
            p = fresh_plan(sym); new = plan_text(sym, p) if p else clean(full, 5)
        elif fam.startswith("bias") and not kind.startswith("v2"):
            res["action"] = "block"; res["reason"] = "short_msg: tin đổi bias chỉ do vòng bias v2 đăng"; new = None
        elif fam == "bias_change" or kind == "v2_flip":
            d_ = res.get("dir")
            if d_ not in ("long", "short"):
                mf = re.search(r"→\s*(TĂNG|GIẢM|TRUNG|ĐỨNG|LONG|SHORT|MUA|BÁN)", U)
                if mf: d_ = {"TĂNG": "long", "LONG": "long", "MUA": "long", "GIẢM": "short", "SHORT": "short", "BÁN": "short"}.get(mf.group(1))
            new = flip_text(sym, full, d_)
        elif fam == "watch" and re.search(r"chờ\s", full):
            new = watch_text(sym, full, res.get("dir")) or clean(full, 4)
        elif kind == "v2_sample" and full.startswith("MẪU"):
            new = full   # tin mau da dung dinh dang, gan nhan MAU
        elif kind == "v2_follow":
            new = follow_text(sym, full)
            if new is None: res["action"] = "block"; res["reason"] = "short_msg: tin giữ lệnh chỉ ghi file"
        elif kind in ("v2_neutral", "v2_resume"):
            h = full.splitlines()[0] if full else ""
            d = None if kind == "v2_neutral" else ("short" if re.search(r"GIẢM|BÁN|🔴", h) else ("long" if re.search(r"TĂNG|MUA|🟢", h) else None))
            new = flip_text(sym, full, d)
        elif kind == "v2_daily":
            new = clean(full, 40)
        elif fam in ("system", "status"):
            new = clean(full, 4)
        else:
            new = signal_text(sym, full, fam, res.get("dir"), bool(res.get("single_tp")))
    except Exception as e:
        new = clean(full, 5); res["short_err"] = type(e).__name__
    if new is not None and kind != "v2_daily": new = _b(new)
    log_full(sym, fam, full, new)
    if new is not None: res["text"] = new
    return res
