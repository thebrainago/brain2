# -*- coding: utf-8 -*-
"""Periodic FXAURUM options snapshot -> C:\\GrokWork\\fxa_levels.json (Max Pain + GEX)."""
from __future__ import annotations
import asyncio, json, math, os, re, sys, time
from datetime import datetime, timezone, date, timedelta
from pathlib import Path
from fxa_lib import now_iso, log as _log, set_below_normal, sierra_kicked, connect

OUT = Path(r"C:\GrokWork\fxa_levels.json")
OUT_E = Path(r"C:\GrokWork\data\fxa_levels.json")
HIST_DIR = Path(r"C:\GrokWork\data\fxa_levels_hist")
LOG = Path(r"C:\GrokWork\fxa\fxa_levels.log")
STOP = Path(r"C:\GrokWork\fxa\STOP_LEVELS")
EC_RE = re.compile(r"^EC", re.I)
try:   # XSD-3 24/11: hop dong GC dang hoat dong (C:\GrokWork\roll\gc_active.json); loi -> GCZ6 nhu cu
    import sys as _sys_ga; _sys_ga.path.insert(0, r"C:\GrokWork\roll"); import gc_active as _GA
except Exception:
    _GA = None
SPECS = {
    "GC": {"exch": "COMEX", "fut": (_GA.symbol() if _GA else "GCZ6"), "mult": 100, "tick": 0.1, "band": 150, "max_exp": 8, "dte_win": 7, "opt_auto": True},   # fut = front (Sierra); options underlying auto-roll 24/11
    "ES": {"exch": "CME", "fut": "ESZ6", "mult": 50, "tick": 0.25, "band": 250, "max_exp": 10, "dte_win": 3},
    "NQ": {"exch": "CME", "fut": "NQZ6", "mult": 20, "tick": 0.25, "band": 600, "max_exp": 10, "dte_win": 3},
}
import random as _rnd
if not os.path.exists(r"C:\GrokWork\fxa\ENABLE_NQ"): SPECS.pop("NQ", None)   # 07/12 giam tai Rithmic: US100 ngoai tam; tao file ENABLE_NQ de bat lai
R_RATE = 0.04
CYCLE_SEC = 900   # 07/12: 600 -> 900 (giam tai Rithmic)
CHAIN_WAIT = 7
T_FLOOR_DAYS = 2.0 / 24.0  # ~2h so 0DTE gamma is large but finite

def log(m): _log(LOG, m)

def norm_cdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

def norm_pdf(x):
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)

def black76(F, K, T, sig, typ):
    if T <= 0 or sig <= 0 or F <= 0 or K <= 0:
        return None
    srt = sig * math.sqrt(T)
    d1 = (math.log(F / K) + 0.5 * sig * sig * T) / srt
    d2 = d1 - srt
    disc = math.exp(-R_RATE * T)
    if typ == "C":
        return disc * (F * norm_cdf(d1) - K * norm_cdf(d2))
    return disc * (K * norm_cdf(-d2) - F * norm_cdf(-d1))

def implied_vol(F, K, T, mid, typ, lo=0.02, hi=3.0):
    if mid is None or mid <= 0 or T <= 0 or F <= 0 or K <= 0:
        return None
    disc = math.exp(-R_RATE * T)
    floor = max(0.0, disc * ((F - K) if typ == "C" else (K - F)))
    if mid < floor * 0.5:
        return None
    a, b = lo, hi
    for _ in range(40):
        m = 0.5 * (a + b)
        p = black76(F, K, T, m, typ)
        if p is None:
            return None
        if abs(p - mid) < max(0.01, mid * 1e-4):
            return max(lo, min(hi, m))
        if p > mid:
            b = m
        else:
            a = m
    return max(lo, min(hi, 0.5 * (a + b)))

def black76_gamma(F, K, T, sig):
    if T <= 0 or sig <= 0 or F <= 0:
        return 0.0
    srt = sig * math.sqrt(T)
    d1 = (math.log(F / K) + 0.5 * sig * sig * T) / srt
    disc = math.exp(-R_RATE * T)
    return disc * norm_pdf(d1) / (F * srt)

def ymd(s):
    s = str(s).replace("-", "")
    return date(int(s[:4]), int(s[4:6]), int(s[6:8]))

def days_to_exp(exp, now=None):
    d = ymd(exp)
    now = now or datetime.now()
    close = datetime(d.year, d.month, d.day, 16, 0)
    return max((close - now).total_seconds() / 86400.0, T_FLOOR_DAYS)

