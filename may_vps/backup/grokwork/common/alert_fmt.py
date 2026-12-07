# alert_fmt.py — common compact formatter + guards for every Telegram alert (24/11/2026, user approved 14:28 UTC+7).
# - Colored bias icon on line 1 (🟢 tăng / 🔴 giảm / 🟡 trung lập), compact Entry · SL · TP in CFD + 1 reason line.
# - Blocks (logs, does not send) any message whose entry/price fields are missing ("KHÔNG CÓ").
# - Bias-change debounce (per symbol): ignore same-bias repeats, 30' cooldown, 6/day; a suppressed flip is kept as
#   "pending" and re-checked by dca_watch.py after the cooldown.
# - Keeps a signal book (sent signals + plan/DCA levels, CFD prices) used by dca_watch.py for "VÙNG DCA" alerts.
# Never reads/prints/logs a Telegram token. No orders. Fails open: any formatter error -> original text is sent.
# 24/11/2026: MUTE_NAS100 flag (delete the file to unmute). Muted NAS100 texts are logged to tg_muted.jsonl, not sent.
from __future__ import annotations
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STATE_PATH = os.path.join(HERE, "alert_state.json")
FINAL_LOG = os.path.join(HERE, "tg_final.jsonl")
BLOCK_LOG = os.path.join(HERE, "tg_blocked.jsonl")
FMT_LOG = os.path.join(HERE, "alert_fmt.log")
MT5_QUOTES = r"C:\GrokWork\idx_alerts\mt5_quotes.json"
if HERE not in sys.path:
    sys.path.insert(0, HERE)
try:
    import cfd_fallback as _CF   # 28/11 t162: MT5 -> (Investing) -> TradingView; khong bao gio gia GC
except Exception:
    _CF = None
XAU_BIAS = r"C:\GrokWork\watch\bias.json"
IDX_STATUS = r"C:\GrokWork\idx_alerts\status.json"
DISABLE_FLAG = os.path.join(HERE, "ALERT_FMT_OFF")   # create this file -> pass-through (original text, no guards)
MUTE_FLAG = os.path.join(HERE, "MUTE_NAS100")        # 24/11/2026: create this file -> do not send NAS100 (log to tg_muted.jsonl)
MUTE_LOG = os.path.join(HERE, "tg_muted.jsonl")
MUTE_SYMS = {"NAS100"}

ICON = {"long": "🟢", "short": "🔴", "neutral": "🟡"}
WORD = {"long": "TĂNG", "short": "GIẢM", "neutral": "TRUNG LẬP"}
ACT = {"long": "MUA", "short": "BÁN"}
LABEL = {"XAU": "XAU", "US500": "US500", "NAS100": "NAS100", "BTCUSD": "BTC", "system": "HỆ THỐNG"}
ALIAS = {"XAU": "XAU", "XAUUSD": "XAU", "GC": "XAU", "GOLD": "XAU", "US500": "US500", "ES": "US500", "SP500": "US500",
         "NAS100": "NAS100", "NQ": "NAS100", "US100": "NAS100", "BTCUSD": "BTCUSD", "BTC": "BTCUSD", "SYSTEM": "system"}
BIAS_COOL_MIN = 30
BIAS_MAX_DAY = 6
SIG_MAX_H = 12.0
LVL_MAX_H = 13.0
FILL_FAMS = ("zone", "break", "engine", "add", "bias")   # DCAFIX 24/11: alerts treated as real entries ("watch" = pending setup)

NUM = r"\d+(?:\.\d+)?"
RNG = NUM + r"(?:\s*[–-]\s*" + NUM + r")?"
MISSING_RE = re.compile(r"(?:\b[Vv]ào|\bSL|\bTP|\b[Gg]iá|\bThủng|\bPhá|\bTHÊM|\bThêm|\bMUA|\bBÁN|\bDCA)\s*:?\s*(?:KHÔNG CÓ|None|nan|\?)(?!\s*(?:mức kế|vùng|đủ))")
BAD_NUM_RE = re.compile(r"(?:[Vv]ào|SL|TP)\s+(?:None|nan|NaN)\b")


def now_local():
    return dt.datetime.now()


def canon(sym):
    s = str(sym or "XAU").strip()
    return ALIAS.get(s.upper(), s)


def is_muted(symbol):
    """True when C:\\GrokWork\\common\\MUTE_NAS100 exists and symbol canonicalizes to NAS100.
    Delete the file to unmute immediately. No Telegram send happens for a muted symbol."""
    try:
        return (canon(symbol) in MUTE_SYMS and os.path.exists(MUTE_FLAG)) or os.path.exists(os.path.join(HERE, "MUTE_%s" % canon(symbol)))   # XSD-8 28/11: co MUTE_<SYM> (vd MUTE_BTCUSD) -> tat
    except Exception:
        return False


def record_mute(res, origin=""):
    rec = dict(ts=now_local().strftime("%Y-%m-%d %H:%M:%S"), status="MUTED",
               sym=res.get("sym"), action="mute", reason=res.get("reason") or "MUTE_NAS100",
               family=res.get("family"), kind=res.get("kind"), origin=origin,
               orig_sha=res.get("orig_sha"), text=res.get("text"),
               text_len=len(res.get("text") or ""))
    _append(MUTE_LOG, rec)
    flog("MUTED %s %s origin=%s" % (res.get("sym"), res.get("family") or res.get("kind"), origin))


