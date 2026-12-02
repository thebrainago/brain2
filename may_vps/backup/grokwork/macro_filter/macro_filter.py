# -*- coding: utf-8 -*-
r"""XAU-MacroFilter (29/11/2026) - daily LOG-ONLY macro/vol context.

Fetches free public series (no API key, 0 Grok tokens, no login):
  FRED DGS2, GVZCLS, VIXCLS
  CBOE VIX3M history
  SqueezeMetrics DIX/GEX CSV
Applies the same publication lags as the 29/11 walk-forward backtest:
  DGS2 lag +1 session; DIX/GEX lag +1 session; GVZ/VIX/VIX3M lag 0 at close.
Writes latest.json + history.jsonl under storage_root pick_root('macro_filter')
(priority E:\GrokWork -> D:\GrokWork_spill -> C:\GrokWork_spill).

Does NOT score, block, or send any alert/Telegram. Info line is appended
only by zone snapshot pre-session text (and for the '1' report source).
Kill switches:
  C:\GrokWork\macro_filter\STOP      -> this job exits without fetching
  C:\GrokWork\macro_filter\MACRO_OFF -> hide the info line (job still writes)
"""
from __future__ import annotations

import csv
import math
import io
import json
import os
import sys
import traceback
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(r"C:\GrokWork\macro_filter")
COMMON = Path(r"C:\GrokWork\common")
STOP = HERE / "STOP"
OFF = HERE / "MACRO_OFF"
LOG = HERE / "macro_filter.log"
POINTER = HERE / "out_dir.txt"
TZ7 = timezone(timedelta(hours=7))
UA = {"User-Agent": "XAU-MacroFilter/1.0 (local research; no login)"}

FRED_IDS = ("DGS2", "GVZCLS", "VIXCLS")
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=%s"
CBOE_VIX3M = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv"
# VIX from FRED is primary; CBOE VIX is a fallback if FRED VIXCLS is stale
CBOE_VIX = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"
DIX_URL = "https://squeezemetrics.com/monitor/static/DIX.csv"
YAHOO_GC = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=1d&range=6mo"

GOLD_DCA_FIXED = {
    "low": {"step": 11, "tp": 16, "stop": 53, "max_layers": 5},
    "normal": {"step": 19, "tp": 29, "stop": 96, "max_layers": 5},
}
SPX_DCA = {
    "low": {"step": 23, "tp": 34, "stop": 115, "max_layers": 5},
    "normal": {"step": 30, "tp": 45, "stop": 150, "max_layers": 5},
    "high": {"step": 38, "tp": 57, "stop": 190, "max_layers": 5},
}


def now7() -> datetime:
    return datetime.now(TZ7)


def now7s() -> str:
    return now7().strftime("%Y-%m-%d %H:%M:%S")


def log(msg: str) -> None:
    try:
        HERE.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (now7s(), msg))
    except Exception:
        pass


def resolve_out() -> Path:
    sys.path.insert(0, str(COMMON))
    try:
        from storage_root import pick_root
        p = pick_root("macro_filter", need_gb=0.2)
    except Exception as e:
        log("storage_root fallback: %s" % e)
        p = Path(r"C:\GrokWork\data\macro_filter")
        p.mkdir(parents=True, exist_ok=True)
    try:
        POINTER.write_text(str(p), encoding="utf-8")
    except Exception:
        pass
    return p


def get(url: str, timeout: int = 45) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def parse_fred(text: str):
    rows = []
    rdr = csv.reader(io.StringIO(text))
    header = True
    for rec in rdr:
        if header:
            header = False
            continue
        if len(rec) < 2:
            continue
        d, v = rec[0].strip(), rec[1].strip()
        if not d or v in (".", "", "NA"):
            continue
        try:
            rows.append((d, float(v)))
        except ValueError:
            continue
    return rows


def parse_cboe(text: str):
    rows = []
    rdr = csv.reader(io.StringIO(text))
    header = None
    for rec in rdr:
        if header is None:
            header = [c.strip().upper() for c in rec]
            continue
        if not rec:
            continue
        dmap = {header[i]: rec[i].strip() if i < len(rec) else "" for i in range(len(header))}
        d = dmap.get("DATE") or dmap.get("TRADE DATE") or ""
        c = dmap.get("CLOSE") or dmap.get("VIX3M") or dmap.get("VIX") or ""
        if not d or not c:
            continue
        # CBOE dates may be MM/DD/YYYY
        ds = d
        if "/" in d:
            try:
                m, day, y = d.split("/")
                ds = "%04d-%02d-%02d" % (int(y), int(m), int(day))
            except Exception:
                continue
        try:
            rows.append((ds, float(c)))
        except ValueError:
            continue
    rows.sort(key=lambda x: x[0])
    return rows


