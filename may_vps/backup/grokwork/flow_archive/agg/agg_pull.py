# -*- coding: utf-8 -*-
r"""agg_pull.py - read-only pull of aggTrades history in small pages + streaming rebuild of order-flow records (09/12/2026 UTC+7).
Raw ticks are NOT stored: each page is folded into 1m bars, sweep runs, absorption zones, stop cascades and discarded.
Usage: python agg_pull.py GC 2026-09-10 2026-12-09     (days = Mon-Fri session day D: D 06:00 -> D+1 06:00, UTC+7; newest first)
Out: C:\GrokWork\flow_archive\agg\out\<ROOT>\<YYYYMMDD>_{bars,sweeps,abs,stops}.csv  + progress.json, agg_pull.log. Stop: file agg\STOP_AGG.
"""
import sys, os, asyncio, json, time, random
from datetime import datetime, timezone, timedelta
sys.path.insert(0, r"C:\GrokWork\fxa"); sys.path.insert(0, r"C:\GrokWork\flow_archive\agg")
import fxa_lib, aggrebuild as A
VN = timezone(timedelta(hours=7)); BASE = r"C:\GrokWork\flow_archive\agg"; OUT = os.path.join(BASE, "out")
CFG = {"GC": dict(ex="COMEX", tick=0.1, page_min=60, sw_min=5, ab_min=20, cands=["GCZ6", "GCG7"]),
       "ES": dict(ex="CME", tick=0.25, page_min=20, sw_min=25, ab_min=50, cands=["ESZ6"])}
def log(m):
    with open(os.path.join(BASE, "agg_pull.log"), "a", encoding="utf-8") as f: f.write("%s %s\n" % (datetime.now().isoformat(timespec="seconds"), m))
def ms(dt): return int(dt.timestamp() * 1000)

class Proc:
    def __init__(self, tick, sw_min, ab_min):
        self.tick = tick; self.sw_min = sw_min; self.ab_min = ab_min
        self.carry = []; self.bars = {}; self.sw = []; self.ab = []; self.cs = []
        self.run = {"B": None, "S": None}; self.zones = {}; self.nprint = 0; self.nev = 0; self.nord = 0; self.nev_n = 0
    def feed(self, rows, final=False):
        rows = self.carry + rows; self.carry = []
        if not rows: return
        if not final:
            lt = rows[-1][5] if len(rows[-1]) > 5 else 0; i = len(rows)
            while i > 0 and (rows[i - 1][5] if len(rows[i - 1]) > 5 else 0) == lt and lt: i -= 1
            if i == 0: self.carry = rows; return
            self.carry = rows[i:]; rows = rows[:i]
        tick = self.tick
        for r in rows:
            m = r[0] // 60000; p = r[1]; q = r[2]; b = self.bars.get(m)
            if b is None: self.bars[m] = [p, p, p, p, q, q if r[3] == "B" else 0, q if r[3] == "S" else 0, 1]
            else:
                if p > b[1]: b[1] = p
                if p < b[2]: b[2] = p
                b[3] = p; b[4] += q; b[7] += 1
                if r[3] == "B": b[5] += q
                elif r[3] == "S": b[6] += q
            if r[4]: self.nord += 1
        self.nprint += len(rows)
        evs = A.events(rows, tick); self.nev += len(evs)
        for e in evs:
            s = e["side"]
            if s not in ("B", "S"): continue
            # sweep runs
            run = self.run[s]
            if run is not None and e["t"] - run["t0"] <= 100:
                run["vol"] += e["vol"]; run["n"] += e["n"]; run["ne"] += 1; run["t1"] = e["t"]
                run["minP"] = min(run["minP"], e["minP"]); run["maxP"] = max(run["maxP"], e["maxP"]); run["lastP"] = e["lastP"]
            else:
                if run is not None: self._emit_run(run)
                self.run[s] = {"t0": e["t"], "t1": e["t"], "side": s, "vol": e["vol"], "n": e["n"], "ne": 1, "minP": e["minP"], "maxP": e["maxP"], "firstP": e["firstP"], "lastP": e["lastP"]}
            # absorption zones
            for pk, (v, c) in e["px"].items():
                k = (s, pk); z = self.zones.get(k)
                if z is not None and e["t"] - z[0] <= 300: z[3] += v; z[4] += c; z[5] += 1
                else:
                    if z is not None and z[3] >= self.ab_min: self.ab.append(z)
                    self.zones[k] = [e["t"], s, round(pk * tick, 4), v, c, 1]
            # stop cascades (need order ids)
            if e["ord"]:
                self.nev_n += 1
                if len(e["ord"]) >= 2:
                    trig = max(e["ord"], key=lambda x: int(x)); st = [o for o in e["ord"] if o != trig]
                    self.cs.append([e["t"], s, e["ord"][trig], sum(e["ord"][o] for o in st), len(st), e["minP"], e["maxP"]])
        if len(self.zones) > 5000:
            t = rows[-1][0]
            for k in [k for k, z in self.zones.items() if t - z[0] > 300]:
                z = self.zones.pop(k)
                if z[3] >= self.ab_min: self.ab.append(z)
    def _emit_run(self, r):
        if r["vol"] >= self.sw_min and round((r["maxP"] - r["minP"]) / self.tick) + 1 >= 2:
            self.sw.append([r["t0"], r["t1"], r["side"], r["vol"], round(r["minP"], 4), round(r["maxP"], 4), round(r["firstP"], 4), round(r["lastP"], 4), r["ne"], r["n"]])
    def finish(self):
        self.feed([], final=True)
        for s in ("B", "S"):
            if self.run[s] is not None: self._emit_run(self.run[s]); self.run[s] = None
        for z in self.zones.values():
            if z[3] >= self.ab_min: self.ab.append(z)
        self.zones = {}; self.ab.sort(key=lambda z: z[0]); self.sw.sort(key=lambda r: r[0])