def mid_of(rec):
    if not rec:
        return None
    bid, ask, last = rec.get("b"), rec.get("a"), rec.get("l")
    try:
        bid = float(bid) if bid not in (None, "", 0, "0") else None
        ask = float(ask) if ask not in (None, "", 0, "0") else None
        last = float(last) if last not in (None, "") else None
    except Exception:
        return None
    if bid and ask and ask >= bid:
        return (bid + ask) / 2.0
    return last

def oi_of(rec):
    if not rec:
        return 0.0
    try:
        return float(rec.get("oi") or 0)
    except Exception:
        return 0.0

async def ibu(g, exch, under, expiration=""):
    resp = await g.rpc("instrumentByUnderlying", {
        "exchange": exch, "underlying": under, "expiration": expiration or "",
    }, timeout=40)
    return resp or {}

def parse_expiries(resp, max_n, today=None):
    today = today or datetime.now().date()
    result = (resp or {}).get("result") or {}
    dates = result.get("expirations") or []
    out = []
    for s in dates:
        s = str(s).replace("-", "")
        if len(s) != 8 or not s.isdigit():
            continue
        try:
            d = ymd(s)
        except Exception:
            continue
        if d < today - timedelta(days=0):
            continue
        out.append(s)
    return sorted(set(out))[:max_n]

def parse_rows(resp):
    result = (resp or {}).get("result") or {}
    rows = result.get("rows") or []
    products = result.get("products") or []
    out = []
    n_ec = 0
    for r in rows:
        if isinstance(r, dict):
            sym = r.get("symbol") or r.get("s")
            k = r.get("strike") or r.get("k")
            typ = str(r.get("right") or r.get("type") or "").upper()[:1]
            exp = str(r.get("expiration") or "")
            prod = str(r.get("productCode") or r.get("product") or "")
            pv = r.get("pointValue")
            exch = r.get("tradingExchange") or ""
        elif isinstance(r, (list, tuple)) and len(r) >= 5:
            sym, k, typ, exp, prod = r[0], r[1], r[2], r[3], r[4]
            pv = r[5] if len(r) > 5 else None
            exch = r[9] if len(r) > 9 else ""
        else:
            continue
        typ = str(typ).upper()[:1]
        if typ not in ("C", "P"):
            continue
        try:
            k = float(k)
        except Exception:
            continue
        prod = str(prod or "")
        if EC_RE.search(prod) or EC_RE.search(str(sym or "")):
            n_ec += 1
            continue
        out.append({
            "symbol": str(sym), "k": k, "typ": typ, "exp": str(exp).replace("-", ""),
            "product": prod, "pointValue": pv, "exch": exch,
        })
    return out, n_ec, products

async def fut_px(g, exch, sym):
    stream = "%s.%s@bookTicker" % (exch, sym)
    await g.rpc("SUBSCRIBE", [stream], timeout=10)
    await g.drain(3)
    last = None
    key = stream.lower()
    for rec in reversed(g.streams.get(key, []) or []):
        if not rec:
            continue
        last = mid_of(rec) or rec.get("l")
        if last:
            try:
                last = float(last)
                break
            except Exception:
                last = None
    await g.rpc("UNSUBSCRIBE", [stream], timeout=8)
    g.streams.pop(key, None)
    return last

def max_pain(strikes):
    if not strikes:
        return None, None
    ks = sorted({s["k"] for s in strikes})
    best_k, best_v = None, None
    for settle in ks:
        pain = 0.0
        for s in strikes:
            k = s["k"]
            if settle > k:
                pain += (settle - k) * s.get("call_oi", 0)
            elif settle < k:
                pain += (k - settle) * s.get("put_oi", 0)
        if best_v is None or pain < best_v:
            best_v, best_k = pain, settle
    return best_k, best_v

