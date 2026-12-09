# -*- coding: utf-8 -*-
r"""flow_rec.py - VPS order-flow archive recorder (09/12/2026, UTC+7). READ-ONLY gateway client: no orders, no credentials, no settings.
Subscribes <front>@sweeps @stops @iceberg @absorption @liquidity for GC and ES on ws://127.0.0.1:9001 (gateway-computed trackers;
@iceberg/@liquidity use the DBO feed that mbo_rec.py already opens, @sweeps/@stops/@absorption need only trades).
Output: C:\GrokWork\data\flow_archive\<YYYYMMDD>\<ROOT>_<kind>.jsonl   (day = box clock UTC+7)
  line = {"r": recv_epoch_ms, "s": "GCG7", "k": "sweeps|stops|iceberg|absorption|liquidity", "d": <gateway data>}
  iceberg records are pushed on every update: "events" timeline is kept only on the closed record (nev = count otherwise).
Housekeeping: days before today are gzipped (.jsonl.gz, original deleted); gz kept RETAIN_DAYS then removed.
Disk guard: C: free < MIN_FREE_GB -> pause writing. Stop: create C:\GrokWork\flow_archive\STOP_FLOW.
Status: C:\GrokWork\flow_archive\flow_rec_status.json (every 30 s). Log: flow_rec.log. Restart: schtasks /Run /TN VPS-FlowRec.
"""
import asyncio, gzip, json, os, shutil, sys, time, random
from datetime import datetime, timedelta
sys.path.insert(0, r"C:\GrokWork\fxa"); sys.path.insert(0, r"C:\GrokWork\roll"); sys.path.insert(0, r"C:\GrokWork\idx_alerts"); sys.path.insert(0, r"C:\GrokWork\mbo_vps")
from fxa_lib import connect, set_below_normal, disk_free_gb
BASE = r"C:\GrokWork\flow_archive"; DATA = r"C:\GrokWork\data\flow_archive"
STOP = os.path.join(BASE, "STOP_FLOW"); LOG = os.path.join(BASE, "flow_rec.log"); STATUS = os.path.join(BASE, "flow_rec_status.json"); PIDF = os.path.join(BASE, "flow_rec.pid")
KINDS = ("sweeps", "stops", "iceberg", "absorption", "liquidity")
MIN_FREE_GB = 3.0; RETAIN_DAYS = 120
os.makedirs(DATA, exist_ok=True)

def log(m):
    line = "%s %s" % (datetime.now().isoformat(timespec="seconds"), m)
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 5_000_000: os.replace(LOG, LOG + ".1")
        with open(LOG, "a", encoding="utf-8") as f: f.write(line + "\n")
    except Exception: pass

def fronts():
    out = []
    try:
        import gc_active as GA; out.append(("COMEX", GA.symbol()))
    except Exception: out.append(("COMEX", "GCG7"))
    try:
        import idx_front as F; out.append(F.front("ES"))
    except Exception: out.append(("CME", "ESZ6"))
    return out

def root_of(sym): return sym[:-2] if len(sym) > 2 and sym[-1].isdigit() else sym

class Writer:
    def __init__(self): self.fh = {}; self.day = None
    def write(self, day, root, kind, line):
        key = (day, root, kind)
        f = self.fh.get(key)
        if f is None:
            d = os.path.join(DATA, day); os.makedirs(d, exist_ok=True)
            f = open(os.path.join(d, "%s_%s.jsonl" % (root, kind)), "a", encoding="utf-8", newline="\n"); self.fh[key] = f
        f.write(line)
    def flush(self):
        for f in self.fh.values():
            try: f.flush()
            except Exception: pass
    def close_old(self, today):
        for key in [k for k in self.fh if k[0] != today]:
            try: self.fh.pop(key).close()
            except Exception: pass
    def close_all(self):
        for f in self.fh.values():
            try: f.close()
            except Exception: pass
        self.fh = {}

def housekeeping(today):
    try:
        for dn in sorted(os.listdir(DATA)):
            p = os.path.join(DATA, dn)
            if not (os.path.isdir(p) and dn.isdigit() and len(dn) == 8): continue
            if dn < today:
                for fn in os.listdir(p):
                    if fn.endswith(".jsonl"):
                        src = os.path.join(p, fn); dst = src + ".gz"
                        try:
                            with open(src, "rb") as fi, gzip.open(dst + ".tmp", "wb", compresslevel=6) as fo: shutil.copyfileobj(fi, fo)
                            os.replace(dst + ".tmp", dst); os.remove(src); log("gzip %s/%s %.1fMB" % (dn, fn, os.path.getsize(dst) / 1e6))
                        except Exception as e: log("gzip err %s %r" % (fn, e))
            cutoff = (datetime.now() - timedelta(days=RETAIN_DAYS)).strftime("%Y%m%d")
            if dn < cutoff:
                shutil.rmtree(p, ignore_errors=True); log("retention removed %s" % dn)
    except Exception as e: log("housekeeping err %r" % e)

