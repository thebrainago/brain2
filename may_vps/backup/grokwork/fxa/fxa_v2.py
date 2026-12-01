# -*- coding: utf-8 -*-
"""fxa_v2.py - SHADOW wall/flip v2 (21/11/2026 upgrade #2/#4). Called from fxa_levels.snapshot_symbol (inside try/except), pure CPU, no gateway calls.
Writes C:\\GrokWork\\fxa_levels_v2.json (separate file; live fxa_levels.json / scoring untouched) + raw dump E:\\GrokWork\\fxa_raw\\.
v2 rules: per-side walls (call wall = max call GEX, put wall = max |put GEX|), expiries with >=1 day left (0DTE reported separately),
DTE <= 45d, |K-F|/F <= 15%, OTM-side IV from true bid/ask only, IV in [lo,hi] + neighbour-median outlier fix, expiry time = real settlement time."""
import json, math, os, gzip, time, datetime as dt

OUT = r"C:\GrokWork\fxa_levels_v2.json"
RAW_DIR = r"C:\GrokWork\data\fxa_raw"
R_RATE = 0.04
CFG = {
    "GC": dict(mult=100, tick=0.1, close=(13, 30), iv=(0.08, 0.80), near=60.0),
    "ES": dict(mult=50, tick=0.25, close=(16, 0), iv=(0.05, 1.00), near=40.0),
    "NQ": dict(mult=20, tick=0.25, close=(16, 0), iv=(0.06, 1.20), near=160.0),
}
FAR_PCT, DTE_MAX, DTE_MIN_MAIN, SPREAD_MAX = 0.15, 45.0, 1.0, 0.60
_prev_vol = {}      # (name) -> {(k,typ,exp): v}

def _nth_sunday(y, m, n):
    d = dt.datetime(y, m, 1); d += dt.timedelta(days=(6 - d.weekday()) % 7); return d + dt.timedelta(weeks=n - 1)
def ny_off(u):
    y = u.year; s = _nth_sunday(y, 3, 2) + dt.timedelta(hours=7); e = _nth_sunday(y, 11, 1) + dt.timedelta(hours=6)
    return -4 if s <= u < e else -5
def exp_epoch(exp, hm):
    d = dt.date(int(exp[:4]), int(exp[4:6]), int(exp[6:8]))
    naive = dt.datetime(d.year, d.month, d.day, hm[0], hm[1])
    for off in (-4, -5):
        u = naive - dt.timedelta(hours=off)
        if ny_off(u) == off: return (u - dt.datetime(1970, 1, 1)).total_seconds()
    return (naive + dt.timedelta(hours=5) - dt.datetime(1970, 1, 1)).total_seconds()

def ncdf(x): return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))
def npdf(x): return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)
def b76(F, K, T, s, typ):
    srt = s * math.sqrt(T); d1 = (math.log(F / K) + 0.5 * s * s * T) / srt; d2 = d1 - srt; disc = math.exp(-R_RATE * T)
    return disc * (F * ncdf(d1) - K * ncdf(d2)) if typ == "C" else disc * (K * ncdf(-d2) - F * ncdf(-d1))
def ivol(F, K, T, mid, typ, lo, hi):
    if mid is None or mid <= 0 or T <= 0: return None
    disc = math.exp(-R_RATE * T); intr = max(0.0, disc * ((F - K) if typ == "C" else (K - F)))
    if mid < intr * 0.98: return None
    a, b = 0.01, 3.0
    for _ in range(50):
        m = 0.5 * (a + b); p = b76(F, K, T, m, typ)
        if abs(p - mid) < max(0.005, mid * 1e-4): a = b = m; break
        if p > mid: b = m
        else: a = m
    v = 0.5 * (a + b)
    return v if lo <= v <= hi else None
def gam(F, K, T, s):
    if T <= 0 or s <= 0 or F <= 0: return 0.0
    srt = s * math.sqrt(T); d1 = (math.log(F / K) + 0.5 * s * s * T) / srt
    return math.exp(-R_RATE * T) * npdf(d1) / (F * srt)

def fnum(x):
    try:
        if x in (None, "", 0, "0"): return None
        v = float(x); return v if v > 0 else None
    except Exception: return None