def parse_dix(text: str):
    rows = []
    rdr = csv.DictReader(io.StringIO(text))
    for rec in rdr:
        d = (rec.get("date") or "").strip()
        if not d:
            continue
        try:
            dix = float(rec["dix"])
            gex = float(rec["gex"])
        except (KeyError, ValueError, TypeError):
            continue
        rows.append((d, dix, gex))
    rows.sort(key=lambda x: x[0])
    return rows


def save_cache(out: Path, name: str, blob: bytes) -> None:
    cdir = out / "cache"
    cdir.mkdir(parents=True, exist_ok=True)
    (cdir / name).write_bytes(blob)


def load_cache(out: Path, name: str) -> bytes | None:
    p = out / "cache" / name
    if p.exists():
        return p.read_bytes()
    return None


def fetch_or_cache(out: Path, name: str, url: str, errors: dict):
    try:
        blob = get(url)
        save_cache(out, name, blob)
        return blob.decode("utf-8", errors="replace"), None
    except Exception as e:
        errors[name] = str(e)[:200]
        log("fetch %s err %s" % (name, e))
        cached = load_cache(out, name)
        if cached:
            return cached.decode("utf-8", errors="replace"), "cache"
        return None, "fail"


def lag_last(rows, lag: int):
    """rows: list[(date, value), ...] sorted. lag=0 -> last, lag=1 -> second last."""
    if not rows or len(rows) <= lag:
        return None
    return rows[-1 - lag]


def five_sess_chg(rows, lag: int):
    """value at -1-lag minus value at -1-lag-5 (5 sessions)."""
    i = len(rows) - 1 - lag
    j = i - 5
    if j < 0 or i < 0:
        return None, None, None
    return rows[i][1] - rows[j][1], rows[i], rows[j]


def sgn_inv_chg(chg):
    if chg is None:
        return None
    if chg < 0:
        return 1
    if chg > 0:
        return -1
    return 0


def fmt_num(x, nd=2):
    if x is None:
        return "KHÔNG CÓ"
    try:
        if abs(x - round(x)) < 0.05:
            return str(int(round(x)))
        if abs(x) >= 100:
            return ("%.1f" % x).replace(".", ",")
        return ("%.*f" % (nd, x)).replace(".", ",")
    except Exception:
        return "KHÔNG CÓ"


def gold_phrase(score, chg):
    if score is None:
        return "vàng KHÔNG CÓ điểm lãi suất 2 năm"
    if score > 0:
        return "vàng nghiêng MUA · lãi suất 2 năm giảm"
    if score < 0:
        return "vàng nghiêng BÁN · lãi suất 2 năm tăng"
    return "vàng không nghiêng · lãi suất 2 năm đứng"


def dix_phrase(d):
    if d is None:
        return "DIX KHÔNG CÓ"
    if d > 0:
        return "DIX mua"
    if d < 0:
        return "DIX bán"
    return "DIX trung tính"


def term_phrase(t):
    if t is None:
        return "kỳ hạn VIX KHÔNG CÓ"
    if t > 0:
        return "VIX contango"
    if t < 0:
        return "VIX đảo kỳ hạn"
    return "VIX kỳ hạn phẳng"


def vol_gold_phrase(gvz, high):
    if gvz is None:
        return "biến động vàng KHÔNG CÓ"
    if high:
        return "biến động vàng cao GVZ %s" % fmt_num(gvz, 1)
    return "biến động vàng thường GVZ %s" % fmt_num(gvz, 1)


def vol_spx_phrase(flags, vix, gex):
    bits = []
    if flags.get("vix_ge_20"):
        bits.append("VIX cao %s" % fmt_num(vix, 1))
    if flags.get("vix_backwardation"):
        bits.append("VIX đảo kỳ hạn")
    if flags.get("gex_negative"):
        bits.append("GEX âm")
    if not bits:
        if vix is None:
            return "biến động SPX KHÔNG CÓ"
        return "biến động SPX thường VIX %s" % fmt_num(vix, 1)
    return "biến động SPX cao · " + " · ".join(bits)


