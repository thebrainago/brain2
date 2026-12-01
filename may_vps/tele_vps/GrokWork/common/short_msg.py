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

def _zl(z, b):
    t = "%s %s %s" % (icon(z["side"]), word(z["side"]), rng(z["lo"] - b, z["hi"] - b))
    if z.get("sl") is not None: t += " · SL " + r(z["sl"] - b)
    if z.get("tp") is not None: t += " · TP " + r(z["tp"] - b)
    return t

def zone_lines(plan, b, P, sides=("sell", "buy"), star=True, max_z=3):
    """-> (lines, star_zone_cfd|None). Moi vung 1 dong: emoji + MUA/BAN + vung gia CFD + SL/TP. Plan tinh theo futures, tru basis."""
    zs = plan.get("zones") or []; out = []; st = None
    s = next((z for z in zs if z.get("kind") == "star"), None) if star else None
    if s and s.get("side") in sides:
        st = dict(side=s["side"], lo=s["lo"] - b, hi=s["hi"] - b); out.append(_zl(s, b))
    c = []
    for z in zs:
        if z is s or z.get("side") not in sides: continue
        m = (z["lo"] + z["hi"]) / 2.0 - b
        if (z["side"] == "buy" and m < P) or (z["side"] == "sell" and m > P): c.append((abs(m - P), z))
    c.sort(key=lambda x: x[0])
    for _, z in c:
        if len(out) >= max_z: break
        ln = _zl(z, b)
        if ln not in out: out.append(ln)
    return out, st

def advice(plan, b, st):
    if not st: return "👉 Chưa có vùng đẹp, chờ giá về các vùng trên rồi mới tính"
    brk = plan.get("breaks") or []; w = word(st["side"]).lower(); z = rng(st["lo"], st["hi"])
    if st["side"] == "sell":
        lv = next((x["level"] for x in brk if x.get("dir") == "long"), None)
        tail = ("vượt %s thì đứng ngoài" % r(lv - b)) if lv is not None else "giá vượt SL thì đứng ngoài"
    else:
        lv = next((x["level"] for x in brk if x.get("dir") == "short"), None)
        tail = ("thủng %s thì đứng ngoài" % r(lv - b)) if lv is not None else "giá thủng SL thì đứng ngoài"
    return "👉 Ưu tiên %s ở %s; %s" % (w, z, tail)

def plan_text(sym, plan, label=None, now=None):
    """Tin vung theo phien / tra loi '1'. plan = dict nhu watch\\plan.json, gia futures."""
    a = canon(sym); now = now or dt.datetime.now(); hm = now.strftime("%H:%M")
    px, b = quote(a)
    if px is None or b is None or not plan: return no_cfd(a, hm)
    lab = label or SESS.get(plan.get("session"), "")
    L = ["📊 %s · %s%s · giá %s" % (NAME[a], (lab + " · ") if lab else "", hm, r(px))]
    zl, st = zone_lines(plan, b, px); L += zl[:3]; L.append(advice(plan, b, st))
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
    neutral = direction not in ("long", "short") or "ĐỨNG NGOÀI" in t or "TRUNG LẬP" in t
    if px is None or b is None: return no_cfd(a, hm, "tin đổi hướng")
    if neutral:
        return _b("🔄 %s · %s · giá %s\nHướng chưa rõ\n👉 Đứng ngoài, chờ tin vùng tiếp theo" % (NAME[a], hm, r(px)))
    side = "sell" if direction == "short" else "buy"
    L = ["🔄 %s · đổi hướng sang %s · %s · giá %s" % (NAME[a], "GIẢM" if side == "sell" else "TĂNG", hm, r(px))]
    plan = _j(PLAN[a]); st = None
    if plan:
        zl, st = zone_lines(plan, b, px, sides=(side,)); L += zl[:2]
        if not st and zl:
            m = re.search(NUM + r"(?:–" + NUM + ")?", zl[0].split(" ", 2)[2]); st = dict(z=m.group(0) if m else None)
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
        if not s or s.startswith("🤖") or re.match(r"^[A-Z_]+\|", s) or s.count("|") >= 2: continue
        if re.match(r"^(Nguồn|Tay:|Gốc |Basis|Bias v2|Lý do|Điểm \d)", s): continue
        if s in ("XAU", "US500", "NAS100"): continue
        s = re.sub(r"^v\d+\.\d+\s*\|\s*", "", s)
        s = re.sub(r"\b[XSN]\d{4}-\d{2}\b\s*", "", s)
        s = re.sub(r"\s*\(([^()]*)\)", lambda m: " · " + m.group(1), s).replace("(", "").replace(")", "")
        s = re.sub(r"\s*·\s*(·\s*)+", " · ", s).strip(" ·")
        out.append(s)
    return "\n".join(out[:max_lines])