def slim(kind, data):
    if kind == "iceberg" and isinstance(data, dict):
        ev = data.get("events")
        if ev is not None and not data.get("closed"):
            data = dict(data); data["nev"] = len(ev); data.pop("events", None)
    return data

async def session(w, stats):
    fr = fronts(); streams = []; keymap = {}
    for ex, sym in fr:
        for k in KINDS:
            st = "%s.%s@%s" % (ex, sym, k); streams.append(st); keymap[st.lower()] = (sym, k)
    ws, g = await connect()
    log("connect md=%s fronts=%s" % (g.logged_in, fr))
    r = await g.rpc("SUBSCRIBE", streams, timeout=15)
    log("SUBSCRIBE %s" % (r.get("error") or "ok"))
    if r.get("error") or g.logged_in is not True:
        try: await ws.close()
        except Exception: pass
        raise RuntimeError("subscribe_failed_or_md_false")
    md_lost = None; last_status = 0; last_flush = time.time(); paused = False; last_roll = time.time(); cur_day = datetime.now().strftime("%Y%m%d")
    try:
        while True:
            if os.path.exists(STOP): log("STOP"); return "stop"
            now = time.time()
            if now - last_roll > 900:
                last_roll = now
                if fronts() != fr: log("front changed -> resubscribe"); return "roll"
            day = datetime.now().strftime("%Y%m%d")
            if day != cur_day:
                w.flush(); w.close_old(day); cur_day = day; housekeeping(day)
            if now - last_flush > 5: w.flush(); last_flush = now
            if now - last_status > 30:
                gb = disk_free_gb("C:\\") or 99.0
                if gb < MIN_FREE_GB and not paused: paused = True; log("DISK_GUARD pause free=%.2fGB" % gb)
                elif gb >= MIN_FREE_GB + 0.5 and paused: paused = False; log("DISK_GUARD resume free=%.2fGB" % gb)
                try:
                    with open(STATUS, "w", encoding="utf-8") as f:
                        json.dump(dict(ts=datetime.now().isoformat(timespec="seconds"), state="paused_disk" if paused else "recording", md=g.logged_in, free_gb=round(gb, 2), fronts=[s for _, s in fr], stats=stats, pid=os.getpid()), f)
                except Exception: pass
                last_status = now
            try: raw = await asyncio.wait_for(ws.recv(), timeout=30)
            except asyncio.TimeoutError: continue
            try: msg = json.loads(raw)
            except Exception: continue
            st = str(msg.get("stream") or "").lower()
            if st == "heartbeat":
                g.logged_in = bool((msg.get("data") or {}).get("md"))
                if not g.logged_in and md_lost is None: md_lost = time.time()
                elif g.logged_in and md_lost is not None:
                    log("md lost %ds then back -> resubscribe" % (time.time() - md_lost)); return "resub"
                continue
            km = keymap.get(st)
            if not km or paused: continue
            sym, k = km
            line = json.dumps({"r": int(time.time() * 1000), "s": sym, "k": k, "d": slim(k, msg.get("data"))}, separators=(",", ":"), ensure_ascii=False) + "\n"
            w.write(day, root_of(sym), k, line)
            key = root_of(sym) + "_" + k; stats[key] = stats.get(key, 0) + 1
    finally:
        w.flush()
        try: await g.rpc("UNSUBSCRIBE", streams, timeout=5)
        except Exception: pass
        try: await ws.close()
        except Exception: pass

async def main():
    try: set_below_normal()
    except Exception: pass
    from single_instance import claim
    claim(PIDF, "flow_rec.py", r"Local\Grok-VPS-FlowRec", log)
    with open(PIDF, "w") as f: f.write(str(os.getpid()))
    w = Writer(); stats = {}; back = 5
    log("start pid=%d" % os.getpid()); housekeeping(datetime.now().strftime("%Y%m%d"))
    while True:
        try:
            res = await session(w, stats); back = 5
            if res == "stop": break
        except Exception as e:
            log("session err %r -> retry in %ds" % (e, back)); await asyncio.sleep(back + random.uniform(0, back * 0.3)); back = min(back * 2, 300)
            if os.path.exists(STOP): break
    w.close_all(); log("exit")

if __name__ == "__main__":
    asyncio.run(main())