def parse_yahoo_ohlc(text):
    """Return list of (date, o, h, l, c) from Yahoo v8 chart JSON. Drops the forming bar if it has nulls."""
    import json as _json
    j = _json.loads(text)
    res = (j.get("chart") or {}).get("result") or []
    if not res:
        return []
    r0 = res[0]
    ts = r0.get("timestamp") or []
    q = (r0.get("indicators") or {}).get("quote") or [{}]
    q0 = q[0]
    rows = []
    for i, tsv in enumerate(ts):
        try:
            o, h, l, c = q0["open"][i], q0["high"][i], q0["low"][i], q0["close"][i]
            if None in (o, h, l, c) or c <= 0:
                continue
            d = datetime.fromtimestamp(int(tsv), timezone.utc).strftime("%Y-%m-%d")
            rows.append((d, float(o), float(h), float(l), float(c)))
        except Exception:
            continue
    # unique by date, last bar wins
    by = {}
    for row in rows:
        by[row[0]] = row
    return [by[k] for k in sorted(by)]


def atr14_wilder(rows):
    """rows: (date,o,h,l,c). Returns (last_date, atr) or None."""
    if len(rows) < 15:
        return None
    trs = []
    prev_c = rows[0][4]
    for d, o, h, l, c in rows[1:]:
        tr = max(h - l, abs(h - prev_c), abs(l - prev_c))
        trs.append((d, tr))
        prev_c = c
    if len(trs) < 14:
        return None
    atr = sum(x[1] for x in trs[:14]) / 14.0
    last_d = trs[13][0]
    for d, tr in trs[14:]:
        atr = (atr * 13 + tr) / 14.0
        last_d = d
    return last_d, atr


def gold_vol_regime(gvz):
    if gvz is None:
        return None
    if gvz < 15:
        return "low"
    if gvz < 25:
        return "normal"
    return "high"


def spx_vol_regime(vix, term_dir, gex):
    if vix is None and term_dir is None and gex is None:
        return None
    high = (vix is not None and vix >= 20) or (term_dir is not None and term_dir < 0) or (gex is not None and gex < 0)
    if high:
        return "high"
    low = (vix is not None and vix < 15) and (term_dir is None or term_dir >= 0) and (gex is None or gex >= 0)
    if low:
        return "low"
    if vix is None:
        return None
    return "normal"


def _rng(a, b, nd=0):
    if a is None and b is None:
        return "KHÔNG CÓ"
    if a is None:
        return fmt_num(b, nd)
    if b is None:
        return fmt_num(a, nd)
    lo, hi = (a, b) if a <= b else (b, a)
    if abs(hi - lo) < 0.51:
        return fmt_num(round((lo + hi) / 2.0), nd)
    return "%s–%s" % (fmt_num(round(lo), nd), fmt_num(round(hi), nd))


def build_dca(gvz, vix, term_dir, gex, atr14, price, edr):
    greg = gold_vol_regime(gvz)
    sreg = spx_vol_regime(vix, term_dir, gex)
    gold = {"regime": greg, "max_layers": 5, "method": None}
    if greg in ("low", "normal"):
        gold.update(GOLD_DCA_FIXED[greg])
        gold["method"] = "table"
        gold["step_atr"] = None
        gold["step_edr"] = None
    elif greg == "high":
        sa = 0.5 * atr14 if atr14 else None
        se = 0.5 * edr if edr else None
        gold["method"] = "0.5xATR14/EDR"
        gold["step_atr"] = None if sa is None else round(sa, 1)
        gold["step_edr"] = None if se is None else round(se, 1)
        steps = [x for x in (sa, se) if x]
        if steps:
            gold["step"] = round(min(steps), 1)
            gold["step_hi"] = round(max(steps), 1)
            gold["tp"] = round(1.5 * min(steps), 1)
            gold["tp_hi"] = round(1.5 * max(steps), 1)
            gold["stop"] = round(5 * min(steps), 1)
            gold["stop_hi"] = round(5 * max(steps), 1)
        else:
            gold["step"] = gold["tp"] = gold["stop"] = None
            gold["note"] = "KHÔNG CÓ ATR/EDR sống; khung nghiên cứu bước 41–58, TP 62–87, dừng 207–292"
    spx = {"regime": sreg, "max_layers": 5, "method": "table"}
    if sreg in SPX_DCA:
        spx.update(SPX_DCA[sreg])
    return gold, spx