def compute_surface(F, items, T, mult):
    """items: {k, typ, mid, oi} for one expiry. OTM-side IV, net-GEX walls."""
    by_k = {}
    for o in items:
        slot = by_k.setdefault(o["k"], {"k": o["k"], "call_oi": 0.0, "put_oi": 0.0,
                                        "call_mid": None, "put_mid": None, "call_iv": None, "put_iv": None})
        if o["typ"] == "C":
            slot["call_oi"] += o.get("oi") or 0
            slot["call_mid"] = o.get("mid")
        else:
            slot["put_oi"] += o.get("oi") or 0
            slot["put_mid"] = o.get("mid")
        if o.get("mid"):
            iv = implied_vol(F, o["k"], T, o["mid"], o["typ"])
            if iv:
                if o["typ"] == "C":
                    slot["call_iv"] = iv
                else:
                    slot["put_iv"] = iv
    levels = []
    n_iv = 0
    for k, s in by_k.items():
        # OTM-side IV: put when K<=spot, call when K>spot
        iv = s["put_iv"] if k <= F else s["call_iv"]
        if iv is None:
            iv = s["call_iv"] or s["put_iv"]
        call_gex = put_gex = 0.0
        if iv:
            g = black76_gamma(F, k, T, iv)
            dollar = g * mult * F * F * 0.01
            call_gex = dollar * s["call_oi"]
            put_gex = -dollar * s["put_oi"]
            n_iv += 1
        s["iv"] = round(iv, 4) if iv else None
        s["call_gex"] = call_gex
        s["put_gex"] = put_gex
        s["net_gex"] = call_gex + put_gex
        levels.append(s)
    levels.sort(key=lambda x: x["k"])
    pos = [x for x in levels if x["net_gex"] > 0]
    neg = [x for x in levels if x["net_gex"] < 0]
    call_wall = max(pos, key=lambda x: x["net_gex"]) if pos else None
    put_wall = min(neg, key=lambda x: x["net_gex"]) if neg else None
    return {
        "n_strikes": len(levels),
        "n_iv": n_iv,
        "call_wall": None if not call_wall else call_wall["k"],
        "put_wall": None if not put_wall else put_wall["k"],
        "call_wall_gex": None if not call_wall else call_wall["net_gex"],
        "put_wall_gex": None if not put_wall else put_wall["net_gex"],
        "levels": levels,
    }

def gamma_flip(F, expiry_bundles, spec):
    """expiry_bundles: list of (T, items, mult). Find spot where total net GEX = 0."""
    opts = []
    for T, items, mult in expiry_bundles:
        # need OTM IV at current F as a first pass; re-solve per grid point is expensive,
        # use IV vs current F (standard)
        by_k = {}
        for o in items:
            slot = by_k.setdefault(o["k"], {"C": None, "P": None, "coi": 0.0, "poi": 0.0})
            if o["typ"] == "C":
                slot["C"] = o.get("mid"); slot["coi"] += o.get("oi") or 0
            else:
                slot["P"] = o.get("mid"); slot["poi"] += o.get("oi") or 0
        for k, s in by_k.items():
            typ = "P" if k <= F else "C"
            mid = s[typ] or s["C"] or s["P"]
            iv = implied_vol(F, k, T, mid, typ if s[typ] else ("C" if s["C"] else "P")) if mid else None
            if not iv:
                continue
            opts.append((k, iv, T, s["coi"], s["poi"], mult))
    if not opts or not F:
        return None
    lo, hi = F * 0.92, F * 1.08
    step = max(spec["tick"], (hi - lo) / 80.0)
    prev_tot = prev_s = None
    s = lo
    while s <= hi:
        tot = 0.0
        for k, iv, T, coi, poi, mult in opts:
            g = black76_gamma(s, k, T, iv)
            dollar = g * mult * s * s * 0.01
            tot += dollar * coi - dollar * poi
        if prev_tot is not None and prev_tot * tot <= 0 and (prev_tot != 0 or tot != 0):
            if tot == prev_tot:
                return round(s, 4)
            w = abs(prev_tot) / (abs(prev_tot) + abs(tot) + 1e-12)
            return round(prev_s + w * (s - prev_s), 4)
        prev_tot, prev_s = tot, s
        s += step
    return None

def slim_level(s):
    return {
        "k": s["k"], "call_oi": s["call_oi"], "put_oi": s["put_oi"],
        "net_gex": None if s["net_gex"] == 0 and not s["iv"] else round(s["net_gex"], 2),
        "iv": s["iv"],
    }

