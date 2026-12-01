# -*- coding: utf-8 -*-
"""Subscribe FXAURUM order-flow trackers and keep a rolling recent.json for of15 annotations."""
from __future__ import annotations
import asyncio, json, os, sys, time
from datetime import datetime
from pathlib import Path
from fxa_lib import now_iso, log as _log, set_below_normal, disk_free_gb, sierra_kicked, connect, MIN_FREE_GB

OUT_DIR = Path(r"C:\GrokWork\data\fxa_flow")
OUT = OUT_DIR / "recent.json"
LOG = OUT_DIR / "flow_watch.log"
STOP = OUT_DIR / "STOP"
PID = Path(r"C:\GrokWork\fxa\fxa_flow_watch.pid")
try:   # XSD-3 24/11: hop dong GC dang hoat dong (C:\GrokWork\roll\gc_active.json); loi -> GCZ6 nhu cu
    import sys as _sys_ga; _sys_ga.path.insert(0, r"C:\GrokWork\roll"); import gc_active as _GA
except Exception:
    _GA = None
SYMBOLS = [
    ("COMEX", (_GA.symbol() if _GA else "GCZ6"), "GC"),
    ("CME", "ESZ6", "ES"),
    ("CME", "NQZ6", "NQ"),
]
TRACKERS = ("iceberg", "liquidity", "sweeps", "stops", "absorption")
KEEP_SEC = 30 * 60
FLUSH_SEC = 5
MAX_EVENTS = 24000
PER_KEY = 800

def log(m): _log(LOG, m)

def ev_time_ms(rec, typ):
    for k in ("ms", "t1", "t0", "lastMs", "firstMs"):
        v = rec.get(k)
        if v:
            try:
                return int(v)
            except Exception:
                pass
    return int(time.time() * 1000)

def ev_price(rec, typ):
    if typ == "sweeps":
        lo, hi = rec.get("minP"), rec.get("maxP")
        try:
            if lo is not None and hi is not None:
                return (float(lo) + float(hi)) / 2.0, float(lo), float(hi)
        except Exception:
            pass
    if typ == "stops":
        p = rec.get("trigP") or rec.get("minP") or rec.get("maxP")
        try:
            lo = float(rec.get("minP") or p)
            hi = float(rec.get("maxP") or p)
            return float(p), lo, hi
        except Exception:
            return None, None, None
    p = rec.get("price")
    try:
        p = float(p)
        return p, p, p
    except Exception:
        return None, None, None

def normalize(typ, rec, default_sym):
    if not rec:
        return None
    typ = typ.lower()
    e = (rec.get("e") or typ).lower()
    sym = rec.get("s") or rec.get("symbol") or default_sym
    if isinstance(sym, str) and "." in typ:
        pass
    # map front to GC/ES/NQ
    su = str(sym).upper().replace("COMEX.", "").replace("CME.", "")
    alias = default_sym
    for front, short in (("GC", "GC"), ("ES", "ES"), ("NQ", "NQ")):
        if su.startswith(front):
            alias = short
            break
    mid, lo, hi = ev_price(rec, typ)
    if mid is None:
        return None
    out = {
        "t": ev_time_ms(rec, typ),
        "typ": typ if typ in TRACKERS else e,
        "sym": alias,
        "side": rec.get("side"),
        "price": mid,
        "lo": lo,
        "hi": hi,
    }
    if typ == "iceberg":
        out["hidden"] = rec.get("hidden")
        out["filled"] = rec.get("filled")
        out["conf"] = rec.get("conf")
        out["closed"] = rec.get("closed")
    elif typ == "liquidity":
        out["outcome"] = rec.get("outcome")
        out["peak"] = rec.get("peak")
        out["executed"] = rec.get("executed")
        out["cancelled"] = rec.get("cancelled")
    elif typ == "sweeps":
        out["vol"] = rec.get("vol")
        out["trades"] = rec.get("trades")
    elif typ == "stops":
        out["stopVol"] = rec.get("stopVol")
        out["trigVol"] = rec.get("trigVol")
    elif typ == "absorption":
        out["vol"] = rec.get("vol")
        out["count"] = rec.get("count")
    return out

def streams_for():
    out = []
    for exch, front, short in SYMBOLS:
        for t in TRACKERS:
            out.append("%s.%s@%s" % (exch, front, t))
    return out

def write_recent(events):
    cutoff = int(time.time() * 1000) - KEEP_SEC * 1000
    ev = [e for e in events if e["t"] >= cutoff]
    # Fair cap so ES absorption/sweeps do not evict GC/NQ icebergs and sweeps.
    buckets = {}
    kept = []
    for e in reversed(ev):  # newest first
        key = "%s:%s" % (e.get("sym"), e.get("typ"))
        n = buckets.get(key, 0)
        if n >= PER_KEY:
            continue
        buckets[key] = n + 1
        kept.append(e)
    ev = list(reversed(kept))
    if len(ev) > MAX_EVENTS:
        ev = ev[-MAX_EVENTS:]
    payload = {
        "updated_local": now_iso(),
        "keep_sec": KEEP_SEC,
        "n": len(ev),
        "counts": {},
        "events": ev,
    }
    for e in ev:
        key = "%s:%s" % (e["sym"], e["typ"])
        if e["typ"] == "liquidity" and e.get("outcome"):
            key += ":" + str(e["outcome"])
        payload["counts"][key] = payload["counts"].get(key, 0) + 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tmp = OUT_DIR / ("recent.%s.tmp" % os.getpid())
    tmp.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for i in range(8):
        try:
            os.replace(tmp, OUT)
            break
        except PermissionError:
            time.sleep(0.2 * (i + 1))
    else:
        # last resort: write next to the target under a unique name and keep going
        alt = OUT_DIR / ("recent_alt_%s.json" % os.getpid())
        try:
            os.replace(tmp, alt)
            log("replace_denied wrote %s" % alt)
        except Exception as e:
            log("replace_fail %s" % e)
            try:
                tmp.unlink()
            except Exception:
                pass
            raise
    return ev

