# -*- coding: utf-8 -*-
"""es_feed.py (XSD-8 28/11/2026, ban sao gc_feed cho ES: CME, gia x100, file E:\\GrokWork\\feeds\\<SYM>.CME.scid). Goc: gc_feed.py (24/11/2026, XSD-3): ghi file scid tự tạo cho hợp đồng GC kế tiếp (mặc định GCG7) từ gateway Fxaurum,
để các reader vàng chuyển tháng mà không cần Sierra mở chart GCG7.
Định dạng giống Sierra: header 56 byte, record 40 byte <qffffIIII (t us từ 1899-12-30, o=0, h=giá nếu bên mua chủ động,
l=giá nếu bên bán chủ động, c=giá, nt=1, v=q, bv=q nếu bán, av=q nếu mua), giá x10. side rỗng -> quy tắc tick.
Chỉ đọc dữ liệu (aggTrades + stream @trade). Không đặt lệnh (fxa_lib chặn place*). Local Python, 0 token.
  python gc_feed.py [--sym GCG7] [--days 4] [--once-backfill]"""
import asyncio, json, os, struct, sys, time, msvcrt, random
from datetime import datetime
sys.path.insert(0, r"C:\GrokWork\fxa"); sys.path.insert(0, r"C:\GrokWork\roll")
from fxa_lib import connect, set_below_normal
sys.path.insert(0, r"C:\GrokWork\idx_alerts")
import idx_front
def front_sym(): return idx_front.front(ROOT)[1]   # t193u: tu chuyen hop dong theo idx_front (ES/NQ H7 luc 00:00 UTC+7 11/12/2026)
EXCH = "CME"; DIV = 100.0; ROOT = "ES"

EPOCH_US = 2209161600 * 1000000
REC = struct.Struct("<qffffIIII")
HDR = bytes.fromhex("5343494438000000280000000100000000000000000000000000000000000000000000000000000000000000000000000000000000000000")
DIR = r"C:\GrokWork\feeds"; LOG = os.path.join(DIR, "%s_feed.log" % ROOT.lower()); STOP = os.path.join(DIR, "STOP")
CHUNK_MS = 90 * 60 * 1000

def log(m):
    with open(LOG, "a", encoding="utf-8") as f: f.write("%s %s\n" % (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), m))

class Writer:
    def __init__(self, sym):
        self.sym = sym; self.path = os.path.join(DIR, "%s.%s.scid" % (sym, EXCH)); self.last_us = 0; self.last_px = None; self.n = 0; self.keys = set()
        if not os.path.exists(self.path) or os.path.getsize(self.path) < 56:
            with open(self.path, "wb") as f: f.write(HDR)
        sz = os.path.getsize(self.path); k = (sz - 56) // 40
        if (sz - 56) % 40:   # cắt record dở
            with open(self.path, "r+b") as f: f.truncate(56 + k * 40)
        if k:
            with open(self.path, "rb") as f:
                f.seek(56 + (k - 1) * 40); r = REC.unpack(f.read(40))
            self.last_us = r[0] - EPOCH_US; self.last_px = r[4] / DIV
        self.f = open(self.path, "ab")

    def add(self, us, px, q, side, oid=""):
        us = int(us); px = float(px); q = int(q or 0)
        if us < self.last_us or q <= 0: return False
        key = (us, round(px, 2), q, side, oid)
        if us == self.last_us and key in self.keys: return False
        if us > self.last_us: self.keys = set()
        self.keys.add(key)
        if side not in ("B", "S"):
            side = "B" if (self.last_px is not None and px > self.last_px) else ("S" if (self.last_px is not None and px < self.last_px) else "S")
        c = round(px * DIV, 1)
        h, l, bv, av = (c, 0.0, 0, q) if side == "B" else (0.0, c, q, 0)
        self.f.write(REC.pack(us + EPOCH_US, 0.0, h, l, c, 1, q, bv, av))
        self.last_us = us; self.last_px = px; self.n += 1
        return True

    def flush(self): self.f.flush()