async def snapshot_symbol(g, name, spec, fut_last, was_live):
    out = {"symbol": name, "front": spec["fut"], "ok": False, "notes": []}
    raw = await ibu(g, spec["exch"], spec["fut"], "")
    if raw.get("error"):
        out["notes"].append("ibu_err:" + str(raw.get("error"))[:160])
    exps = parse_expiries(raw, spec["max_exp"])
    out["expiries_available"] = exps
    if not exps:
        # fallback optionChain current + next month
        today = datetime.now().date()
        for ym in (today.strftime("%Y%m"), (today.replace(day=1) + timedelta(days=32)).strftime("%Y%m")[:6]):
            resp = await g.rpc("optionChain", {"exchange": spec["exch"], "product": name, "expiration": ym}, timeout=20)
            more = parse_expiries(resp, spec["max_exp"], today)
            for e in more:
                if e not in exps:
                    exps.append(e)
        out["expiries_available"] = exps
        out["notes"].append("used_optionChain_fallback")
    if not exps:
        out["notes"].append("no_future_expiries")
        return out, was_live
    F = fut_last
    if not F:
        out["notes"].append("no_fut_px")
        return out, was_live
    out["spot"] = F

    all_rows = []
    used = []
    for exp in exps:
        rawc = await ibu(g, spec["exch"], spec["fut"], exp)
        rows, n_ec, products = parse_rows(rawc)
        kept = [r for r in rows if abs(r["k"] - F) <= spec["band"]]
        used.append({"exp": exp, "n_raw": len(rows) + n_ec, "n_ec": n_ec, "n_std": len(rows),
                     "n_kept": len(kept), "products": products})
        for r in kept:
            r["exp"] = exp
        all_rows.extend(kept)
        await asyncio.sleep(0.15)
    out["chains"] = used
    if not all_rows:
        out["notes"].append("no_standard_options_in_band")
        return out, was_live

    # chainSub per expiry then brief @bookTicker on the band
    quoted = {}
    by_exp_syms = {}
    for r in all_rows:
        by_exp_syms.setdefault(r["exp"], []).append(r)
    for exp, items in by_exp_syms.items():
        syms = [o["symbol"] for o in items]
        try:
            await g.rpc("chainSub", {
                "exchange": spec["exch"], "underlying": spec["fut"],
                "expiration": exp, "symbols": syms,
            }, timeout=20)
        except Exception as e:
            out["notes"].append("chainSub_%s:%s" % (exp, e))
        streams = []
        for o in items:
            ex = o.get("exch") or spec["exch"]
            streams.append("%s.%s@bookTicker" % (ex, o["symbol"]))
        for i in range(0, len(streams), 80):
            batch = streams[i:i + 80]
            await g.rpc("SUBSCRIBE", batch, timeout=20)
            await g.drain(CHAIN_WAIT)
            for key, msgs in list(g.streams.items()):
                if "bookticker" not in key.lower():
                    continue
                for rec in msgs:
                    if not rec:
                        continue
                    sym = str(rec.get("s") or key.split("@")[0].split(".", 1)[-1]).upper()
                    quoted[sym] = rec
            await g.rpc("UNSUBSCRIBE", batch, timeout=15)
            g.streams.clear()
            kick, reason, snap, live_now = sierra_kicked(was_live)
            was_live = was_live or live_now
            if kick:
                out["notes"].append("sierra_kick_" + reason)
                out["aborted"] = True
                try:
                    await g.rpc("chainUnsub", {"exchange": spec["exch"], "underlying": spec["fut"], "expiration": exp}, timeout=10)
                except Exception:
                    pass
                return out, was_live
        try:
            await g.rpc("chainUnsub", {
                "exchange": spec["exch"], "underlying": spec["fut"], "expiration": exp,
            }, timeout=10)
        except Exception:
            pass

    n_mid = n_oi = 0
    by_exp = {}
    for o in all_rows:
        rec = quoted.get(str(o["symbol"]).upper())
        if rec is None:
            # stream s may be exact "ESZ6 C5650"
            for k, v in quoted.items():
                if k.endswith(str(o["symbol"]).upper()) or str(o["symbol"]).upper() in k:
                    rec = v
                    break
        oi = oi_of(rec)
        mid = mid_of(rec)
        if oi:
            n_oi += 1
        if mid:
            n_mid += 1
        by_exp.setdefault(o["exp"], []).append({
            "k": o["k"], "typ": o["typ"], "oi": oi, "mid": mid, "symbol": o["symbol"],
            "v": (rec or {}).get("v"), "nv": (rec or {}).get("nv"),
        })
    out["n_options"] = len(all_rows)
    out["n_quoted"] = len(quoted)
    out["n_mid"] = n_mid
    out["n_oi"] = n_oi

    dte_win = spec["dte_win"]
    window_items = []  # for primary GEX (near DTE)
    all_by_k = {}
    per = []
    bundles = []
    for exp, items in sorted(by_exp.items(), key=lambda x: x[0]):
        Tdays = days_to_exp(exp)
        T = Tdays / 365.0
        agg = {}
        for it in items:
            a = agg.setdefault(it["k"], {"k": it["k"], "call_oi": 0.0, "put_oi": 0.0})
            b = all_by_k.setdefault(it["k"], {"k": it["k"], "call_oi": 0.0, "put_oi": 0.0})
            if it["typ"] == "C":
                a["call_oi"] += it["oi"] or 0
                b["call_oi"] += it["oi"] or 0
            else:
                a["put_oi"] += it["oi"] or 0
                b["put_oi"] += it["oi"] or 0
        mp = max_pain(list(agg.values()))
        surf = compute_surface(F, items, T, spec["mult"])
        if Tdays <= dte_win + 0.05:
            window_items.extend(items)
            bundles.append((T, items, spec["mult"]))
        per.append({
            "exp": exp,
            "T_days": round(Tdays, 3),
            "n": len(items),
            "n_oi": sum(1 for it in items if it["oi"]),
            "n_mid": sum(1 for it in items if it["mid"]),
            "max_pain": mp[0],
            "gex": {k: surf.get(k) for k in ("n_iv", "n_strikes", "call_wall", "put_wall",
                                              "call_wall_gex", "put_wall_gex")},
            "top": [slim_level(x) for x in sorted(surf["levels"], key=lambda z: abs(z["net_gex"]), reverse=True)[:8]],
        })
    if not bundles and per:
        # no expiry inside DTE window — use nearest
        nearest = sorted(by_exp.items(), key=lambda x: x[0])[0]
        T = days_to_exp(nearest[0]) / 365.0
        window_items = nearest[1]
        bundles.append((T, window_items, spec["mult"]))
        out["notes"].append("dte_fallback_nearest")

    # aggregate GEX across the DTE window
    # Recompute net GEX(K) summed across window expiries
    acc = {}
    for T, items, mult in bundles:
        surf = compute_surface(F, items, T, mult)
        for lv in surf["levels"]:
            a = acc.setdefault(lv["k"], {"k": lv["k"], "call_oi": 0, "put_oi": 0, "net_gex": 0.0, "iv": lv["iv"]})
            a["call_oi"] += lv["call_oi"]
            a["put_oi"] += lv["put_oi"]
            a["net_gex"] += lv["net_gex"]
    acc_list = list(acc.values())
    pos = [x for x in acc_list if x["net_gex"] > 0]
    neg = [x for x in acc_list if x["net_gex"] < 0]
    cw = max(pos, key=lambda x: x["net_gex"]) if pos else None
    pw = min(neg, key=lambda x: x["net_gex"]) if neg else None
    flip = gamma_flip(F, bundles, spec)
    mp_all = max_pain(list(all_by_k.values()))
    # max pain on the window too
    win_k = {}
    for it in window_items:
        a = win_k.setdefault(it["k"], {"k": it["k"], "call_oi": 0.0, "put_oi": 0.0})
        if it["typ"] == "C":
            a["call_oi"] += it["oi"] or 0
        else:
            a["put_oi"] += it["oi"] or 0
    mp_win = max_pain(list(win_k.values()))
    gex_ok = any(p.get("gex", {}).get("n_iv") for p in per)
    out.update({
        "ok": True,
        "gex_available": bool(gex_ok),
        "dte_window_days": dte_win,
        "max_pain": mp_win[0] or mp_all[0],
        "max_pain_all_oi": mp_all[0],
        "call_wall": None if not cw else cw["k"],
        "put_wall": None if not pw else pw["k"],
        "gamma_flip": flip,
        "call_wall_gex": None if not cw else round(cw["net_gex"], 2),
        "put_wall_gex": None if not pw else round(pw["net_gex"], 2),
        "top": [slim_level(x) for x in sorted(acc_list, key=lambda z: abs(z["net_gex"]), reverse=True)[:12]],
        "expiries": per,
    })
    if not gex_ok:
        out["notes"].append("max_pain_only_no_iv_mids" if n_oi else "no_oi_no_mids")
    elif n_oi == 0:
        out["notes"].append("gex_from_mids_but_oi_zero")
    try:   # 21/11/2026 SHADOW v2 (separate file; never raises, never changes out)
        import fxa_v2
        fxa_v2.on_snapshot(name, spec, F, all_rows, quoted, dict(out))
    except Exception as _e:
        log("v2_hook_err %s" % _e)
    return out, was_live