def dca_gold_phrase(g):
    if not g or not g.get("regime"):
        return "DCA vàng KHÔNG CÓ chế độ"
    lab = {"low": "thấp", "normal": "vừa", "high": "cao"}.get(g["regime"], g["regime"])
    if g.get("step") is None:
        return "DCA vàng biến động %s · %s" % (lab, g.get("note") or "KHÔNG CÓ bước")
    if g.get("step_hi") and g["step_hi"] != g["step"]:
        step = _rng(g["step"], g["step_hi"])
        tp = _rng(g["tp"], g.get("tp_hi"))
        st = _rng(g["stop"], g.get("stop_hi"))
    else:
        step, tp, st = fmt_num(g["step"], 0 if g.get("method") == "table" else 0), fmt_num(g["tp"], 0), fmt_num(g["stop"], 0)
        if g.get("method") != "table":
            step, tp, st = fmt_num(round(g["step"]), 0), fmt_num(round(g["tp"]), 0), fmt_num(round(g["stop"]), 0)
    return "DCA vàng biến động %s · bước %s · tối đa 5 tầng · TP %s · dừng tổng trừ %s" % (lab, step, tp, st)


def dca_spx_phrase(s):
    if not s or not s.get("regime") or s.get("step") is None:
        return "DCA US500 KHÔNG CÓ chế độ"
    lab = {"low": "thấp", "normal": "vừa", "high": "cao"}.get(s["regime"], s["regime"])
    return "DCA US500 biến động %s · bước %s · tối đa 5 tầng · TP %s · dừng tổng trừ %s" % (
        lab, fmt_num(s["step"], 0), fmt_num(s["tp"], 0), fmt_num(s["stop"], 0)
    )


def build_lines(rec):
    g = gold_phrase(rec.get("gold_score"), rec.get("dgs2_chg_5d"))
    vg = vol_gold_phrase(rec.get("gvz"), rec.get("vol_flags", {}).get("gvz_ge_25"))
    dg = dca_gold_phrase(rec.get("dca_gold") or {})
    rec["info_line_xau"] = "🔎 Vĩ mô · %s · %s · %s · tham khảo, không tính điểm" % (g, vg, dg)

    sc = rec.get("spx_weekly_score")
    sc_s = "KHÔNG CÓ" if sc is None else "%+d" % int(sc)
    comps = rec.get("spx_components") or {}
    mid = "SPX tuần %s · %s · %s" % (
        sc_s,
        dix_phrase(comps.get("dix_gt_45")),
        term_phrase(comps.get("vix_term")),
    )
    vs = vol_spx_phrase(rec.get("vol_flags") or {}, rec.get("vix"), rec.get("gex"))
    ds = dca_spx_phrase(rec.get("dca_spx") or {})
    rec["info_line_spx"] = "🔎 Vĩ mô · %s · %s · %s · tham khảo, không tính điểm" % (mid, vs, ds)

    rec["info_line"] = (
        "🔎 Vĩ mô · %s · %s · %s · %s · %s · %s · tham khảo, không tính điểm"
        % (g, mid, vg, vs, dg, ds)
    )
    rec["dca_line_xau"] = dg
    rec["dca_line_spx"] = ds
    return rec


