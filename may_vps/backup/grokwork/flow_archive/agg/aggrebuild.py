# -*- coding: utf-8 -*-
r"""aggrebuild.py - rebuild Fxaurum-style order-flow records from aggTrades rows (read-only helper, 09/12/2026 UTC+7).
Rows: [timeMs, price, qty, side("B"/"S"/""), ordId, tu_us].  Definitions follow the Fxaurum docs (ORDERFLOW page, API aggTrades):
 * matching event = consecutive prints sharing `tu` (exchange match time, microseconds); fallback key = (timeMs, side) if tu missing.
 * raw sweep record (gateway flowRecs.sw): one per matching event: [first print ms, side, vol, minP, maxP, nPrints].
 * raw absorption record (flowRecs.ab): per (matching event, price) sum of vol, count of prints.
 * sweep RUN (Sweeps tracker): same-side events, window `winMs` (default 100) measured from the START of the run; run kept if
   vol >= minVol (default 100) and (maxP-minP)/tick+1 >= minRange (default 2 ticks). Buy and sell are independent flows.
 * absorption ZONE (Absorption tracker): same (side, price) records grouped inside abWinMs (default 300 ms from first record);
   fires when sum vol >= abMinVol (default 150). side B = buyers lifted the ask and the ask absorbed -> resistance; S -> support.
 * stop cascade (flowRecs.cs): matching event with >=2 distinct aggressor order ids (needs ordId): trigger = max order id, stops = the others.
"""
def tick_of(root): return 0.1 if root == "GC" else 0.25

def events(rows, tick):
    out = []; cur = None
    for r in rows:
        t, p, q, s, o, tu = r[0], r[1], r[2], r[3], r[4], r[5] if len(r) > 5 else 0
        key = tu if tu else (t, s)
        if cur is None or cur["k"] != key or cur["side"] != s:
            if cur: out.append(cur)
            cur = {"k": key, "t": t, "side": s, "vol": 0, "minP": p, "maxP": p, "firstP": p, "lastP": p, "n": 0, "px": {}, "ord": {}}
        cur["vol"] += q; cur["n"] += 1; cur["lastP"] = p
        if p < cur["minP"]: cur["minP"] = p
        if p > cur["maxP"]: cur["maxP"] = p
        pk = round(p / tick)
        a = cur["px"].get(pk)
        if a is None: cur["px"][pk] = [q, 1]
        else: a[0] += q; a[1] += 1
        if o: cur["ord"][o] = cur["ord"].get(o, 0) + q
    if cur: out.append(cur)
    return out

def sweep_runs(evs, tick, win_ms=100, min_vol=1, min_range=2):
    runs = []
    for side in ("B", "S"):
        run = None
        for e in evs:
            if e["side"] != side: continue
            if run is not None and e["t"] - run["t0"] <= win_ms:
                run["vol"] += e["vol"]; run["n"] += e["n"]; run["ne"] += 1; run["t1"] = e["t"]
                run["minP"] = min(run["minP"], e["minP"]); run["maxP"] = max(run["maxP"], e["maxP"]); run["lastP"] = e["lastP"]
            else:
                if run is not None: runs.append(run)
                run = {"t0": e["t"], "t1": e["t"], "side": side, "vol": e["vol"], "n": e["n"], "ne": 1, "minP": e["minP"], "maxP": e["maxP"], "firstP": e["firstP"], "lastP": e["lastP"]}
        if run is not None: runs.append(run)
    out = [r for r in runs if r["vol"] >= min_vol and round((r["maxP"] - r["minP"]) / tick) + 1 >= min_range]
    out.sort(key=lambda r: r["t0"]); return out

def abs_zones(evs, tick, win_ms=300, min_vol=1):
    zones = {}; out = []
    for e in evs:
        if e["side"] not in ("B", "S"): continue
        for pk, (v, c) in e["px"].items():
            k = (e["side"], pk); z = zones.get(k)
            if z is not None and e["t"] - z["t0"] <= win_ms:
                z["vol"] += v; z["cnt"] += c; z["ne"] += 1
            else:
                if z is not None and z["vol"] >= min_vol: out.append(z)
                zones[k] = {"t0": e["t"], "side": e["side"], "price": round(pk * tick, 4), "vol": v, "cnt": c, "ne": 1}
    for z in zones.values():
        if z["vol"] >= min_vol: out.append(z)
    out.sort(key=lambda z: z["t0"]); return out

def stop_cascades(evs, tick):
    out = []
    for e in evs:
        if e["side"] not in ("B", "S") or len(e["ord"]) < 2: continue
        trig = max(e["ord"], key=lambda x: int(x)); stops = [o for o in e["ord"] if o != trig]
        out.append({"t": e["t"], "side": e["side"], "trigVol": e["ord"][trig], "stopVol": sum(e["ord"][o] for o in stops), "stopCount": len(stops), "minP": e["minP"], "maxP": e["maxP"]})
    return out
