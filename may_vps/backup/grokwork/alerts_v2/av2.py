# -*- coding: utf-8 -*-
"""av2.py - alerts_v2: ma thong bao thong nhat (Telegram) cho XAU / US500 / he thong.
Chay nhu mot lop HAU XU LY trong alert_fmt.render (fail-open): moi loi -> tra ve tin cu, khong bao gio lam mat tin.
MODE (file C:\\GrokWork\\alerts_v2\\MODE): off | shadow (chi ghi preview) | live (thay noi dung tin).
Khong doc/ghi/in token. Khong dat lenh.
"""
from __future__ import annotations
import contextlib
import datetime as dt
import json
import os
import re
import time
import traceback

BASE = os.environ.get("AV2_BASE", r"C:\GrokWork\alerts_v2")

# 07/12/2026: TP/SL theo loai tin + khop lenh theo gia CFD + R (C:\GrokWork\common\tpsl_rules.json). Loi/thieu -> hanh vi cu.
try:
    import sys as _sys
    _TPD = os.environ.get("TPSL_DIR", r"C:\GrokWork\common")
    if _TPD not in _sys.path:
        _sys.path.append(_TPD)
    import tpsl_cfg as TPC
except Exception:
    TPC = None


def _apply_rule(name, d):
    """Doi d['sl'], d['tp'] theo luat name (tpsl_rules.json). -> True neu da ap dung."""
    try:
        if TPC is None or not d or d.get("sl") is None:
            return False
        r = TPC.adjust(name, d["side"], d["lo"], d["hi"], d["sl"])
        if not r:
            return False
        d["sl0"], d["tp0"] = d.get("sl"), d.get("tp")
        d["sl"], d["tp"] = r
        d["rule"] = name
        return True
    except Exception:
        return False


def _rule_sync(tr, d, force=False):
    """Lenh chua vao (PLAN/ARMED) hoac pha muc: so lenh = dung vung/SL/TP cua tin vua gui (R khop voi tin).
    Lenh dang chay (ACTIVE/BE): giu nguyen muc cu cua lenh."""
    if force or tr.get("status") in ("PLAN", "ARMED"):
        tr["lo"], tr["hi"] = d["lo"], d["hi"]
        tr["entry"] = (d["lo"] + d["hi"]) / 2.0
        tr["sl"], tr["tp"] = d["sl"], d["tp"]
    tr["rule"] = d.get("rule")
    tr["updated"] = now().strftime("%Y-%m-%d %H:%M:%S")


def _risk0(tr):
    """Rui ro goc (dong bang khi lenh vao) - R luon tinh theo SL goc, khong theo SL bi tin sau ghi de."""
    r0 = tr.get("risk0")
    if not r0:
        if tr.get("sl") is None or tr.get("entry") is None:
            return None
        r0 = abs(tr["entry"] - tr["sl"])
    try:
        mr = TPC.min_risk(tr["sym"]) if TPC is not None else 0.0
    except Exception:
        mr = 0.0
    r0 = max(float(r0), mr)
    return r0 if r0 > 0 else None


def _capR(R, tr, why=""):
    try:
        cap = TPC.r_cap() if TPC is not None else None
    except Exception:
        cap = None
    if R is None or not cap or abs(R) <= cap:
        return R
    log("R-cap %s %s %+.1fR -> %+.1fR %s" % (tr.get("id"), tr.get("sym"), R, cap if R > 0 else -cap, why))
    return cap if R > 0 else -cap
STATE = os.path.join(BASE, "state")
PREV = os.path.join(BASE, "preview")
MODE_FILE = os.path.join(BASE, "MODE")
BOOK = os.path.join(STATE, "book.json")
DEDUPE = os.path.join(STATE, "dedupe.json")
LOGF = os.path.join(BASE, "av2.log")
PREV_JSONL = os.path.join(PREV, "preview.jsonl")
PREV_TXT = os.path.join(PREV, "preview.log")

LABEL = {"XAU": "XAU", "US500": "US500", "system": "HỆ THỐNG"}
LETTER = {"XAU": "X", "US500": "S"}
TOL = {"XAU": 2.5, "US500": 4.0}
STALE_PX = {"XAU": 30.0, "US500": 80.0}      # tin kenh ngoai: gia lech so voi CFD hien tai > nguong -> coi la tin cu
SESS = {"Á": "Á", "ÂU": "ÂU", "MỸ": "MỸ", "ĐÊM": "ĐÊM"}
NUM = r"\d+(?:\.\d+)?"
RNG = NUM + r"(?:\s*[–-]\s*" + NUM + r")?"
_clock = {"now": None}
_modecache = {"t": 0.0, "v": "off"}


# ------------------------------------------------------------------ utils
def now():
    return _clock["now"] or dt.datetime.now()


def set_now(t):
    _clock["now"] = t


def log(msg):
    try:
        os.makedirs(BASE, exist_ok=True)
        if os.path.exists(LOGF) and os.path.getsize(LOGF) > 1_000_000:
            os.replace(LOGF, LOGF + ".1")
        with open(LOGF, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (now().strftime("%Y-%m-%d %H:%M:%S"), msg))
    except Exception:
        pass


