# -*- coding: utf-8 -*-
"""Shared read-only helpers for FXAURUM gateway clients. No orders, no credentials."""
from __future__ import annotations
import asyncio, ctypes, json, os, time
from datetime import datetime
from pathlib import Path

URI = "ws://127.0.0.1:9001/"
ENGINE_GC = Path(r"C:\GrokWork\engine_state.json")
try:   # XSD-3 24/11: hop dong GC dang hoat dong (C:\GrokWork\roll\gc_active.json); loi -> GCZ6 nhu cu
    import sys as _sys_ga; _sys_ga.path.insert(0, r"C:\GrokWork\roll"); import gc_active as _GA
except Exception:
    _GA = None
SCID_GC = Path(_GA.feed_file() if _GA else r"C:\GrokWork\feeds\GCG7.COMEX.scid")
STALL_SEC = 45
MIN_FREE_GB = 2.0
FORBIDDEN = {
    "placeorder", "modifyorder", "cancelorder", "cancelallorders",
    "exitposition", "flatten", "bracketorder", "subscribeorders",
    "copyconfig", "sendorder",
}

def now_iso():
    return datetime.now().isoformat(timespec="seconds")

def log(path: Path, msg: str):
    line = "%s %s" % (now_iso(), msg)
    print(line, flush=True)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass

def set_below_normal():
    try:
        ctypes.windll.kernel32.SetPriorityClass(
            ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000
        )
    except Exception:
        pass

def disk_free_gb(letter="C:\\"):
    avail = ctypes.c_ulonglong(); total = ctypes.c_ulonglong(); free = ctypes.c_ulonglong()
    ok = ctypes.windll.kernel32.GetDiskFreeSpaceExW(
        letter, ctypes.byref(avail), ctypes.byref(total), ctypes.byref(free)
    )
    return (avail.value / (1024.0 ** 3)) if ok else None

def sierra_snap():
    out = {"ok": False}
    try:
        d = json.loads(ENGINE_GC.read_text(encoding="utf-8"))
        out.update({
            "ok": True,
            "status": d.get("status"),
            "symbol": d.get("symbol"),
            "data_age_sec": d.get("data_age_sec"),
            "last_tick_local": d.get("last_tick_local"),
            "last_price": d.get("last_price"),
        })
        out["scid_age"] = round(time.time() - SCID_GC.stat().st_mtime, 2)
    except Exception as e:
        out["error"] = str(e)[:160]
    return out

def sierra_kicked(was_live):
    s = sierra_snap()
    live_now = False
    if s.get("status", "").upper() == "LIVE":
        try:
            if float(s.get("data_age_sec") or 99) < 20 and float(s.get("scid_age") or 99) < 20:
                live_now = True
        except Exception:
            pass
    if not was_live:
        return False, "n/a", s, live_now
    if s.get("status", "").upper() != "LIVE":
        return True, "engine_status_" + str(s.get("status")), s, live_now
    try:
        if s.get("data_age_sec") is not None and float(s["data_age_sec"]) >= STALL_SEC:
            return True, "engine_data_age", s, live_now
    except Exception:
        pass
    _stall = STALL_SEC if (not _GA or _GA.symbol() in SCID_GC.name) else 2700   # XSD-8 28/11: GCZ6 sau FND co the im >15' ban dem -> 45'   # XSD-9 27/11: file Sierra khong phai hop dong active (GCZ6 mong sau roll) -> nguong 900s, tranh kick gia
    if s.get("scid_age") is not None and s["scid_age"] >= _stall:
        return True, "scid_age", s, live_now
    return False, "ok", s, live_now

class Gw:
    def __init__(self, ws):
        self.ws = ws
        self.n = 1
        self.pending = {}
        self.logged_in = None
        self.notices = []
        self.streams = {}

    def handle(self, raw):
        try:
            msg = json.loads(raw)
        except Exception:
            return
        if msg.get("stream") == "heartbeat":
            data = msg.get("data") or {}
            if "md" in data:
                self.logged_in = bool(data.get("md"))
            return
        if msg.get("stream") == "notice":
            data = msg.get("data") or {}
            self.notices.append({k: data.get(k) for k in ("level", "msg")})
            return
        if "id" in msg and "stream" not in msg:
            self.pending[msg["id"]] = msg
            return
        st = str(msg.get("stream") or "").lower()
        if st:
            self.streams.setdefault(st, []).append(msg.get("data"))

    async def rpc(self, method, params=None, timeout=30):
        if method.lower() in FORBIDDEN or method.lower().startswith("place"):
            raise RuntimeError("forbidden " + method)
        rid = self.n; self.n += 1
        msg = {"method": method, "id": rid}
        if params is not None:
            msg["params"] = params
        await self.ws.send(json.dumps(msg, separators=(",", ":")))
        t0 = time.time()
        while time.time() - t0 < timeout:
            if rid in self.pending:
                return self.pending.pop(rid)
            try:
                raw = await asyncio.wait_for(self.ws.recv(), timeout=0.5)
            except asyncio.TimeoutError:
                continue
            self.handle(raw)
        return {"id": rid, "error": "timeout"}

    async def drain(self, seconds):
        end = time.time() + seconds
        while time.time() < end:
            try:
                raw = await asyncio.wait_for(self.ws.recv(), timeout=0.5)
            except asyncio.TimeoutError:
                continue
            self.handle(raw)

async def connect():
    import websockets
    ws = await websockets.connect(
        URI, max_size=128_000_000, ping_interval=20, ping_timeout=20,
        close_timeout=5, open_timeout=8,
    )
    g = Gw(ws)
    # Heartbeat is ~15s; wait long enough to see md=true/false.
    t0 = time.time()
    await g.drain(2)
    while g.logged_in is None and time.time() - t0 < 22:
        await g.drain(1)
    if g.logged_in is None:
        try:
            await g.rpc("ping", None, timeout=8)
        except Exception:
            pass
        t1 = time.time()
        while g.logged_in is None and time.time() - t1 < 16:
            await g.drain(1)
    return ws, g