def compute(out: Path) -> dict:
    errors = {}
    sources = {}

    fred = {}
    for sid in FRED_IDS:
        text, how = fetch_or_cache(out, "fred_%s.csv" % sid, FRED_URL % sid, errors)
        if text:
            fred[sid] = parse_fred(text)
            last = fred[sid][-1] if fred[sid] else None
            sources[sid] = {"src": "FRED", "cached": how == "cache", "n": len(fred[sid]), "last": last}
        else:
            fred[sid] = []
            sources[sid] = {"src": "FRED", "error": errors.get("fred_%s.csv" % sid, "KHÔNG CÓ")}

    text, how = fetch_or_cache(out, "cboe_vix3m.csv", CBOE_VIX3M, errors)
    vix3m = parse_cboe(text) if text else []
    sources["VIX3M"] = {
        "src": "CBOE",
        "cached": how == "cache",
        "n": len(vix3m),
        "last": vix3m[-1] if vix3m else None,
        "error": errors.get("cboe_vix3m.csv"),
    }

    # optional CBOE VIX fallback
    text, how = fetch_or_cache(out, "cboe_vix.csv", CBOE_VIX, errors)
    vix_cboe = parse_cboe(text) if text else []
    sources["VIX_CBOE"] = {
        "src": "CBOE",
        "cached": how == "cache",
        "n": len(vix_cboe),
        "last": vix_cboe[-1] if vix_cboe else None,
        "error": errors.get("cboe_vix.csv"),
    }

    text, how = fetch_or_cache(out, "dix.csv", DIX_URL, errors)
    dix_rows = parse_dix(text) if text else []
    sources["DIX"] = {
        "src": "SqueezeMetrics",
        "cached": how == "cache",
        "n": len(dix_rows),
        "last": dix_rows[-1][:2] if dix_rows else None,
        "error": errors.get("dix.csv"),
    }

    dgs2 = fred.get("DGS2") or []
    gvz = fred.get("GVZCLS") or []
    vix_fred = fred.get("VIXCLS") or []
    # Prefer FRED VIX; if FRED last date older than CBOE by >0, still use FRED for lag-0
    # consistency unless FRED empty.
    vix = vix_fred if vix_fred else vix_cboe

    chg, dgs2_used, dgs2_base = five_sess_chg(dgs2, lag=1)
    gold_score = sgn_inv_chg(chg)

    # lag+1 DIX/GEX
    dix_u = lag_last([(d, x) for d, x, _g in dix_rows], 1)
    gex_u = lag_last([(d, g) for d, _x, g in dix_rows], 1)
    dix_val = dix_u[1] if dix_u else None
    gex_val = gex_u[1] if gex_u else None
    dix_dir = None
    if dix_val is not None:
        if dix_val > 0.45:
            dix_dir = 1
        elif dix_val < 0.42:
            dix_dir = -1
        else:
            dix_dir = 0

    vix_u = lag_last(vix, 0)
    vix3m_u = lag_last(vix3m, 0)
    vix_val = vix_u[1] if vix_u else None
    vix3m_val = vix3m_u[1] if vix3m_u else None
    term_dir = None
    if vix_val is not None and vix3m_val is not None:
        diff = vix3m_val - vix_val
        term_dir = 1 if diff > 0 else (-1 if diff < 0 else 0)

    if dix_dir is None and term_dir is None:
        spx_weekly = None
    else:
        spx_weekly = int(max(-2, min(2, (dix_dir or 0) + (term_dir or 0))))

    gvz_u = lag_last(gvz, 0)
    gvz_val = gvz_u[1] if gvz_u else None

    flags = {
        "gvz_ge_25": bool(gvz_val is not None and gvz_val >= 25),
        "vix_ge_20": bool(vix_val is not None and vix_val >= 20),
        "vix_backwardation": bool(term_dir is not None and term_dir < 0),
        "gex_negative": bool(gex_val is not None and gex_val < 0),
    }

    atr14 = atr14_date = gc_px = edr = None
    text, how = fetch_or_cache(out, "yahoo_gc_1d.json", YAHOO_GC, errors)
    gc_rows = []
    if text:
        try:
            gc_rows = parse_yahoo_ohlc(text)
        except Exception as e:
            errors["yahoo_gc_1d.json"] = str(e)[:200]
            gc_rows = []
    sources["GC=F"] = {
        "src": "Yahoo GC=F daily",
        "cached": how == "cache",
        "n": len(gc_rows),
        "last": (gc_rows[-1][0], gc_rows[-1][4]) if gc_rows else None,
        "error": errors.get("yahoo_gc_1d.json"),
    }
    if gc_rows:
        gc_px = gc_rows[-1][4]
        a = atr14_wilder(gc_rows)
        if a:
            atr14_date, atr14 = a
    if gc_px and gvz_val:
        edr = gc_px * gvz_val / 100.0 / math.sqrt(252.0)
    dca_gold, dca_spx = build_dca(gvz_val, vix_val, term_dir, gex_val, atr14, gc_px, edr)

    # as_of: most recent lag-0 session date we actually used
    dates = [x[0] for x in (gvz_u, vix_u, vix3m_u) if x]
    as_of = max(dates) if dates else (dgs2_used[0] if dgs2_used else None)

    # stale: last lag-0 input older than 4 calendar days (covers long weekends)
    stale = False
    try:
        if as_of:
            ad = datetime.strptime(as_of, "%Y-%m-%d").date()
            stale = (now7().date() - ad).days > 4
    except Exception:
        stale = True

    rec = {
        "fetched_utc7": now7s(),
        "as_of": as_of,
        "stale": stale,
        "gold_score": gold_score,
        "gold_components": {"dgs2_5d": gold_score},
        "dgs2_chg_5d": None if chg is None else round(chg, 4),
        "dgs2_used": {"date": dgs2_used[0], "value": dgs2_used[1]} if dgs2_used else None,
        "dgs2_base": {"date": dgs2_base[0], "value": dgs2_base[1]} if dgs2_base else None,
        "spx_weekly_score": spx_weekly,
        "spx_components": {"dix_gt_45": dix_dir, "vix_term": term_dir},
        "dix": dix_val,
        "dix_date": dix_u[0] if dix_u else None,
        "gex": gex_val,
        "gex_date": gex_u[0] if gex_u else None,
        "gvz": gvz_val,
        "gvz_date": gvz_u[0] if gvz_u else None,
        "vix": vix_val,
        "vix_date": vix_u[0] if vix_u else None,
        "vix3m": vix3m_val,
        "vix3m_date": vix3m_u[0] if vix3m_u else None,
        "vol_flags": flags,
        "gc_close": gc_px,
        "atr14": None if atr14 is None else round(atr14, 2),
        "atr14_date": atr14_date,
        "edr": None if edr is None else round(edr, 2),
        "dca_gold": dca_gold,
        "dca_spx": dca_spx,
        "lags": {
            "DGS2": 1,
            "DIX": 1,
            "GEX": 1,
            "GVZCLS": 0,
            "VIXCLS": 0,
            "VIX3M": 0,
        },
        "rules": {
            "gold": "+1 if DGS2 lag+1 is down over 5 sessions, else -1 (0 if unchanged)",
            "spx_weekly": "clip(dix_gt_45 + vix_term, -2, +2); DIX>0.45 +1, DIX<0.42 -1; VIX3M>VIX +1, backwardation -1",
            "vol": "GVZ>=25; VIX>=20; VIX backwardation; GEX<0 (lag+1)",
        },
        "note": "LOG-ONLY. Tham khảo, không tính điểm, không chặn lệnh.",
        "kill_switch_off_file": str(OFF),
        "sources": sources,
        "errors": errors,
    }
    rec = build_lines(rec)
    if stale:
        for k in ("info_line", "info_line_xau", "info_line_spx"):
            rec[k] = rec[k].replace("tham khảo, không tính điểm", "dữ liệu cũ · tham khảo, không tính điểm")
    return rec


