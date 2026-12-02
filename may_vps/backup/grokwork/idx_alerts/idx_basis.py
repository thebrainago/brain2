# -*- coding: utf-8 -*-
"""idx_basis.py - real US500/NAS100 CFD vs ES/NQ futures basis. No estimates.
basis = futures - CFD, only when both quotes share the same minute (UTC+7).
Sources tried (local, no Grok, no sign-up, no login, no bypass):
1) XM MT5 history for US500Cash# / US100Cash# if those files are fresh (terminal
   already running; this script never starts MT5 or logs in). Cash indices, not
   futures. This is what the broker's US500 / NAS100 typically track.
2) Investing.com index CFDs (US 500 / US Tech 100) if the home PC can reach them
   (they are often blocked here; we do not bypass that).
Paired with a live gateway/engine futures price at the same minute, else Yahoo
ES=F / NQ=F 1m (delayed, only as the futures leg). If no same-minute pair,
return (None, None). Never estimate.
"""
import os, re, json, time, datetime as dt, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
INV_CFD = {
    "US500": {"names": ("US 500",), "yahoo_fut": "ES=F"},
    "NAS100": {"names": ("US Tech 100", "US 100"), "yahoo_fut": "NQ=F"},
}
INV_URLS = (
    "https://www.investing.com/indices/indices-cfds",
    "https://ca.investing.com/indices/indices-cfds",
    "https://au.investing.com/indices/indices-cfds",
)
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1m&range=1d&includePrePost=true"
_cache = {}

def _now():
    return dt.datetime.now()

def _log(path, rec):
    if not path:
        return
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        rec = dict(rec); rec.setdefault("ts_local", _now().strftime("%Y-%m-%d %H:%M:%S"))
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass

def _get(url, timeout=12):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/json,*/*",
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", "replace")

def _parse_num(s):
    s = str(s).replace(",", "").strip()
    return float(s)

def _minute_key(t):
    if t is None:
        return None
    if isinstance(t, (int, float)):
        t = dt.datetime.fromtimestamp(t)
    return t.replace(second=0, microsecond=0)

def fetch_investing_cfds():
    """-> {CFD: {"px": float, "minute": datetime, "src": str, "raw_time": str}} or {}."""
    ck = _cache.get("inv")
    if ck and time.time() - ck[0] < 30:
        return ck[1]
    out = {}
    err = None
    for url in INV_URLS:
        try:
            st, body = _get(url, timeout=12)
            if st != 200 or "US 500" not in body:
                err = "http %s or page missing US 500" % st
                continue
            # Row: name ... last ... time  (html table). Prefer compact text then regex.
            text = re.sub(r"(?is)<script[^>]*>.*?</script>", " ", body)
            text = re.sub(r"(?is)<style[^>]*>.*?</style>", " ", text)
            text = re.sub(r"<[^>]+>", " ", text)
            text = re.sub(r"&[a-z]+;", " ", text)
            text = re.sub(r"\s+", " ", text)
            for cfd, meta in INV_CFD.items():
                for name in meta["names"]:
                    # e.g. "US 500 7,248.23 7,237.90 7,282.48 7,224.48 +10.33 +0.14% 21:30:03"
                    pat = re.escape(name) + r"\s+([0-9,]+\.\d+)\s+[0-9,.]+\s+[0-9,.]+\s+[0-9,.]+\s+[+\-0-9,.]+\s+[+\-0-9.%]+\s+(\d{1,2}:\d{2}:\d{2})"
                    m = re.search(pat, text)
                    if not m:
                        pat2 = re.escape(name) + r".{0,80}?([0-9,]+\.\d+).{0,120}?(\d{1,2}:\d{2}:\d{2})"
                        m = re.search(pat2, text)
                    if not m:
                        continue
                    px = _parse_num(m.group(1))
                    hh, mm, ss = [int(x) for x in m.group(2).split(":")]
                    # Investing CFD table times are exchange time (ET). Convert to UTC+7.
                    now = _now()
                    et = (now - dt.timedelta(hours=7)).replace(hour=hh, minute=mm, second=ss, microsecond=0)
                    # If ET clock is ahead of now-7h by many hours, it is yesterday.
                    if et > now - dt.timedelta(hours=7) + dt.timedelta(minutes=5):
                        et = et - dt.timedelta(days=1)
                    local = et + dt.timedelta(hours=7)
                    if abs((now - local).total_seconds()) > 24 * 3600:
                        continue
                    out[cfd] = {"px": px, "minute": _minute_key(local), "src": "Investing " + name,
                                "raw_time": m.group(2) + " ET", "t": local}
                    break
            if out:
                break
        except Exception as e:
            err = type(e).__name__ + ": " + str(e)[:160]
    _cache["inv"] = (time.time(), out, err)
    return out

def fetch_yahoo_futures(sym):
    """-> list of (minute_local, close) newest last, plus last dict."""
    ck = _cache.get("yh_" + sym)
    if ck and time.time() - ck[0] < 30:
        return ck[1]
    bars = []
    try:
        st, body = _get(YAHOO.format(sym=sym), timeout=12)
        if st != 200:
            _cache["yh_" + sym] = (time.time(), bars)
            return bars
        j = json.loads(body)
        res = j["chart"]["result"][0]
        ts = res.get("timestamp") or []
        cl = (res["indicators"]["quote"][0].get("close") or [])
        for i, t in enumerate(ts):
            if i < len(cl) and cl[i] is not None:
                bars.append((_minute_key(t), float(cl[i]), dt.datetime.fromtimestamp(t)))
    except Exception:
        bars = []
    _cache["yh_" + sym] = (time.time(), bars)
    return bars

def engine_1m_map(eng):
    """Engine stores 1m closes under the (legacy) key gc_1m_close: {'YYYY-MM-DD HH:MM': px}."""
    out = {}
    d = (eng or {}).get("gc_1m_close") or {}
    if isinstance(d, dict):
        for k, v in d.items():
            t = None
            try:
                t = dt.datetime.strptime(str(k)[:16], "%Y-%m-%d %H:%M")
            except Exception:
                continue
            try:
                out[_minute_key(t)] = float(v)
            except Exception:
                pass
    return out

# XM MT5 cash CFDs (US500 / NAS100). Read-only: we never start the terminal.
MT5_CFD = {"US500": "US500Cash#", "NAS100": "US100Cash#"}
MT5_BASES = os.path.join(os.path.expanduser("~"), "AppData", "Roaming", "MetaQuotes", "Terminal")

def mt5_cfd_freshness(cfd, max_age_s=180):
    """Scan XM MT5 history/tick files. -> dict or None. Never starts the terminal."""
    sym = MT5_CFD.get(cfd)
    if not sym or not os.path.isdir(MT5_BASES):
        return None
    newest = None
    newest_p = None
    try:
        for root, dirs, files in os.walk(MT5_BASES):
            # skip deep noise; we only care about bases that contain the symbol folder
            low = root.lower()
            if sym.lower() not in low and "us500" not in low and "us100" not in low:
                # still descend into bases/*/history and */ticks
                if not any(x in low for x in ("metaquotes", "terminal", "bases", "history", "ticks", "xmglobal")):
                    dirs[:] = []
                    continue
            for fn in files:
                pth = os.path.join(root, fn)
                if sym.lower() not in pth.lower() and sym.replace("#", "").lower() not in pth.lower():
                    continue
                try:
                    mt = os.path.getmtime(pth)
                except Exception:
                    continue
                if newest is None or mt > newest:
                    newest, newest_p = mt, pth
    except Exception as e:
        return dict(ok=False, reason=type(e).__name__, symbol=sym)
    if newest is None:
        return dict(ok=False, reason="symbol files not found", symbol=sym)
    age = time.time() - newest
    return dict(ok=age <= max_age_s, age_s=round(age, 1), path=newest_p, symbol=sym,
                mtime=dt.datetime.fromtimestamp(newest).strftime("%Y-%m-%d %H:%M:%S"))

def _as_dt(x):
    if x is None:
        return None
    if isinstance(x, dt.datetime):
        return x
    s = str(x).replace("T", " ")[:19]
    try:
        return dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
    except Exception:
        return None

def _fut_from_live(eng, mk, cfd_t=None):
    """Use a live gateway/core futures print if it shares the CFD minute, or is within 60s."""
    eng = eng or {}
    fl = eng.get("fut_live")
    if not fl:
        px, t = eng.get("last_price"), _as_dt(eng.get("last_tick_local") or eng.get("updated_local"))
        if px is not None and t is not None:
            fl = (px, t)
    if not fl:
        return None, None
    try:
        px, t = fl
        t = _as_dt(t)
        if px is None or t is None:
            return None, None
        if _minute_key(t) == mk:
            return float(px), "gateway trade"
        ref = cfd_t or mk
        if abs((t - ref).total_seconds()) <= 60:
            return float(px), "gateway trade"
    except Exception:
        return None, None
    return None, None


def fetch_mt5_cfd(cfd, max_age_s=90):
    """Live XM MT5 mid from idx_mt5_quotes.py output. No login here."""
    path = os.path.join(HERE, "mt5_quotes.json")
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception:
        return None
    q = (d.get("quotes") or {}).get(cfd)
    if not q or not q.get("ok") or q.get("px") is None:
        return None
    try:
        t = dt.datetime.strptime(q["t"][:19], "%Y-%m-%d %H:%M:%S")
    except Exception:
        return None
    if (_now() - t).total_seconds() > max_age_s:
        return None
    return {"px": float(q["px"]), "minute": _minute_key(t), "src": q.get("src") or "XM MT5",
            "t": t, "symbol": q.get("symbol")}

