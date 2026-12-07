# -*- coding: utf-8 -*-
r"""mbo_rec.py - VPS MBO recorder (02/12/2026, UTC+7). READ-ONLY gateway client: no orders, no credentials, no settings.
Subscribes <front>@mbo (per-level order queue snapshot) + <front>@trade for GC/ES/NQ on ws://127.0.0.1:9001.
Writes one gzip JSONL per symbol per hour: C:\GrokWork\mbo_vps\data\open\MBO_<ROOT>_<YYYY-MM-DD>_<HH>h[_pN].jsonl.gz
line = {"r": recv_epoch_ms, "k": "mbo"|"trade", "d": <gateway data>}.  Rotates at hour change or ~45MB compressed,
closed chunks move to data\ready\ for mbo_upload.py. Stop: create C:\GrokWork\mbo_vps\STOP_REC. Disk guard: < 5 GB free -> pause writing.
"""
import asyncio, gzip, json, os, sys, time, ctypes, random
from datetime import datetime
sys.path.insert(0, r"C:\GrokWork\fxa"); sys.path.insert(0, r"C:\GrokWork\roll"); sys.path.insert(0, r"C:\GrokWork\idx_alerts")
from fxa_lib import connect, set_below_normal, disk_free_gb
BASE = r"C:\GrokWork\mbo_vps"; OPEN = os.path.join(BASE, "data", "open"); READY = os.path.join(BASE, "data", "ready")
STOP = os.path.join(BASE, "STOP_REC"); LOG = os.path.join(BASE, "mbo_rec.log"); STATUS = os.path.join(BASE, "mbo_rec_status.json")
PIDF = os.path.join(BASE, "mbo_rec.pid")
MAX_GZ = 45 * 1024 * 1024; MIN_FREE_GB = 5.0
for d in (OPEN, READY): os.makedirs(d, exist_ok=True)

def log(m):
    line = "%s %s" % (datetime.now().isoformat(timespec="seconds"), m)
    try:
        with open(LOG, "a", encoding="utf-8") as f: f.write(line + "\n")
    except Exception: pass

def fronts():
    out = []
    try:
        import gc_active as GA; out.append(("COMEX", GA.symbol()))
    except Exception: out.append(("COMEX", "GCG7"))
    try:
        import idx_front as F; out += [F.front("ES")] + ([F.front("NQ")] if os.path.exists(r"C:\GrokWork\mbo_vps\ENABLE_NQ") else [])   # 07/12: NQ tat (giam tai Rithmic)
    except Exception: out += [("CME", "ESZ6")]
    return out

def chunk_name(sym, hour, part):
    """MBO_<ROOT>_<YYYY-MM-DD>_<HH>h[_pN].jsonl.gz, date/hour UTC+7 (box clock). ROOT = contract minus month/year (GCG7 -> GC)."""
    root = sym[:-2] if len(sym) > 2 and sym[-1].isdigit() else sym
    d = "%s-%s-%s_%sh" % (hour[0:4], hour[4:6], hour[6:8], hour[9:11])
    return "MBO_%s_%s%s.jsonl.gz" % (root, d, "" if part <= 1 else "_p%d" % part)

class Chunk:
    def __init__(self, sym):
        self.sym = sym; self.hour = None; self.part = 0; self.fh = None; self.raw = None; self.path = None; self.n = 0
    def _open(self, hour):
        if self.hour != hour: self.part = 0
        self.hour = hour; self.part += 1
        self.path = os.path.join(OPEN, chunk_name(self.sym, hour, self.part))
        while os.path.exists(self.path) or os.path.exists(os.path.join(READY, os.path.basename(self.path))):
            self.part += 1; self.path = os.path.join(OPEN, chunk_name(self.sym, hour, self.part))
        self.raw = open(self.path, "wb"); self.fh = gzip.GzipFile(fileobj=self.raw, mode="wb", compresslevel=6); self.n = 0
    def close(self):
        if not self.fh: return
        try: self.fh.close(); self.raw.close()
        except Exception as e: log("close err %s %s" % (self.path, e))
        dst = os.path.join(READY, os.path.basename(self.path))
        try:
            if self.n: os.replace(self.path, dst); log("ready %s n=%d %.1fMB" % (os.path.basename(dst), self.n, os.path.getsize(dst) / 1e6))
            else: os.remove(self.path)
        except Exception as e: log("move err %s" % e)
        self.fh = None
    def write(self, line, hour):
        if self.fh is None or hour != self.hour or self.raw.tell() >= MAX_GZ:
            self.close(); self._open(hour)
        self.fh.write(line); self.n += 1