def write_outputs(out: Path, rec: dict) -> None:
    latest = out / "latest.json"
    hist = out / "history.jsonl"
    tmp = out / "latest.json.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, indent=2)
    os.replace(tmp, latest)
    with open(hist, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    # easy-read lines for the '1' report
    (out / "FOR_REPORT_1.txt").write_text(rec.get("info_line") or "", encoding="utf-8")
    (out / "line_xau.txt").write_text(rec.get("info_line_xau") or "", encoding="utf-8")
    (out / "line_spx.txt").write_text(rec.get("info_line_spx") or "", encoding="utf-8")


def main() -> int:
    HERE.mkdir(parents=True, exist_ok=True)
    if STOP.exists():
        log("STOP file present, exit")
        print("STOP")
        return 0
    out = resolve_out()
    log("start out=%s" % out)
    try:
        rec = compute(out)
        write_outputs(out, rec)
        log(
            "ok as_of=%s gold=%s spx_w=%s flags=%s stale=%s"
            % (
                rec.get("as_of"),
                rec.get("gold_score"),
                rec.get("spx_weekly_score"),
                rec.get("vol_flags"),
                rec.get("stale"),
            )
        )
        print(json.dumps({k: rec[k] for k in ("as_of", "gold_score", "spx_weekly_score", "vol_flags", "info_line", "stale") if k in rec}, ensure_ascii=False))
        return 0
    except Exception:
        err = traceback.format_exc()[-600:]
        log("ERR " + err)
        print("ERR", err)
        return 1


if __name__ == "__main__":
    sys.exit(main())