def jload(p, d=None):
    try:
        with open(p, encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return d


def jsave(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp%d" % os.getpid()
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False)
    for i in range(6):
        try:
            os.replace(tmp, p)
            return
        except PermissionError:
            time.sleep(0.05 * (i + 1))
    os.replace(tmp, p)


def mode():
    if time.time() - _modecache["t"] > 2.0:
        try:
            with open(MODE_FILE, encoding="utf-8-sig") as f:
                v = f.read().strip().lower()
            _modecache["v"] = v if v in ("off", "shadow", "live") else "off"
        except Exception:
            _modecache["v"] = "off"
        _modecache["t"] = time.time()
    return _modecache["v"]


@contextlib.contextmanager
def lock(name="book", timeout=3.0):
    os.makedirs(STATE, exist_ok=True)
    p = os.path.join(STATE, name + ".lock")
    t0 = time.time()
    fd = None
    while True:
        try:
            fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(p) > 10:
                    os.remove(p)
                    continue
            except Exception:
                pass
            if time.time() - t0 > timeout:
                raise TimeoutError("lock " + name)
            time.sleep(0.05)
    try:
        yield
    finally:
        try:
            os.close(fd)
            os.remove(p)
        except Exception:
            pass


def g(x):
    if x is None:
        return "-"
    s = "%.1f" % (float(x) + (1e-7 if x >= 0 else -1e-7))
    return s.rstrip("0").rstrip(".") if "." in s else s


def fnum(s):
    try:
        return float(str(s).replace(",", ""))
    except Exception:
        return None


def rng_of(s):
    p = [float(x) for x in re.findall(NUM, str(s or ""))]
    if not p:
        return None, None
    return min(p), max(p)


def rng_txt(lo, hi):
    return g(lo) if hi is None or abs(hi - lo) < 1e-9 else "%s–%s" % (g(lo), g(hi))


def nopar(t):
    return re.sub(r"\s*[()（）]\s*", " · ", t).replace(" ·  · ", " · ").replace("· ·", "·")


def hm_of(s, dflt=None):
    m = re.search(r"\b(\d{2}:\d{2})\b", s or "")
    return m.group(1) if m else (dflt or now().strftime("%H:%M"))


def split_prefix(text):
    lines = str(text).replace("\r", "").split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines:
        m = re.match(r"^\s*(v\d+(?:\.\d+)?|exp\d+)\s*\|\s*(.*)$", lines[0])
        if m:
            lines[0] = m.group(2).strip()
    while lines and lines[0].strip().upper() in ("US500", "NAS100", "BTCUSD", "XAU", "XAUUSD"):
        lines.pop(0)
    return [l.strip() for l in lines if l.strip()]


def side_of(s):
    m = re.search(r"\b(MUA|LONG|BÁN|SHORT)\b", s or "")
    if not m:
        return None
    return "long" if m.group(1) in ("MUA", "LONG") else "short"


def act(side):
    return {"long": "MUA", "short": "BÁN"}.get(side, "")


def icon(side):
    return {"long": "🟢", "short": "🔴"}.get(side, "🟡")


def buysell(side):
    return {"long": "BUY", "short": "SELL"}.get(side, "-")


# ------------------------------------------------------------------ book (registry of setups)
def book_load():
    b = jload(BOOK, {}) or {}
    b.setdefault("seq", {})
    b.setdefault("trades", {})
    t = now()
    keep = {}
    for k, v in b["trades"].items():
        try:
            age = (t - dt.datetime.strptime(v["created"][:19], "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600
        except Exception:
            age = 999
        if age <= 40:
            keep[k] = v
    b["trades"] = keep
    cut = (t - dt.timedelta(days=3)).strftime("%d%m")
    b["seq"] = {k: v for k, v in b["seq"].items() if True}
    return b


def book_save(b):
    jsave(BOOK, b)


def new_id(b, sym):
    t = now()
    key = "%s%s" % (sym, t.strftime("%Y%m%d"))
    n = b["seq"].get(key, 0) + 1
    b["seq"][key] = n
    if len(b["seq"]) > 12:
        for k in sorted(b["seq"])[:-12]:
            b["seq"].pop(k, None)
    return "%s%s-%02d" % (LETTER.get(sym, "Z"), t.strftime("%d%m"), n)


LIVE_ST = ("PLAN", "ARMED", "ACTIVE", "BE")


def find_trade(b, sym, side, lo, hi, kinds=None, max_age_h=14, states=LIVE_ST):
    best = None
    bd = 1e9
    t = now()
    tol = TOL.get(sym, 3.0)
    for tr in b["trades"].values():
        if tr["sym"] != sym or tr["side"] != side or tr["status"] not in states:
            continue
        if kinds and tr["kind"] not in kinds:
            continue
        try:
            age = (t - dt.datetime.strptime(tr["created"][:19], "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600
        except Exception:
            continue
        if age > max_age_h:
            continue
        a_lo, a_hi = tr["lo"], tr["hi"]
        gap = max(0.0, max(a_lo, lo) - min(a_hi, hi))     # khoang cach giua 2 vung (0 neu chong nhau)
        if gap <= tol and gap < bd:
            best, bd = tr, gap
    return best


def add_trade(b, sym, side, kind, lo, hi, sl=None, tp=None, strength=None, src=None, score=None, unit="CFD", status="PLAN",
              eng=None, parent=None, managed="v2"):
    tid = new_id(b, sym)
    tr = dict(id=tid, sym=sym, side=side, kind=kind, lo=lo, hi=hi, entry=(lo + hi) / 2.0, sl=sl, tp=tp, strength=strength, src=src,
              score=score, unit=unit, status=status, created=now().strftime("%Y-%m-%d %H:%M:%S"), eng=eng, parent=parent,
              managed=managed, sent=[], r1=False)
    b["trades"][tid] = tr
    return tr


def update_trade(tr, **kw):
    for k, v in kw.items():
        if v is not None:
            tr[k] = v
    tr["updated"] = now().strftime("%Y-%m-%d %H:%M:%S")


def open_trades(b, sym, side=None, max_age_h=10):
    out = []
    t = now()
    for tr in b["trades"].values():
        if tr["sym"] != sym or tr["status"] not in ("ARMED", "ACTIVE", "BE"):
            continue
        if side and tr["side"] != side:
            continue
        try:
            age = (t - dt.datetime.strptime(tr["created"][:19], "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600
        except Exception:
            continue
        if age <= max_age_h:
            out.append(tr)
    return out


# ------------------------------------------------------------------ bias state (written by av2_daemon)
def held_bias(sym):
    j = jload(os.path.join(STATE, "bias_%s.json" % sym), None)
    if not j:
        return None
    try:
        ts = dt.datetime.strptime(j["ts"][:19], "%Y-%m-%d %H:%M:%S")
        if (now() - ts).total_seconds() > 600:
            return None
    except Exception:
        return None
    return j


def daemon_alive(max_age=240):
    j = jload(os.path.join(STATE, "heartbeat.json"), None)
    try:
        ts = dt.datetime.strptime(j["ts"][:19], "%Y-%m-%d %H:%M:%S")
        return (now() - ts).total_seconds() <= max_age
    except Exception:
        return False


BIAS_WORD = {"LONG": "TĂNG", "SHORT": "GIẢM", "NEUTRAL": "TRUNG TÍNH"}


def bias_phrase(hb):
    if not hb or not hb.get("held"):
        return None
    w = BIAS_WORD.get(hb["held"], hb["held"])
    since = (hb.get("since") or "")[11:16]
    return "%s%s" % (w, (" từ " + since) if since else "")


def ctx_flags(sym, side):
    """-> (counter: bool, neutral: bool, hb)"""
    hb = held_bias(sym)
    if not hb:
        return False, False, None
    h = hb.get("held")
    if h == "NEUTRAL":
        return False, True, hb
    if h in ("LONG", "SHORT") and side in ("long", "short") and ((h == "LONG") != (side == "long")):
        return True, False, hb
    return False, False, hb


# ------------------------------------------------------------------ strength / sources / lot
def groups_of(src):
    s = (src or "").lower()
    gs = set()
    if re.search(r"options|fxa|otl|gld|put|call|gex", s):
        gs.add("OPT")
    if re.search(r"vwap|profile|poc|pd_|\bib\b|vah|val", s):
        gs.add("PRF")
    if re.search(r"dòng lệnh|big trade|imb|delta|absorption|stacked", s):
        gs.add("FLOW")
    if "kênh ngoài" in s:
        gs.add("EXT")
    return gs


def strength_from(src):
    gs = groups_of(src)
    if len(gs) >= 3 and "FLOW" in gs:
        return "Mạnh"
    if len(gs) >= 2 and "FLOW" in gs:
        return "TB"
    return "Yếu"


def lot_factor(strength, kind, counter=False, neutral=False):
    f = {"Mạnh": 1.0, "TB": 0.7, "Yếu": 0.5}.get(strength, 0.5)
    if kind in ("dca", "add"):
        f *= 0.5
    if counter:
        f *= 0.5
    if neutral:
        f *= 0.5
    return max(0.25, round(f, 2))


def clean_src(s):
    if not s:
        return None
    s = re.sub(r"^watchdog\s*·\s*", "", s.strip())
    s = re.sub(r"\s*·\s*(fxa|OTL|WyckFlow|FirmTape)\s*cũ\s*\d+h", "", s)
    return s.strip(" ·") or None


def bot_line(tid, action, sym, side, entry, sl, tp, lot, ref="-", unit="CFD"):
    f = lambda v: "-" if v is None else (g(v) if not isinstance(v, str) else v)
    return "🤖 " + "|".join([tid or "-", action, sym, buysell(side), f(entry), f(sl), f(tp), ("-" if lot is None else ("%.2f" % lot).rstrip("0").rstrip(".")), ref or "-", unit])


# ------------------------------------------------------------------ parsing of legacy texts
def _line(lines, pat):
    for l in lines:
        m = re.search(pat, l)
        if m:
            return m
    return None


def parse_common(lines, body_txt):
    d = {}
    head = lines[0] if lines else ""
    m = re.search(r"\b(Mạnh|TB|Yếu)\b", head)
    d["strength"] = m.group(1) if m else None
    d["weak"] = bool(re.search(r"⚠️\s*yếu", head, re.I))
    m = _line(lines, r"^Nguồn:\s*(.+)$")
    d["src"] = clean_src(m.group(1)) if m else None
    m = re.search(r"[Đđ]iểm\s+(\d)/5", body_txt) or re.search(r"\b(\d)/5\b", head)
    d["score"] = m.group(1) if m else None
    d["nobasis"] = bool(re.search(r"KHÔNG CÓ basis CFD|giá GC|chưa có basis", body_txt))
    d["hm"] = hm_of(head)
    return d


def parse_signal(fam, lines, body_txt):
    """zone / break / engine / add / watch -> dict or None"""
    d = parse_common(lines, body_txt)
    head = lines[0]
    d["side"] = side_of(head) or side_of(body_txt.split("\n")[1] if "\n" in body_txt else "")
    m = re.search(r"Vào(?:\s+thêm)?\s+(" + RNG + r")\s*·\s*SL\s+(?:" + NUM + r"\s*→\s*)?(" + NUM + r")\s*·\s*TP\s+(?:" + NUM + r"\s*→\s*)?(" + NUM + r")", body_txt)
    if m:
        d["lo"], d["hi"] = rng_of(m.group(1))
        d["sl"], d["tp"] = fnum(m.group(2)), fnum(m.group(3))
    elif fam == "watch":
        mw = re.search(r"Chờ (?:hồi|lùi)\s+(" + RNG + r")", body_txt)
        ms = re.search(r"\bSL\s+(" + NUM + r")", body_txt)
        if not mw:
            return None
        d["lo"], d["hi"] = rng_of(mw.group(1))
        d["sl"] = fnum(ms.group(1)) if ms else None
        d["tp"] = None
        mm = re.search(r"CANH (?:SHORT|LONG)\s+(" + NUM + r")", head)
        d["watch_level"] = fnum(mm.group(1)) if mm else None
        d["detail"] = (_line(lines, r"^Khớp:\s*(.+)$") or [None, None])[1] if _line(lines, r"^Khớp:\s*(.+)$") else None
    else:
        return None
    if d.get("lo") is None:
        return None
    if fam == "break":
        mm = re.search(r"PHÁ\s+(" + NUM + r")", head)
        d["level"] = fnum(mm.group(1)) if mm else None
        mm = re.search(r"đuổi\s+(LONG|SHORT)", head)
        if mm:
            d["side"] = "long" if mm.group(1) == "LONG" else "short"
    if fam == "zone":
        d["zk"] = "star" if "⭐" in head else ("dca" if "DCA" in head else "zone")
    if fam in ("engine", "add"):
        mcs = re.findall(r"\b([CE]-\d{4})\b", body_txt)
        d["eng"] = (mcs[-1] if fam == "add" else mcs[0]) if mcs else None
        ms = re.search(r"Bộ\s+([CE])(?:\s+(\d)/5)?", head + " " + body_txt)
        d["set"] = ms.group(1) if ms else None
        if ms and ms.group(2):
            d["score"] = ms.group(2)
        if fam == "add":
            mp = re.search(r"CẬP NHẬT\s+([CE]-\d{4})", head)
            d["parent_eng"] = mp.group(1) if mp else None
    if d["side"] is None:
        return None
    return d


def parse_plan(lines, body_txt):
    d = parse_common(lines, body_txt)
    head = lines[0]
    ms = re.search(r"PHIÊN\s+(Á|ÂU|MỸ|ĐÊM)", head)
    d["sess"] = ms.group(1) if ms else ""
    star = None
    for l in lines:
        m = re.search(r"⭐\s*(MUA|BÁN)(?:\s+vào)?\s+(" + RNG + r")\s*·\s*SL\s+(" + NUM + r")\s*·\s*TP\s+(" + NUM + r")(.*)$", l)
        if m:
            lo, hi = rng_of(m.group(2))
            q = re.search(r"\b(Mạnh|TB|Yếu)\b", m.group(5) or "")
            star = dict(side=side_of(m.group(1)), lo=lo, hi=hi, sl=fnum(m.group(3)), tp=fnum(m.group(4)), strength=q.group(1) if q else None,
                        weak="yếu" in (m.group(5) or ""))
    d["star"] = star
    d["no_star"] = bool(_line(lines, r"⭐.*KHÔNG CÓ vùng vào"))
    levels = []
    for l in lines:
        if re.match(r"^(Vào sớm/DCA|DCA)\s*:", l):
            txt = l.split(":", 1)[1]
            for sd, grp in re.findall(r"(MUA|BÁN)\s+((?:" + RNG + r")(?:\s*/\s*(?:" + RNG + r"))*)", txt):
                for x in re.split(r"\s*/\s*", grp):
                    lo, hi = rng_of(x)
                    if lo is not None:
                        levels.append(dict(side=side_of(sd), lo=lo, hi=hi))
    d["early"] = levels
    brks = []
    for l in lines:
        for mm in re.finditer(r"(Phá|Thủng)\s+(" + NUM + r")\s+đuổi\s+(LONG|SHORT)", l):
            brks.append(dict(side="long" if mm.group(3) == "LONG" else "short", level=float(mm.group(2))))
    d["breaks"] = brks
    return d


def parse_event(lines, body_txt):
    head = lines[0]
    m = re.search(r"CẬP NHẬT\s+([CE]-\d{4})\s+(MUA|BÁN)", head)
    if not m:
        return None
    d = dict(eng=m.group(1), side=side_of(m.group(2)), hm=hm_of(head))
    ev = ""
    for l in lines[1:3]:
        ev += " " + l
    d["raw"] = body_txt
    if re.search(r"Chạm TP|✅", head + ev):
        d["ev"] = "TP"
    elif re.search(r"Chạm SL|❌", head + ev):
        d["ev"] = "SL"
    elif re.search(r"\+1R|🛡️", head + ev):
        d["ev"] = "BE"
    elif re.search(r"Hết giờ|⏱️|hết giờ", head + ev):
        d["ev"] = "TIME"
    elif re.search(r"cắt|✂", head + ev, re.I) and "cân nhắc" in (head + ev).lower():
        d["ev"] = "CUT"
    elif re.search(r"Cảnh báo|WARN|cảnh báo", head + ev):
        d["ev"] = "WARN"
    elif re.search(r"Giữ|👍", head + ev):
        d["ev"] = "HOLD"
    elif re.search(r"Kết thúc|🏁", head + ev):
        d["ev"] = "END"
    elif re.search(r"Đảo hướng", head + ev):
        d["ev"] = "REV"
    else:
        d["ev"] = "INFO"
    mp = re.search(r"Giá\s+(" + NUM + r")", body_txt)
    d["price"] = fnum(mp.group(1)) if mp else None
    mr = re.search(r"([+-]\d+(?:\.\d+)?)\s*R\b", body_txt)
    d["R"] = fnum(mr.group(1)) if mr else None
    ms = re.search(r"SL\s+(" + NUM + r")\s*→\s*(" + NUM + r")", body_txt)
    d["sl_old"], d["sl_new"] = (fnum(ms.group(1)), fnum(ms.group(2))) if ms else (None, None)
    d["final"] = bool(re.search(r"·\s*đóng\b|→ ĐÓNG", body_txt))
    mw = re.search(r"Lý do:\s*(.+)$", body_txt, re.M)
    d["why"] = mw.group(1).strip() if mw else None
    return d


# ------------------------------------------------------------------ rendering
def head_line(sym, kind, tid=None, hm=None, side=None, ic=None):
    ic = ic or icon(side)
    parts = ["%s %s" % (ic, LABEL.get(sym, sym)), kind]
    if tid:
        parts.append(tid)
    parts.append(hm or now().strftime("%H:%M"))
    return " · ".join(parts)


def strength_line(strength, src, score=None, weak=False):
    s = strength or strength_from(src)
    bits = ["Độ mạnh %s%s" % (s, " yếu" if (weak and s != "Yếu") else "")]
    bits.append("Nguồn %s" % (src or "không rõ"))
    if score:
        bits.append("Điểm %s/5" % score)
    return " · ".join(bits)


def ctx_line(counter, neutral, hb, lot):
    if hb and not counter and not neutral and hb.get("held") in ("LONG", "SHORT"):
        return "Bias %s cùng chiều" % BIAS_WORD.get(hb["held"])
    if counter:
        return "⚠️ NGƯỢC BIAS %s · giảm size lot x%s · TP nhanh" % (BIAS_WORD.get(hb.get("held"), ""), ("%.2f" % lot).rstrip("0").rstrip("."))
    if neutral:
        return "🟡 Bias TRUNG TÍNH đang đứng ngoài · chỉ vào nếu M5 xác nhận rõ · lot x%s" % ("%.2f" % lot).rstrip("0").rstrip(".")
    return None


def finish(lines, bot=None):
    out = [l for l in lines if l]
    if bot:
        out.extend(bot if isinstance(bot, list) else [bot])
    return nopar("\n".join(out))


def r_zone(sym, d, tr, ref=None):
    side = d["side"]
    counter, neutral, hb = ctx_flags(sym, side)
    star = d.get("zk") == "star"
    kind_lab = "VÀO VÙNG ⭐" if star else "VÀO VÙNG DCA"
    strength = d.get("strength") or strength_from(d.get("src"))
    lot = lot_factor(strength, "star" if star else "dca", counter, neutral)
    unit = "GC" if d.get("nobasis") else "CFD"
    lines = [head_line(sym, kind_lab, tr["id"], d["hm"], side),
             "%s · Vào %s · SL %s · TP %s" % (act(side), rng_txt(d["lo"], d["hi"]), g(d["sl"]), g(d["tp"])),
             strength_line(strength, d.get("src"), d.get("score"), d.get("weak")),
             ctx_line(counter, neutral, hb, lot)]
    if d.get("nobasis"):
        lines.append("⚠️ Chưa có basis CFD, giá GC, không đưa vào bot")
    if star:
        tay = "Tay: chờ M5 đóng xác nhận trong vùng rồi vào · SL ngoài tường · lot x%s" % ("%.2f" % lot).rstrip("0").rstrip(".")
        action = "ARM"
    else:
        par = ref
        if par:
            tay = "Tay: chỉ thêm nếu vùng 2 rõ và dùng chung SL của %s · không thêm lần 3" % par["id"]
        else:
            tay = "Tay: vùng sớm, chờ M5 xác nhận · không bình quân giá xuống khi chưa có vùng 2 rõ"
        action = "ADD" if par else "ARM"
    lines.append(tay)
    bot = bot_line(tr["id"], action, sym, side, tr["entry"], d["sl"], d["tp"], lot, (ref or {}).get("id") if ref else "-", unit)
    return finish(lines, bot), dict(lot=lot, action=action)


def r_break(sym, d, tr):
    side = d["side"]
    counter, neutral, hb = ctx_flags(sym, side)
    strength = d.get("strength") or strength_from(d.get("src"))
    lot = lot_factor(strength, "break", counter, neutral)
    unit = "GC" if d.get("nobasis") else "CFD"
    lv = d.get("level")
    lines = [head_line(sym, "PHÁ MỨC", tr["id"], d["hm"], side),
             "%s đuổi%s · Vào %s · SL %s · TP %s" % (act(side), (" · phá %s" % g(lv)) if lv else "", rng_txt(d["lo"], d["hi"]), g(d["sl"]), g(d["tp"])),
             strength_line(strength, d.get("src"), d.get("score"), d.get("weak")),
             ctx_line(counter, neutral, hb, lot)]
    if d.get("nobasis"):
        lines.append("⚠️ Chưa có basis CFD, giá GC, không đưa vào bot")
    lines.append("Tay: đuổi sau khi M5 đã đóng ngoài mức · SL %s · không đuổi lần 2 · lot x%s" % (g(d["sl"]), ("%.2f" % lot).rstrip("0").rstrip(".")))
    bot = bot_line(tr["id"], "ENTER", sym, side, tr["entry"], d["sl"], d["tp"], lot, "-", unit)
    return finish(lines, bot), dict(lot=lot, action="ENTER")


def r_engine(sym, d, tr):
    side = d["side"]
    counter, neutral, hb = ctx_flags(sym, side)
    strength = d.get("strength") or strength_from(d.get("src"))
    lot = lot_factor(strength, "engine", counter, neutral)
    unit = "GC" if d.get("nobasis") else "CFD"
    setlab = ("Bộ %s%s" % (d.get("set") or "", (" %s/5" % d["score"]) if d.get("score") else "")).strip()
    lines = [head_line(sym, "VÀO LỆNH " + setlab, tr["id"], d["hm"], side),
             "%s · Vào %s · SL %s · TP %s" % (act(side), rng_txt(d["lo"], d["hi"]), g(d["sl"]), g(d["tp"])),
             strength_line(strength, d.get("src")),
             ctx_line(counter, neutral, hb, lot)]
    if d.get("nobasis"):
        lines.append("⚠️ Chưa có basis CFD, giá GC, không đưa vào bot")
    lines.append("Tay: vào theo Vào/SL/TP · mã gốc %s · lot x%s" % (d.get("eng") or "-", ("%.2f" % lot).rstrip("0").rstrip(".")))
    bot = bot_line(tr["id"], "ENTER", sym, side, tr["entry"], d["sl"], d["tp"], lot, "-", unit)
    return finish(lines, bot), dict(lot=lot, action="ENTER")


def r_add(sym, d, tr, parent):
    side = d["side"]
    counter, neutral, hb = ctx_flags(sym, side)
    strength = d.get("strength") or strength_from(d.get("src"))
    lot = lot_factor(strength, "add", counter, neutral)
    unit = "GC" if d.get("nobasis") else "CFD"
    pid = parent["id"] if parent else "-"
    lines = [head_line(sym, "DỒN LỆNH", tr["id"], d["hm"], side),
             "%s thêm · Vào %s · SL chung %s · TP %s · gốc %s" % (act(side), rng_txt(d["lo"], d["hi"]), g(d["sl"]), g(d["tp"]), pid),
             strength_line(strength, d.get("src"), d.get("score")),
             ctx_line(counter, neutral, hb, lot),
             "Tay: thêm đúng 1 lần, dùng SL chung mới · không thêm lần 3 · lot x%s" % ("%.2f" % lot).rstrip("0").rstrip(".")]
    bot = bot_line(tr["id"], "ADD", sym, side, tr["entry"], d["sl"], d["tp"], lot, pid, unit)
    return finish(lines, bot), dict(lot=lot, action="ADD")


def r_watch(sym, d, tr):
    side = d["side"]
    counter, neutral, hb = ctx_flags(sym, side)
    strength = d.get("strength") or strength_from(d.get("src"))
    lot = lot_factor(strength, "watch", counter, neutral)
    unit = "GC" if d.get("nobasis") else "CFD"
    lines = [head_line(sym, "CANH " + ("LONG" if side == "long" else "SHORT"), tr["id"], d["hm"], side),
             "%s · chờ %s %s %s · SL %s" % (act(side), "hồi" if side == "short" else "lùi", rng_txt(d["lo"], d["hi"]), "bị từ chối" if side == "short" else "giữ được", g(d["sl"])),
             strength_line(strength, d.get("src")),
             ctx_line(counter, neutral, hb, lot),
             "Tay: chưa phải lệnh · chỉ vào khi M5 xác nhận tại vùng · không đuổi"]
    bot = bot_line(tr["id"], "WATCH", sym, side, tr["entry"], d["sl"], None, lot, "-", unit)
    return finish(lines, bot), dict(lot=lot, action="WATCH")


def r_followup(sym, tr, ev, d=None, hm=None, price=None, why=None, R=None):
    """ev: BE | TP | SL | TIME | CUT | WARN | HOLD | END | CANCEL | FLIPX"""
    side = tr["side"]
    hm = hm or now().strftime("%H:%M")
    ent, sl, tp = tr.get("entry"), tr.get("sl"), tr.get("tp")
    rtxt = (" · %+.1fR" % R) if R is not None else ""
    ptxt = (" · giá %s" % g(price)) if price is not None else ""
    ref = "%s %s %s" % (act(side), tr["id"], g(ent))
    if ev == "BE":
        lines = [head_line(sym, "DỜI SL", tr["id"], hm, side),
                 "%s · SL %s→%s hòa vốn · TP giữ %s%s%s" % (act(side), g(sl), g(ent), g(tp), rtxt, ptxt),
                 "Lý do: %s" % (why or "đạt +1R"),
                 "Tay: dời SL về hòa vốn · chốt 1 phần 50% nếu muốn khóa lãi"]
        bot = [bot_line(tr["id"], "MOVE_SL", sym, side, ent, ent, tp, None, "-", tr.get("unit", "CFD")),
               bot_line(tr["id"], "PARTIAL", sym, side, "-", "-", "-", 0.5, "-", tr.get("unit", "CFD"))]
    elif ev == "TP":
        lines = [head_line(sym, "ĐÓNG", tr["id"], hm, side),
                 "%s · chạm TP %s · chốt lời%s%s" % (act(side), g(tp), rtxt, ptxt),
                 "Tay: đóng toàn bộ %s" % tr["id"]]
        bot = bot_line(tr["id"], "CLOSE", sym, side, "-", "-", "-", None, "TP", tr.get("unit", "CFD"))
    elif ev == "SL":
        lines = [head_line(sym, "ĐÓNG", tr["id"], hm, side),
                 "%s · chạm SL %s · cắt lỗ%s%s" % (act(side), g(sl), rtxt, ptxt),
                 "Tay: đóng toàn bộ %s nếu chưa tự đóng · không vào lại cùng vùng ngay" % tr["id"]]
        bot = bot_line(tr["id"], "CLOSE", sym, side, "-", "-", "-", None, "SL", tr.get("unit", "CFD"))
    elif ev in ("TIME", "END"):
        lines = [head_line(sym, "ĐÓNG", tr["id"], hm, side),
                 "%s · hết thời gian theo dõi%s%s" % (act(side), rtxt, ptxt),
                 "Tay: đóng %s nếu chưa có lãi từ +0.5R, còn lại dời SL hòa vốn" % tr["id"]]
        bot = bot_line(tr["id"], "CLOSE", sym, side, "-", "-", "-", None, "TIME", tr.get("unit", "CFD"))
    elif ev == "CUT":
        lines = [head_line(sym, "ĐÓNG", tr["id"], hm, side),
                 "%s · cắt sớm%s%s" % (act(side), rtxt, ptxt),
                 "Lý do: %s" % (why or "chưa đạt +0.5R đúng hạn"),
                 "Tay: đóng %s theo kế hoạch cắt sớm" % tr["id"]]
        bot = bot_line(tr["id"], "CLOSE", sym, side, "-", "-", "-", None, "CUT", tr.get("unit", "CFD"))
    elif ev == "WARN":
        lines = [head_line(sym, "CẢNH BÁO", tr["id"], hm, side, "🟡"),
                 "%s · dòng lệnh quay ngược%s%s" % (act(side), rtxt, ptxt),
                 "Lý do: %s" % (why or "delta nến M5 ngược chiều"),
                 "Tay: giữ SL %s · không thêm · cân nhắc chốt 1 phần" % g(sl)]
        bot = bot_line(tr["id"], "HOLD", sym, side, "-", sl, "-", None, "WARN", tr.get("unit", "CFD"))
    elif ev == "HOLD":
        lines = [head_line(sym, "GIỮ", tr["id"], hm, side, "🟡"),
                 "%s · giữ lệnh, SL TP không đổi%s%s" % (act(side), rtxt, ptxt),
                 "Tay: giữ %s" % tr["id"]]
        bot = bot_line(tr["id"], "HOLD", sym, side, "-", sl, tp, None, "-", tr.get("unit", "CFD"))
    elif ev == "CANCEL":
        lines = [head_line(sym, "HỦY", tr["id"], hm, side, "⚪"),
                 "%s · %s hết hiệu lực%s" % (act(side), tr["id"], (": " + why) if why else ""),
                 "Tay: bỏ vùng %s, không vào" % g(ent)]
        bot = bot_line(tr["id"], "CANCEL", sym, side, "-", "-", "-", None, "-", tr.get("unit", "CFD"))
    else:
        return None
    return finish(lines, bot)



# ------------------------------------------------------------------ bias messages (daemon)
CONF_WORD = {"TB": "trung bình", "tb": "trung bình", "cao": "cao", "trung bình": "trung bình", "thấp": "thấp"}


def _fl_R(tr, price):
    try:
        risk = _risk0(tr)
        if not risk or price is None or tr.get("unit", "CFD") != "CFD":
            return None
        sg = 1 if tr["side"] == "long" else -1
        return _capR(sg * (price - tr["entry"]) / risk, tr, "gia")
    except Exception:
        return None


def flip_actions(b, sym, new, price):
    """Chi dan cho lenh dang mo khi bias doi / dung ngoai. -> list(dict(tr, act, txt, bot))"""
    out = []
    for tr in sorted(open_trades(b, sym), key=lambda x: x["created"]):
        R = _fl_R(tr, price)
        rtxt = ("%+.1fR" % R) if R is not None else None
        if new in ("LONG", "SHORT"):
            opp = (new == "LONG") != (tr["side"] == "long")
            if not opp:
                continue
            if tr["status"] == "BE":
                a, t = "HOLD", "giữ, SL đã hòa vốn"
            elif R is None:
                a, t = "CLOSE", "đóng nếu chưa lãi từ +0.5R, còn lại dời SL hòa vốn"
            elif R >= 0.5:
                a, t = "MOVE_SL", "dời SL hòa vốn %s, đang %s" % (g(tr["entry"]), rtxt)
            else:
                a, t = "CLOSE", "đóng, đang %s" % rtxt
        else:
            if tr["status"] == "BE":
                a, t = "HOLD", "giữ, SL hòa vốn, không DCA"
            elif R is not None and R >= 0.5:
                a, t = "MOVE_SL", "dời SL hòa vốn %s, đang %s, không DCA" % (g(tr["entry"]), rtxt)
            else:
                a, t = "HOLD", "giữ SL không đổi, không DCA%s" % ((", đang " + rtxt) if rtxt else "")
        out.append(dict(tr=tr, act=a, txt="%s %s %s: %s" % (tr["id"], act(tr["side"]), g(tr["entry"]), t)))
    return out


def _star_wait(b, sym, new):
    side = {"LONG": "long", "SHORT": "short"}.get(new)
    if not side:
        return None
    c = [tr for tr in b["trades"].values() if tr["sym"] == sym and tr["kind"] == "star" and tr["side"] == side and tr["status"] in ("PLAN", "ARMED")]
    c.sort(key=lambda x: x["created"])
    return c[-1] if c else None


def _acts_lines(acts, sym):
    L, bots = [], []
    for a in acts[:3]:
        L.append("• " + a["txt"])
        tr = a["tr"]
        if a["act"] == "CLOSE":
            bots.append(bot_line(tr["id"], "CLOSE", sym, tr["side"], "-", "-", "-", None, "BIAS", tr.get("unit", "CFD")))
        elif a["act"] == "MOVE_SL":
            bots.append(bot_line(tr["id"], "MOVE_SL", sym, tr["side"], tr["entry"], tr["entry"], tr.get("tp"), None, "BIAS", tr.get("unit", "CFD")))
        else:
            bots.append(bot_line(tr["id"], "HOLD", sym, tr["side"], "-", tr.get("sl"), tr.get("tp"), None, "BIAS", tr.get("unit", "CFD")))
    if len(acts) > 3:
        L.append("• và %d lệnh khác theo cùng quy tắc" % (len(acts) - 3))
    return L, bots


def msg_flip(sym, old, new, conf, hm, hold_min, b, price, reason=None, band=False):
    side = {"LONG": "long", "SHORT": "short"}[new]
    acts = flip_actions(b, sym, new, price)
    L = [head_line(sym, "BIAS ĐỔI", None, hm, side, "🔄"),
         "%s → %s · tin cậy %s · đã xác nhận giữ %d phút%s" % (BIAS_WORD.get(old, "?"), BIAS_WORD[new], CONF_WORD.get(conf, conf or "thấp"), hold_min, " ngoài VWAP + 2 ATR" if band else "")]
    if reason:
        L.append("Lý do: " + reason[:90])
    al, bots = _acts_lines(acts, sym)
    if al:
        L.append("Lệnh ngược bias đang mở:")
        L.extend(al)
    else:
        L.append("Không có lệnh ngược bias đang mở")
    st = _star_wait(b, sym, new)
    L.append(("Chờ ⭐ %s %s %s" % (st["id"], act(st["side"]), rng_txt(st["lo"], st["hi"]))) if st else "Chưa có ⭐ cùng chiều")
    L.append("Tay: không mở lệnh mới chỉ vì bias đổi · chỉ vào tại ⭐ hoặc DCA khi M5 xác nhận")
    head_bot = "🤖 BIAS|%s|%s|%s|since=%s" % (sym, new, (conf or "thấp").replace(" ", "_"), hm)
    return finish(L, [head_bot] + bots)


def msg_neutral(sym, old, why, hm, b, price, until_hm=None, code="chop"):
    acts = flip_actions(b, sym, "NEUTRAL", price)
    L = [head_line(sym, "ĐỨNG NGOÀI", None, hm, None, "🟡"),
         "Bias đảo liên tục, chưa có hướng rõ · %s" % why,
         "Giữ nguyên trạng thái này tới khi một chiều ổn định đủ 60 phút" + ((", sớm nhất %s" % until_hm) if until_hm else "")]
    al, bots = _acts_lines(acts, sym)
    if al:
        L.append("Lệnh đang mở:")
        L.extend(al)
    else:
        L.append("Không có lệnh đang mở")
    L.append("Tay: không mở lệnh mới · ⭐ chỉ vào nửa size khi M5 xác nhận rõ · không DCA")
    return finish(L, ["🤖 BIAS|%s|NEUTRAL|%s|until=%s" % (sym, code, until_hm or "-")] + bots)


def msg_resume(sym, new, flip, hm, b, price):
    side = {"LONG": "long", "SHORT": "short"}[new]
    L = [head_line(sym, "BIAS RÕ LẠI", None, hm, side, "🔄"),
         "%s ổn định đủ 60 phút, thoát trạng thái đứng ngoài%s" % (BIAS_WORD[new], " · đổi hướng so với trước khi đứng ngoài" if flip else "")]
    acts = flip_actions(b, sym, new, price)
    al, bots = _acts_lines(acts, sym)
    if al:
        L.append("Lệnh ngược bias đang mở:")
        L.extend(al)
    st = _star_wait(b, sym, new)
    L.append(("Chờ ⭐ %s %s %s" % (st["id"], act(st["side"]), rng_txt(st["lo"], st["hi"]))) if st else "Chưa có ⭐ cùng chiều")
    L.append("Tay: vào lại tại ⭐ khi M5 xác nhận · lot bình thường")
    return finish(L, ["🤖 BIAS|%s|%s|resume|since=%s" % (sym, new, hm)] + bots)



# ---------------------------------------------------------------- M1 + delta GC (08/12/2026, tpsl_rules.json "m1")
M1LOG = os.path.join(_TPD, "m1_shadow.jsonl")


def _m1log(rec):
    try:
        rec["ts"] = now().strftime("%Y-%m-%d %H:%M:%S")
        with open(M1LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


def _m1_virtual(tr, price, t):
    """Lenh ao (che do shadow): sau khi M1 xac nhan ma M5 chua vao, theo doi SL/TP/8h bang gia CFD hien tai va ghi ket qua."""
    v = tr.get("m1sh")
    if not v or v.get("done"):
        return False
    sg = 1 if tr["side"] == "long" else -1
    sl, tp, fp = tr.get("sl"), tr.get("tp"), v["px"]
    ex = why = None
    if sl is not None and sg * (price - sl) <= 0:
        ex, why = sl, "SL"
    elif tp is not None and sg * (price - tp) >= 0:
        ex, why = tp, "TP"
    elif t.timestamp() - v["ep"] > 480 * 60:
        ex, why = price, "TIME"
    if ex is None:
        return False
    r0 = max(float(v.get("r0") or 0), 1.0)
    pnl = sg * (ex - fp) - 0.25
    v["done"] = True
    _m1log(dict(ev="m1_virtual_exit", id=tr.get("id"), side=tr["side"], fill=fp, exit=ex, why=why, pnl=round(pnl, 2), R=round(pnl / r0, 2),
                m5_status=tr.get("status")))
    return True


def _m1_step(tr, sym, price, t, sg, sl, lo, hi, tol, ts):
    """Goi moi chu ky khi lenh ARMED da cham vung. Nen M1 CFD tu mau gia (nhu M5). Khi nen M1 dong thoa:
    dung chieu + trong dai vung + khong thung SL + delta GC cong don tu luc cham vung CUNG chieu -> xac nhan.
    live: lenh ACTIVE ngay (tra True). shadow: ghi log + lenh ao, khong doi lenh that. Khong goi API, chi doc file tick local."""
    mode = TPC.m1_mode() if TPC is not None else "off"
    if mode == "off":
        tr.pop("m1", None)
        return False
    k1 = int(t.timestamp() // 60)
    m1 = tr.get("m1")
    fired = False
    if m1 and m1[0] != k1:
        o, c, lo_, hi_ = m1[1], m1[2], m1[3], m1[4]
        r0 = abs(tr["entry"] - sl) or 1.0
        if sg > 0:
            ok = c > o and lo - tol <= c <= hi + tol + 0.5 * r0 and lo_ > sl
        else:
            ok = c < o and lo - tol - 0.5 * r0 <= c <= hi + tol and hi_ < sl
        if ok:
            try:
                import gc_bars as _G
                t0 = int(dt.datetime.strptime(tr["touched_at"][:19], "%Y-%m-%d %H:%M:%S").timestamp()) // 60 * 60
                d = _G.delta_since(t0, (m1[0] + 1) * 60)
            except Exception:
                d = None
            if d is None or sg * d <= 0:
                ok = False          # khong co delta GC (feed cu/loi) hoac delta khong dong thuan -> khong xac nhan
        m1 = None
        if ok:
            fired = True
            if mode == "live":
                tr["status"], tr["activated_at"], tr["fill_px"] = "ACTIVE", ts, c
                tr["risk0"] = abs(tr["entry"] - sl)
                tr["r1"] = False
                tr["route"] = "m1"
                tr.pop("m5", None)
                tr.pop("m1", None)
                log("fill %s %s M1 xac nhan dong %s delta %+d" % (tr["id"], sym, g(c), d))
                _m1log(dict(ev="m1_fill_live", id=tr["id"], side=tr["side"], px=c, delta=d))
                return True
            if not tr.get("m1sh"):
                tr["m1sh"] = dict(px=c, ep=t.timestamp(), r0=abs(tr["entry"] - sl), delta=d)
                _m1log(dict(ev="m1_fire", id=tr["id"], side=tr["side"], px=c, delta=d, sl=sl, tp=tr.get("tp"), m5_status=tr.get("status"),
                            touched_at=tr.get("touched_at")))
    if not m1 or m1[0] != k1:
        m1 = [k1, price, price, price, price]
    else:
        m1[2], m1[3], m1[4] = price, min(m1[3], price), max(m1[4], price)
    tr["m1"] = m1
    return False


def manager_events(b, sym, price):
    """Theo doi lenh v2 (zone/break) bang gia CFD hien tai -> list(dict(tr, ev, R, text)). Khong bao lenh engine (engine tu bao).
    07/12/2026 (tpsl_rules.json fill.enabled): vung ARMED phai CHAM gia CFD [lo-tol, hi+tol] roi co nen M5 dong xac nhan moi thanh ACTIVE;
    chua xac nhan ma cham SL/TP/qua 8h -> HUY (giu luat cu). R = (thoat - vao)/rui ro goc, thoat TP/SL tinh tai muc, chan |R| <= cap.
    Lenh da vao (ACTIVE/BE) -> luon bao dong lenh (moi do manh)."""
    if TPC is None or not TPC.fill_on():
        return _manager_events_old(b, sym, price)
    out = []
    t = now()
    ts = t.strftime("%Y-%m-%d %H:%M:%S")
    tol = TPC.fill_tol(sym)
    m5c = TPC.m5_confirm()
    since = str(TPC.cfg().get("plan_manage_since") or "")
    dirty = False
    for tr in list(b["trades"].values()):
        if tr["sym"] != sym or tr.get("managed") != "v2" or tr.get("unit") != "CFD":
            continue
        if tr["kind"] not in ("star", "break", "dca"):
            continue
        try:
            if _m1_virtual(tr, price, t):
                dirty = True
        except Exception:
            pass
        st = tr["status"]
        plan_m = (st == "PLAN" and tr["kind"] == "star" and tr.get("sl") is not None and tr.get("tp") is not None
                  and since and str(tr.get("created", "")) >= since)
        if st not in ("ARMED", "ACTIVE", "BE") and not plan_m:
            continue
        sg = 1 if tr["side"] == "long" else -1
        e, sl, tp = tr["entry"], tr.get("sl"), tr.get("tp")
        loud = tr["kind"] in ("star", "break") or tr.get("strength") in ("Mạnh", "TB")
        waiting = st in ("ARMED", "PLAN")
        try:
            t0 = tr.get("activated_at") if not waiting else None
            age = (t - dt.datetime.strptime((t0 or tr.get("armed_at") or tr["created"])[:19], "%Y-%m-%d %H:%M:%S")).total_seconds() / 60
        except Exception:
            age = 0
        ev = None
        if waiting:
            if not tr.get("touched") and tr["lo"] - tol <= price <= tr["hi"] + tol:
                tr["touched"], tr["touched_at"] = True, ts
                dirty = True
            if tr.get("touched") and sl is not None:
                k = int(t.timestamp() // 300)
                m = tr.get("m5")
                if m and m[0] != k:          # nen M5 truoc (tu luc cham vung) da dong
                    o, c, lo_, hi_ = m[1], m[2], m[3], m[4]
                    r0 = abs(e - sl) or 1.0
                    if sg > 0:
                        ok = c > o and tr["lo"] - tol <= c <= tr["hi"] + tol + 0.5 * r0 and lo_ > sl
                    else:
                        ok = c < o and tr["lo"] - tol - 0.5 * r0 <= c <= tr["hi"] + tol and hi_ < sl
                    if not m5c:
                        ok = sg * (c - sl) > 0
                    m = None
                    if ok:
                        tr["status"], tr["activated_at"], tr["fill_px"] = "ACTIVE", ts, c
                        tr["risk0"] = abs(e - sl)
                        tr["r1"] = False
                        waiting, st, age = False, "ACTIVE", 0
                        log("fill %s %s M5 xac nhan dong %s" % (tr["id"], sym, g(c)))
                        tr["route"] = "m5"
                        tr.pop("m1", None)
                        if TPC.m1_mode() != "off":
                            _m1log(dict(ev="m5_fill", id=tr["id"], side=tr["side"], px=c, m1_fired=bool(tr.get("m1sh"))))
                if waiting:
                    try:
                        if _m1_step(tr, sym, price, t, sg, sl, tr["lo"], tr["hi"], tol, ts):
                            waiting, st, age = False, "ACTIVE", 0
                            m = None
                            tr["status"] = "ACTIVE"
                    except Exception as _ex:
                        log("m1_step %s: %s" % (tr.get("id"), _ex))
                if waiting:
                    if not m or m[0] != k:
                        m = [k, price, price, price, price]
                    else:
                        m[2], m[3], m[4] = price, min(m[3], price), max(m[4], price)
                    tr["m5"] = m
                else:
                    tr.pop("m5", None)
                dirty = True
        if waiting:
            if tr.get("touched") and tp is not None and sg * (price - tp) >= 0:
                ev = "CANCEL_TP"
            elif tr.get("touched") and sl is not None and sg * (price - sl) <= 0:
                ev = "CANCEL_SL"
            elif age > 480:
                ev = "CANCEL_TIME"
            R = None
        else:
            risk = _risk0(tr)
            R = None
            if tp is not None and sg * (price - tp) >= 0:
                ev, px_ = "TP", tp
            elif st == "BE" and sg * (price - e) <= 0:
                ev, px_ = "SL_BE", e
            elif sl is not None and st != "BE" and sg * (price - sl) <= 0:
                ev, px_ = "SL", sl
            else:
                px_ = price
                Rp = (sg * (price - e) / risk) if risk else None
                be_ok = not tr.get("rule") or bool(TPC.cfg().get("be_on_rule_trades"))   # luat TP/SL moi: 1 TP, khong doi SL hoa von
                if be_ok and Rp is not None and Rp >= 1.0 and not tr.get("r1"):
                    ev = "BE"
                elif age > 480:
                    ev = "TIME"
            if ev and risk:
                R = _capR(sg * (px_ - e) / risk, tr, ev)
                if ev == "SL_BE":
                    R = 0.0
        if not ev:
            continue
        dirty = True
        if ev == "BE":
            tr["r1"] = True
            tr["status"] = "BE"
        else:
            tr["status"] = "CLOSED"
            tr["closed_by"] = ev
            tr["closed_at"] = ts
            if R is not None:
                tr["R"] = round(R, 2)
        if ev.startswith("CANCEL"):
            if st == "PLAN" and not tr.get("touched"):
                continue                     # ke hoach chua cham vung: dong im lang
            if not (loud or tr.get("touched")):
                continue
        elif not (loud or (TPC.close_all() and tr.get("activated_at"))):
            continue
        if ev.startswith("CANCEL"):
            why = {"CANCEL_TP": "giá đã chạy hết tới TP khi chưa có M5 xác nhận", "CANCEL_SL": "giá thủng SL khi chưa có M5 xác nhận",
                   "CANCEL_TIME": "quá 8 giờ chưa có xác nhận"}[ev]
            txt = r_followup(sym, tr, "CANCEL", None, t.strftime("%H:%M"), price, why, None)
        elif ev == "SL_BE":
            txt = r_followup(sym, dict(tr, sl=e), "SL", None, t.strftime("%H:%M"), price, None, R)
            txt = txt.replace("cắt lỗ", "hòa vốn") if txt else txt
        else:
            txt = r_followup(sym, tr, ev, None, t.strftime("%H:%M"), price, None, R)
        if txt:
            out.append(dict(tr=tr, ev=ev, R=R, text=txt))
    if dirty and not out:
        try:
            book_save(b)
        except Exception:
            pass
    return out


def _manager_events_old(b, sym, price):
    """Theo doi lenh v2 (zone/break) bang gia CFD hien tai -> list(dict(tr, ev, R, text)). Khong bao lenh engine (engine tu bao)."""
    out = []
    t = now()
    for tr in list(b["trades"].values()):
        if tr["sym"] != sym or tr.get("managed") != "v2" or tr["status"] not in ("ARMED", "ACTIVE", "BE") or tr.get("unit") != "CFD":
            continue
        if tr["kind"] not in ("star", "break", "dca"):
            continue
        sg = 1 if tr["side"] == "long" else -1
        e, sl, tp = tr["entry"], tr.get("sl"), tr.get("tp")
        loud = tr["kind"] in ("star", "break") or tr.get("strength") in ("Mạnh", "TB")
        try:
            age = (t - dt.datetime.strptime((tr.get("armed_at") or tr["created"])[:19], "%Y-%m-%d %H:%M:%S")).total_seconds() / 60
        except Exception:
            age = 0
        R = _fl_R(tr, price)
        ev = None
        armed = tr["status"] == "ARMED"
        if tp is not None and sg * (price - tp) >= 0:
            ev = "CANCEL_TP" if armed else "TP"
        elif tr["status"] == "BE" and sg * (price - e) <= 0:
            ev = "SL_BE"
        elif sl is not None and tr["status"] != "BE" and sg * (price - sl) <= 0:
            ev = "CANCEL_SL" if armed else "SL"
        elif R is not None and R >= 1.0 and not tr.get("r1"):
            ev = "BE"
        elif age > 480:
            ev = "CANCEL_TIME" if armed else "TIME"
        if not ev:
            continue
        if ev == "BE":
            tr["r1"] = True
            tr["status"] = "BE"
        else:
            tr["status"] = "CLOSED"
            tr["closed_by"] = ev
        if not loud:
            continue
        if ev.startswith("CANCEL"):
            why = {"CANCEL_TP": "giá đã chạy hết tới TP khi chưa có M5 xác nhận", "CANCEL_SL": "giá thủng SL khi chưa có M5 xác nhận",
                   "CANCEL_TIME": "quá 8 giờ chưa có xác nhận"}[ev]
            txt = r_followup(sym, tr, "CANCEL", None, t.strftime("%H:%M"), price, why, R)
        elif ev == "SL_BE":
            txt = r_followup(sym, dict(tr, sl=e), "SL", None, t.strftime("%H:%M"), price, None, R)
            txt = txt.replace("cắt lỗ", "hòa vốn") if txt else txt
        else:
            txt = r_followup(sym, tr, ev, None, t.strftime("%H:%M"), price, None, R)
        if txt:
            out.append(dict(tr=tr, ev=ev, R=R, text=txt))
    return out


# ------------------------------------------------------------------ dedupe
def dedupe_hit(key, ttl_min):
    dd = jload(DEDUPE, {}) or {}
    t = now().timestamp()
    dd = {k: v for k, v in dd.items() if t - v < 6 * 3600}
    hit = key in dd and (t - dd[key]) < ttl_min * 60
    if not hit:
        dd[key] = t
    jsave(DEDUPE, dd)
    return hit


# ------------------------------------------------------------------ builders per family
def _build(sym, orig, res, kind, fam):
    lines = split_prefix(res.get("_body") or orig)
    body_txt = "\n".join(lines)
    if not lines:
        return None
    # ---- bias flips: tin cu bi thay boi daemon v2 (chi chan khi daemon dang song)
    if fam in ("bias_change", "pre_bias"):
        if daemon_alive():
            return dict(action="block", reason="bias do av2 quan ly (tin cu bi bo)", type="bias_legacy")
        return None
    if sym == "system":
        return _build_system(lines, body_txt)
    b = book_load()
    out = None
    if fam == "session_bias":
        out = _b_session_bias(sym, lines, body_txt)
    elif fam == "session_plan":
        out = _b_plan(sym, b, lines, body_txt)
    elif fam == "zone":
        out = _b_zone(sym, b, lines, body_txt)
    elif fam == "break":
        out = _b_break(sym, b, lines, body_txt)
    elif fam == "engine" and re.search(r"CẬP NHẬT.*Dồn lệnh|Vào thêm", body_txt):
        out = _b_add(sym, b, lines, body_txt)
    elif fam == "engine":
        out = _b_engine(sym, b, lines, body_txt)
    elif fam == "add":
        out = _b_add(sym, b, lines, body_txt)
    elif fam == "event":
        out = _b_event(sym, b, lines, body_txt)
    elif fam == "watch":
        out = _b_watch(sym, b, lines, body_txt)
    elif fam == "conflict":
        out = _b_conflict(sym, lines, body_txt)
    elif fam in ("pre_dca",) or (fam == "pre" and "VÙNG DCA" in lines[0]):
        out = _b_dca(sym, b, lines, body_txt)
    elif fam == "other" and "Kênh ngoài" in body_txt:
        out = _b_ext(sym, lines, body_txt)
    if out is not None and out.get("_book"):
        book_save(b)
    return out


def _b_session_bias(sym, lines, body):
    head = lines[0]
    ms = re.search(r"PHIÊN\s+(Á|ÂU|MỸ|ĐÊM)", head)
    sess = ms.group(1) if ms else ""
    mp = re.search(r"giá\s+(" + NUM + r")", head)
    px = fnum(mp.group(1)) if mp else None
    if px is None:
        return None
    raw = None
    mr = re.search(r"^(LONG|SHORT|TRUNG LẬP)\b(.*)$", body, re.M)
    if mr:
        raw = {"LONG": "LONG", "SHORT": "SHORT"}.get(mr.group(1), "NEUTRAL")
        rest = mr.group(2).strip(" ·")
    else:
        rest = ""
    mc = re.search(r"tin cậy\s+(cao|trung bình|thấp|TB)", rest)
    conf = mc.group(1) if mc else "thấp"
    reason = re.sub(r"^tin cậy\s+(cao|trung bình|thấp|TB)\s*·?\s*", "", rest).strip()[:100]
    hb = held_bias(sym)
    held = hb.get("held") if hb else None
    word = BIAS_WORD.get(held or raw or "NEUTRAL")
    side = {"LONG": "long", "SHORT": "short"}.get(held or raw)
    L = [head_line(sym, "BIAS PHIÊN %s" % sess, None, hm_of(head), side, "🧭"),
         "%s · giá %s · tin cậy %s" % (word, g(px), conf)]
    if hb and held and raw and raw != held:
        L.append("Bias giữ %s%s · tín hiệu thô lúc này %s, chưa đủ 30 phút xác nhận" % (word, (" từ " + hb["since"][11:16]) if hb.get("since") else "", BIAS_WORD.get(raw)))
    elif hb and held and hb.get("since"):
        L.append("Giữ từ %s" % hb["since"][11:16])
    if reason:
        L.append("Lý do: " + reason)
    L.append("Tay: " + ("đứng ngoài, chỉ vào ⭐ nửa size khi M5 xác nhận" if (held or raw) in (None, "NEUTRAL") else
                         "ưu tiên %s tại ⭐ · ngược bias chỉ nửa size" % ("MUA" if (held or raw) == "LONG" else "BÁN")))
    bot = "🤖 BIAS|%s|%s|%s|session=%s" % (sym, held or raw or "NEUTRAL", conf.replace(" ", "_"), sess)
    return dict(text=finish(L, bot), type="bias_session", id=None)


def _b_plan(sym, b, lines, body):
    d = parse_plan(lines, body)
    head = lines[0]
    unit = "GC" if d.get("nobasis") else "CFD"
    hb = held_bias(sym)
    L = [head_line(sym, "KẾ HOẠCH %s" % d["sess"], None, d["hm"], None, "📊")]
    botparts = []
    n_new = 0
    if d["star"] and d["star"]["side"]:
        s = d["star"]
        if sym == "US500" and _apply_rule("US500_session_plan", s):
            s["single"] = True
        tr = find_trade(b, sym, s["side"], s["lo"], s["hi"], kinds=("star",), max_age_h=2)
        if not tr:
            tr = add_trade(b, sym, s["side"], "star", s["lo"], s["hi"], s["sl"], s["tp"], s.get("strength") or d.get("strength"), d.get("src"), d.get("score"), unit)
            n_new += 1
        else:
            update_trade(tr, sl=s["sl"], tp=s["tp"])
        if s.get("rule"):
            _rule_sync(tr, s)
        counter, neutral, hbb = ctx_flags(sym, s["side"])
        q = s.get("strength") or d.get("strength") or strength_from(d.get("src"))
        L.append("⭐ %s %s · Vào %s · SL %s · TP %s · %s%s" % (tr["id"], act(s["side"]), rng_txt(s["lo"], s["hi"]), g(s["sl"]), g(s["tp"]), q,
                                                         " · ⚠️ ngược bias" if counter else ""))
        botparts.append("%s:%s:%s:%s:%s" % (tr["id"], buysell(s["side"]), g(tr["entry"]), g(s["sl"]), g(s["tp"])))
    else:
        L.append("⭐ Chưa có vùng vào trong tầm scalp")
    early = []
    for lv in d["early"][:6]:
        tr = find_trade(b, sym, lv["side"], lv["lo"], lv["hi"], kinds=("star", "dca"), max_age_h=2)
        if not tr:
            tr = add_trade(b, sym, lv["side"], "dca", lv["lo"], lv["hi"], None, None, None, d.get("src"), None, unit)
            n_new += 1
        early.append((lv, tr))
    for sd in ("long", "short"):
        xs = [(lv, tr) for lv, tr in early if lv["side"] == sd and tr["kind"] == "dca"][:2]
        if xs:
            L.append("Sớm/DCA %s: %s" % (act(sd), " · ".join("%s %s" % (tr["id"], rng_txt(lv["lo"], lv["hi"])) for lv, tr in xs)))
            for lv, tr in xs:
                botparts.append("%s:%s:%s:-:-" % (tr["id"], buysell(sd), g(tr["entry"])))
    bk = []
    for br in d["breaks"][:2]:
        lvl = br["level"]
        tr = find_trade(b, sym, br["side"], lvl, lvl, kinds=("break",), max_age_h=2)
        if not tr:
            tr = add_trade(b, sym, br["side"], "break", lvl, lvl, None, None, None, d.get("src"), None, unit)
            n_new += 1
        bk.append("%s %s %s %s" % ("Phá" if br["side"] == "long" else "Thủng", tr["id"], "LONG trên" if br["side"] == "long" else "SHORT dưới", g(lvl)))
        botparts.append("%s:%s:%s:-:-" % (tr["id"], buysell(br["side"]), g(lvl)))
    if bk:
        L.append(" · ".join(bk))
    L.append("Nguồn %s%s" % (d.get("src") or "không rõ", (" · Bias " + bias_phrase(hb)) if bias_phrase(hb) else ""))
    if d.get("nobasis"):
        L.append("⚠️ Chưa có basis CFD, giá GC, không đưa vào bot")
    L.append("Tay: chỉ vào tại tường có M5 xác nhận · SL ngoài tường · không bình quân xuống khi chưa có vùng 2 rõ")
    bot = ("🤖 PLAN|%s|%s|%s" % (sym, unit, "|".join(botparts))) if botparts else None
    return dict(text=finish(L, bot), type="plan", id=None, _book=True)


def _match_or_create(b, sym, d, kind, status, parent=None, managed="v2"):
    unit = "GC" if d.get("nobasis") else "CFD"
    lo, hi = d["lo"], d["hi"]
    tr = find_trade(b, sym, d["side"], lo, hi, kinds=(("star", "dca") if kind in ("star", "dca") else (kind,)), max_age_h=14)
    created = False
    if not tr:
        tr = add_trade(b, sym, d["side"], kind, lo, hi, d.get("sl"), d.get("tp"), d.get("strength"), d.get("src"), d.get("score"), unit, status, d.get("eng"), parent, managed)
        created = True
    else:
        update_trade(tr, sl=d.get("sl") if d.get("sl") is not None else None, tp=d.get("tp"), strength=d.get("strength") or tr.get("strength"),
                     src=d.get("src") or tr.get("src"), lo=None, hi=None)
        if kind in ("star", "dca"):
            tr["kind"] = kind if tr["kind"] != "star" or kind == "star" else tr["kind"]
        if tr["status"] == "PLAN":
            tr["status"] = status
    return tr, created


def _same_alert_dup(tr, key):
    return key in tr.get("sent", [])


def _b_zone(sym, b, lines, body):
    d = parse_signal("zone", lines, body)
    if not d:
        return None
    kind = "star" if d["zk"] == "star" else "dca"
    single = sym == "XAU" and _apply_rule("XAU_zone", d)
    parent = None
    if kind == "dca":
        ps = open_trades(b, sym, d["side"])
        ps = [p for p in ps if p["kind"] in ("star", "break", "engine") and p["status"] in ("ARMED", "ACTIVE", "BE")]
        parent = ps[-1] if ps else None
    tr, created = _match_or_create(b, sym, d, kind, "ARMED")
    if tr["status"] == "PLAN":
        tr["status"] = "ARMED"
    if tr["status"] in ("CLOSED", "CANCEL"):
        tr, created = add_trade(b, sym, d["side"], kind, d["lo"], d["hi"], d.get("sl"), d.get("tp"), d.get("strength"), d.get("src"), d.get("score")), True
    if parent and parent["id"] == tr["id"]:
        parent = None
    if kind == "dca" and not parent and d.get("sl") is not None:
        pass
    tr["sent"] = (tr.get("sent", []) + ["zone"])[-6:]
    tr["armed_at"] = now().strftime("%Y-%m-%d %H:%M:%S")
    if single:
        _rule_sync(tr, d)
    text, meta = r_zone(sym, d, tr, parent)
    update_trade(tr, lot=meta["lot"])
    return dict(text=text, type="zone", id=tr["id"], _book=True, single_tp=bool(single))


def _b_break(sym, b, lines, body):
    d = parse_signal("break", lines, body)
    if not d:
        return None
    lvl = d.get("level") or d["lo"]
    single = sym == "XAU" and _apply_rule("XAU_break", d)
    dd = dict(d)
    tr = find_trade(b, sym, d["side"], lvl, lvl, kinds=("break",), max_age_h=14)
    if not tr:
        tr = add_trade(b, sym, d["side"], "break", d["lo"], d["hi"], d.get("sl"), d.get("tp"), d.get("strength"), d.get("src"), d.get("score"),
                       "GC" if d.get("nobasis") else "CFD", "ACTIVE")
    else:
        update_trade(tr, sl=d.get("sl"), tp=d.get("tp"), lo=d["lo"], hi=d["hi"], strength=d.get("strength"), src=d.get("src"))
        tr["entry"] = (d["lo"] + d["hi"]) / 2.0
        tr["status"] = "ACTIVE"
    tr["sent"] = (tr.get("sent", []) + ["break"])[-6:]
    if single:
        _rule_sync(tr, d, force=True)
    if TPC is not None and TPC.fill_on():   # lenh pha muc vao ngay: dong bang rui ro goc tu luc nay
        tr["activated_at"] = now().strftime("%Y-%m-%d %H:%M:%S")
        tr["risk0"] = abs(tr["entry"] - tr["sl"]) if tr.get("sl") is not None else None
        tr["r1"] = False
    text, meta = r_break(sym, d, tr)
    update_trade(tr, lot=meta["lot"])
    return dict(text=text, type="break", id=tr["id"], _book=True, single_tp=bool(single))


def _b_engine(sym, b, lines, body):
    d = parse_signal("engine", lines, body)
    if not d or not d.get("eng"):
        return None
    unit = "GC" if d.get("nobasis") else "CFD"
    tr = add_trade(b, sym, d["side"], "engine", d["lo"], d["hi"], d.get("sl"), d.get("tp"), d.get("strength"), d.get("src"), d.get("score"), unit, "ACTIVE", d["eng"], None, "engine")
    text, meta = r_engine(sym, d, tr)
    update_trade(tr, lot=meta["lot"])
    return dict(text=text, type="engine", id=tr["id"], _book=True)


def _by_eng(b, sym, code):
    for tr in b["trades"].values():
        if tr["sym"] == sym and tr.get("eng") == code:
            return tr
    return None


def _b_add(sym, b, lines, body):
    d = parse_signal("add", lines, body)
    if not d:
        return None
    parent = _by_eng(b, sym, d.get("parent_eng")) if d.get("parent_eng") else None
    unit = "GC" if d.get("nobasis") else "CFD"
    tr = add_trade(b, sym, d["side"], "add", d["lo"], d["hi"], d.get("sl"), d.get("tp"), d.get("strength"), d.get("src"), d.get("score"), unit, "ACTIVE", d.get("eng"), parent["id"] if parent else None, "engine")
    if parent:
        update_trade(parent, sl=d.get("sl"), tp=d.get("tp"))
    text, meta = r_add(sym, d, tr, parent)
    update_trade(tr, lot=meta["lot"])
    return dict(text=text, type="add", id=tr["id"], _book=True)


def _b_event(sym, b, lines, body):
    d = parse_event(lines, body)
    if not d:
        return None
    tr = _by_eng(b, sym, d["eng"])
    if not tr:
        # tin goc truoc khi cai v2: tao ho so toi thieu tu dong event
        mm = re.search(r"vào\s+(" + NUM + r")\s*·\s*SL\s+(" + NUM + r")\s*·\s*TP\s+(" + NUM + r")", body)
        if not mm:
            return None
        e0 = float(mm.group(1))
        tr = add_trade(b, sym, d["side"], "engine", e0, e0, fnum(mm.group(2)), fnum(mm.group(3)), None, None, None, "CFD", "ACTIVE", d["eng"], None, "engine")
    ev = d["ev"]
    if ev in ("INFO", "REV"):
        return None
    if ev == "BE":
        tr["status"] = "BE"
        tr["r1"] = True
    if d.get("final") or ev in ("TP", "SL", "END"):
        tr["status"] = "CLOSED"
        tr["closed_by"] = ev
    tr["sent"] = (tr.get("sent", []) + [ev])[-8:]
    text = r_followup(sym, tr, "BE" if ev == "BE" else ev, d, d["hm"], d.get("price"), d.get("why"), d.get("R"))
    if not text:
        return None
    return dict(text=text, type="followup_" + ev, id=tr["id"], _book=True)


def _b_watch(sym, b, lines, body):
    d = parse_signal("watch", lines, body)
    if not d:
        return None
    key = "watch|%s|%s|%s" % (sym, d["side"], g(round((d["lo"] + d["hi"]) / 2 / TOL[sym])))
    if dedupe_hit(key, 90):
        return dict(action="block", reason="CANH trùng trong 90 phút", type="watch_dup")
    tr = add_trade(b, sym, d["side"], "watch", d["lo"], d["hi"], d.get("sl"), None, d.get("strength"), d.get("src"), None, "GC" if d.get("nobasis") else "CFD", "PLAN", None, None, "none")
    text, meta = r_watch(sym, d, tr)
    update_trade(tr, lot=meta["lot"])
    return dict(text=text, type="watch", id=tr["id"], _book=True)


def _b_conflict(sym, lines, body):
    if dedupe_hit("conflict|%s" % sym, 45):
        return dict(action="block", reason="xung đột trùng trong 45 phút", type="conflict_dup")
    hm = hm_of(lines[0])
    sh = _line(lines, r"^(?:Short|Bán):\s*(.+)$")
    lg = _line(lines, r"^(?:Long|Mua):\s*(.+)$")
    L = [head_line(sym, "ĐỨNG NGOÀI", None, hm, None, "🟡"),
         "Hai chiều xung đột, chưa có hướng rõ",
         ("Bán: " + sh.group(1)[:70]) if sh else None, ("Mua: " + lg.group(1)[:70]) if lg else None,
         "Nguồn watchdog · Độ mạnh Yếu",
         "Tay: không mở lệnh mới · lệnh đang mở giữ SL không đổi, không DCA"]
    return dict(text=finish(L, "🤖 BIAS|%s|NEUTRAL|conflict|-" % sym), type="conflict", id=None)


def _b_dca(sym, b, lines, body):
    head = lines[0]
    side = side_of(head)
    m = re.search(r"Vào\s+(" + RNG + r")\s*·\s*TP về bờ\s+(" + NUM + r")\s*·\s*TP gốc\s+(" + NUM + r"|—)", body)
    mpar = re.search(r"Lệnh\s+(MUA|BÁN)\s+(" + RNG + r")\s+\((\d{2}:\d{2})\)", body)
    if not (side and m):
        return None
    dlo, dhi = rng_of(m.group(1)); lvl = (dlo + dhi) / 2.0; tp_b = float(m.group(2)); tp_o = fnum(m.group(3))
    parent = None
    if mpar:
        plo, phi = rng_of(mpar.group(2))
        parent = find_trade(b, sym, side, plo, phi, states=("ARMED", "ACTIVE", "BE", "PLAN", "CLOSED"), max_age_h=14)
    tr = find_trade(b, sym, side, dlo, dhi, kinds=("dca",), max_age_h=6, states=("ARMED", "ACTIVE", "BE"))
    if tr is None:
        tr = add_trade(b, sym, side, "dca", dlo, dhi, parent.get("sl") if parent else None, tp_b, None, "dca_watch", None, "CFD", "ARMED", None, parent["id"] if parent else None, "v2")
    counter, neutral, hb = ctx_flags(sym, side)
    lot = lot_factor("Yếu", "dca", counter, neutral)
    hm = hm_of(head)
    pid = parent["id"] if parent else "-"
    sl_txt = ("SL chung %s" % g(parent["sl"])) if parent and parent.get("sl") is not None else "chưa có SL chung"
    L = [head_line(sym, "DCA", tr["id"], hm, side),
         "%s thêm · Vào %s · TP về bờ %s · %s · gốc %s" % (act(side), rng_txt(dlo, dhi), g(tp_b), sl_txt, pid),
         "Độ mạnh Yếu · Nguồn vùng sau của lệnh gốc" + ((" · TP gốc %s" % g(tp_o)) if tp_o else ""),
         ctx_line(counter, neutral, hb, lot),
         "Tay: chỉ thêm nếu vùng 2 rõ và có SL chung · không thêm lần 3 · lot x%s" % ("%.2f" % lot).rstrip("0").rstrip(".")]
    bot = bot_line(tr["id"], "ADD", sym, side, lvl, parent.get("sl") if parent else None, tp_b, lot, pid, "CFD")
    return dict(text=finish(L, bot), type="dca", id=tr["id"], _book=True)


def _b_ext(sym, lines, body):
    head = lines[0] if lines[0].startswith("📡") else (lines[1] if len(lines) > 1 else "")
    mch = re.search(r"Kênh ngoài\s+(\S+)", head)
    ch = mch.group(1) if mch else "?"
    side = side_of(head)
    st = re.search(r"\b(Mạnh|TB|Yếu)\b", head)
    src = clean_src((_line(lines, r"^Nguồn:\s*(.+)$") or [None, None])[1]) if _line(lines, r"^Nguồn:\s*(.+)$") else None
    news = [l for l in lines if not (l.startswith(("📡", "Nguồn:", "🟢 ", "🔴 ", "🟡 ")) or re.match(r"^Giá\s+\d", l)) and l not in ("XAU", "US500")]
    mp = re.search(r"^Giá\s+(" + NUM + r")", body, re.M)
    px = fnum(mp.group(1)) if mp else None
    if news and "KHÔNG CÓ" in news[0]:
        return dict(action="block", reason="kênh ngoài không có nội dung", type="ext_empty")
    key = "ext|%s|%s|%s|%s" % (sym, ch, side, re.sub(r"\d+", "#", (news[0] if news else ""))[:60])
    if dedupe_hit(key, 90):
        return dict(action="block", reason="kênh ngoài trùng trong 90 phút", type="ext_dup")
    # chong tin cu: gia trong tin lech xa gia CFD hien tai
    try:
        import alert_fmt as _A
        c = _A.cfd_px(sym)
        if c is not None and px is not None and abs(px - c) > STALE_PX.get(sym, 50):
            return dict(action="block", reason="kênh ngoài giá cũ lệch %.0f điểm" % abs(px - c), type="ext_stale")
    except Exception:
        pass
    strength = st.group(1) if st else strength_from(src)
    hm = hm_of(head)
    L = [head_line(sym, "KÊNH NGOÀI %s" % ch, None, hm, side, icon(side) if side else "🟡"),
         ("%s · " % act(side) if side else "") + ((news[0][:90]) if news else "tin kênh ngoài") + ((" · giá %s" % g(px)) if px is not None else ""),
         strength_line(strength, src),
         "Tay: chỉ tham khảo · không vào chỉ vì kênh ngoài, cần tường và M5 xác nhận"]
    return dict(text=finish(L), type="ext", id=None)


def _build_system(lines, body):
    t = body
    if not re.search(r"Feed|feed|mất", t):
        return None
    key = "sys|" + re.sub(r"\d+", "#", lines[0])[:60]
    if dedupe_hit(key, 60):
        return dict(action="block", reason="cảnh báo hệ thống trùng trong 60 phút", type="system_dup")
    first = re.sub(r"^⚠️\s*", "", lines[0])
    L = ["🛠️ HỆ THỐNG · %s · %s" % ("FEED", hm_of(lines[0])), first[:140]]
    src = _line(lines, r"^Nguồn:\s*(.+)$")
    L.append("Nguồn %s · Độ mạnh Mạnh" % (src.group(1) if src else "watchdog"))
    L.append("Tay: không tin các tín hiệu mới cho tới khi feed hồi phục")
    return dict(text=finish(L, "🤖 SYS|FEED|DOWN"), type="system", id=None)


# ------------------------------------------------------------------ preview + hook
def preview_write(rec):
    try:
        os.makedirs(PREV, exist_ok=True)
        with open(PREV_JSONL, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        with open(PREV_TXT, "a", encoding="utf-8") as f:
            f.write("===== %s | %s | %s | %s | %s\n" % (rec.get("ts"), rec.get("sym"), rec.get("family"), rec.get("type"), rec.get("action")))
            f.write("-- cũ:\n%s\n" % (rec.get("legacy") or ""))
            f.write("-- v2:\n%s\n" % (rec.get("v2") or ("[CHẶN] " + str(rec.get("reason")))))
    except Exception:
        pass


def validate(text):
    if not text or "(" in text or ")" in text:
        return False
    if "KHÔNG CÓ" in text or " None" in text or "nan" in text.split():
        return False
    if len(text.split("\n")) > 9:
        return False
    return True


NOBASIS_RAW = re.compile(r"KHÔNG CÓ basis CFD|giá GC|chưa có basis")
NOCFD_LAB = {"zone": "VÀO VÙNG", "break": "PHÁ MỨC", "engine": "VÀO LỆNH", "add": "DỒN LỆNH", "watch": "CANH", "session_plan": "KẾ HOẠCH PHIÊN",
             "session_bias": "BIAS PHIÊN", "pre_dca": "VÙNG DCA", "pre": "TIN", "event": "SỰ KIỆN", "other": "TIN"}


def _nocfd(sym, raw, fam):
    """28/11 t162: tin co marker KHONG CO basis CFD (gia GC) -> khong in gia GC; chi bao KHONG CO gia CFD, khong dong bot."""
    lines = split_prefix(raw)
    if not lines:
        return None
    body = "\n".join(lines)
    head = lines[0]
    side = side_of(head) or side_of(body)
    m = _line(lines, r"^Nguồn:\s*(.+)$")
    src = clean_src(m.group(1)) if m else None
    mm = re.search(r"\b(Mạnh|TB|Yếu)\b", head)
    strength = mm.group(1) if mm else strength_from(src)
    L = [head_line(sym, NOCFD_LAB.get(fam, "TIN"), None, hm_of(head), side, icon(side) if side else "🟡"),
         "KHÔNG CÓ giá CFD · Exness chưa trả giá · không vào lệnh theo tin này",
         strength_line(strength, src)]
    return dict(text=finish(L), type="nocfd", id=None, nocfd=True)


def post(symbol, orig, res, kind="alert", body=None):
    """Goi o cuoi alert_fmt.render. Tra ve res (da sua) - khong bao gio nem loi."""
    try:
        md = mode()
        if md == "off" or not isinstance(res, dict):
            return res
        if res.get("action") != "send":
            return res
        sym = res.get("sym")
        if sym not in ("XAU", "US500", "system"):
            return res
        if str(kind).startswith("v2"):
            return res
        fam = res.get("family")
        if body is not None:
            res["_body"] = body
        try:
            rawt = str(res.get("_body") or orig)
            if sym in ("XAU", "US500") and fam != "nocfd" and NOBASIS_RAW.search(rawt) and fam in NOCFD_LAB:
                out = _nocfd(sym, rawt, fam)
            else:
                with lock():
                    out = _build(sym, orig, res, kind, fam)
        finally:
            res.pop("_body", None)
        if out is None:
            return res
        txt = out.get("text")
        if out.get("action") != "block" and not out.get("nocfd") and not validate(txt):
            log("validate-fail %s %s -> giu tin cu: %s" % (sym, fam, (txt or "")[:120].replace("\n", " / ")))
            return res
        rec = dict(ts=now().strftime("%Y-%m-%d %H:%M:%S"), sym=sym, family=fam, type=out.get("type"), id=out.get("id"), mode=md,
                   action=out.get("action", "send"), reason=out.get("reason"), legacy=res.get("text"), v2=txt)
        preview_write(rec)
        if md == "live":
            if out.get("action") == "block":
                res["action"] = "block"
                res["reason"] = "av2: " + str(out.get("reason"))
            elif txt:
                res["text"] = txt
                res["v2"] = out.get("id") or True
                if out.get("single_tp"):
                    res["single_tp"] = True
                if out.get("nocfd"):
                    res["meta"] = {}
                    res["family"] = "nocfd"
        return res
    except Exception:
        log("post error: " + traceback.format_exc()[-400:].replace("\n", " | "))
        return res
