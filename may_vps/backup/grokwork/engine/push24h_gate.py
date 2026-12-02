# push24h_gate.py - 20/11/2026 (UTC+7). Exception to the 14:00-20:00 push window for the GC live engine.
# A signal with score>=4 whose direction matches a wall break is pushed 24h:
#   short: last closed M5 close AND current price below a "support" level (put wall / -GEX wall / zones BREAK_LO) in a NEGATIVE-gamma regime
#   long : last closed M5 close AND current price above a "resistance" level (call wall / zones BREAK_HI)
# Fail-closed: any error / stale or missing data -> (False, reason) -> normal window rules apply.
# Rollback: set "push24h_enabled": false in engine_config.json (+ restart engine) or restore the backup in C:\GrokWork\backup_*_pre_push24h.
import os, re, json, datetime as dt

ZONES = r"C:\GrokWork\zones.json"
FXA = r"C:\GrokWork\fxa_levels.json"
MAX_DIST = 200.0          # GC points: level further than this from price is ignored
FXA_MAX_AGE_S = 1800      # fxa_levels.json refreshes every 10 min
WALLS_MAX_AGE_H = 36.0    # walls.txt is refreshed on each "1" report
_cache = {}

def _jload(path):
    try:
        m = os.path.getmtime(path)
        c = _cache.get(path)
        if c and c[0] == m: return c[1], m
        with open(path, encoding="utf-8") as fh: j = json.load(fh)
        _cache[path] = (m, j); return j, m
    except Exception:
        return None, None

def _parse_dt(s):
    try: return dt.datetime.strptime(str(s)[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S")
    except Exception: return None

def regime_negative(walls_hdr, walls_fresh, fxa_gc):
    """True/False/None. Prefers the OTL/FlashAlpha NetGEX in the walls.txt header; falls back to the Platform GEX of the two walls."""
    if walls_fresh and walls_hdr:
        m = re.search(r"NetGEX\s*([+-]?\d+(?:\.\d+)?)\s*([BMK])?", walls_hdr, re.I)
        if m: return float(m.group(1)) < 0
    if fxa_gc and fxa_gc.get("gex_available"):
        pg = fxa_gc.get("put_wall_gex"); cg = fxa_gc.get("call_wall_gex")
        if pg is not None: return (pg or 0) + (cg or 0) < 0
    return None

def levels(now, walls, walls_hdr, walls_mtime, zones, fxa_gc, fxa_age_s):
    """-> (short_levels, long_levels, neg_regime); each level = (price, label)."""
    S, L = [], []
    for z in (zones or {}).get("zones", []):
        if str(z.get("side", "")).upper() != "BREAK": continue
        ex = _parse_dt(z.get("expires")); cr = _parse_dt(z.get("created"))
        if ex and now > ex: continue
        if cr and now < cr: continue
        try: lv = float(z["level"])
        except Exception: continue
        if z.get("break_dir") == "below": S.append((lv, "zones %s %g" % (z.get("id", "BREAK_LO"), lv)))
        elif z.get("break_dir") == "above": L.append((lv, "zones %s %g" % (z.get("id", "BREAK_HI"), lv)))
    wfresh = bool(walls) and walls_mtime is not None and (now - dt.datetime.fromtimestamp(walls_mtime)).total_seconds() <= WALLS_MAX_AGE_H * 3600
    if wfresh:
        for w in walls:
            st = str(w.get("strength", "")).lower(); lab = str(w.get("label", "")).lower(); t = str(w.get("type", "")).upper()
            if st not in ("medium", "strong"): continue
            if t == "PUTWALL" or (t == "OTHER" and ("-gex" in lab or "put" in lab)): S.append((float(w["price"]), "walls %s %g" % (t, w["price"])))
            elif t == "CALLWALL": L.append((float(w["price"]), "walls CALLWALL %g" % w["price"]))
    if fxa_gc and fxa_age_s is not None and fxa_age_s <= FXA_MAX_AGE_S:
        if fxa_gc.get("put_wall"): S.append((float(fxa_gc["put_wall"]), "fxa put_wall %g" % fxa_gc["put_wall"]))
        if fxa_gc.get("call_wall"): L.append((float(fxa_gc["call_wall"]), "fxa call_wall %g" % fxa_gc["call_wall"]))
    neg = regime_negative(walls_hdr, wfresh, fxa_gc if (fxa_gc and fxa_age_s is not None and fxa_age_s <= FXA_MAX_AGE_S) else None)
    return S, L, neg

def decide(direction, score, price, m5_close, now, walls, walls_hdr, walls_mtime, zones, fxa_gc, fxa_age_s):
    """Pure function (used live and for replay). now = naive local datetime (UTC+7)."""
    if score is None or score < 4: return False, "score<4"
    if price is None or m5_close is None: return False, "no price/M5 close"
    S, L, neg = levels(now, walls, walls_hdr, walls_mtime, zones, fxa_gc, fxa_age_s)
    if direction == "short":
        if neg is not True: return False, "short needs negative gamma (regime=%s)" % neg
        hit = [(lv, lb) for lv, lb in S if m5_close < lv and price < lv and (lv - price) <= MAX_DIST]
        if hit:
            lv, lb = min(hit, key=lambda x: x[0] - price)
            return True, "24h: M5 close %.1f + price %.1f below %s (neg gamma)" % (m5_close, price, lb)
        return False, "no broken support level (levels=%s)" % ([lb for _, lb in S][:6])
    if direction == "long":
        hit = [(lv, lb) for lv, lb in L if m5_close > lv and price > lv and (price - lv) <= MAX_DIST]
        if hit:
            lv, lb = min(hit, key=lambda x: price - x[0])
            return True, "24h: M5 close %.1f + price %.1f above %s" % (m5_close, price, lb)
        return False, "no broken resistance level (levels=%s)" % ([lb for _, lb in L][:6])
    return False, "bad direction"

def decide_live(direction, score, price, m5_close, now, walls, walls_hdr, walls_mtime):
    zones, _ = _jload(ZONES)
    fx, fm = _jload(FXA)
    gc = ((fx or {}).get("symbols") or {}).get("GC")
    age = (dt.datetime.now().timestamp() - fm) if fm else None
    return decide(direction, score, price, m5_close, now, walls, walls_hdr, walls_mtime, zones, gc, age)