async def backfill(g, w, start_ms, end_ms):
    a = start_ms; tot = 0
    while a < end_ms:
        b = min(a + CHUNK_MS, end_ms)
        r = await g.rpc("aggTrades", {"exchange": EXCH, "symbol": w.sym, "startTime": a, "endTime": b, "limit": 0}, timeout=180)
        if r.get("error"): log("backfill_err %s %s-%s %s" % (w.sym, a, b, str(r.get("error"))[:120])); a = b; continue
        rows = sorted((x for x in (r.get("result") or []) if isinstance(x, list) and len(x) >= 6), key=lambda x: x[5])
        for x in rows:
            if w.add(x[5], x[1], x[2], x[3], x[4]): tot += 1
        w.flush(); a = b; await asyncio.sleep(1.0)
    return tot

def status(w, live):
    try:
        json.dump({"t": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "pid": os.getpid(), "sym": w.sym, "file": w.path,
                   "records": (os.path.getsize(w.path) - 56) // 40, "last_trade": datetime.fromtimestamp(w.last_us / 1e6).strftime("%Y-%m-%d %H:%M:%S") if w.last_us else None,
                   "last_px": w.last_px, "live": live}, open(os.path.join(DIR, "%s_feed_status.json" % ROOT.lower()), "w"))
    except Exception: pass

async def run(sym, days, once):
    w = Writer(sym); log("START pid=%d sym=%s file=%s last=%s" % (os.getpid(), sym, w.path, w.last_us))
    troll = time.time(); back = 30
    while not os.path.exists(STOP):
        if front_sym() != sym: log("ROLL %s -> %s" % (sym, front_sym())); return "ROLL"
        ws = None
        try:
            ws, g = await connect()
            if g.logged_in is not True: log("not logged in"); raise RuntimeError("no_login")
            now = int(time.time() * 1000)
            start = int((w.last_us // 1000) if w.last_us else now - days * 86400000)
            n = await backfill(g, w, start, now); log("backfill %s +%d rec (from %s)" % (sym, n, datetime.fromtimestamp(start / 1000)))
            status(w, False)
            if once: return
            st = "%s.%s@trade" % (EXCH, sym); key = st.lower()
            await g.rpc("SUBSCRIBE", [st], timeout=10); log("live subscribed " + st); back = 30
            # vá khoảng giữa backfill và subscribe
            gap_from = int(w.last_us // 1000) if w.last_us else int(time.time() * 1000)
            n2 = await backfill(g, w, gap_from, int(time.time() * 1000)); log("gap_after_sub +%d" % n2)
            idle = 0; tlast = time.time()
            while not os.path.exists(STOP):
                await g.drain(1)
                msgs = g.streams.pop(key, []) or []
                for d in msgs:
                    if isinstance(d, dict) and d.get("e") == "trade": w.add(d.get("tu") or int(d.get("T", 0)) * 1000, d.get("p"), d.get("q"), d.get("side") or "", d.get("o") or "")
                if msgs: w.flush(); idle = 0
                else: idle += 1
                for k in list(g.streams.keys()):
                    if k != key: g.streams.pop(k, None)
                if time.time() - tlast > 15: status(w, True); tlast = time.time()
                if time.time() - troll > 60:
                    troll = time.time()
                    if front_sym() != sym: log("ROLL %s -> %s" % (sym, front_sym())); return "ROLL"
                if g.logged_in is False: raise RuntimeError("gateway_logged_out")
        except Exception as e:
            log("loop_err %s: %s -> retry 30s" % (type(e).__name__, e))
        finally:
            if ws is not None:
                try: await ws.close()
                except Exception: pass
        status(w, False)
        if once: return
        await asyncio.sleep(back + random.uniform(0, 15)); back = min(back * 2, 120)
    log("STOP")

def main():
    os.makedirs(DIR, exist_ok=True); set_below_normal()
    a = sys.argv; fixed = a[a.index("--sym") + 1] if "--sym" in a else None
    days = float(a[a.index("--days") + 1]) if "--days" in a else 0.25
    lk = open(os.path.join(DIR, "%s_feed.lock" % ROOT.lower()), "w")
    try: msvcrt.locking(lk.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError: log("another instance for %s; exit" % ROOT); return 0
    sym = fixed or front_sym()
    while True:
        r = asyncio.run(run(sym, days, "--once-backfill" in a))
        if r == "ROLL" and not fixed:
            sym = front_sym(); days = max(days, 5); continue
        break

if __name__ == "__main__":
    try: main()
    except Exception as e: log("FATAL %s" % e)