def signal_text(sym, text, family, direction=None):
    """Tin bat ngo / cham vung / pha muc / engine: 1 dong vung + 1 dong viec lam. Gia trong text da la CFD."""
    a = canon(sym); hm = dt.datetime.now().strftime("%H:%M"); body = str(text or "")
    if "KHÔNG CÓ giá CFD" in body: return no_cfd(a, hm, "tin này")
    d = direction
    if d not in ("long", "short"):
        if re.search(r"\bBÁN\b|SHORT", body): d = "short"
        elif re.search(r"\bMUA\b|LONG", body): d = "long"
    m_e = re.search(r"Vào(?: thêm)?\s+(" + NUM + r")(?:\s*[–-]\s*(" + NUM + "))?", body)
    m_sl = re.search(r"SL\s+(" + NUM + ")", body); m_tp = re.search(r"TP1?\s+(" + NUM + ")", body)
    if not m_e or d not in ("long", "short"):
        c = clean(body, 4)
        return c if c else body
    px, _ = quote(a); side = "sell" if d == "short" else "buy"
    lo = float(m_e.group(1).replace(",", ".")); hi = float((m_e.group(2) or m_e.group(1)).replace(",", "."))
    kind = {"zone": "giá vào vùng", "watch": "giá vào vùng", "break": "giá phá mức", "add": "vào thêm",
            "pre_dca": "sắp tới vùng", "event": "tin tức"}.get(family, "tín hiệu")
    L = ["⚡ %s · %s %s · %s%s" % (NAME[a], kind, word(side), hm, (" · giá " + r(px)) if px else "")]
    t = "%s %s %s" % (icon(side), word(side), rng(lo, hi))
    if m_sl: t += " · SL " + r(m_sl.group(1).replace(",", "."))
    if m_tp: t += " · TP " + r(m_tp.group(1).replace(",", "."))
    L.append(t)
    L.append("👉 %s quanh %s khi nến M5 xác nhận; sai thì cắt ở SL" % (word(side).capitalize(), rng(lo, hi)) if m_sl
             else "👉 %s quanh %s khi nến M5 xác nhận" % (word(side).capitalize(), rng(lo, hi)))
    return _b("\n".join(L))

def shorten(res, orig_text=""):
    """Hook cuoi alert_fmt.render. Khong gui -> giu nguyen. Moi loi -> giu ban cu da lam sach."""
    if not isinstance(res, dict) or res.get("action") != "send": return res
    sym = canon(res.get("sym")); fam = str(res.get("family") or ""); kind = str(res.get("kind") or ""); full = str(res.get("text") or "")
    U = full.upper()
    if fam not in ("session_plan", "session_bias") and kind != "v2_daily":
        if "KẾ HOẠCH" in U or "VÙNG TRƯỚC" in U: fam = "session_plan"
        elif "BIAS TRƯỚC" in U: fam = "session_bias"
    try:
        if fam == "session_bias":
            if fresh_plan(sym):   # gop vao tin vung, khong gui rieng
                res["action"] = "block"; res["reason"] = "short_msg: bias gop vao tin vung"; new = None
            else: new = clean(full, 3)
        elif fam == "session_plan":
            p = fresh_plan(sym); new = plan_text(sym, p) if p else clean(full, 5)
        elif fam == "bias_change" or kind == "v2_flip":
            new = flip_text(sym, full, res.get("dir"))
        elif kind == "v2_daily":
            new = clean(full, 40)
        elif fam in ("system", "status"):
            new = clean(full, 4)
        else:
            new = signal_text(sym, full, fam, res.get("dir"))
    except Exception as e:
        new = clean(full, 5); res["short_err"] = type(e).__name__
    if new is not None and kind != "v2_daily": new = _b(new)
    log_full(sym, fam, full, new)
    if new is not None: res["text"] = new
    return res