async def seed_flowrecs(g, events):
    cutoff = int(time.time() * 1000) - KEEP_SEC * 1000
    n = 0
    for exch, front, short in SYMBOLS:
        resp = await g.rpc("flowRecs", {"exchange": exch, "symbol": front}, timeout=25)
        result = (resp or {}).get("result") or {}
        mapping = {
            "ice": "iceberg", "lq": "liquidity", "sw": "sweeps",
            "cs": "stops", "ab": "absorption",
        }
        for key, typ in mapping.items():
            rows = result.get(key) or []
            if not isinstance(rows, list):
                continue
            for rec in rows:
                if typ == "sweeps" and isinstance(rec, (list, tuple)) and len(rec) >= 4:
                    rec = {"ms": rec[0], "side": rec[1], "vol": rec[2], "minP": rec[3], "maxP": rec[3] if len(rec) < 5 else rec[4]}
                if typ == "stops" and isinstance(rec, (list, tuple)) and len(rec) >= 4:
                    rec = {"ms": rec[0], "side": rec[1], "trigVol": rec[2], "trigP": rec[3],
                           "minP": rec[3], "maxP": rec[3] if len(rec) < 5 else rec[4]}
                ev = normalize(typ, rec, short)
                if ev and ev["t"] >= cutoff:
                    events.append(ev)
                    n += 1
    return n

async def run_once():
    ws = g = None
    events = []
    try:
        ws, g = await connect()
        log("login md=%s" % g.logged_in)
        if OUT.exists():
            age = time.time() - OUT.stat().st_mtime
            if age > 600:
                log("GAP flow offline_sec=%.0f" % age)
                try:
                    with (OUT_DIR / "gaps.jsonl").open("a", encoding="utf-8") as gf:
                        gf.write(json.dumps({"ts": now_iso(), "offline_sec": int(age)}) + "\n")
                except Exception:
                    pass
        if g.logged_in is not True:
            log("not logged in")
            return 2
        kick, reason, snap, live = sierra_kicked(False)
        was_live = live
        log("sierra %s" % snap)
        nseed = await seed_flowrecs(g, events)
        events[:] = write_recent(events)
        log("seeded %s kept %s" % (nseed, len(events)))
        params = streams_for()
        sub = await g.rpc("SUBSCRIBE", params, timeout=20)
        log("SUBSCRIBE %s" % ((sub or {}).get("result") or (sub or {}).get("error") or "ok"))
        last_flush = time.time()
        while True:
            if STOP.exists():
                log("STOP")
                return 0
            gb = disk_free_gb()
            if gb is not None and gb < MIN_FREE_GB:
                log("DISK_GUARD E=%.2f" % gb)
                return 0
            kick, reason, snap, live_now = sierra_kicked(was_live)
            was_live = was_live or live_now
            if kick:
                log("SIERRA_KICKED %s" % reason)
                try:
                    await g.rpc("UNSUBSCRIBE", params, timeout=8)
                except Exception:
                    pass
                return 0
            try:
                await g.drain(1.0)
            except Exception as e:
                log("drain %s" % e)
                return 1
            new = 0
            for key, msgs in list(g.streams.items()):
                typ = key.split("@")[-1].lower() if "@" in key else ""
                default_sym = "GC"
                if "esz6" in key: default_sym = "ES"
                elif "nqz6" in key: default_sym = "NQ"
                elif "comex.gc" in key: default_sym = "GC"
                if typ not in TRACKERS:
                    continue
                for rec in msgs:
                    ev = normalize(typ, rec, default_sym)
                    if ev:
                        events.append(ev)
                        new += 1
                g.streams[key] = []
            if new or (time.time() - last_flush) >= FLUSH_SEC:
                events[:] = write_recent(events)
                last_flush = time.time()
                if new:
                    log("flush +%s n=%s" % (new, len(events)))
        return 0
    finally:
        if ws is not None:
            try:
                await ws.close()
            except Exception:
                pass

async def main():
    set_below_normal()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    Path(r"C:\GrokWork\fxa").mkdir(parents=True, exist_ok=True)
    PID.write_text(str(os.getpid()), encoding="utf-8")
    log("START fxa_flow_watch pid=%s" % os.getpid())
    if STOP.exists():
        try:
            STOP.unlink()
        except Exception:
            pass
    rc = 1
    try:
        rc = await run_once()
    except Exception as e:
        log("ERROR %s: %s" % (type(e).__name__, e))
        rc = 1
    log("EXIT %s" % rc)
    return 0 if rc in (0, 2) else rc

if __name__ == "__main__":
    sys.exit(asyncio.run(main()) or 0)
