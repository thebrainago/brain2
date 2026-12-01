# -*- coding: utf-8 -*-
"""Live ES/NQ trade feed from the Fxaurum gateway (ws://127.0.0.1:9001/).
Trade-only, read-only, no orders. Used when Sierra ES/NQ scid files are stale.
Runs as a thread inside idx_watchdog (one process). Writes feed/*.json under idx_alerts.
"""
import os, json, time, gzip, threading, queue, traceback, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
URI = "ws://127.0.0.1:9001/"
FEED_DIR = os.path.join(HERE, "feed")
STOP_FILE = os.path.join(HERE, "STOP")
MBO_TODAY = r"C:\GrokWork\data\mbo_data"   # VPS: khong co o E

def _now():
    return dt.datetime.now()

def jsave(p, o):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False)
    os.replace(tmp, p)

def log(g, m):
    p = (g or {}).get("log") or os.path.join(HERE, "idx_alerts.log")
    try:
        with open(p, "a", encoding="utf-8") as f:
            f.write("%s feed %s\n" % (_now().strftime("%Y-%m-%d %H:%M:%S"), m))
    except Exception:
        pass

def _minute5(t):
    return t.replace(minute=t.minute // 5 * 5, second=0, microsecond=0)

class SymBars:
    def __init__(s, code):
        s.code = code
        s.bars = []          # closed M5: t,o,h,l,c,v,d
        s.cur = None
        s.last_t = None
        s.last_p = None
        s.sess_pv = 0.0
        s.sess_v = 0.0
        s.sess_day = None
        s.prices = []        # (p, v) today for a rough POC
        s.lock = threading.Lock()
        s.q = queue.Queue()

    def push(s, t, p, q, side):
        """side B = buy ( +delta ), S = sell ( -delta )."""
        d = float(q) if str(side).upper().startswith("B") else -float(q)
        s.q.put((t, float(p), float(q), d))

    def drain(s):
        evs = []
        while True:
            try:
                evs.append(s.q.get_nowait())
            except queue.Empty:
                break
        with s.lock:
            for t, p, q, d in evs:
                if s.sess_day != t.date():
                    s.sess_day = t.date(); s.sess_pv = 0.0; s.sess_v = 0.0; s.prices = []
                    s.bars = []; s.cur = None
                elif s.last_t is not None and (t - s.last_t).total_seconds() > 10 * 60:
                    # hole (e.g. MBO stopped) — do not blend pre-gap volume into VWAP/POC/FLOW
                    s.sess_pv = 0.0; s.sess_v = 0.0; s.prices = []
                    s.bars = []; s.cur = None
                bs = _minute5(t)
                if s.cur is not None and s.cur["t"] != bs:
                    s.bars.append(dict(s.cur))
                    if len(s.bars) > 800:
                        del s.bars[:200]
                    s.cur = None
                if s.cur is None:
                    s.cur = dict(t=bs, o=p, h=p, l=p, c=p, v=0.0, d=0.0)
                k = s.cur
                k["h"] = max(k["h"], p); k["l"] = min(k["l"], p); k["c"] = p
                k["v"] += q; k["d"] += d
                s.sess_pv += p * q; s.sess_v += q
                s.prices.append((p, q))
                if len(s.prices) > 200000:
                    del s.prices[:50000]
                s.last_t = t; s.last_p = p
        return evs

    def flush(s, now=None):
        now = now or _now()
        with s.lock:
            if s.cur is not None and now >= s.cur["t"] + dt.timedelta(minutes=5):
                s.bars.append(dict(s.cur)); s.cur = None
                if len(s.bars) > 800:
                    del s.bars[:200]

    def snapshot(s, now=None):
        s.flush(now)
        with s.lock:
            vwap = (s.sess_pv / s.sess_v) if s.sess_v else (s.last_p)
            poc = vah = val = None
            if s.prices:
                # 0.25-tick histogram POC / 70% value area
                buckets = {}
                for p, q in s.prices:
                    b = round(round(p / 0.25) * 0.25, 2)
                    buckets[b] = buckets.get(b, 0.0) + q
                poc = max(buckets, key=buckets.get)
                tot = sum(buckets.values()); need = 0.70 * tot
                lv = sorted(buckets)
                i = lv.index(poc); lo = hi = i; acc = buckets[poc]
                while acc < need and (lo > 0 or hi < len(lv) - 1):
                    left = buckets[lv[lo - 1]] if lo > 0 else -1
                    right = buckets[lv[hi + 1]] if hi < len(lv) - 1 else -1
                    if right > left:
                        hi += 1; acc += buckets[lv[hi]]
                    else:
                        lo -= 1; acc += buckets[lv[lo]]
                val, vah = lv[lo], lv[hi]
            closed = list(s.bars)
            if s.cur is not None:
                # do not treat the in-progress bar as closed
                pass
            today = dict(vwap=vwap, poc=poc, vah=vah, val=val, volume=s.sess_v, source="gateway_trades")
            last_bars = []
            for b in closed[-12:]:
                last_bars.append(dict(t=b["t"].strftime("%Y-%m-%d %H:%M:%S"), c=b["c"], d=b["d"], v=b["v"],
                                      o=b["o"], h=b["h"], l=b["l"], vw=vwap))
            return dict(
                source="fxa_gateway_trade",
                symbol=s.code,
                last_price=s.last_p,
                last_tick_local=s.last_t.strftime("%Y-%m-%d %H:%M:%S") if s.last_t else None,
                updated_local=(now or _now()).strftime("%Y-%m-%d %H:%M:%S"),
                data_age_sec=(now - s.last_t).total_seconds() if s.last_t else None,
                status="LIVE" if (s.last_t and (now - s.last_t).total_seconds() <= 30) else "STALE_DATA",
                today=today,
                prior_day={},
                last_bars_5m=last_bars,
                n_bars=len(closed),
                n_prices=len(s.prices),
            )

class GatewayFeed:
    def __init__(s, gcfg):
        import idx_front
        s.g = gcfg
        s.front = idx_front
        s.syms = {c: SymBars(c) for c in (gcfg.get("symbols") or ["ES", "NQ"])}
        s.thread = None
        s.stop = threading.Event()
        s.connected = False
        s.md = None
        s.contracts = {}
        s.last_err = None

    def start(s):
        if s.thread and s.thread.is_alive():
            return
        s.stop.clear()
        s.thread = threading.Thread(target=s._run, name="idx-gw-feed", daemon=True)
        s.thread.start()

    def join_stop(s, timeout=3):
        s.stop.set()
        if s.thread:
            s.thread.join(timeout=timeout)

    def drain_all(s):
        out = {}
        for c, sb in s.syms.items():
            out[c] = sb.drain()
        return out

    def quote(s, code):
        sb = s.syms.get(code)
        return sb.snapshot(_now()) if sb else None

    def _streams(s):
        names = []
        contracts = {}
        for code in s.syms:
            name, exch, sym = s.front.stream_name(code, "trade")
            names.append(name)
            contracts[code] = "%s.%s" % (exch, sym)
        return names, contracts

    def _seed_mbo(s):
        """Load today's recorded MBO trades (if any) so M5 history is not empty after a recorder stop."""
        day = _now().strftime("%Y%m%d")
        for code, sb in s.syms.items():
            _, exch, sym = s.front.stream_name(code, "trade")
            path = os.path.join(MBO_TODAY, day, "%s_%s_%s.jsonl.gz" % (day, exch, sym))
            if not os.path.exists(path):
                continue
            n = 0
            try:
                with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
                    for line in f:
                        try:
                            o = json.loads(line)
                        except Exception:
                            continue
                        st = str(o.get("stream") or "")
                        if "@trade" not in st.lower():
                            continue
                        d = o.get("data") or {}
                        if not isinstance(d, dict) or d.get("p") is None:
                            continue
                        T = d.get("T")
                        if not T:
                            continue
                        t = dt.datetime.fromtimestamp(T / 1000.0)
                        sb.push(t, d["p"], d.get("q") or 1, d.get("side") or "B")
                        n += 1
                sb.drain()
                log(s.g, "seeded %s n=%d last=%s %s" % (code, n, sb.last_p, sb.last_t))
            except Exception:
                log(s.g, "seed fail %s %s" % (code, traceback.format_exc()[-200:]))

    def _run(s):
        try:
            s._seed_mbo()
        except Exception:
            log(s.g, "seed " + traceback.format_exc()[-200:])
        backoff = 2
        while not s.stop.is_set():
            try:
                asyncio = __import__("asyncio")
                asyncio.run(s._session())
                backoff = 2
            except Exception as e:
                s.last_err = type(e).__name__ + ": " + str(e)[:160]
                s.connected = False
                log(s.g, "session end %s" % s.last_err)
            if s.stop.is_set():
                break
            time.sleep(backoff)
            backoff = min(30, backoff * 2)

    async def _session(s):
        import asyncio, websockets
        streams, contracts = s._streams()
        s.contracts = contracts
        log(s.g, "connecting %s" % contracts)
        async with websockets.connect(URI, max_size=2_000_000, ping_interval=20, ping_timeout=20,
                                      close_timeout=5, open_timeout=8) as ws:
            logged = None
            t0 = time.time()
            while time.time() - t0 < 10 and not s.stop.is_set():
                try:
                    raw = await asyncio.wait_for(ws.recv(), timeout=1)
                except asyncio.TimeoutError:
                    continue
                try:
                    msg = json.loads(raw)
                except Exception:
                    continue
                if msg.get("stream") == "heartbeat":
                    data = msg.get("data") or {}
                    logged = bool(data.get("md"))
                    log(s.g, "heartbeat md=%s clients=%s" % (data.get("md"), data.get("clients")))
                    break
            if logged is not True:
                raise RuntimeError("gateway md=%s" % logged)
            await ws.send(json.dumps({"id": 1, "method": "SUBSCRIBE", "params": streams}, separators=(",", ":")))
            s.connected = True
            s.md = True
            log(s.g, "subscribed %s" % streams)
            try:
                while not s.stop.is_set():
                    # resubscribe if the front month rolled
                    new_streams, new_c = s._streams()
                    if new_c != s.contracts:
                        log(s.g, "roll %s -> %s" % (s.contracts, new_c))
                        try:
                            await ws.send(json.dumps({"id": 2, "method": "UNSUBSCRIBE", "params": streams}, separators=(",", ":")))
                        except Exception:
                            pass
                        streams, s.contracts = new_streams, new_c
                        await ws.send(json.dumps({"id": 3, "method": "SUBSCRIBE", "params": streams}, separators=(",", ":")))
                    try:
                        raw = await asyncio.wait_for(ws.recv(), timeout=1)
                    except asyncio.TimeoutError:
                        continue
                    try:
                        msg = json.loads(raw)
                    except Exception:
                        continue
                    st = (msg.get("stream") or "")
                    if st == "heartbeat":
                        s.md = bool((msg.get("data") or {}).get("md"))
                        continue
                    d = msg.get("data") if isinstance(msg.get("data"), dict) else {}
                    if "@trade" not in st and d.get("e") != "trade":
                        continue
                    if d.get("p") is None or not d.get("T"):
                        continue
                    t = dt.datetime.fromtimestamp(d["T"] / 1000.0)
                    raw_sym = str(d.get("s") or "")
                    for code, cname in s.contracts.items():
                        if raw_sym.upper() == cname.split(".", 1)[-1].upper() or raw_sym.upper().startswith(code):
                            s.syms[code].push(t, d["p"], d.get("q") or 1, d.get("side") or "B")
                            break
            finally:
                try:
                    await ws.send(json.dumps({"id": 9, "method": "UNSUBSCRIBE", "params": streams}, separators=(",", ":")))
                except Exception:
                    pass
                s.connected = False

def write_quotes(feed, gcfg):
    os.makedirs(FEED_DIR, exist_ok=True)
    status = dict(ts=_now().strftime("%Y-%m-%d %H:%M:%S"), connected=feed.connected, md=feed.md,
                  contracts=feed.contracts, err=feed.last_err, syms={})
    for code in feed.syms:
        q = feed.quote(code)
        jsave(os.path.join(FEED_DIR, "%s_quote.json" % code), q)
        status["syms"][code] = dict(last_price=q.get("last_price"), last_tick=q.get("last_tick_local"),
                                    age=q.get("data_age_sec"), status=q.get("status"), n_bars=q.get("n_bars"),
                                    contract=(feed.contracts or {}).get(code))
    jsave(os.path.join(FEED_DIR, "status.json"), status)
    return status