# ---- 24/11/2026 GC options auto-roll (user duyet 09:59): options lay theo hop dong co so co ky han > hom nay.
# Muc options duoc quy ve "front terms" (gia Sierra/front) = strike - spread (spread = gia fut options - gia front),
# de moi noi doc fxa_levels(.json/_v2.json) van so sanh dung voi gia GC front. Truong raw: opt_underlying, opt_fut_px, spread_opt_minus_front.
MONTH_CODES = "FGHJKMNQUVXZ"; GC_OPT_MONTHS = "GJMQVZ"

def _next_months(fut, n=4, allowed=GC_OPT_MONTHS):
    root, mc, yd = fut[:-2], fut[-2], int(fut[-1])
    y = 2020 + yd; m = MONTH_CODES.index(mc) + 1; out = []
    while len(out) < n:
        c = MONTH_CODES[m - 1]
        if c in allowed: out.append("%s%s%d" % (root, c, y % 10))
        m += 1
        if m > 12: m = 1; y += 1
    return out

async def pick_opt_under(g, spec):
    today = datetime.now().date()
    for u in _next_months(spec["fut"], 4):
        raw = await ibu(g, spec["exch"], u, "")
        exps = parse_expiries(raw, 99)
        after = [e for e in exps if ymd(e) > today]
        log("opt_under_check %s exps=%d after_today=%d" % (u, len(exps), len(after)))
        if after: return u
    return spec["fut"]