def write_day(root, day, P):
    d = os.path.join(OUT, root); os.makedirs(d, exist_ok=True)
    def w(name, head, rows):
        p = os.path.join(d, "%s_%s.csv" % (day, name))
        with open(p + ".tmp", "w", encoding="utf-8", newline="\n") as f:
            f.write(head + "\n")
            for r in rows: f.write(",".join(str(x) for x in r) + "\n")
        os.replace(p + ".tmp", p)
    w("bars", "m,o,h,l,c,vol,bvol,svol,n", [[m] + P.bars[m] for m in sorted(P.bars)])
    w("sweeps", "t0,t1,side,vol,minP,maxP,firstP,lastP,nev,nprint", P.sw)
    w("abs", "t0,side,price,vol,cnt,nev", P.ab)
    w("stops", "t,side,trigVol,stopVol,stopCount,minP,maxP", P.cs)

async def rpc_retry(g, m, p, timeout=240, tries=4):
    for i in range(tries):
        try:
            r = await g.rpc(m, p, timeout=timeout)
            if r.get("status") == 200: return r.get("result") or []
            log("rpc status %s %s" % (r.get("status"), str(r.get("error"))[:120]))
        except Exception as e: log("rpc err %r try %d" % (e, i))
        await asyncio.sleep(5 * (i + 1))
    return None

async def main():
    root = sys.argv[1]; d0 = datetime.strptime(sys.argv[2], "%Y-%m-%d").date(); d1 = datetime.strptime(sys.argv[3], "%Y-%m-%d").date()
    c = CFG[root]; os.makedirs(os.path.join(OUT, root), exist_ok=True)
    try: fxa_lib.set_below_normal()
    except Exception: pass
    days = []; d = d1
    while d >= d0:
        if d.weekday() < 5: days.append(d)
        d -= timedelta(days=1)
    ws, g = await fxa_lib.connect(); log("start %s %s..%s days=%d md=%s" % (root, d0, d1, len(days), g.logged_in))
    t_all = time.time(); tot = 0
    for d in days:
        if os.path.exists(os.path.join(BASE, "STOP_AGG")): log("STOP"); break
        day = d.strftime("%Y%m%d")
        if os.path.exists(os.path.join(OUT, root, day + "_bars.csv")): continue
        s0 = datetime(d.year, d.month, d.day, 6, 0, tzinfo=VN); s1 = s0 + timedelta(days=1)
        # contract choice: most prints in a 20-min probe around 21:00 (UTC+7)
        sym = None; best = -1
        for cand in c["cands"]:
            pr = await rpc_retry(g, "aggTrades", {"exchange": c["ex"], "symbol": cand, "startTime": ms(s0 + timedelta(hours=15)), "endTime": ms(s0 + timedelta(hours=15, minutes=20)), "limit": 0})
            n = len(pr) if pr else 0
            if n > best: best = n; sym = cand
            await asyncio.sleep(0.2)
        if best <= 0: log("%s %s no data (probe 0) -> write empty marker" % (root, day)); P = Proc(c["tick"], c["sw_min"], c["ab_min"]); P.finish(); write_day(root, day, P); continue
        P = Proc(c["tick"], c["sw_min"], c["ab_min"]); t_day = time.time(); t = s0; ok = True
        while t < s1:
            t2 = min(t + timedelta(minutes=c["page_min"]), s1)
            rows = await rpc_retry(g, "aggTrades", {"exchange": c["ex"], "symbol": sym, "startTime": ms(t), "endTime": ms(t2) - 1, "limit": 0})
            if rows is None: ok = False; log("%s %s page fail %s" % (root, day, t)); break
            P.feed(rows); del rows; t = t2; await asyncio.sleep(0.15)
        if not ok: continue
        P.finish(); write_day(root, day, P); tot += P.nprint
        log("%s %s %s prints=%d events=%d ordId%%=%.0f sweeps=%d abs=%d cs=%d bars=%d %.0fs" % (root, day, sym, P.nprint, P.nev, 100 * P.nord / max(1, P.nprint), len(P.sw), len(P.ab), len(P.cs), len(P.bars), time.time() - t_day))
        with open(os.path.join(BASE, "progress_%s.json" % root), "w") as f: json.dump({"last_day": day, "prints": tot, "elapsed_s": int(time.time() - t_all)}, f)
    log("done %s prints=%d %.0fs" % (root, tot, time.time() - t_all)); await ws.close()
asyncio.run(main())
