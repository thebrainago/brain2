# -*- coding: utf-8 -*-
"""daily_report.py - bao cao sang 07:30 UTC+7 len the brain-xau / the brain-sp500.
Chi doc du lieu engine/Fxaurum/EA/journal. Gui qua tg_route (khong in token).
Khong khoi dong neu RAM trong < 350 MB hoac commit > 93%. Quy trinh ngan."""
from __future__ import annotations
import os, sys, json, csv, re, glob, time, struct, argparse, traceback
import datetime as dt
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = r"C:\GrokWork"
COMMON = os.path.join(BASE, "common")
HE = os.path.join(BASE, "he_2911")
IDX = os.path.join(BASE, "idx_alerts")
OUT_DIR = os.path.join(HERE, "out")
STATE_DIR = os.path.join(HERE, "state")
LAST_RUN = os.path.join(STATE_DIR, "last_run.json")
LOG = os.path.join(HERE, "daily_report.log")
MIN_FREE_MB = 350
MAX_COMMIT_PCT = 93.0
OVERNIGHT_FROM_HOUR = 16  # 16:00 UTC+7 ngay truoc -> now
NOTIONAL_MIN = 1_000_000
GC_MULT, ES_MULT = 100.0, 50.0
SCID_HDR, SCID_REC = 56, 40
EPOCH_US = 2209161600 * 1_000_000
SYSTEMS_XAU = ("g2", "x1", "xs2", "xs4", "xs6", "xs7", "xs10")
SYSTEMS_US500 = ("u13", "u12", "u2", "up1", "up2")
COMMON_FILES = os.path.join(os.environ.get("APPDATA", r"C:\Users\Administrator\AppData\Roaming"),
                            "MetaQuotes", "Terminal", "Common", "Files", "he2911")
DEMO_TERM = r"C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075"
DEMO_LOGIN = "__REDACTED_ACCOUNT__"

def now():
    return dt.datetime.now()

def log(m):
    try:
        os.makedirs(HERE, exist_ok=True)
        if os.path.exists(LOG) and os.path.getsize(LOG) > 800_000:
            os.replace(LOG, LOG + ".1")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (now().strftime("%Y-%m-%d %H:%M:%S"), m))
    except Exception:
        pass

def jload(p, default=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def jdump(p, o):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1, default=str)
    os.replace(tmp, p)

def read_text(p, enc="utf-8"):
    try:
        with open(p, encoding=enc, errors="replace") as f:
            return f.read()
    except Exception:
        return ""