def _sh(x, s):
    return None if x is None else round(float(x) - s, 2)

def shift_v1(rec, s):
    for k in ("spot", "max_pain", "max_pain_all_oi", "call_wall", "put_wall", "gamma_flip"):
        if rec.get(k) is not None: rec[k] = _sh(rec[k], s)
    for t in rec.get("top") or []: t["k"] = _sh(t.get("k"), s)
    for e in rec.get("expiries") or []:
        e["max_pain"] = _sh(e.get("max_pain"), s)
        gx = e.get("gex") or {}
        for k in ("call_wall", "put_wall"):
            if gx.get(k) is not None: gx[k] = _sh(gx[k], s)
        for t in e.get("top") or []: t["k"] = _sh(t.get("k"), s)

def shift_v2_file(name, s, meta):
    import fxa_v2
    with open(fxa_v2.OUT, encoding="utf-8") as f: doc = json.load(f)
    g = (doc.get("symbols") or {}).get(name)
    if not g or g.get("levels_terms") == "front": return False   # hook khong ghi moi -> khong dich 2 lan
    for k in ("spot", "call_wall", "put_wall", "call_wall_above", "put_wall_below", "gamma_flip", "max_pain"):
        if g.get(k) is not None: g[k] = _sh(g[k], s)
    zd = g.get("zero_dte") or {}
    for k in ("call_wall", "put_wall"):
        if zd.get(k) is not None: zd[k] = _sh(zd[k], s)
    for c in g.get("oi_clusters") or []: c["k"] = _sh(c.get("k"), s)
    vol = g.get("volume") or {}
    for key in ("top_day_volume", "top_delta_since_prev"):
        for x in vol.get(key) or []:
            if isinstance(x, dict) and x.get("k") is not None: x["k"] = _sh(x["k"], s)
    v1 = g.get("v1") or {}
    for k in ("call_wall", "put_wall", "gamma_flip", "max_pain"):
        if v1.get(k) is not None: v1[k] = _sh(v1[k], s)
    g.update(meta)
    tmp = fxa_v2.OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(doc, f, ensure_ascii=False, indent=1)
    os.replace(tmp, fxa_v2.OUT)
    return True

async def snapshot_rolled(g, name, spec, front_px, was_live):
    under = await pick_opt_under(g, spec)
    if under == spec["fut"]:
        rec, wl = await snapshot_symbol(g, name, spec, front_px, was_live)
        rec["opt_underlying"] = under; rec["levels_terms"] = "front"; rec["spread_opt_minus_front"] = 0.0; rec["front_spot"] = front_px   # XSD-8: cung hop dong -> spread 0
        return rec, wl
    opx = await fut_px(g, spec["exch"], under)
    if not opx or not front_px:
        log("opt_roll %s no_px opx=%s front=%s" % (under, opx, front_px))
        return {"symbol": name, "front": spec["fut"], "ok": False, "notes": ["no_px_for_spread_" + under], "opt_underlying": under}, was_live
    s = float(opx) - float(front_px)
    sp = dict(spec); sp["fut"] = under
    rec, wl = await snapshot_symbol(g, name, sp, opx, was_live)
    shift_v1(rec, s)
    meta = {"opt_underlying": under, "opt_fut_px": round(float(opx), 2), "front": spec["fut"], "front_spot": front_px,
            "spread_opt_minus_front": round(s, 2), "levels_terms": "front"}
    rec.update(meta)
    try: v2ok = shift_v2_file(name, s, meta)
    except Exception as e: v2ok = "err %s" % e
    log("opt_roll %s under=%s opx=%.2f front=%.2f spread=%.2f v2_shift=%s" % (name, under, opx, front_px, s, v2ok))
    return rec, wl