def recover_open():
    for f in os.listdir(OPEN):   # leftovers from a crash: readable up to the cut, ship them
        try: os.replace(os.path.join(OPEN, f), os.path.join(READY, f)); log("recovered %s" % f)
        except Exception: pass

async def session(chunks, stats):
    fr = fronts(); streams = []; keymap = {}
    for ex, sym in fr:
        for k in ("mbo", "trade"):
            st = "%s.%s@%s" % (ex, sym, k); streams.append(st); keymap[st.lower()] = (sym, k)
    ws, g = await connect()
    log("connect md=%s fronts=%s" % (g.logged_in, fr))
    r = await g.rpc("SUBSCRIBE", streams, timeout=15)
    log("SUBSCRIBE %s" % (r.get("error") or "ok"))
    if r.get("error") or g.logged_in is not True:
        try: await ws.close()
        except Exception: pass
        raise RuntimeError("subscribe_failed_or_md_false")   # 07/12: khong ngoi cho voi subscribe chet; backoff co jitter o main()
    md_lost = None
    last_status = 0; paused = False; last_roll = time.time()
    try:
        while True:
            if os.path.exists(STOP): log("STOP"); return "stop"
            if time.time() - last_roll > 900:
                last_roll = time.time()
                if fronts() == fr: pass
                else:
                    log("front changed -> resubscribe"); return "roll"
            try: raw = await asyncio.wait_for(ws.recv(), timeout=30)
            except asyncio.TimeoutError: continue
            now = time.time()
            if now - last_status > 30:
                gb = disk_free_gb("C:\\") or 99.0
                if gb < MIN_FREE_GB and not paused: paused = True; log("DISK_GUARD pause free=%.2fGB" % gb)
                elif gb >= MIN_FREE_GB + 0.5 and paused: paused = False; log("DISK_GUARD resume free=%.2fGB" % gb)
                with open(STATUS, "w", encoding="utf-8") as f:
                    json.dump(dict(ts=datetime.now().isoformat(timespec="seconds"), state="paused_disk" if paused else "recording", md=g.logged_in, free_gb=round(gb, 2), stats=stats, pid=os.getpid()), f)
                last_status = now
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
            line = (json.dumps({"r": int(now * 1000), "k": k, "d": msg.get("data")}, separators=(",", ":")) + "\n").encode()
            hour = datetime.now().strftime("%Y%m%d_%H")
            c = chunks.setdefault(sym, Chunk(sym)); c.write(line, hour)
            stats[sym + "_" + k] = stats.get(sym + "_" + k, 0) + 1
            if hour != stats.get("_hour"):
                stats["_hour"] = hour
                for s2, c2 in chunks.items():
                    if c2.hour and c2.hour != hour: c2.close()
    finally:
        try: await g.rpc("UNSUBSCRIBE", streams, timeout=5)
        except Exception: pass
        try: await ws.close()
        except Exception: pass

def _below_normal():
    import ctypes
    k = ctypes.windll.kernel32
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    try: k.SetPriorityClass(k.GetCurrentProcess(), 0x00004000)
    except Exception: pass

async def main():
    _below_normal()
    sys.path.insert(0, BASE)
    from single_instance import claim
    claim(PIDF, "mbo_rec.py", r"Local\Grok-VPS-MboRec", log)
    with open(PIDF, "w") as f: f.write(str(os.getpid()))
    recover_open(); chunks = {}; stats = {}; back = 5
    log("start pid=%d" % os.getpid())
    while True:
        try:
            res = await session(chunks, stats); back = 5
            if res == "stop": break
        except Exception as e:
            log("session err %r -> retry in %ds" % (e, back)); await asyncio.sleep(back + random.uniform(0, back * 0.3)); back = min(back * 2, 300)
            if os.path.exists(STOP): break
    for c in chunks.values(): c.close()
    log("exit")

if __name__ == "__main__":
    asyncio.run(main())