def basis_real(cfd, eng=None, basis_log=None, fut_live=None):
    """-> (basis, src) or (None, None). basis = futures - CFD."""
    if fut_live is not None and isinstance(eng, dict) and "fut_live" not in eng:
        eng = dict(eng or {}); eng["fut_live"] = fut_live
    # History-file walk only when the live quotes file is missing/stale.
    mt = None   # VPS 01/12: chi Exness (mt5_quotes.json), khong do file lich su XM
    if mt:
        _log(basis_log, dict(cfd=cfd, src="XM MT5 " + (mt.get("symbol") or ""), ok=False,
                             reason="files stale or unreadable as a same-minute quote" if not mt.get("ok")
                             else "fresh files present but no tick parser (binary .hcc/.tkc not decoded)",
                             **{k: v for k, v in mt.items() if k != "ok"}))
        # We do not invent a price from a binary file we cannot parse.
    mq = fetch_mt5_cfd(cfd)
    if mq:
        q_mt5 = mq
        inv = {}
    else:
        q_mt5 = None
        inv = {}   # VPS 01/12: khong dung Investing - khong co gia Exness thi KHONG CO
    q = q_mt5 or inv.get(cfd)
    if not q:   # 28/11 t162: nguon 3 = TradingView (ES1! - SPX cung do tre); khong uoc luong
        try:
            import sys as _sy
            if r"C:\\GrokWork\\common" not in _sy.path: _sy.path.insert(0, r"C:\\GrokWork\\common")
            import cfd_fallback as _cf
            tb, ts_ = _cf.tv_basis(cfd)
            if tb is not None:
                _log(basis_log, dict(cfd=cfd, ok=True, basis=tb, src=ts_))
                return tb, ts_
        except Exception:
            pass
    yahoo_sym = INV_CFD.get(cfd, {}).get("yahoo_fut")
    ybars = []   # VPS 01/12: chan futures lay tu dong ES/engine + scid live
    emap = engine_1m_map(eng)
    # Prefer a CFD quote, then look for futures at the exact same minute.
    if q and q.get("minute") is not None:
        mk = q["minute"]
        fut = src_f = None
        fl_px, fl_src = _fut_from_live(eng, mk, q.get('t'))
        if fl_px is not None:
            fut, src_f = fl_px, fl_src
        if fut is None and mk in emap:
            # Only trust engine 1m if that minute is recent (engine may be stale/backfill).
            age = (_now() - mk).total_seconds()
            if age <= 180:
                fut, src_f = emap[mk], "engine 1m"
        if fut is None:
            for ym, yc, yt in reversed(ybars):
                if ym == mk:
                    fut, src_f = yc, "Yahoo " + yahoo_sym
                    break
        rec = dict(cfd=cfd, cfd_px=q["px"], cfd_t=q["t"].strftime("%Y-%m-%d %H:%M:%S"),
                   cfd_src=q["src"], fut_px=fut, fut_src=src_f, minute=mk.strftime("%Y-%m-%d %H:%M"))
        if fut is not None:
            b = round(float(fut) - float(q["px"]), 2)
            rec["basis"] = b
            rec["ok"] = True
            rec["src"] = "%s %s vs %s" % (q.get("src") or "CFD", q["t"].strftime("%H:%M:%S"), src_f)
            _log(basis_log, rec)
            return b, rec["src"]
        rec["ok"] = False
        rec["reason"] = "no same-minute futures"
        _log(basis_log, rec)
    else:
        _log(basis_log, dict(cfd=cfd, ok=False, reason="no Investing CFD quote",
                             inv_err=(_cache.get("inv") or (0, {}, None))[2] if _cache.get("inv") else None,
                             yahoo_last=(ybars[-1][0].strftime("%Y-%m-%d %H:%M"), ybars[-1][1]) if ybars else None))
    return None, None

def probe():
    print("LOCAL", _now().strftime("%Y-%m-%d %H:%M:%S UTC+7"))
    inv = fetch_investing_cfds()
    print("Investing CFDs:", {k: {kk: (str(vv) if isinstance(vv, dt.datetime) else vv) for kk, vv in v.items()} for k, v in inv.items()} or _cache.get("inv"))
    for cfd, meta in INV_CFD.items():
        bars = fetch_yahoo_futures(meta["yahoo_fut"])
        last = None
        if bars:
            last = (bars[-1][0].strftime("%Y-%m-%d %H:%M"), bars[-1][1], bars[-1][2].strftime("%H:%M:%S"))
        print("Yahoo", meta["yahoo_fut"], "n", len(bars), "last", last)
        b, s = basis_real(cfd, None, os.path.join(HERE, "basis_log.jsonl"))
        print("basis", cfd, b, s)
    return 0

if __name__ == "__main__":
    raise SystemExit(probe())