async def cycle():
    ws = g = None
    report = {"updated_local": now_iso(), "source": "FXAURUM Rithmic API",
              "mode": "snapshot_10min", "weight": "OI", "symbols": {}}
    kicked = False
    try:
        ws, g = await connect()
        report["login"] = g.logged_in
        if g.logged_in is not True:
            report["error"] = "not_logged_in"
            return report, True
        kick, reason, snap, live = sierra_kicked(False)
        report["sierra"] = {"status": snap.get("status"), "data_age_sec": snap.get("data_age_sec"),
                            "last_price": snap.get("last_price")}
        was_live = live
        spots = {}
        for name, spec in SPECS.items():
            spots[name] = await fut_px(g, spec["exch"], spec["fut"])
        report["spots"] = spots
        log("spots %s login=%s" % (spots, g.logged_in))
        for name, spec in SPECS.items():
            if STOP.exists():
                report["stopped"] = True
                break
            kick, reason, snap, live_now = sierra_kicked(was_live)
            was_live = was_live or live_now
            if kick:
                report["aborted"] = "sierra_kick_" + reason
                kicked = True
                break
            try:
                log("snapshot_start %s" % name)
                if spec.get("opt_auto"): rec, was_live = await snapshot_rolled(g, name, spec, spots.get(name), was_live)
                else: rec, was_live = await snapshot_symbol(g, name, spec, spots.get(name), was_live)
                log("snapshot_done %s ok=%s notes=%s" % (name, rec.get("ok"), rec.get("notes")))
                report["symbols"][name] = rec
                if rec.get("aborted"):
                    report["aborted"] = "sierra_kick"
                    kicked = True
                    break
            except Exception as e:
                report["symbols"][name] = {"ok": False, "error": "%s: %s" % (type(e).__name__, e)}
                log("%s error %s" % (name, e))
        return report, kicked
    finally:
        if ws is not None:
            try:
                await ws.close()
            except Exception:
                pass


