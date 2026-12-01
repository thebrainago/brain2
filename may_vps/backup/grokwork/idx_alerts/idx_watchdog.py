# -*- coding: utf-8 -*-
"""idx_watchdog.py - one process, both ES (US500) and NQ (NAS100).
Reads Sierra scid files, updates bias, fires VÀO VÙNG / PHÁ MỨC from idx plans.
DRY-RUN by default: never sends Telegram, only appends alerts_es_nq_dryrun.jsonl.
Does not import gold zonewatch/msgfmt and never writes gold watch/plan files.
Prefers Sierra scid when that file is fresh; otherwise uses the local Fxaurum
gateway trade stream (idx_feed) and today's MBO seed. Auto-roll is in idx_front.
"""
import os, sys, json, time, math, struct, traceback, datetime as dt, collections
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import idx_msgfmt as M
import idx_basis
import idx_feed
import idx_send
try:
    import ib_tracker   # 29/11: informational IB-break line for US500 (not scored)
except Exception:
    ib_tracker = None

STOP_FILE = os.path.join(HERE, "STOP")

EPOCH = dt.datetime(1899, 12, 30); OFF = dt.timedelta(hours=7)
REC = struct.Struct("<qffffIIII")
NY = ZoneInfo("America/New_York")

def load_g():
    return json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))

def load_sym(code):
    return json.load(open(os.path.join(HERE, "config_%s.json" % code), encoding="utf-8"))

def log(g, m):
    p = g.get("log") or os.path.join(HERE, "idx_alerts.log")
    try:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if os.path.exists(p) and os.path.getsize(p) > 1_000_000:
            os.replace(p, p + ".1")
        with open(p, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), m))
    except Exception:
        pass

def market_open(t):
    e = (t - OFF).replace(tzinfo=dt.timezone.utc).astimezone(NY)
    wd, h = e.weekday(), e.hour
    if wd == 5: return False
    if wd == 4 and h >= 17: return False
    if wd == 6 and h < 18: return False
    if h == 17: return False
    return True