def ram():
    """-> (free_mb, commit_pct) or (None, None)."""
    try:
        import ctypes
        class MS(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        m = MS(); m.dwLength = ctypes.sizeof(MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        free = m.ullAvailPhys / (1024 * 1024)
        commit = 100.0 * (m.ullTotalPageFile - m.ullAvailPageFile) / m.ullTotalPageFile if m.ullTotalPageFile else 0.0
        return int(free), round(commit, 1)
    except Exception:
        return None, None

def ram_ok():
    free, commit = ram()
    if free is None:
        return False, free, commit
    return (free >= MIN_FREE_MB and commit <= MAX_COMMIT_PCT), free, commit

def g(x, nd=1):
    if x is None:
        return "KHÔNG CÓ"
    try:
        x = float(x)
    except Exception:
        return "KHÔNG CÓ"
    s = ("%." + str(nd) + "f") % (x + (1e-7 if x >= 0 else -1e-7))
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s

def money(x):
    if x is None:
        return "KHÔNG CÓ"
    return g(x, 2)

def usd_short(n):
    if n is None:
        return "KHÔNG CÓ"
    n = float(n)
    if abs(n) >= 1e9:
        return g(n / 1e9, 1) + " tỷ USD"
    if abs(n) >= 1e6:
        return g(n / 1e6, 1) + " triệu USD"
    return g(n, 0) + " USD"

def parse_dt(s):
    if not s:
        return None
    s = str(s).strip().replace("T", " ").replace(".", "-")
    s = re.sub(r"[.].*$", "", s)
    s = s[:19]
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(s, fmt)
        except Exception:
            continue
    return None

def overnight_start(t=None):
    t = t or now()
    d0 = t.replace(hour=0, minute=0, second=0, microsecond=0)
    start = d0 - dt.timedelta(days=1) + dt.timedelta(hours=OVERNIGHT_FROM_HOUR)
    if t < start:
        start -= dt.timedelta(days=1)
    return start

# ---------------- basis & conversion ----------------
def live_basis(asset):
    """asset XAU|US500 -> dict ok, basis, fut, cfd, src, fut_sym, t or ok=False."""
    q = jload(os.path.join(IDX, "mt5_quotes.json"), {}) or {}
    b = ((q.get("basis") or {}).get(asset)) or {}
    t = parse_dt(b.get("t") or q.get("ts"))
    age = (now() - t).total_seconds() if t else 9999
    if b.get("ok") and b.get("basis") is not None and age <= 120:
        return dict(ok=True, basis=float(b["basis"]), fut=b.get("fut"), cfd=b.get("cfd"),
                    src=b.get("src") or "Exness", fut_sym=b.get("fut_sym") or "", t=t)
    # fallback: quotes mid + engine last_price
    qq = ((q.get("quotes") or {}).get(asset)) or {}
    st_p = os.path.join(BASE, "engine_state.json") if asset == "XAU" else os.path.join(BASE, "engine_ES", "engine_state.json")
    st = jload(st_p, {}) or {}
    try:
        tq = parse_dt(qq.get("t")); tf = parse_dt(st.get("last_tick_local"))
        if qq.get("ok") and qq.get("px") and st.get("last_price") and tq and tf:
            if (now() - tq).total_seconds() <= 120 and (now() - tf).total_seconds() <= 120:
                v = round(float(st["last_price"]) - float(qq["px"]), 2)
                lo, hi = ((-20, 80) if asset == "XAU" else (-80, 80))
                if lo <= v <= hi:
                    return dict(ok=True, basis=v, fut=float(st["last_price"]), cfd=float(qq["px"]),
                                src="Exness %s tính lại" % qq.get("symbol", ""), fut_sym=st.get("symbol", ""), t=tq)
    except Exception:
        pass
    return dict(ok=False, basis=None, fut=None, cfd=None, src="KHÔNG CÓ", fut_sym="", t=None)

def to_cfd(px, basis):
    if px is None or basis is None:
        return None
    return round(float(px) - float(basis), 2)

def px_line(label, fut_px, basis, nd=1):
    if fut_px is None:
        return "%s: KHÔNG CÓ" % label
    if basis is None:
        return "%s gốc %s · chưa có basis nên chưa đổi CFD" % (label, g(fut_px, nd))
    cfd = to_cfd(fut_px, basis)
    return "%s CFD %s · Gốc %s · lệch %s" % (label, g(cfd, nd), g(fut_px, nd), g(basis, 2))

# ---------------- levels / walls ----------------
def parse_walls_text(text):
    rows, hdr = [], ""
    for line in (text or "").splitlines():
        if line.startswith("#"):
            if not hdr:
                hdr = line.strip()
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 2:
            continue
        try:
            px = float(parts[1])
        except Exception:
            continue
        rows.append(dict(type=parts[0].upper(), price=px,
                         strength=parts[2].lower() if len(parts) > 2 else "",
                         label=parts[3] if len(parts) > 3 else ""))
    return hdr, rows

def walls_file_dt(path):
    name = os.path.basename(path)
    m = re.search(r"walls_(\d{8})_(\d{4})", name)
    if m:
        try:
            return dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M")
        except Exception:
            pass
    try:
        return dt.datetime.fromtimestamp(os.path.getmtime(path))
    except Exception:
        return None

def wall_shift(history_dir, current_path, start, wanted=("CALLWALL", "PUTWALL", "MAXPAIN", "GAMMAFLIP")):
    files = []
    if history_dir and os.path.isdir(history_dir):
        for p in glob.glob(os.path.join(history_dir, "walls_*.txt")):
            t = walls_file_dt(p)
            if t and t >= start:
                files.append((t, p))
    files.sort()
    first = parse_walls_text(read_text(files[0][1]))[1] if files else []
    _, last = parse_walls_text(read_text(current_path) if current_path and os.path.exists(current_path) else "")
    if not last and files:
        last = parse_walls_text(read_text(files[-1][1]))[1]
    def by_type(rows):
        d = {}
        for r in rows:
            if r["type"] in wanted:
                d[r["type"]] = r
        return d
    a, b = by_type(first), by_type(last)
    out = []
    for typ in wanted:
        if typ in a and typ in b:
            dlt = round(b[typ]["price"] - a[typ]["price"], 2)
            out.append(dict(type=typ, from_=a[typ]["price"], to=b[typ]["price"], delta=dlt))
        elif typ in b and typ not in a:
            out.append(dict(type=typ, from_=None, to=b[typ]["price"], delta=None, new=True))
        elif typ in a and typ not in b:
            out.append(dict(type=typ, from_=a[typ]["price"], to=None, delta=None, gone=True))
    return out, (files[0][0] if files else None)

WALL_VI = {"CALLWALL": "Tường gọi", "PUTWALL": "Tường put", "MAXPAIN": "Đau tối đa", "GAMMAFLIP": "Lật gamma"}

def fxa_walls(asset):
    """asset GC|ES from fxa_levels.json (live, not v2 shadow)."""
    doc = jload(os.path.join(BASE, "fxa_levels.json"), {}) or {}
    sym = "GC" if asset == "XAU" else "ES"
    s = ((doc.get("symbols") or {}).get(sym)) or {}
    if not s.get("ok"):
        return {}, doc.get("updated_local")
    return dict(call=s.get("call_wall"), put=s.get("put_wall"), pain=s.get("max_pain"),
                flip=s.get("gamma_flip"), spot=s.get("spot"),
                updated=doc.get("updated_local")), doc.get("updated_local")

# ---------------- signals / overnight ----------------
def load_signals(path, start):
    rows = []
    if not os.path.exists(path):
        return rows
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            r = csv.DictReader(f)
            for row in r:
                t = parse_dt(row.get("time_local"))
                if t and t >= start:
                    try:
                        row["_t"] = t
                        row["price"] = float(row["price"]) if row.get("price") not in (None, "") else None
                    except Exception:
                        row["price"] = None
                    rows.append(row)
    except Exception as e:
        log("doc signals loi %s: %s" % (path, type(e).__name__))
    return rows

def notional(asset, lots, px):
    if lots is None or px is None:
        return None
    m = GC_MULT if asset == "XAU" else ES_MULT
    return float(lots) * m * float(px)

def parse_lots(detail):
    m = re.search(r"(\d+)\s+lots", str(detail or ""), re.I)
    return int(m.group(1)) if m else None

def big_trades(rows, asset, basis):
    ev = []
    for row in rows:
        typ = str(row.get("type") or "")
        if not typ.startswith("BIG_TRADE"):
            continue
        lots = parse_lots(row.get("detail"))
        px = row.get("price")
        n = notional(asset, lots, px)
        if n is None or n < NOTIONAL_MIN:
            continue
        side = "MUA" if "BUY" in typ or row.get("direction") == "long" else "BÁN"
        ev.append(dict(t=row["_t"], side=side, lots=lots, fut=px, cfd=to_cfd(px, basis),
                       notional=n, strength=row.get("strength")))
    ev.sort(key=lambda x: x["t"])
    return ev

def sweeps(rows, state, basis, asset):
    """Quet: unfinished auction, pha IB, day thap/cao phien moi, pha moc hom truoc."""
    out = []
    for row in rows:
        typ = str(row.get("type") or "")
        px = row.get("price")
        if typ in ("UNFINISHED_HIGH", "UNFINISHED_LOW"):
            huong = "cao" if "HIGH" in typ else "thấp"
            out.append((row["_t"], "Dấu auction chưa xong phía %s tại CFD %s · Gốc %s" %
                        (huong, g(to_cfd(px, basis), 1 if asset == "XAU" else 2), g(px, 1 if asset == "XAU" else 2))))
        elif typ in ("IB_BREAK_UP", "IB_BREAK_DOWN"):
            huong = "phá IB lên" if typ.endswith("UP") else "phá IB xuống"
            out.append((row["_t"], "%s tại CFD %s · Gốc %s · %s" %
                        (huong, g(to_cfd(px, basis), 1 if asset == "XAU" else 2), g(px, 1 if asset == "XAU" else 2),
                         row.get("detail") or "")))
        elif typ in ("DELTA_DIV_BEAR", "DELTA_DIV_BULL") and "new session" in str(row.get("detail") or "").lower():
            huong = "quét cao phiên" if typ.endswith("BEAR") else "quét thấp phiên"
            out.append((row["_t"], "%s tại CFD %s · Gốc %s" %
                        (huong, g(to_cfd(px, basis), 1 if asset == "XAU" else 2), g(px, 1 if asset == "XAU" else 2))))
    # pha moc hom truoc neu gia phien da vuot
    try:
        today = (state or {}).get("today") or {}
        prior = (state or {}).get("prior_day") or {}
        nd = 1 if asset == "XAU" else 2
        if prior.get("high") and today.get("high") and float(today["high"]) > float(prior["high"]):
            out.append((None, "Đã quét cao hôm trước CFD %s · Gốc %s" %
                        (g(to_cfd(prior["high"], basis), nd), g(prior["high"], nd))))
        if prior.get("low") and today.get("low") and float(today["low"]) < float(prior["low"]):
            out.append((None, "Đã quét thấp hôm trước CFD %s · Gốc %s" %
                        (g(to_cfd(prior["low"], basis), nd), g(prior["low"], nd))))
    except Exception:
        pass
    # unique by text, keep order
    seen, uniq = set(), []
    for t, s in out:
        if s in seen:
            continue
        seen.add(s)
        if t:
            uniq.append("%s %s" % (t.strftime("%H:%M"), s))
        else:
            uniq.append(s)
    return uniq[:8]

# optional light scid tail (skipped automatically if anything fails)
def scid_path(asset):
    try:
        sys.path.insert(0, os.path.join(BASE, "roll"))
        if asset == "XAU":
            import gc_active as GA
            return GA.feed_file()
        import idx_active as IA
        return IA.scid("ES")
    except Exception:
        pass
    return os.path.join(BASE, "feeds", "GCG7.COMEX.scid" if asset == "XAU" else "ESZ6.CME.scid")

def scid_clusters(asset, start, basis, limit=12):
    path = scid_path(asset)
    if not path or not os.path.exists(path):
        return []
    div = 10.0 if asset == "XAU" else 100.0
    start_us = int((start - dt.timedelta(hours=7) - dt.datetime(1970, 1, 1)).total_seconds() * 1e6) + EPOCH_US
    try:
        sz = os.path.getsize(path)
        if sz < SCID_HDR + SCID_REC:
            return []
        n = (sz - SCID_HDR) // SCID_REC
        with open(path, "rb") as f:
            lo, hi = 0, n
            while lo < hi:
                mid = (lo + hi) // 2
                f.seek(SCID_HDR + mid * SCID_REC)
                r = f.read(SCID_REC)
                if len(r) < SCID_REC:
                    break
                ts = struct.unpack_from("<q", r)[0]
                if ts < start_us:
                    lo = mid + 1
                else:
                    hi = mid
            f.seek(SCID_HDR + lo * SCID_REC)
            key = side = None
            vol = pv = 0.0
            ev = []
            def flush(t_us, sd, v, psum):
                if sd is None or v <= 0:
                    return
                px = (psum / v) / div
                ntn = notional(asset, v, px)
                if ntn and ntn >= NOTIONAL_MIN:
                    tloc = dt.datetime(1970, 1, 1) + dt.timedelta(microseconds=t_us - EPOCH_US) + dt.timedelta(hours=7)
                    ev.append(dict(t=tloc, side="MUA" if sd == "B" else "BÁN", lots=int(v), fut=px,
                                   cfd=to_cfd(px, basis), notional=ntn, strength="scid"))
            recs = 0
            while True:
                chunk = f.read(SCID_REC * 4096)
                if not chunk:
                    break
                for i in range(0, len(chunk) - SCID_REC + 1, SCID_REC):
                    r = chunk[i:i + SCID_REC]
                    ts, _o, _h, _l, c, _nt, v, bv, av = struct.unpack("<qffffIIII", r)[:9]
                    recs += 1
                    if recs > 400000:
                        break
                    sd = "B" if av > 0 and bv == 0 else ("S" if bv > 0 and av == 0 else None)
                    k = ts // 1000
                    if k != key or sd != side:
                        if key is not None:
                            flush(key * 1000, side, vol, pv)
                        key, side, vol, pv = k, sd, 0.0, 0.0
                    if sd:
                        vol += v
                        pv += v * c
                if recs > 400000:
                    break
            if key is not None:
                flush(key * 1000, side, vol, pv)
        ev.sort(key=lambda x: -x["notional"])
        return ev[:limit]
    except Exception as e:
        log("scid cluster loi: %s" % type(e).__name__)
        return []

# ---------------- demo account from files ----------------
def parse_log_rows(nm):
    p = os.path.join(COMMON_FILES, "log_%s.csv" % nm)
    rows = []
    if not os.path.exists(p):
        return rows
    raw = read_text(p).splitlines()
    for line in raw[1:]:
        if not line.strip() or line.lower().startswith("thoi_gian"):
            continue
        parts = line.split(";")
        if len(parts) < 3:
            continue
        rows.append(parts)
    return rows

def demo_from_files():
    """Reconstruct positions & realized P/L from EA logs; journal for errors / last position count."""
    realized = 0.0
    realized_n = 0
    opens = []  # unmatched vao
    books = defaultdict(list)
    notes = []
    for grp, names in (("XAU", SYSTEMS_XAU), ("US500", SYSTEMS_US500)):
        for nm in names:
            stack = []
            for parts in parse_log_rows(nm):
                ev = parts[2]
                t = parts[0]
                if ev == "vao":
                    try:
                        lot = float(parts[3]); px = float(parts[4])
                    except Exception:
                        continue
                    rec = dict(he=nm, asset=grp, symbol=parts[1], t=t, lot=lot, px=px, comment=parts[-1] if parts else "")
                    stack.append(rec)
                    opens.append(rec)
                elif ev == "ra":
                    try:
                        lot = float(parts[3]); px = float(parts[4]); pl = float(parts[10]) if len(parts) > 10 else 0.0
                    except Exception:
                        pl = 0.0; lot = 0; px = None
                    realized += pl
                    realized_n += 1
                    books[nm].append(dict(t=t, ev="ra", lot=lot, px=px, pl=pl, symbol=parts[1]))
                    # close FIFO
                    left = lot
                    keep = []
                    for rec in opens:
                        if rec["he"] != nm or left <= 0:
                            keep.append(rec)
                            continue
                        if rec["lot"] <= left + 1e-9:
                            left -= rec["lot"]
                        else:
                            rec["lot"] -= left
                            left = 0
                            keep.append(rec)
                    opens = keep
                elif ev in ("dong_ro_mua", "dong_ro_ban") or ev.startswith("tong_ket"):
                    notes.append("%s %s %s %s" % (nm, t, ev, parts[-1] if parts else ""))
    lots = jload(os.path.join(HE, "he_lots.json"), {}) or {}
    start_bal = lots.get("balance")
    # journal: last known position count + errors
    journal_pos = None
    ea_errors = []
    day = now().strftime("%Y%m%d")
    for rel, enc in ((os.path.join("Logs", day + ".log"), None),
                     (os.path.join("MQL5", "Logs", day + ".log"), None)):
        p = os.path.join(DEMO_TERM, rel)
        if not os.path.exists(p):
            continue
        raw = open(p, "rb").read(4)
        enc = "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8"
        for line in read_text(p, enc).splitlines():
            low = line.lower()
            m = re.search(r"(\d+)\s+positions", line, re.I)
            if m:
                try:
                    journal_pos = int(m.group(1))
                except Exception:
                    pass
            if "BRAIN_XuLiLenh" in line or "r5L" in line or "HE2911" in line:
                # "loi 0" la thanh cong (launcher mo 12, loi 0) — khong coi la loi
                if re.search(r"\bloi\s*0\b", low):
                    continue
                if any(k in low for k in ("error", "failed", "tu choi", "exception", "cannot", "init_failed")) or re.search(r"\bloi\b", low):
                    ea_errors.append(re.sub(r"\s+", " ", line).strip()[:220])
    # he_run
    st = jload(os.path.join(HE, "state", "status.json"), {}) or {}
    he_err = []
    try:
        for line in read_text(os.path.join(HE, "he_run.log")).splitlines()[-400:]:
            if "LOI" in line or "loi cycle" in line.lower():
                t = parse_dt(line[:19])
                if t and t >= overnight_start():
                    he_err.append(line[:220])
    except Exception:
        pass
    bal = None
    if start_bal is not None:
        bal = round(float(start_bal) + realized, 2)
    equity = bal
    return dict(start_balance=start_bal, realized=round(realized, 2), realized_n=realized_n,
                balance=bal, equity=equity, opens=opens, books=books, notes=notes,
                journal_pos=journal_pos, ea_errors=ea_errors[:8], he_status=st, he_err=he_err[:5],
                lots_login=lots.get("login"))

# ---------------- compose messages ----------------
LEVEL_ORDER = [
    ("Tường gọi", "call"), ("Tường put", "put"), ("Đau tối đa", "pain"), ("Lật gamma", "flip"),
    ("POC phiên", "poc"), ("VAH", "vah"), ("VAL", "val"), ("VWAP", "vwap"),
    ("Cao phiên", "high"), ("Thấp phiên", "low"),
    ("POC hôm trước", "pd_poc"), ("Cao hôm trước", "pd_high"), ("Thấp hôm trước", "pd_low"),
    ("POC trần", "npoc"),
]

def collect_levels(state, fxa):
    today = (state or {}).get("today") or {}
    prior = (state or {}).get("prior_day") or {}
    naked = (state or {}).get("naked_pocs") or []
    d = dict(call=fxa.get("call"), put=fxa.get("put"), pain=fxa.get("pain"), flip=fxa.get("flip"),
             poc=today.get("poc"), vah=today.get("vah"), val=today.get("val"), vwap=today.get("vwap"),
             high=today.get("high"), low=today.get("low"),
             pd_poc=prior.get("poc"), pd_high=prior.get("high"), pd_low=prior.get("low"),
             npoc=naked[0]["price"] if naked else None)
    return d

def fmt_big(ev, nd):
    t = ev["t"].strftime("%H:%M") if ev.get("t") else ""
    cfd = g(ev.get("cfd"), nd) if ev.get("cfd") is not None else "KHÔNG CÓ"
    goc = g(ev.get("fut"), nd)
    return "%s %s %s lô · CFD %s · Gốc %s · khoảng %s" % (
        t, ev["side"], ev.get("lots") or "?", cfd, goc, usd_short(ev.get("notional")))

def fmt_shift(sh, basis, nd):
    name = WALL_VI.get(sh["type"], sh["type"])
    if sh.get("new"):
        return "%s mới xuất hiện CFD %s · Gốc %s" % (name, g(to_cfd(sh["to"], basis), nd), g(sh["to"], nd))
    if sh.get("gone"):
        return "%s biến mất, trước đó gốc %s" % (name, g(sh["from_"], nd))
    dlt = sh.get("delta") or 0
    if abs(dlt) < 1e-9:
        return "%s giữ nguyên gốc %s · CFD %s" % (name, g(sh["to"], nd), g(to_cfd(sh["to"], basis), nd))
    huong = "lên" if dlt > 0 else "xuống"
    return "%s dịch %s %s điểm · CFD %s · Gốc %s trước %s" % (
        name, huong, g(abs(dlt), nd), g(to_cfd(sh["to"], basis), nd), g(sh["to"], nd), g(sh["from_"], nd))

def fmt_demo(demo, asset, test=False):
    lines = ["Hệ 29/11 demo %s:" % DEMO_LOGIN]
    st = demo.get("he_status") or {}
    assets = {a.get("asset"): a for a in (st.get("assets") or []) if isinstance(a, dict)}
    a = assets.get(asset) or {}
    stt = {"chay": "đang chạy", "cho_nen_moi": "chờ nến mới", "cho_mt5_demo": "chờ terminal demo",
           "loi": "lỗi", "cho_nen_cfd": "chờ nến CFD", "cho_tick_futures": "chờ tick futures"}.get(a.get("state") or st.get("state"), a.get("state") or st.get("state") or "KHÔNG CÓ")
    lb = a.get("last_bar") or ""
    lb_s = ""
    t = parse_dt(str(lb).replace("+00:00", ""))
    if t:
        # last_bar is UTC
        lb_s = " · nến gần %s UTC+7" % (t + dt.timedelta(hours=7)).strftime("%H:%M")
    lines.append("Bộ sinh tin: %s%s" % (stt, lb_s))
    if demo.get("balance") is not None:
        src = "số dư lot lúc cài + lãi đã chốt trong log EA"
        lines.append("Số dư %s USD · Vốn %s USD · nguồn %s" % (money(demo["balance"]), money(demo.get("equity")), src))
    else:
        lines.append("Số dư: KHÔNG CÓ file cập nhật · Vốn: KHÔNG CÓ")
    mine = [o for o in demo.get("opens") or [] if o.get("asset") == asset]
    other = [o for o in demo.get("opens") or [] if o.get("asset") != asset]
    if not mine:
        lines.append("Lệnh mở %s: không có" % ("XAUUSDm" if asset == "XAU" else "US500m"))
    else:
        lines.append("Lệnh mở:")
        for o in mine:
            c = str(o.get("comment") or "")
            chieu = "BÁN" if ("XL_S" in c or "XL_HS" in c) else "MUA"
            lines.append("%s %s %s lot vào %s lúc %s hệ %s" % (chieu, o["symbol"], g(o["lot"], 2), g(o["px"], 3), o["t"], o["he"]))
    if other:
        lines.append("Lệnh mở tài sản kia: %d lệnh — xem kênh còn lại" % len(other))
    # overnight closed trades of this asset
    closed = []
    names = SYSTEMS_XAU if asset == "XAU" else SYSTEMS_US500
    for nm in names:
        for b in demo.get("books", {}).get(nm, []):
            closed.append((nm, b))
    if closed:
        bits = []
        for nm, b in closed[-6:]:
            bits.append("%s ra %s lot giá %s lãi %s" % (nm, g(b["lot"], 2), g(b["px"], 3), money(b["pl"])))
        lines.append("Giao dịch đã chốt: " + " · ".join(bits))
    errs = list(demo.get("ea_errors") or []) + list(demo.get("he_err") or [])
    if errs:
        lines.append("Lỗi: " + " | ".join(errs[:3]))
    else:
        lines.append("Lỗi EA: không có trong log hôm nay")
    if demo.get("journal_pos") is not None and not mine and not other:
        # only mention if consistent
        pass
    return lines

def build_full(asset, test=False):
    """Ban day du cu (moc, lenh lon, quet, tuong, demo) - chi ghi file out/, khong gui kenh."""
    nd = 1 if asset == "XAU" else 2
    fut_name = "GCG7" if asset == "XAU" else "ESZ6"
    cfd_name = "XAUUSDm" if asset == "XAU" else "US500m"
    title_asset = "XAU" if asset == "XAU" else "US500"
    st_p = os.path.join(BASE, "engine_state.json") if asset == "XAU" else os.path.join(BASE, "engine_ES", "engine_state.json")
    sig_p = os.path.join(BASE, "engine_signals.csv") if asset == "XAU" else os.path.join(BASE, "engine_ES", "engine_signals.csv")
    walls_p = os.path.join(BASE, "walls.txt") if asset == "XAU" else os.path.join(BASE, "engine_ES", "walls_none.txt")
    hist_p = os.path.join(BASE, "walls_history") if asset == "XAU" else ""
    state = jload(st_p, {}) or {}
    bs = live_basis(asset)
    basis = bs["basis"] if bs.get("ok") else None
    start = overnight_start()
    tnow = now()
    lines = ["BÁO CÁO NGÀY · %s · %s UTC+7" % (title_asset, tnow.strftime("%d/%m %H:%M"))]
    if test:
        lines.append("TIN THỬ · kiểm tra gửi kênh")
    # price / basis
    if bs.get("ok"):
        src = bs.get("src") or "Exness"
        lines.append("Giá CFD Exness %s: %s · Gốc %s %s · basis %s · %s" % (
            cfd_name, g(bs.get("cfd"), 3 if asset == "XAU" else 2), bs.get("fut_sym") or fut_name,
            g(bs.get("fut"), nd), g(bs.get("basis"), 2), src))
    else:
        last = state.get("last_price")
        lines.append("Giá CFD: KHÔNG CÓ basis sống · Gốc engine %s %s" % (state.get("symbol") or fut_name, g(last, nd)))
    fxa, _ = fxa_walls(asset)
    lv = collect_levels(state, fxa)
    lines.append("Vùng và mức:")
    any_lv = False
    for label, key in LEVEL_ORDER:
        if lv.get(key) is None:
            continue
        lines.append(px_line(label, lv[key], basis, nd))
        any_lv = True
    if not any_lv:
        lines.append("KHÔNG CÓ mức mới")
    # overnight
    rows = load_signals(sig_p, start)
    lines.append("Đêm qua từ %s:" % start.strftime("%H:%M %d/%m"))
    evs = big_trades(rows, asset, basis)
    # merge scid if engine list is thin and RAM still ok
    ok, free, _ = ram_ok()
    if ok and free and free >= 400:
        extra = scid_clusters(asset, start, basis)
        have = {(e["t"].strftime("%H:%M"), e["side"], e.get("lots")) for e in evs}
        for e in extra:
            k = (e["t"].strftime("%H:%M"), e["side"], e.get("lots"))
            if k not in have:
                evs.append(e)
        evs.sort(key=lambda x: x["t"])
    if evs:
        # keep top by notional, chronological among top 8
        top = sorted(evs, key=lambda x: -x["notional"])[:8]
        top = sorted(top, key=lambda x: x["t"])
        lines.append("Lệnh lớn:")
        for e in top:
            lines.append(fmt_big(e, nd))
    else:
        lines.append("Lệnh lớn: không thấy cụm từ khoảng 1 triệu USD trở lên trong cửa sổ này")
    sw = sweeps(rows, state, basis, asset)
    if sw:
        lines.append("Quét: " + " · ".join(sw))
    else:
        lines.append("Quét: không thấy quét rõ")
    shifts, _ = wall_shift(hist_p, walls_p, start) if asset == "XAU" else ([], None)
    if not shifts and fxa:
        # ES: only current fxa walls, no history comparison unless hist exists
        lines.append("Tường Fxaurum hiện tại: " + " · ".join(
            px_line(WALL_VI[k], fxa[v], basis, nd) for k, v in
            (("CALLWALL", "call"), ("PUTWALL", "put"), ("MAXPAIN", "pain"), ("GAMMAFLIP", "flip")) if fxa.get(v) is not None))
    elif shifts:
        moved = [fmt_shift(s, basis, nd) for s in shifts]
        lines.append("Tường: " + " · ".join(moved))
    else:
        lines.append("Tường: KHÔNG CÓ lịch sử để so dịch")
    # demo
    demo = getattr(build_message, "_demo", None)
    if demo is None:
        demo = demo_from_files()
        build_message._demo = demo
    lines.extend(fmt_demo(demo, asset, test=test))
    text = "\n".join(lines)
    # no parentheses by construction; strip any that slipped in
    text = text.replace("(", "").replace(")", "")
    return text, demo, bs

def zone_plan(asset):
    """Ke hoach vung tinh lai luc chay, cung cach tin truoc phien (khong ghi plan.json)."""
    for p in (os.path.join(BASE, "zone_snapshot"), os.path.join(BASE, "zonewatch"), IDX, COMMON, os.path.join(BASE, "roll")):
        if p not in sys.path: sys.path.append(p)
    t = now(); hm = t.hour * 60 + t.minute
    sess = "asia" if 390 <= hm < 840 else ("eu" if 840 <= hm < 1170 else "us")
    if asset == "XAU":
        import zone_snapshot as Z, msgfmt as MZ
        eng = MZ.jload(MZ.ENGINE_STATE, None)
        return Z.render(sess, t, eng)[3] if eng else None
    import idx_zone_snapshot as IZ, idx_msgfmt as MI
    g_ = IZ.load_cfg(); cfg = IZ.load_sym("ES"); eng = IZ.load_eng(g_, cfg)
    title = {"asia": "PHIÊN Á", "eu": "PHIÊN ÂU", "us": "PHIÊN MỸ"}[sess]
    return MI.render_session(cfg, g_, sess, title, t, eng)[3] if eng else None

def build_message(asset, test=False):
    """01/12 lenh anh: tin ra kenh NGAN - chi vung gia CFD + 1 dong 👉 (common\\short_msg.plan_text).
    Ban day du ghi out/*_full_*.txt."""
    full, demo, bs = build_full(asset, test=test)
    try: write_out(asset, full, "full")
    except Exception: pass
    if COMMON not in sys.path: sys.path.insert(0, COMMON)
    import short_msg as SM
    fb = None
    try:   # 04/12 CHE DO DU PHONG: flow GC/ES mat >10 phut -> bao cao tu nen MT5 (common\fallback_mode.py, tat bang file common\FALLBACK_OFF)
        import fallback_mode as FB
        fb = FB.text(asset, label="báo cáo sáng")
    except Exception:
        log("fallback %s loi %s" % (asset, traceback.format_exc()[-300:]))
    try:
        plan = None if fb else zone_plan(asset)
    except Exception:
        log("zone_plan %s loi %s" % (asset, traceback.format_exc()[-300:])); plan = None
    if fb:
        text = fb
    elif plan:
        text = SM.plan_text(asset, plan, label="báo cáo sáng")
    else:
        text = "📊 %s · báo cáo sáng · %s\nKHÔNG CÓ dữ liệu giá mới\n\n👉 Đứng ngoài, chờ tin vùng phiên tiếp theo" % (SM.NAME[asset], now().strftime("%H:%M"))
    if test:
        text = "TIN THỬ\n" + text
    return text, demo, bs

def send_text(symbol, text, dry=False):
    if COMMON not in sys.path:
        sys.path.insert(0, COMMON)
    import tg_route
    return tg_route.send(symbol, text, kind="v2_daily", dry_run=dry)

def write_out(asset, text, tag):
    os.makedirs(OUT_DIR, exist_ok=True)
    fn = os.path.join(OUT_DIR, "%s_%s_%s.txt" % (now().strftime("%Y%m%d_%H%M%S"), tag, asset.lower()))
    with open(fn, "w", encoding="utf-8") as f:
        f.write(text)
    return fn

def run(dry=False, test=False):
    ok, free, commit = ram_ok()
    rec = dict(ts=now().strftime("%Y-%m-%d %H:%M:%S"), tz="UTC+7", dry=dry, test=test,
               free_mb=free, commit_pct=commit, ok=False)
    if not ok:
        rec.update(error="ram", note="free %s MB commit %s%% — không chạy" % (free, commit))
        jdump(LAST_RUN, rec)
        log("BO QUA RAM free=%s commit=%s" % (free, commit))
        return 2, rec
    results = {}
    try:
        build_message._demo = None
        for asset, route in (("XAU", "XAU"), ("US500", "US500")):
            text, demo, bs = build_message(asset, test=test)
            tag = "test" if test else ("dry" if dry else "live")
            path = write_out(asset, text, tag)
            # --dry: chi ghi file, khong goi Telegram. --test/live: gui that qua tg_route.
            if dry:
                sent, info = True, "dry_file"
            else:
                sent, info = send_text(route, text, dry=False)
            results[asset] = dict(path=path, sent=bool(sent), info=str(info)[:160],
                                  basis=bs.get("basis") if bs else None, nchar=len(text))
            log("%s %s sent=%s info=%s file=%s" % (asset, tag, sent, info, path))
        rec.update(ok=all(v["sent"] or dry for v in results.values()), results=results,
                   demo_balance=(build_message._demo or {}).get("balance"),
                   kind="test" if test else ("dry" if dry else "live"))
        if dry:
            rec["ok"] = True
            rec["info"] = "dry_run"
    except Exception:
        rec.update(ok=False, error=type(sys.exc_info()[1]).__name__, trace=traceback.format_exc()[-800:])
        log("LOI " + rec.get("trace", ""))
    prev = jload(LAST_RUN, {}) or {}
    for k in ("first_scheduled", "skip_catchup_before", "installed_ts"):
        if k in prev and k not in rec:
            rec[k] = prev[k]
    jdump(LAST_RUN, rec)
    return (0 if rec.get("ok") else 1), rec

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--test", action="store_true")
    args = ap.parse_args(argv)
    code, rec = run(dry=args.dry, test=args.test)
    # never print secrets; rec has no token
    print(json.dumps({k: rec[k] for k in rec if k != "trace"}, ensure_ascii=False, indent=1))
    return code

if __name__ == "__main__":
    sys.exit(main())