def append_hist(report):
    try:
        HIST_DIR.mkdir(parents=True, exist_ok=True)
        stamp = (report.get("updated_local") or now_iso()).replace(":", "").replace("-", "").replace("T", "_")[:15]
        # compact one-line record for wall-reaction tests
        row = {"ts": report.get("updated_local"), "spots": report.get("spots"), "login": report.get("login")}
        syms = {}
        for n, s in (report.get("symbols") or {}).items():
            zerodte = None
            for e in s.get("expiries") or []:
                if e.get("T_days") is not None and float(e["T_days"]) < 1:
                    zerodte = {k: e.get(k) for k in ("exp", "T_days", "max_pain")}
                    zerodte.update((e.get("gex") or {}))
                    break
            syms[n] = {
                "ok": s.get("ok"), "spot": s.get("spot"),
                "max_pain": s.get("max_pain"), "call_wall": s.get("call_wall"),
                "put_wall": s.get("put_wall"), "gamma_flip": s.get("gamma_flip"),
                "call_wall_gex": s.get("call_wall_gex"), "put_wall_gex": s.get("put_wall_gex"),
                "gex_available": s.get("gex_available"), "primary_exp": s.get("primary_exp"),
                "dte0": zerodte,
            }
        row["symbols"] = syms
        with (HIST_DIR / "levels.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        snap = HIST_DIR / ("%s.json" % stamp)
        # keep full snapshot only as compact key fields already in jsonl; skip bulky full copy
        # (full C:\GrokWork\fxa_levels.json remains the latest)
        _ = snap
    except Exception as e:
        log("hist_append_fail %s" % e)


def _fmt_gex(x):
    try:
        x = float(x)
    except Exception:
        return ""
    ax = abs(x)
    if ax >= 1e9:
        return "%+.2fB" % (x / 1e9)
    if ax >= 1e6:
        return "%+.2fM" % (x / 1e6)
    if ax >= 1e3:
        return "%+.2fK" % (x / 1e3)
    return "%+.0f" % x

def write_walls_txt(report):
    """Refresh C:\\GrokWork\\walls.txt from the live GC fxa_levels snapshot (VPS).
    walls.txt on the home PC is a manual OTL/FlashAlpha "1" file and was stale since 20/11;
    the engine also falls back to fxa_levels.json when walls are older than 36h. Writing
    this file lets wall_near / scoring use current GEX walls. Source field has no commas.
    """
    gc = ((report or {}).get("symbols") or {}).get("GC") or {}
    if not gc.get("ok") or not gc.get("gex_available"):
        log("walls_txt skip gc ok=%s gex=%s" % (gc.get("ok"), gc.get("gex_available")))
        return
    ts = (report.get("updated_local") or now_iso()).replace("T", " ")
    if len(ts) > 19:
        ts = ts[:19]
    spot = gc.get("spot") or gc.get("front_spot")
    net = None
    try:
        if gc.get("call_wall_gex") is not None and gc.get("put_wall_gex") is not None:
            net = float(gc["call_wall_gex"]) + float(gc["put_wall_gex"])
    except Exception:
        net = None
    net_s = ("NetGEX %s FXA wall-gex" % _fmt_gex(net)) if net is not None else "NetGEX n/a"
    hdr = "# FXA Data %s UTC+7 | GC %s | %s | source FXAURUM | gia GC" % (
        ts, ("%.2f" % float(spot)) if spot is not None else "n/a", net_s
    )
    rows = [hdr]
    def add(typ, price, strength, src):
        if price is None:
            return
        src = str(src).replace(",", " ")
        rows.append("%s,%s,%s,%s" % (typ, price, strength, src))
    add("CALLWALL", gc.get("call_wall"), "medium", "FXA call GEX %s" % _fmt_gex(gc.get("call_wall_gex")))
    add("PUTWALL", gc.get("put_wall"), "medium", "FXA put GEX %s" % _fmt_gex(gc.get("put_wall_gex")))
    add("MAXPAIN", gc.get("max_pain"), "medium", "FXA max pain")
    add("GAMMAFLIP", None if gc.get("gamma_flip") is None else round(float(gc["gamma_flip"]), 2), "medium", "FXA gamma flip")
    text = "\n".join(rows) + "\n"
    dest = Path(r"C:\GrokWork\walls.txt")
    hist_dir = Path(r"C:\GrokWork\walls_history")
    try:
        hist_dir.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(".tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, dest)
        stamp = ts.replace(":", "").replace("-", "").replace(" ", "_")[:13]
        snap = hist_dir / ("walls_%s.txt" % stamp)
        if not snap.exists():
            snap.write_text(text, encoding="utf-8")
        log("walls_txt wrote cw=%s pw=%s mp=%s flip=%s net=%s" % (
            gc.get("call_wall"), gc.get("put_wall"), gc.get("max_pain"), gc.get("gamma_flip"), net_s
        ))
    except Exception as e:
        log("walls_txt_fail %s" % e)

def write_report(report):
    text = json.dumps(report, ensure_ascii=False, indent=2, default=str)
    for path in (OUT, OUT_E):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(text, encoding="utf-8")
            os.replace(tmp, path)
        except Exception as e:
            log("write_fail %s %s" % (path, e))
    append_hist(report)
    write_walls_txt(report)

async def main():
    set_below_normal()
    LOG.parent.mkdir(parents=True, exist_ok=True)
    log("START fxa_levels pid=%s cycle=%ss" % (os.getpid(), CYCLE_SEC))
    once = "--once" in sys.argv
    while True:
        t0 = time.time()
        if STOP.exists():
            log("STOP")
            return 0
        try:
            report, kicked = await cycle()
            write_report(report)
            bits = []
            for n, s in (report.get("symbols") or {}).items():
                bits.append("%s ok=%s oi=%s mid=%s mp=%s cw=%s pw=%s flip=%s notes=%s" % (
                    n, s.get("ok"), s.get("n_oi"), s.get("n_mid"), s.get("max_pain"),
                    s.get("call_wall"), s.get("put_wall"), s.get("gamma_flip"),
                    ",".join(s.get("notes") or [])
                ))
            log("wrote " + " | ".join(bits) + " aborted=%s" % report.get("aborted"))
            if kicked:
                log("SIERRA_KICKED exit 0")
                return 0
        except Exception as e:
            log("cycle_err %s: %s" % (type(e).__name__, e))
        if once:
            break
        await asyncio.sleep(max(30, CYCLE_SEC - (time.time() - t0)) + _rnd.uniform(0, 60))
    return 0

if __name__ == "__main__":
    sys.exit(asyncio.run(main()) or 0)