class Core:
    def __init__(s):
        s.bars = []; s.cur = None; s.sid = None; s.pv = s.v = s.pv2 = 0.0
        s.last_t = None; s.last_p = None; s.floor_t = dt.datetime(2000, 1, 1)
    def tick(s, t, p, v, d):
        ev = None
        if s.last_t is not None and (t - s.last_t).total_seconds() > 10 * 60:
            ev = (s.last_t, t, s.last_p, p); s.floor_t = t.replace(second=0, microsecond=0)
        bs = t.replace(minute=t.minute // 5 * 5, second=0, microsecond=0)
        if s.cur is not None and s.cur["t"] != bs: s._close()
        if s.cur is None: s.cur = dict(t=bs, o=p, h=p, l=p, c=p, v=0.0, d=0.0)
        k = s.cur; k["h"] = max(k["h"], p); k["l"] = min(k["l"], p); k["c"] = p; k["v"] += v; k["d"] += d
        sid = (t - dt.timedelta(hours=6)).date()
        if sid != s.sid: s.sid = sid; s.pv = s.v = s.pv2 = 0.0
        s.pv += p * v; s.v += v; s.pv2 += p * p * v
        s.last_t = t; s.last_p = p
        return ev
    def _close(s):
        b = dict(s.cur); vw = s.pv / s.v if s.v else b["c"]
        b["vw"] = vw; b["sid"] = s.sid
        s.bars.append(b)
        if len(s.bars) > 800: del s.bars[:200]
        s.cur = None
    def flush_to(s, now):
        if s.cur is not None and now >= s.cur["t"] + dt.timedelta(minutes=5): s._close()

class SymLive:
    def __init__(s, cfg, g):
        s.cfg = cfg; s.g = g; s.core = Core(); s.fpos = None
        s.feed = {"last_live": None, "live_since": None}
        s.first = True
        s.source = "none"
        s.gw = None
        s.state_p = os.path.join(cfg["watch_dir"], "watchdog_state.json")
        s.st = M.jload(s.state_p, {}) or {}
        s.stale_logged = False
        s.eng_last = None
        s.ib = None
        try:
            if ib_tracker is not None and cfg.get("code") == "ES":
                s.ib = ib_tracker.IBTracker(cfg, g)
        except Exception:
            s.ib = None
    def emit(s, kind, direction, text, extra):
        stopped = os.path.exists(STOP_FILE)
        dry = bool(s.g.get("dry_run", True))
        ib_ln = ""
        if s.ib is not None and text and kind not in ("status_stale", "feed_stale"):
            try:
                ib_ln = s.ib.line(dt.datetime.now(), s.eng_last) or ""
            except Exception:
                ib_ln = ""
            if ib_ln:
                text = text + "\n" + ib_ln   # informational only; score/would_send unchanged
        rec = dict(ts=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), kind=kind, direction=direction,
                   cfd=s.cfg["cfd"], symbol=s.cfg["code"], text=text, sent=False, dry_run=dry, stopped=stopped)
        if extra: rec.update(extra)
        if ib_ln: rec["ib_line"] = ib_ln
        if stopped:
            rec["would_send"] = False
            rec["gate"] = "STOP"
        # Live send only when dry_run is false, STOP is absent, and would_send is True.
        if (not dry) and (not stopped) and rec.get("would_send") and text:
            # 28/11: feed/status health messages go to the system route, trade alerts to the asset route
            _sys = kind in ("status_stale", "feed_stale")
            ok, why = idx_send.send("system" if _sys else s.cfg["cfd"], text, kind="health" if _sys else "alert")
            rec["sent"] = bool(ok)
            rec["send_via"] = why
        p = s.g.get("dryrun_log") or os.path.join(HERE, "alerts_es_nq_dryrun.jsonl")
        try:
            os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
            with open(p, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        except Exception:
            pass
        log(s.g, "%s %s %s would_send=%s sent=%s src=%s | %s" % (
            s.cfg["cfd"], kind, direction, rec.get("would_send"), rec.get("sent"),
            s.source, (text or "").replace("\n", " / ")[:240]))
    def read_new(s, seed=True):
        scid = s.cfg["scid"]; div = float(s.cfg.get("price_divisor") or 100.0)
        if not os.path.exists(scid):
            return []
        size = os.path.getsize(scid); n = (size - 56) // 40
        if s.fpos is None:
            s.fpos = max(0, n - (150000 if seed else 0))
        recs = n - s.fpos
        if recs <= 0:
            return []
        evs = []
        with open(scid, "rb") as f:
            f.seek(56 + s.fpos * 40); buf = f.read(recs * 40)
        s.fpos += len(buf) // 40
        now = dt.datetime.now()
        for i in range(0, len(buf) - 39, 40):
            t, o, h, l, c, nt, v, bv, av = REC.unpack_from(buf, i)
            if c <= 0 or v <= 0: continue
            tl = EPOCH + dt.timedelta(microseconds=t) + OFF
            if tl > now + dt.timedelta(minutes=5): continue
            ev = s.core.tick(tl, c / div, float(v), float(av) - float(bv))
            if ev: evs.append(ev)
        return evs
    def scid_last(s):
        scid = s.cfg["scid"]; div = float(s.cfg.get("price_divisor") or 100.0)
        if not os.path.exists(scid):
            return None, None
        size = os.path.getsize(scid)
        n = (size - 56) // 40
        if n <= 0:
            return None, None
        with open(scid, "rb") as f:
            f.seek(56 + (n - 1) * 40)
            buf = f.read(40)
        if len(buf) < 40:
            return None, None
        t, o, h, l, c, nt, v, bv, av = REC.unpack_from(buf, 0)
        if c <= 0:
            return None, None
        tl = EPOCH + dt.timedelta(microseconds=t) + OFF
        return tl, c / div

    def adopt_feed(s):
        if s.gw is None:
            return []
        code = s.cfg["code"]
        sb = s.gw.syms.get(code)
        if sb is None:
            return []
        evs = sb.drain()
        with sb.lock:
            feed_bars = list(sb.bars)
            last_t, last_p = sb.last_t, sb.last_p
            cur = dict(sb.cur) if sb.cur is not None else None
        if feed_bars and (s.source != "gateway" or len(s.core.bars) < len(feed_bars)):
            s.core = Core()
            for b in feed_bars:
                bb = dict(b)
                bb["vw"] = bb.get("c"); bb["sid"] = (bb["t"] - dt.timedelta(hours=6)).date()
                s.core.bars.append(bb)
            if cur is not None:
                s.core.cur = cur
            if last_t is not None:
                s.core.last_t = last_t
                s.core.last_p = last_p
        s.source = "gateway"
        gaps = []
        for t, p, q, d in evs:
            ev = s.core.tick(t, p, q, d)
            if ev:
                gaps.append(ev)
        return gaps

    def cycle(s, boot=False):
        now = dt.datetime.now()
        scid_t, scid_p = s.scid_last()
        scid_fresh = scid_t is not None and (now - scid_t).total_seconds() <= 120
        evs = []
        if scid_fresh:
            if s.source != "sierra":
                s.core = Core()
            evs = s.read_new(seed=s.first and s.source != "sierra")
            s.source = "sierra"
        else:
            evs = s.adopt_feed()
            if s.source != "gateway" and scid_t is not None:
                s.source = "sierra_stale"
        s.core.flush_to(now)
        eng = M.merge_eng(s.cfg, s.g, s.core, s.gw)
        s.eng_last = eng
        if s.ib is not None:
            try:
                s.ib.update(now, s.core, eng)
            except Exception:
                log(s.g, "ib_tracker %s" % traceback.format_exc()[-300:])
        lt = s.core.last_t
        if s.first:
            s.first = False
            if lt is None or (now - lt).total_seconds() > 600:
                when = lt.strftime("%d/%m %H:%M") if lt else "?"
                tick = lt.strftime("%H:%M:%S") if lt else "?"
                s.emit("status_stale", None,
                       M.with_sym(s.cfg, "⚠️ Feed %s mất từ %s, tick cuối %s. Chưa gửi lệnh. Đang chờ gateway Fxaurum hoặc chart %s." % (
                           s.cfg["cfd"], when, tick, s.cfg["futures"])),
                       dict(last_tick=str(lt), last_price=s.core.last_p, would_send=False, gate="feed stale", source=s.source))
                s.stale_logged = True
        elif lt is not None and market_open(now) and (now - lt).total_seconds() > 10 * 60 and not s.stale_logged:
            s.emit("feed_stale", None,
                   M.with_sym(s.cfg, "⚠️ Feed %s mất từ %s — hệ thống đang mù, kiểm tra gateway Fxaurum / Sierra." % (s.cfg["cfd"], lt.strftime("%d/%m %H:%M"))),
                   dict(last_tick=str(lt), would_send=False, gate="stale", source=s.source))
            s.stale_logged = True
        if lt is not None and (now - lt).total_seconds() <= 90:
            s.stale_logged = False
        try:
            msg = M.bias_tick(s.cfg, s.g, now, s.core, eng, dry=bool(s.g.get("dry_run", True)))
            if msg:
                s.emit("bias_change", None, msg, dict(would_send=True if not s.g.get("dry_run") else False, gate="dry-run" if s.g.get("dry_run") else "ok"))
        except Exception:
            log(s.g, "bias_tick %s %s" % (s.cfg["cfd"], traceback.format_exc()[-300:]))
        try:
            M.plan_tick(s.cfg, s.g, now, s.core, eng, s.emit, dry=bool(s.g.get("dry_run", True)), feed=s.feed)
        except Exception:
            log(s.g, "plan_tick %s %s" % (s.cfg["cfd"], traceback.format_exc()[-300:]))
        try:
            M.jsave(s.state_p, dict(last_tick=str(lt), last_price=s.core.last_p, bars=len(s.core.bars), fpos=s.fpos,
                                    updated=now.strftime("%Y-%m-%d %H:%M:%S"), cfd=s.cfg["cfd"], source=s.source))
        except Exception:
            pass

def main():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)  # BELOW_NORMAL
    except Exception:
        pass
    g = load_g()
    once = "--once" in sys.argv
    dry = bool(g.get("dry_run", True)) or ("--dry" in sys.argv)
    g["dry_run"] = dry
    lockp = os.path.join(HERE, "idx_watchdog.lock")
    lockf = open(lockp, "w")
    try:
        import msvcrt
        msvcrt.locking(lockf.fileno(), msvcrt.LK_NBLCK, 1)
    except Exception:
        # non-Windows or already running
        if os.name == "nt" and "--once" not in sys.argv:
            log(g, "another idx_watchdog instance running; exit")
            return 0
    gw = idx_feed.GatewayFeed(g)
    lives = [SymLive(load_sym(code), g) for code in g.get("symbols") or ["ES", "NQ"]]
    for lv in lives:
        lv.gw = gw
    if not once and not g.get("gateway_off"):   # VPS 01/12: scid es_feed live -> khong can stream gateway
        gw.start()
        # let the first heartbeat + seed finish before the first cycle
        time.sleep(2)
    log(g, "idx_watchdog start pid=%s dry=%s stop=%s syms=%s" % (
        os.getpid(), dry, os.path.exists(STOP_FILE), [x.cfg["cfd"] for x in lives]))
    interval = int(g.get("interval_sec") or 15)
    try:
        while True:
            t0 = time.time()
            stopped = os.path.exists(STOP_FILE)
            try:
                feed_st = idx_feed.write_quotes(gw, g)
            except Exception:
                feed_st = {"err": "write_quotes"}
                log(g, "write_quotes " + traceback.format_exc()[-200:])
            status = {"ts": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "pid": os.getpid(),
                      "dry_run": dry, "stopped": stopped, "feed": feed_st, "syms": []}
            for lv in lives:
                try:
                    lv.cycle()
                except Exception:
                    log(g, "cycle %s %s" % (lv.cfg["cfd"], traceback.format_exc()[-400:]))
                status["syms"].append(dict(cfd=lv.cfg["cfd"], last_tick=str(lv.core.last_t), last_price=lv.core.last_p,
                                           bars=len(lv.core.bars), fpos=lv.fpos, source=lv.source))
            try:
                M.jsave(g.get("status") or os.path.join(HERE, "status.json"), status)
            except Exception:
                pass
            if once:
                break
            dt_s = interval - (time.time() - t0)
            if dt_s > 0:
                time.sleep(dt_s)
    finally:
        try:
            gw.join_stop(timeout=3)
        except Exception:
            pass
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