def _jload(p, d=None):
    try:
        with open(p, encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return d


def _jsave(p, o):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def _append(p, rec, cap=3_000_000):
    try:
        if os.path.exists(p) and os.path.getsize(p) > cap:
            os.replace(p, p + ".1")
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


def flog(msg):
    try:
        if os.path.exists(FMT_LOG) and os.path.getsize(FMT_LOG) > 1_000_000:
            os.replace(FMT_LOG, FMT_LOG + ".1")
        with open(FMT_LOG, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (now_local().strftime("%Y-%m-%d %H:%M:%S"), msg))
    except Exception:
        pass


def fnum(s):
    try:
        return float(str(s).replace(",", ""))
    except Exception:
        return None


def g(x, sym="XAU"):
    if x is None:
        return "—"
    nd = 0 if sym == "BTCUSD" else (1 if sym in ("XAU", "US500") else 1)
    s = ("%." + str(nd) + "f") % (x + (1e-7 if x >= 0 else -1e-7))   # DCAFIX: half-up (3642.15 -> 3642.2)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def rng_mid(s):
    if s is None:
        return None
    p = [fnum(x) for x in re.split(r"\s*[–-]\s*", str(s).strip()) if fnum(x) is not None]
    return sum(p) / len(p) if p else None


# ---------------- live basis (futures/GC minus CFD) for messages printed in futures prices ----------------
def cfd_px(sym):
    q = _jload(MT5_QUOTES, {}) or {}
    r = (q.get("quotes") or {}).get(sym) or {}
    try:
        t = dt.datetime.strptime(str(r.get("t"))[:19], "%Y-%m-%d %H:%M:%S")
        if r.get("ok") and (now_local() - t).total_seconds() <= 120:
            return float(r.get("px"))
    except Exception:
        pass
    try:
        if _CF is not None:
            q = _CF.quote(sym)
            if q and not q.get("delayed"):
                return float(q["px"])
    except Exception:
        pass
    return None


def fut_px(sym):
    try:
        if sym == "XAU":
            b = _jload(XAU_BIAS, {}) or {}
            t = dt.datetime.strptime(str(b.get("ts"))[:19], "%Y-%m-%d %H:%M:%S")
            if (now_local() - t).total_seconds() <= 120 and b.get("price"):
                return float(b["price"])
        elif sym in ("US500", "NAS100"):
            st = _jload(IDX_STATUS, {}) or {}
            for r in st.get("syms") or []:
                if r.get("cfd") == sym and r.get("last_price"):
                    t = dt.datetime.strptime(str(r.get("last_tick"))[:19], "%Y-%m-%d %H:%M:%S")
                    if (now_local() - t).total_seconds() <= 120:
                        return float(r["last_price"])
    except Exception:
        pass
    try:   # VPS 01/12: du phong = engine_state (GC: C:\\GrokWork\\engine_state.json, ES: engine_ES)
        p = {"XAU": r"C:\GrokWork\engine_state.json", "US500": r"C:\GrokWork\engine_ES\engine_state.json"}.get(sym)
        st = _jload(p, {}) if p else {}
        t = dt.datetime.strptime(str(st.get("last_tick_local"))[:19], "%Y-%m-%d %H:%M:%S")
        if st.get("last_price") and (now_local() - t).total_seconds() <= 120:
            return float(st["last_price"])
    except Exception:
        pass
    return None


def basis_block(sym, max_age=60):
    """VPS 01/12: khoi basis do cfd_quotes.py (Exness demo) ghi: futures live - mid CFD, do tung lan. -> dict hoac None."""
    q = _jload(MT5_QUOTES, {}) or {}
    b = (q.get("basis") or {}).get(sym) or {}
    try:
        t = dt.datetime.strptime(str(b.get("t"))[:19], "%Y-%m-%d %H:%M:%S")
        if b.get("ok") and b.get("basis") is not None and (now_local() - t).total_seconds() <= max_age:
            return b
    except Exception:
        pass
    return None


def live_basis(sym):
    bb = basis_block(sym)
    if bb is not None:
        return float(bb["basis"])
    c, f = cfd_px(sym), fut_px(sym)
    if c is None and f is not None and sym == "US500" and _CF is not None:
        try:
            tb, _ts = _CF.tv_basis(sym)
            if tb is not None and abs(tb) <= 80:
                return tb
        except Exception:
            pass
    if c is None or f is None:
        return None
    b = f - c
    lo, hi = {"XAU": (-20, 80), "US500": (-80, 80), "NAS100": (-400, 400)}.get(sym, (0, 0))   # VPS: GCG7 contango ~+25
    return b if lo <= b <= hi else None


# ---------------- parsing ----------------
def family_of(t):
    if "BIAS ĐỔI" in t:
        return "bias_change"
    if "BIAS TRƯỚC PHIÊN" in t:
        return "session_bias"
    if "KẾ HOẠCH PHIÊN" in t:
        return "session_plan"
    if "VÙNG TRƯỚC PHIÊN" in t:
        return "snapshot"
    if re.search(r"Feed .* mất|mất từ|hệ thống đang mù|feed_stale|Feed GC", t) and "Vào" not in t:
        return "system"
    if "ĐỨNG NGOÀI" in t:
        return "conflict"
    if "CẬP NHẬT" in t and re.search(r"Chạm SL|Chạm TP|Đạt \+1R|hết giờ|Hết giờ|cảnh báo|CẢNH BÁO|trạng thái|P/L", t):
        return "event"
    if "CẬP NHẬT" in t and (re.search(r"\bThêm\s+" + NUM, t) or "DỒN LỆNH" in t):
        return "add"
    if "VÀO VÙNG" in t or "CHẠM VÙNG" in t:
        return "zone"
    if "⚡ PHÁ" in t:
        return "break"
    if re.search(r"CANH (SHORT|LONG)", t):
        return "watch"
    if re.search(r"BỘ [A-Z]\b|Bộ E|Pullback về VWAP|Giá GC:", t):
        return "engine"
    return "other"


def dir_of(s):
    if s is None:
        return None
    m = re.search(r"\b(MUA|LONG|BÁN|SHORT)\b", s)
    if not m:
        return None
    return "long" if m.group(1) in ("MUA", "LONG") else "short"


def quality_of(t):
    weak = bool(re.search(r"⚠️\s*yếu", t, re.I))
    m = re.search(r"\b(Mạnh|TB|Yếu)\b", t)
    q = m.group(1) if m else None
    m2 = re.search(r"[Đđ]iểm\s+(\d)/5", t)
    if m2:
        q = (q + " · " if q else "") + "%s/5" % m2.group(1)
    if weak:
        if q:
            q = re.sub(r"^Yếu\s*·\s*", "", q)
        q = "⚠️ yếu" + ((" · " + q) if q else "")
    return q


def time_of(head):
    m = re.search(r"\b(\d{2}:\d{2})(?::\d{2})?\b", head)
    return m.group(1) if m else now_local().strftime("%H:%M")


def line_after(t, key):
    m = re.search(r"^\s*" + key + r"\s*:?\s*(.+)$", t, re.M)
    return m.group(1).strip() if m else None


def extract_px(t, fam, sym):
    """-> dict(entry=str|None, sl, tp, unit='cfd'|'fut'|'gc')"""
    out = dict(entry=None, sl=None, tp=None, unit="cfd")
    m = re.search(r"^CFD:\s*Vào\s+(" + RNG + r")\s*·\s*TP\s+(" + NUM + r")\s*·\s*SL\s+(" + NUM + r")", t, re.M)
    if m:
        out.update(entry=m.group(1), tp=m.group(2), sl=m.group(3))
        return out
    m = re.search(r"Giá GC:\s*" + NUM + r"\s*\|\s*CFD\s*≈\s*(" + NUM + r")", t)
    if m:
        out["entry"] = m.group(1)
        m2 = re.search(r"SL:\s*GC\s*" + NUM + r"\s*\|\s*CFD\s*≈\s*(" + NUM + r")", t)
        m3 = re.search(r"TP[^:\n]*:\s*GC\s*" + NUM + r"\s*\|\s*CFD\s*≈\s*(" + NUM + r")", t)
        out["sl"] = m2.group(1) if m2 else None
        out["tp"] = m3.group(1) if m3 else None
        return out
    m = re.search(r"(?:\bVào|\bvào|\bThêm)\s+(" + RNG + r")", t)
    if m:
        out["entry"] = m.group(1)
    m = re.search(r"\bSL\s+(" + NUM + r")", t)
    if m:
        out["sl"] = m.group(1)
    m = re.search(r"\bTP\s+(" + NUM + r"(?:\s*/\s*" + NUM + r")?)", t)
    if m:
        out["tp"] = m.group(1).replace(" ", "")
    if fam == "engine" and sym in ("US500", "NAS100") and "giá GC" not in t:
        out["unit"] = "fut"
    if fam == "engine" and "giá GC" in t:
        out["unit"] = "gc"
    return out


def conv(s, b):
    """shift every number in a price string by -b (futures -> CFD)."""
    if s is None or b is None:
        return s
    return re.sub(NUM, lambda m: g(float(m.group(0)) - b), s)


def reason_of(t, fam):
    parts = []
    for key in ("Lý do", "Khớp", "Tín hiệu", "Trend"):
        v = line_after(t, key)
        if v:
            parts.append(v)
            break
    if "thiếu dòng lệnh" in t and not any("dòng lệnh" in p for p in parts):
        parts.append("thiếu dòng lệnh")
    if not parts:
        v = line_after(t, "Nguồn")
        if v:
            parts.append(v.replace("watchdog · ", ""))
    if re.search(r"ngược xu hướng|NGƯỢC XU HƯỚNG", t):
        parts.append("⚠️ ngược bias")
    r = " · ".join(parts)
    r = re.sub(r"\s+", " ", r).strip(" ·")
    return (r[:110] + "…") if len(r) > 111 else r


def split_prefix(text):
    """strip leading 'v1.4 | ' / exp header / symbol-only line -> (tag, body)."""
    lines = [l for l in str(text).replace("\r", "").split("\n")]
    tag = None
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines:
        m = re.match(r"^\s*(v\d+(?:\.\d+)?|exp\d+)\s*\|\s*(.*)$", lines[0])
        if m:
            tag = m.group(1)
            rest = m.group(2).strip()
            if re.search(r"THỬ NGHIỆM|🧪", rest) and len(lines) > 1 and not re.search(r"MUA|BÁN|CẬP NHẬT", rest):
                tag = (tag + " " + re.sub(r"🧪\s*THỬ NGHIỆM\s*[–-]?\s*", "", rest)).strip()
                lines = lines[1:]
            else:
                lines[0] = rest
    while lines and lines[0].strip().upper() in ("US500", "NAS100", "BTCUSD", "XAU", "XAUUSD"):
        lines.pop(0)
    return tag, "\n".join(lines).strip()


# ---------------- state ----------------
def load_state():
    st = _jload(STATE_PATH, {}) or {}
    st.setdefault("bias", {}); st.setdefault("signals", []); st.setdefault("levels", []); st.setdefault("fired", {})
    st.setdefault("pending_bias", {})
    return st


def prune(st):
    now = now_local()
    def age_h(ts):
        try:
            return (now - dt.datetime.strptime(ts[:19], "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600
        except Exception:
            return 999
    st["signals"] = [s for s in st["signals"] if age_h(s.get("ts", "")) <= 24][-60:]
    st["levels"] = [l for l in st["levels"] if age_h(l.get("ts", "")) <= LVL_MAX_H][-200:]
    st["fired"] = {k: v for k, v in st["fired"].items() if age_h(v) <= 24}
    return st


def open_signals(st, sym, direction=None):
    now = now_local(); out = []
    for s in st.get("signals", []):
        if s.get("sym") != sym or not s.get("active", True):
            continue
        if direction and s.get("dir") != direction:
            continue
        try:
            a = (now - dt.datetime.strptime(s["ts"][:19], "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600
        except Exception:
            continue
        if a <= SIG_MAX_H:
            out.append(s)
    return out


# ---------------- render ----------------
def head(icon, sym, *parts):
    return " · ".join([("%s %s" % (icon, LABEL.get(sym, sym)))] + [p for p in parts if p])


def px_line(e, sl, tp, sym, entry_word="Vào"):
    bits = ["%s %s" % (entry_word, e if e else "—"), "SL %s" % (sl if sl else "—"), "TP %s" % (tp if tp else "—")]
    return " · ".join(bits)


def _render_legacy(symbol, text, kind="alert"):
    """-> dict(action='send'|'block', text, family, dir, meta...). Never raises (caller also guards)."""
    sym = canon(symbol)
    orig = "" if text is None else str(text)
    res = dict(action="send", text=orig, family="passthrough", sym=sym, dir=None, kind=kind, orig_sha=hashlib.sha1(orig.encode("utf-8")).hexdigest()[:12])
    def _finish(r):
        if r.get("action") == "send" and is_muted(sym):
            r["action"] = "mute"
            r["reason"] = "MUTE_NAS100"
        return r
    if os.path.exists(DISABLE_FLAG) or sym == "system" or kind == "health":
        return _finish(res)
    m0 = re.match(r"^(🟢|🔴|🟡) (XAU|US500|NAS100|BTC|HỆ THỐNG) · ", orig)
    if m0:   # already in the compact format (dca_watch / pending bias re-send)
        res["dir"] = {"🟢": "long", "🔴": "short"}.get(m0.group(1), "neutral")
        res["family"] = "pre_bias" if "ĐỔI BIAS" in orig.split("\n")[0] else ("pre_dca" if "VÙNG DCA" in orig.split("\n")[0] else "pre")
        return _finish(res)
    nop = orig.startswith("[NOPREFIX]")
    tag, body = split_prefix(orig[10:].lstrip() if nop else orig)
    fam = family_of(body)
    res["family"] = fam
    if fam == "system":
        return _finish(res)
    # ---- guard: missing price fields ----
    if MISSING_RE.search(body) or BAD_NUM_RE.search(body):
        if fam not in ("bias_change", "conflict") or re.search(r"[Vv]ào\s+KHÔNG CÓ|giá KHÔNG CÓ", body):
            res.update(action="block", reason="missing price (KHÔNG CÓ)")
            return res
    if fam == "session_bias" and (re.search(r"^KHÔNG CÓ\s*:", body, re.M) or not re.search(r"giá\s+" + NUM, body)):
        res.update(action="block", reason="missing price (bias phiên không có giá)")
        return res
    lines = [l.strip() for l in body.split("\n") if l.strip()]
    h0 = lines[0] if lines else ""
    hm = time_of(h0)
    if fam == "add" and re.search(r"Đổi lúc (\d{2}:\d{2})", body):
        hm = re.search(r"Đổi lúc (\d{2}:\d{2})", body).group(1)
    elif fam in ("engine", "add") and not re.search(r"\b\d{2}:\d{2}\b", h0):
        mt = re.search(r"(?:Mã [A-Z]-\d+ · |Giờ: )\d{4}-\d{2}-\d{2} (\d{2}:\d{2})", body) or re.search(r"Đổi lúc (\d{2}:\d{2})", body)
        if mt:
            hm = mt.group(1)
    q = quality_of(body)
    st = load_state()
    out = None
    meta = {}
    if fam == "bias_change":
        m = re.search(r"BIAS ĐỔI:\s*(LONG|SHORT|TRUNG LẬP)?\s*→\s*(LONG|SHORT)", body)
        old = {"LONG": "long", "SHORT": "short"}.get(m.group(1) if m else None, "neutral")
        new = "long" if (m and m.group(2) == "LONG") else ("short" if m else dir_of(h0))
        conf = re.search(r"·\s*(cao|trung bình|thấp|tb)\s*·", h0)
        res["dir"] = new; meta.update(old=old, new=new)
        b = st["bias"].get(sym) or {}
        now = now_local(); day = now.strftime("%Y-%m-%d")
        why = None
        if b.get("last") == new:
            why = "bias không đổi so với tin đổi bias trước"
        else:
            try:
                last_t = dt.datetime.strptime(b.get("ts", "")[:19], "%Y-%m-%d %H:%M:%S")
                if (now - last_t).total_seconds() < BIAS_COOL_MIN * 60:
                    why = "debounce %d'" % BIAS_COOL_MIN
            except Exception:
                pass
            if (b.get("day") or {}).get(day, 0) >= BIAS_MAX_DAY:
                why = "đủ %d tin đổi bias/ngày" % BIAS_MAX_DAY
        act = re.search(r"👉\s*(MUA|BÁN)\s+vào\s+(" + RNG + r")\s*·\s*SL\s+(" + NUM + r")\s*·\s*TP\s+(" + NUM + r")", body)
        L = [head(ICON.get(new, "🟡"), sym, "ĐỔI BIAS: %s → %s" % (WORD.get(old, "?"), WORD.get(new, "?")), (conf.group(1) if conf else None), hm)]
        same = [s for s in open_signals(st, sym, new) if s.get("fam") in FILL_FAMS]   # DCAFIX 24/11: open trade same side
        if same:
            s = same[-1]
            L.append("✅ Xác nhận lệnh %s %s (%s): giữ lệnh, KHÔNG phải lệnh mới" % (ACT[new], s.get("entry_s") or g(s.get("entry"), sym), s.get("hm", "")))
            meta["confirm_of"] = s.get("ts")
        elif act and dir_of(act.group(1)) == new:
            L.append("👉 " + px_line(act.group(2), act.group(3), act.group(4), sym, "%s" % act.group(1)))
            meta.update(entry=act.group(2), sl=act.group(3), tp=act.group(4))
        else:
            L.append("👉 Chưa có vùng vào %s đẹp trong tầm scalp" % ACT.get(new, ""))
        r = line_after(body, "Lý do")
        if r:
            L.append("💬 " + re.sub(r"\s*;\s*", "; ", r)[:110])
        opp = [s for s in open_signals(st, sym) if s.get("dir") and s["dir"] != new]
        if opp:
            s = opp[-1]
            L.append("⚠️ Lệnh %s %s (%s) đang ngược bias mới → cân nhắc hedge/thoát" % (ACT[s["dir"]], s.get("entry_s") or g(s.get("entry"), sym), s.get("hm", "")))
        out = "\n".join(L)
        if why:
            res.update(action="suppress", reason=why)
    elif fam == "session_bias":
        m = re.search(r"^(LONG|SHORT|TRUNG LẬP)\b(.*)$", body, re.M)
        d = {"LONG": "long", "SHORT": "short"}.get(m.group(1) if m else None, "neutral")
        res["dir"] = d
        ses = re.search(r"PHIÊN (Á|ÂU|MỸ|ĐÊM)", body)
        price = re.search(r"giá\s+(" + NUM + r")", h0)
        L = [head(ICON[d], sym, "BIAS PHIÊN %s: %s" % (ses.group(1) if ses else "", WORD[d]), hm, ("giá " + price.group(1)) if price else None)]
        if m and m.group(2).strip(" ·"):
            L.append("💬 " + m.group(2).strip(" ·")[:110])
        out = "\n".join(L)
    elif fam == "session_plan":
        ses = re.search(r"PHIÊN (Á|ÂU|MỸ|ĐÊM)", body)
        star = re.search(r"⭐\s*(MUA|BÁN)\s+vào\s+(" + RNG + r")\s*·\s*SL\s+(" + NUM + r")\s*·\s*TP\s+(" + NUM + r")(.*)$", body, re.M)
        d = dir_of(star.group(1)) if star else "neutral"
        res["dir"] = d
        L = [head(ICON.get(d, "🟡"), sym, "KẾ HOẠCH PHIÊN %s" % (ses.group(1) if ses else ""), hm)]
        if star:
            qq = quality_of(star.group(5) or "")
            L.append("⭐ %s%s" % (px_line(star.group(2), star.group(3), star.group(4), sym, star.group(1)), (" · " + qq) if qq else ""))
            meta["star"] = dict(dir=d, entry=star.group(2))
        dca = line_after(body, r"Vào sớm/DCA")
        if dca:
            L.append("DCA: " + dca.replace("⚠️ ngược xu hướng", "⚠️").strip())
            lv = []
            for side, grp in re.findall(r"(MUA|BÁN)\s+((?:" + RNG + r")(?:\s*/\s*(?:" + RNG + r"))*)", dca):
                for x in re.split(r"\s*/\s*", grp):
                    v = rng_mid(x)
                    if v is not None:
                        lv.append(dict(dir=dir_of(side), px=v, s=x.strip()))
            meta["dca_levels"] = lv
        brk = [l for l in lines if l.startswith("Phá ") or l.startswith("Thủng ")]
        if brk:
            L.append("⚡ " + brk[0].replace("⚠️ ngược xu hướng", "⚠️"))
        out = "\n".join(L)
    elif fam in ("zone", "break", "engine", "watch", "add"):
        P = extract_px(body, fam, sym)
        d = dir_of(h0) or dir_of(body)
        if fam == "break":
            mm = re.search(r"đuổi (LONG|SHORT)", h0)
            d = dir_of(mm.group(1)) if mm else d
        res["dir"] = d
        e, sl, tp = P["entry"], P["sl"], P["tp"]
        unit_note = None
        nocfd = False
        if P["unit"] in ("fut", "gc"):
            b = live_basis(sym)
            if b is not None:
                e, sl, tp = conv(e, b), conv(sl, b), conv(tp, b)
                res["basis_used"] = b; res["fut_entry"] = P["entry"]
            else:
                unit_note = "giá futures (chưa có basis CFD)"
                nocfd = True
        if fam == "zone":
            star = "⭐" in h0
            lab = "Vùng ⭐" if star else ("Vùng DCA" if "DCA" in h0 else "Chạm vùng")
            mz = re.search(r"CHẠM VÙNG\s*·\s*\S*\s*(?:MUA|BÁN)\s*(" + RNG + r")", h0)
            if mz and not e:
                e = mz.group(1)
            if not tp:
                mt = re.search(r"TP\s+(" + NUM + r"(?:\s*/\s*" + NUM + r")*)", body)
                tp = mt.group(1) if mt else None
        elif fam == "break":
            ml = re.search(r"PHÁ\s+(" + NUM + r")", h0)
            lab = "Phá %s" % ml.group(1) if ml else "Phá mức"
        elif fam == "watch":
            lab = "Canh"
            mw = re.search(r"Chờ (?:hồi|lùi)\s+(" + RNG + r")", body)
            if mw:
                e = mw.group(1)
            ms = re.search(r"SL\s+(" + NUM + r")", body)
            sl = ms.group(1) if ms else sl
        elif fam == "add":
            mh = re.search(r"CẬP NHẬT\s+([A-Z]-\d{3,4})", h0) or re.search(r"tín hiệu\s+([A-Z]-\d{3,4})", h0)
            lab = "DCA (cập nhật %s)" % (mh.group(1) if mh else "lệnh mở")
        else:
            ms = re.search(r"BỘ ([A-Z])\b", body)
            lab = ("Bộ %s" % ms.group(1)) if ms else ("Pullback VWAP" if "Pullback" in body else "Bộ E")
            if tag and tag.startswith("exp"):
                bits = tag.split(" ", 1)
                lab = ("Bộ B" if "Pullback" in tag else "Bộ A") + ((" · " + bits[1]) if len(bits) > 1 else "") + " (" + bits[0] + ")"
                tag = None
            elif tag:
                lab += " " + tag
                tag = None
        if tag:
            lab += " · " + tag
        if nocfd:   # 28/11 t162: khong co gia CFD tu MT5/TradingView -> KHONG in gia GC
            res["text"] = "\n".join([head(ICON.get(d, "🟡"), sym, ACT.get(d, ""), lab, q, hm),
                                     "KHÔNG CÓ giá CFD · Exness chưa trả giá · không vào lệnh theo tin này"])
            res["meta"] = {}
            res["family"] = "nocfd"
            return _finish(res)
        if not (e or sl or tp):   # unknown layout (old format): keep its lines, just add icon/header
            keep = [l for l in lines[1:] if not re.match(r"^(Chú thích|Mã [A-Z]-|Giờ:|Basis GC|Nguồn:)", l)]
            res["text"] = "\n".join([head(ICON.get(d, "🟡"), sym, ACT.get(d, ""), lab, q, hm)] + keep[:3])
            res["meta"] = {}
            return res
        L = [head(ICON.get(d, "🟡"), sym, ACT.get(d, ""), lab, q, hm)]
        word = "Thêm" if fam == "add" else "Vào"
        L.append(px_line(e, sl, tp, sym, word) + ((" · " + unit_note) if unit_note else ""))
        r = reason_of(body, fam)
        if fam == "watch":
            r = (r + " · chờ M5 xác nhận") if r else "chờ M5 xác nhận"
        if r:
            L.append("💬 " + r)
        out = "\n".join(L)
        meta.update(entry=e, sl=sl, tp=tp)
    elif fam == "event":
        mh = re.search(r"tín hiệu\s+([A-Z]-\d{3,4})\s+(MUA|BÁN)", h0)
        d = dir_of(mh.group(2)) if mh else dir_of(h0)
        res["dir"] = d
        ev = lines[1] if len(lines) > 1 else ""
        evs = re.split(r"\s+lúc\s+", ev)[0]
        tm = re.search(r"lúc\s+(\d{2}:\d{2})", ev)
        pl = re.search(r"P/L\s+([^·]+\([^)]*\))", body)
        gp = re.search(r"^Giá\s+(" + NUM + r")", body, re.M)
        gpx = gp.group(1) if gp else None
        b = live_basis(sym) if (sym in ("US500", "NAS100") or "giá GC" in body or sym == "XAU") else None
        if gpx and b is not None:
            gpx = conv(gpx, b)
        L = [head(ICON.get(d, "🟡"), sym, "CẬP NHẬT %s %s" % (mh.group(1) if mh else "", ACT.get(d, "")), tm.group(1) if tm else hm)]
        L.append(" · ".join([x for x in (evs, ("giá " + gpx) if gpx else None, ("P/L " + pl.group(1).strip()) if pl else None) if x]))
        out = "\n".join(L)
    elif fam == "conflict":
        out = head("🟡", sym, "ĐỨNG NGOÀI · 2 chiều xung đột", hm) + "\n" + "\n".join(lines[2:4])
    else:
        # unknown / snapshot: keep content, add icon + symbol header, drop legends
        d = dir_of(h0)
        res["dir"] = d
        keep = [l for l in lines if not re.match(r"^(Chú thích|Mã [A-Z]-|Giờ:|Basis GC)", l)]
        out = head(ICON.get(d, "🟡"), sym, "") .rstrip(" ·") + "\n" + "\n".join(keep)
    res["text"] = out if out else orig
    res["meta"] = meta
    return _finish(res)


# ---- alerts_v2 hook (28/11/2026): lop hau xu ly tin, fail-open. File C:\\GrokWork\\alerts_v2\\MODE = off | shadow | live.
# Tat ngay khong can restart: ghi "off" vao MODE. Go bo han: chay C:\\GrokWork\\rollback_alerts_v2.ps1
_AV2 = {"mod": None, "mt": 0.0}


def _av2_load():
    import importlib
    p = os.environ.get("AV2_BASE", r"C:\GrokWork\alerts_v2")
    f = os.path.join(p, "av2.py")
    try:
        mt = os.path.getmtime(f)
    except Exception:
        return None
    if p not in sys.path:
        sys.path.insert(0, p)
    if _AV2["mod"] is None:
        import av2 as m
        _AV2["mod"] = m
        _AV2["mt"] = mt
    elif mt != _AV2["mt"]:
        _AV2["mod"] = importlib.reload(_AV2["mod"])
        _AV2["mt"] = mt
    return _AV2["mod"]


def render(symbol, text, kind="alert"):
    """-> dict(action, text, family, ...). alerts_v2 chen o day; moi loi -> ket qua cu."""
    if str(kind).startswith("v2"):   # tin do daemon alerts_v2 tao (da dung mau) - khong qua parser cu
        sym = canon(symbol)
        orig = "" if text is None else str(text)
        res = dict(action="send", text=orig, family="v2", sym=sym, dir=None, kind=kind,
                   orig_sha=hashlib.sha1(orig.encode("utf-8")).hexdigest()[:12])
        if kind == "v2_flip":
            res["family"] = "bias_change"
            res["dir"] = "long" if orig.startswith("\U0001F7E2") else ("short" if orig.startswith("\U0001F534") else None)
        if is_muted(sym):
            res["action"] = "mute"
            res["reason"] = "MUTE_NAS100"
        return _short(res, orig)
    try:   # 04/12 CHE DO DU PHONG: ke hoach/bias truoc phien khi flow GC/ES mat -> tin vung tu nen MT5 (fallback_mode.py)
        import fallback_mode as _FB
        _fr = _FB.intercept_session(symbol, text, kind)
        if _fr is not None:
            _fr["orig_sha"] = hashlib.sha1(("" if text is None else str(text)).encode("utf-8")).hexdigest()[:12]
            return _fr
    except Exception as e:
        flog("fallback hook error %s: %s" % (type(e).__name__, str(e)[:160]))
    res = _render_legacy(symbol, text, kind)
    try:
        m = _av2_load()
        if m is not None:
            body = None
            if res.get("fut_entry") is not None and res.get("basis_used") is not None:   # VPS 01/12
                _b = float(res["basis_used"])
                body = re.sub(r"(?m)^(Vào(?: thêm)?\s+)(.+)$", lambda mm: mm.group(1) + conv(mm.group(2), _b), str(text))
            res = (m.post(symbol, text, res, kind, body=body) if body is not None else m.post(symbol, text, res, kind)) or res
    except Exception as e:
        flog("av2 hook error %s: %s" % (type(e).__name__, str(e)[:160]))
    return _short(res, text)


def _short(res, orig):
    """VPS 01/12 08:46: tin ngan chi vung CFD + viec lam (short_msg). Loi -> giu res."""
    try:
        p = os.path.dirname(os.path.abspath(__file__))
        if p not in sys.path:
            sys.path.insert(0, p)
        import short_msg
        return short_msg.shorten(res, orig)
    except Exception as e:
        flog("short_msg error %s: %s" % (type(e).__name__, str(e)[:160]))
        return res


PRICE_FAMS = ("zone", "break", "engine", "watch", "add", "event", "pre_dca")
FUT_NAME = {"XAU": "GC", "US500": "ES"}


def _basis_line(res, orig):
    """VPS 01/12: them 1 dong Goc futures + basis dung + nguon Exness vao tin co gia (truoc dong bot). Toi da 9 dong."""
    if not isinstance(res, dict) or res.get("action") != "send":
        return res
    sym = res.get("sym"); txt = res.get("text") or ""
    if sym not in FUT_NAME or res.get("family") not in PRICE_FAMS or "KHÔNG CÓ" in txt or "Gốc " in txt:
        return res
    fn = FUT_NAME[sym]; o = "" if orig is None else str(orig)
    used = res.get("basis_used")
    if used is None:
        mb = re.search(r"Basis GC\S*CFD:\s*(-?" + NUM + r")", o)
        used = fnum(mb.group(1)) if mb else None
    bb = basis_block(sym, 120)
    if used is None and bb is not None:
        used = float(bb["basis"])
    if used is None:
        return res
    goc = None
    if res.get("fut_entry"):                       # tin goc in gia futures -> lay dung muc goc
        goc = "%s %s" % (fn, res["fut_entry"])
    else:                                          # tin da o gia CFD -> goc = CFD + basis dung
        mv = re.search(r"Vào(?: thêm)?\s+(" + RNG + r")", txt)
        if mv:
            goc = "%s %s" % (fn, conv(mv.group(1), -float(used)))
        elif bb and bb.get("fut"):
            goc = "%s hiện %s" % (fn, g(float(bb["fut"]), sym))
    src = (bb or {}).get("src") or "Exness"
    line = " · ".join([x for x in (("Gốc " + goc) if goc else None, "basis %s" % g(float(used), sym), src) if x])
    L = txt.split("\n")
    if len(L) >= 9:
        return res
    k = next((i for i, l in enumerate(L) if l.startswith("\U0001F916")), len(L))
    L.insert(k, line)
    res["text"] = "\n".join(L)
    return res



# ---------------- commit (after a successful send) ----------------
def commit(res, message_id=None):
    try:
        if not res or res.get("action") not in ("send", "mute"):
            return
        sym = res.get("sym"); fam = res.get("family"); meta = res.get("meta") or {}
        now = now_local(); ts = now.strftime("%Y-%m-%d %H:%M:%S")
        if res.get("action") == "send":
            _append(FINAL_LOG, dict(ts=ts, sym=sym, family=fam, dir=res.get("dir"), mid=message_id, orig_sha=res.get("orig_sha"), text=res.get("text")))
        st = prune(load_state())
        if fam in ("bias_change", "pre_bias") and res.get("dir") in ("long", "short"):
            b = st["bias"].get(sym) or {}
            day = now.strftime("%Y-%m-%d"); dc = b.get("day") or {}
            dc = {k: v for k, v in dc.items() if k >= (now - dt.timedelta(days=3)).strftime("%Y-%m-%d")}
            dc[day] = dc.get(day, 0) + 1
            st["bias"][sym] = dict(last=res["dir"], ts=ts, day=dc)
            st["pending_bias"].pop(sym, None)
            for s in st["signals"]:
                if s.get("sym") == sym and s.get("dir") != res["dir"] and s.get("active", True):
                    s["active"] = False; s["closed_by"] = "bias_flip " + ts
        if fam in ("zone", "break", "engine", "watch", "add") and res.get("dir") in ("long", "short"):
            e = rng_mid(meta.get("entry"))
            if e is not None:
                if fam == "add":
                    st["fired"]["%s|%s|%s" % (sym, res["dir"], g(e, sym))] = ts
                else:
                    for s in st["signals"]:   # opposite signal on the same symbol closes DCA tracking of older ones
                        if s.get("sym") == sym and s.get("dir") != res["dir"] and s.get("active", True):
                            s["active"] = False; s["closed_by"] = "opposite_signal " + ts
                    st["signals"].append(dict(sym=sym, dir=res["dir"], entry=e, entry_s=meta.get("entry"), sl=fnum(meta.get("sl")),
                                              tp=meta.get("tp"), fam=fam, ts=ts, hm=now.strftime("%H:%M"), mid=message_id, active=True))
                st["levels"].append(dict(sym=sym, dir=res["dir"], px=e, s=meta.get("entry"), ts=ts, src=fam))
        if fam == "session_plan":
            for lv in meta.get("dca_levels") or []:
                st["levels"].append(dict(sym=sym, dir=lv["dir"], px=lv["px"], s=lv["s"], ts=ts, src="plan"))
            s0 = meta.get("star")
            if s0 and s0.get("dir") in ("long", "short") and rng_mid(s0.get("entry")) is not None:
                st["levels"].append(dict(sym=sym, dir=s0["dir"], px=rng_mid(s0["entry"]), s=s0["entry"], ts=ts, src="plan⭐"))
        if fam == "bias_change" and meta.get("entry") and res.get("dir") in ("long", "short"):
            # DCAFIX 24/11: a bias-flip 👉 entry (no open trade on that side) is an ENTRY, not a DCA level
            e = rng_mid(meta["entry"])
            if e is not None:
                st["signals"].append(dict(sym=sym, dir=res["dir"], entry=e, entry_s=meta["entry"], sl=fnum(meta.get("sl")), tp=meta.get("tp"),
                                          fam="bias", ts=ts, hm=now.strftime("%H:%M"), mid=message_id, active=True))
                st["levels"].append(dict(sym=sym, dir=res["dir"], px=e, s=meta["entry"], ts=ts, src="bias👉"))
        _jsave(STATE_PATH, st)
    except Exception as ex:
        flog("commit error %s: %s" % (type(ex).__name__, str(ex)[:200]))


def record_block(res, origin=""):
    rec = dict(ts=now_local().strftime("%Y-%m-%d %H:%M:%S"), sym=res.get("sym"), action=res.get("action"), reason=res.get("reason"),
               family=res.get("family"), origin=origin, orig_sha=res.get("orig_sha"), text=res.get("text"))
    _append(BLOCK_LOG, rec)
    if res.get("action") == "suppress" and res.get("family") == "bias_change":
        try:
            st = load_state()
            st["pending_bias"][res["sym"]] = dict(dir=res.get("dir"), ts=rec["ts"], text=res.get("text"), reason=res.get("reason"))
            _jsave(STATE_PATH, st)
        except Exception:
            pass


# ---------------- CLI for the PowerShell senders ----------------
def _cli(argv):
    # alert_fmt.py render --symbol XAU --in in.txt --out out.json   (exit 0 send, 3 block/suppress, 1 error)
    # alert_fmt.py commit --res out.json [--mid 123]
    def opt(n, d=None):
        return argv[argv.index(n) + 1] if n in argv and argv.index(n) + 1 < len(argv) else d
    cmd = argv[0] if argv else ""
    if cmd == "render":
        with open(opt("--in"), encoding="utf-8-sig") as f:
            text = f.read()
        r = render(opt("--symbol", "XAU"), text, opt("--kind", "alert"))
        if r["action"] == "mute":
            record_mute(r, origin=opt("--origin", "ps"))
            flog("MUTE %s %s: %s" % (r["sym"], r["family"], r.get("reason")))
        elif r["action"] != "send":
            record_block(r, origin=opt("--origin", "ps"))
            flog("%s %s %s: %s" % (r["action"].upper(), r["sym"], r["family"], r.get("reason")))
        with open(opt("--out"), "w", encoding="utf-8") as f:
            json.dump(r, f, ensure_ascii=False)
        with open(opt("--out") + ".txt", "w", encoding="utf-8") as f:
            f.write(r["text"])
        if r["action"] == "send":
            return 0
        if r["action"] == "mute":
            return 4
        return 3
    if cmd == "commit":
        r = _jload(opt("--res"), None)
        mid = opt("--mid")
        commit(r, int(mid) if mid and mid.isdigit() else None)
        return 0
    print("usage: alert_fmt.py render|commit")
    return 2


if __name__ == "__main__":
    try:
        sys.exit(_cli(sys.argv[1:]))
    except Exception as e:
        flog("cli error %s: %s" % (type(e).__name__, str(e)[:200]))
        sys.exit(1)