def build_items(all_rows, quoted):
    items = []; samples = []
    for o in all_rows:
        sym = str(o["symbol"]).upper(); rec = quoted.get(sym)
        if rec is None:
            for k, v in quoted.items():
                if k.endswith(sym) or sym in k: rec = v; break
        rec = rec or {}
        if rec and len(samples) < 4: samples.append(rec)
        try: oi = float(rec.get("oi") or 0)
        except Exception: oi = 0.0
        last = fnum(rec.get("l"))
        v = rec.get("v")
        try: v = float(v) if v not in (None, "") else None
        except Exception: v = None
        items.append(dict(k=o["k"], typ=o["typ"], exp=o["exp"], oi=oi, b=fnum(rec.get("b")), a=fnum(rec.get("a")), l=last, v=v,
                          has_rec=bool(rec)))
    return items, samples

def compute(name, F, items, now):
    cfg = CFG[name]; lo_iv, hi_iv = cfg["iv"]; mult = cfg["mult"]
    by_exp = {}
    for it in items: by_exp.setdefault(it["exp"], []).append(it)
    res = {"ok": True, "spot": F, "n_items": len(items), "n_oi": sum(1 for i in items if i["oi"]), "n_two_sided": 0, "n_stale_only": 0,
           "n_iv_ok": 0, "n_iv_rej": 0, "n_iv_fixed": 0, "expiries": []}
    inc = []; zero = []
    for exp, its in sorted(by_exp.items()):
        T_days = (exp_epoch(exp, cfg["close"]) - now) / 86400.0
        row = {"exp": exp, "T_days": round(T_days, 3), "n": len(its), "n_oi": sum(1 for i in its if i["oi"]),
               "oi_calls": sum(i["oi"] for i in its if i["typ"] == "C"), "oi_puts": sum(i["oi"] for i in its if i["typ"] == "P")}
        if T_days < 0.02: row["used"] = "expired"
        elif T_days < DTE_MIN_MAIN: row["used"] = "zero_dte_separate"; zero.append((exp, T_days, its))
        elif T_days > DTE_MAX: row["used"] = "beyond_45d"
        else: row["used"] = "main"; inc.append((exp, T_days, its))
        res["expiries"].append(row)

    def surf(T_days, its):
        T = max(T_days, 2.0 / 24.0) / 365.0
        byk = {}
        for i in its:
            if abs(i["k"] - F) / F > FAR_PCT: continue
            s = byk.setdefault(i["k"], {"k": i["k"], "coi": 0.0, "poi": 0.0, "C": None, "P": None})
            if i["typ"] == "C": s["coi"] += i["oi"]
            else: s["poi"] += i["oi"]
            bid, ask = i["b"], i["a"]
            if bid and ask and ask >= bid:
                mid = (bid + ask) / 2.0
                if (ask - bid) / mid <= SPREAD_MAX: s[i["typ"]] = mid; res["n_two_sided"] += 1
                else: res["n_iv_rej"] += 1
            elif i["l"]: res["n_stale_only"] += 1
        ivs = {}
        for k, s in byk.items():
            typ = "P" if k <= F else "C"; iv = None
            if s[typ]: iv = ivol(F, k, T, s[typ], typ, lo_iv, hi_iv)
            if iv is None:
                ot = "C" if typ == "P" else "P"
                if s[ot]: iv = ivol(F, k, T, s[ot], ot, lo_iv, hi_iv)
            if iv is not None: ivs[k] = iv
            elif s["C"] or s["P"]: res["n_iv_rej"] += 1
        ks = sorted(ivs)
        for idx, k in enumerate(ks):   # neighbour-median outlier fix
            nb = [ivs[x] for x in ks[max(0, idx - 3):idx] + ks[idx + 1:idx + 4]]
            if len(nb) >= 3:
                med = sorted(nb)[len(nb) // 2]
                if abs(ivs[k] - med) > 0.5 * med: ivs[k] = med; res["n_iv_fixed"] += 1
        res["n_iv_ok"] += len(ivs)
        return T, byk, ivs

    def gex_table(buckets):
        agg = {}; opts = []
        for T_days, its in buckets:
            T, byk, ivs = surf(T_days, its)
            for k, s in byk.items():
                iv = ivs.get(k)
                a = agg.setdefault(k, {"k": k, "call_oi": 0.0, "put_oi": 0.0, "call_gex": 0.0, "put_gex": 0.0})
                a["call_oi"] += s["coi"]; a["put_oi"] += s["poi"]
                if iv:
                    u = gam(F, k, T, iv) * mult * F * F * 0.01
                    a["call_gex"] += u * s["coi"]; a["put_gex"] -= u * s["poi"]
                    opts.append((k, iv, T, s["coi"], s["poi"]))
        return agg, opts

    def walls(agg):
        L = list(agg.values())
        cw = max((x for x in L if x["call_gex"] > 0), key=lambda x: x["call_gex"], default=None)
        pw = min((x for x in L if x["put_gex"] < 0), key=lambda x: x["put_gex"], default=None)
        cwa = max((x for x in L if x["k"] > F and x["call_gex"] > 0), key=lambda x: x["call_gex"], default=None)
        pwb = min((x for x in L if x["k"] < F and x["put_gex"] < 0), key=lambda x: x["put_gex"], default=None)
        r = lambda x, f: None if x is None else x[f]
        return {"call_wall": r(cw, "k"), "put_wall": r(pw, "k"), "call_wall_gex": None if cw is None else round(cw["call_gex"]),
                "put_wall_gex": None if pw is None else round(pw["put_gex"]),
                "call_wall_above": r(cwa, "k"), "put_wall_below": r(pwb, "k")}

    agg, opts = gex_table([(td, its) for _, td, its in inc])
    res.update(walls(agg))
    res["net_gex_at_spot"] = None
    def total(s):
        t = 0.0
        for k, iv, T, coi, poi in opts: t += gam(s, k, T, iv) * mult * s * s * 0.01 * (coi - poi)
        return t
    flip = None; note = None
    if opts:
        res["net_gex_at_spot"] = round(total(F))
        lo, hi = F * (1 - FAR_PCT), F * (1 + FAR_PCT); n = 120; step = (hi - lo) / n; xs = [lo + i * step for i in range(n + 1)]
        tv = [total(x) for x in xs]; cr = []
        for i in range(n):
            if tv[i] == 0 or tv[i] * tv[i + 1] < 0:
                w = abs(tv[i]) / (abs(tv[i]) + abs(tv[i + 1]) + 1e-12); cr.append(xs[i] + w * step)
        if cr: flip = round(min(cr, key=lambda x: abs(x - F)), 2)
        else: note = "no_zero_crossing_within_15pct (net GEX %s everywhere)" % ("negative" if tv[len(tv) // 2] < 0 else "positive")
    else: note = "no_valid_iv_options"
    res["gamma_flip"] = flip; res["flip_note"] = note
    res["regime"] = None if res["net_gex_at_spot"] is None else ("negative_gamma" if res["net_gex_at_spot"] < 0 else "positive_gamma")
    # 0DTE separate
    if zero:
        a0, _ = gex_table([(td, its) for _, td, its in zero]); w0 = walls(a0)
        res["zero_dte"] = {"exps": [e for e, _, _ in zero], "call_wall": w0["call_wall"], "put_wall": w0["put_wall"]}
    # OI clusters (main expiries only), near price
    near = cfg["near"]; cl = [x for x in agg.values() if abs(x["k"] - F) <= near and (x["call_oi"] + x["put_oi"]) > 0]
    cl.sort(key=lambda x: -(x["call_oi"] + x["put_oi"]))
    tot_near = sum(x["call_oi"] + x["put_oi"] for x in cl) or 1.0
    res["oi_clusters"] = [{"k": x["k"], "oi": int(x["call_oi"] + x["put_oi"]), "call_oi": int(x["call_oi"]), "put_oi": int(x["put_oi"]),
                           "share": round((x["call_oi"] + x["put_oi"]) / tot_near, 3)} for x in cl[:6]]
    # max pain (main expiries, within 15%)
    return res

def volume_block(name, items, F, near):
    """item 4: per-strike intraday option volume if the quote record carries it."""
    withv = [i for i in items if i["v"] is not None]
    blk = {"available": bool(withv), "n_with_v": len(withv), "n_items": len(items)}
    if not withv: return blk
    cur = {(i["k"], i["typ"], i["exp"]): i["v"] for i in withv}
    prev = _prev_vol.get(name); _prev_vol[name] = cur
    byk = {}
    for (k, typ, exp), v in cur.items():
        if abs(k - F) > near: continue
        a = byk.setdefault(k, {"k": k, "vol": 0.0, "dvol": 0.0}); a["vol"] += v
        if prev is not None and (k, typ, exp) in prev: a["dvol"] += max(0.0, v - prev[(k, typ, exp)])
    top = sorted(byk.values(), key=lambda x: -x["vol"])[:6]
    blk["top_day_volume"] = [{"k": x["k"], "vol": int(x["vol"])} for x in top]
    blk["top_delta_since_prev"] = [{"k": x["k"], "dvol": int(x["dvol"])} for x in sorted(byk.values(), key=lambda x: -x["dvol"])[:4] if x["dvol"] > 0] if prev is not None else None
    blk["total_v"] = int(sum(cur.values()))
    return blk

def _jload(p):
    try:
        with open(p, encoding="utf-8") as f: return json.load(f)
    except Exception: return None

def on_snapshot(name, spec, F, all_rows, quoted, v1=None):
    """Never raises. Writes shadow outputs."""
    t0 = time.time()
    try:
        if name not in CFG or not F: return
        now = time.time()
        items, samples = build_items(all_rows, quoted)
        res = compute(name, F, items, now)
        res["volume"] = volume_block(name, items, F, CFG[name]["near"])
        res["ts"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if v1:
            res["v1"] = {k: v1.get(k) for k in ("call_wall", "put_wall", "gamma_flip", "max_pain", "put_wall_gex", "call_wall_gex", "dte_window_days")}
        res["calc_s"] = round(time.time() - t0, 2)
        doc = _jload(OUT) or {"symbols": {}}
        doc.setdefault("symbols", {})[name] = res
        doc["updated_local"] = res["ts"]; doc["note"] = "SHADOW v2 - not used by scoring/alerts"
        tmp = OUT + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f: json.dump(doc, f, ensure_ascii=False, indent=1)
        os.replace(tmp, OUT)
        os.makedirs(RAW_DIR, exist_ok=True)
        raw = {"ts": res["ts"], "name": name, "F": F, "samples": samples, "items": [[i["exp"], i["k"], i["typ"], i["oi"], i["b"], i["a"], i["l"], i["v"]] for i in items]}
        with open(os.path.join(RAW_DIR, "%s_latest.json" % name), "w", encoding="utf-8") as f: json.dump(raw, f)
        with gzip.open(os.path.join(RAW_DIR, "%s_raw_%s.jsonl.gz" % (name, res["ts"][:10])), "ab") as f:
            f.write((json.dumps({"ts": res["ts"], "F": F, "items": raw["items"]}) + "\n").encode("utf-8"))
        h = {"ts": res["ts"], "name": name, "spot": F}
        for k in ("call_wall", "put_wall", "gamma_flip", "call_wall_above", "put_wall_below", "net_gex_at_spot", "regime", "flip_note"): h[k] = res.get(k)
        h["oi_clusters"] = res.get("oi_clusters"); h["v1"] = res.get("v1")
        hp = os.path.join(r"C:\GrokWork\data\fxa_levels_hist", "levels_v2.jsonl")
        os.makedirs(os.path.dirname(hp), exist_ok=True)
        with open(hp, "a", encoding="utf-8") as f: f.write(json.dumps(h, ensure_ascii=False) + "\n")
    except Exception as e:
        try:
            with open(r"C:\GrokWork\fxa\fxa_v2_err.log", "a", encoding="utf-8") as f: f.write("%s %s: %s\n" % (dt.datetime.now().isoformat(timespec="seconds"), name, repr(e)))
        except Exception: pass

if __name__ == "__main__":     # selftest with synthetic chain
    import random
    random.seed(1); F = 3570.0; now = time.time(); items = []
    exps = [(dt.datetime.utcnow() + dt.timedelta(days=d)).strftime("%Y%m%d") for d in (0, 3, 4, 30)]
    for exp in exps:
        for k in range(3400, 3750, 5):
            for typ in ("C", "P"):
                T = max(1, 3) / 365.0; iv = 0.22 + 0.0002 * abs(k - F); p = b76(F, k, 4 / 365.0, iv, typ)
                items.append(dict(k=float(k), typ=typ, exp=exp, oi=float(random.randint(0, 800) + (6000 if (k == 3600 and typ == "C") else 0) + (5000 if (k == 3550 and typ == "P") else 0)),
                                  b=max(0.1, p - 0.4), a=p + 0.4, l=p, v=None, has_rec=True))
    r = compute("GC", F, items, now)
    print(json.dumps({k: r[k] for k in ("call_wall", "put_wall", "call_wall_above", "put_wall_below", "gamma_flip", "flip_note", "net_gex_at_spot", "regime", "n_iv_ok", "n_iv_fixed", "oi_clusters", "zero_dte")}, indent=1))
