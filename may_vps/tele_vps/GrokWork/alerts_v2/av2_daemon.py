# -*- coding: utf-8 -*-
"""av2_daemon.py - alerts_v2: bias on dinh (hysteresis) + chi dan lenh dang mo + theo doi lenh v2.
Chay: pythonw av2_daemon.py   (BelowNormal, 1 instance, dung bang file STOP). KHONG dat lenh. Chi doc file bias/engine, ghi state/preview.
MODE: shadow = chi ghi preview (khong gui) | live = gui qua tg_route (cung chat/route cu) | off = khong lam gi.
"""
import os, sys, time, json, re, datetime as dt, traceback

BASE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("AV2_BASE", BASE)
sys.path.insert(0, BASE)
COMMON = os.environ.get("AV2_COMMON", r"C:\GrokWork\common")
if COMMON not in sys.path:
    sys.path.insert(1, COMMON)
import av2, bias_sm

SRC = {
    "XAU": dict(bias=r"C:\GrokWork\watch\bias.json", bstate=r"C:\GrokWork\watch\bias_state.json", eng=r"C:\GrokWork\engine_state.json"),
    "US500": dict(bias=r"C:\GrokWork\idx_alerts\watch\ES\bias.json", bstate=r"C:\GrokWork\idx_alerts\watch\ES\bias_state.json", eng=None),
}
SMCFG = dict(hold_s=840, grace_s=240, cool_s=3600, win_s=14400, max_flips=2, neutral_exit_s=840,
             band_k=0.0, chop_n=None, chop_win_s=3600, day_cap=6)   # VPS 01/12 09:06: xem _slot()
LOOP_S = 15
STALE_S = 180
SM_DIR = av2.STATE
STOP = os.path.join(BASE, "STOP")
PIDF = os.path.join(SM_DIR, "daemon.pid")
HB = os.path.join(SM_DIR, "heartbeat.json")
DLOG = os.path.join(BASE, "av2_daemon.log")


def dlog(m):
    try:
        if os.path.exists(DLOG) and os.path.getsize(DLOG) > 400000:
            os.replace(DLOG, DLOG + ".1")
        with open(DLOG, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (av2.now().strftime("%Y-%m-%d %H:%M:%S"), m))
    except Exception:
        pass


def vi_reason(r):
    r = str(r or "")
    m = re.search(r"raw dao (\d+) lan/(\d+)p", r)
    if m:
        return "bias thô đảo chiều %s lần trong %s phút" % (m.group(1), m.group(2))
    m = re.search(r"lat (\d+) lan trong (\d+)h", r)
    if m:
        return "đã đổi hướng %s lần trong %s giờ" % (m.group(1), m.group(2))
    m = re.search(r"dat tran (\d+)", r)
    if m:
        return "đã đủ %s lần đổi hướng hôm nay" % m.group(1)
    if "mau thuan" in r:
        return "tín hiệu mâu thuẫn kéo dài"
    return r[:60]


class Core:
    """Xu ly 1 mau bias -> list tin (kind, text). Khong I/O mang; dung de replay."""

    def __init__(self, smcfg=None):
        self.cfg = dict(SMCFG)
        self.cfg.update(smcfg or {})
        self.sm = {}
        self.bars = {}
        self.last_sig = {}

    def st(self, sym):
        if sym not in self.sm:
            self.sm[sym] = bias_sm.load(os.path.join(SM_DIR, "sm_%s.json" % sym))
            self.bars[sym] = av2.jload(os.path.join(SM_DIR, "bars_%s.json" % sym), []) or []
        return self.sm[sym]

    def atr(self, sym, t, price):
        b = self.bars.setdefault(sym, [])
        k = int(t // 300) * 300
        if b and b[-1][0] == k:
            b[-1][1] = max(b[-1][1], price); b[-1][2] = min(b[-1][2], price); b[-1][3] = price
        else:
            b.append([k, price, price, price])
        del b[:-40]
        done = [x for x in b if x[0] < k][-12:]
        if len(done) < 5:
            return None
        rng = [x[1] - x[2] for x in done]
        # nen M5 tu mau 60s: range thap hon true range -> nhan he so 1.0 (da chap nhan; band chi la ho tro)
        return sum(rng) / len(rng)

    def handle(self, sym, t, raw, price, vwap=None, price_cfd=None, conf=None, reason=None, book=None, init_held=None, init_since=None):
        """-> (event|None, [(kind, text)])"""
        st = self.st(sym)
        out = []
        if st["held"] is None and init_held in ("LONG", "SHORT"):
            st.update(held=init_held, since=init_since or t, last_dir=init_held)
            dlog("%s init tu bias cu: %s" % (sym, init_held))
        atr = self.atr(sym, t, price) if price is not None else None
        day = dt.datetime.fromtimestamp(t).strftime("%Y-%m-%d")
        cs = st.get("cand_start")
        ev = bias_sm.step(st, t, raw, price, vwap, atr, self.cfg, day=day)
        if ev and book is not None:
            hm = dt.datetime.fromtimestamp(t).strftime("%H:%M")
            if ev["type"] == "FLIP":
                hold_min = int((t - cs) / 60) if cs else int(self.cfg["hold_s"] / 60)
                out.append(("v2_flip", av2.msg_flip(sym, ev["old"], ev["new"], conf, hm, hold_min, book, price_cfd, vi_short(reason),
                                                    band=bool(self.cfg.get("band_k") and vwap is not None and atr))))
            elif ev["type"] == "NEUTRAL":
                until = dt.datetime.fromtimestamp(t + self.cfg["neutral_exit_s"]).strftime("%H:%M")
                out.append(("v2_neutral", av2.msg_neutral(sym, ev["old"], vi_reason(ev.get("reason")), hm, book, price_cfd, until, neutral_code(ev.get("reason")))))
            elif ev["type"] == "RESUME":
                out.append(("v2_resume", av2.msg_resume(sym, ev["new"], ev.get("flip"), hm, book, price_cfd)))
        return ev, out


def neutral_code(r):
    r = str(r or "")
    return "chop" if r.startswith("nhieu") else ("flips" if r.startswith("lat") else ("cap" if r.startswith("dat tran") else "conflict"))


def vi_short(reason):
    r = str(reason or "")
    if not r or r.startswith("KHÔNG CÓ"):
        return None
    return r[:90]


def epoch_of(s):
    try:
        return dt.datetime.strptime(str(s)[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S").timestamp()
    except Exception:
        return None


def read_vwap(sym):
    p = SRC[sym].get("eng")
    if not p:
        return None
    j = av2.jload(p, None)
    try:
        lt = epoch_of(j.get("last_tick_local"))
        if lt is None or time.time() - lt > 300:
            return None
        v = (j.get("today") or {}).get("vwap")
        return float(v) if v else None
    except Exception:
        return None


def cfd_price(sym):
    try:
        import alert_fmt as A
        return A.cfd_px(sym)
    except Exception:
        return None


def send(sym, kind, text):
    md = av2.mode()
    rec = dict(ts=av2.now().strftime("%Y-%m-%d %H:%M:%S"), sym=sym, family="v2_daemon", type=kind, id=None, mode=md,
               action="send" if md == "live" else "shadow", reason=None, legacy=None, v2=text)
    key = "%s|%s|%s" % (sym, kind, text)
    if av2.dedupe_hit(key, 10):
        return
    if not av2.validate(text):
        dlog("validate-fail %s %s: %s" % (sym, kind, text[:100].replace("\n", " / ")))
        rec["action"] = "invalid"
        av2.preview_write(rec)
        return
    if md == "live":
        try:
            import tg_route
            ok, info = tg_route.send(sym, text, kind=kind)
            rec["reason"] = "ok" if ok else str(info)[:120]
            dlog("send %s %s ok=%s %s" % (sym, kind, ok, str(info)[:80]))
        except Exception as e:
            rec["reason"] = "ex %s" % type(e).__name__
            dlog("send ex " + traceback.format_exc()[-300:].replace("\n", " | "))
    av2.preview_write(rec)


def alive_other():
    j = av2.jload(PIDF, None)
    try:
        pid = int(j["pid"])
        if pid == os.getpid():
            return False
        hb = av2.jload(HB, None)
        t = epoch_of(hb["ts"])
        return t is not None and time.time() - t < 90 and pid_exists(pid)
    except Exception:
        return False


def pid_exists(pid):
    try:
        import ctypes
        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
        if h:
            ctypes.windll.kernel32.CloseHandle(h)
            return True
        return False
    except Exception:
        try:
            os.kill(pid, 0)
            return True
        except Exception:
            return False


def lower_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)  # BELOW_NORMAL
    except Exception:
        pass


def main():
    os.makedirs(SM_DIR, exist_ok=True)
    os.makedirs(av2.PREV, exist_ok=True)
    if alive_other():
        dlog("da co daemon dang chay -> thoat")
        return
    try:
        if os.path.exists(STOP):
            os.remove(STOP)
    except Exception:
        pass
    av2.jsave(PIDF, dict(pid=os.getpid(), start=av2.now().strftime("%Y-%m-%d %H:%M:%S")))
    lower_priority()
    dlog("start pid=%s mode=%s" % (os.getpid(), av2.mode()))
    core = Core()
    last_t = {}
    while True:
        if os.path.exists(STOP):
            dlog("STOP -> thoat")
            break
        try:
            md = av2.mode()
            if md != "off":
                for sym, cfg in SRC.items():
                    try:
                        step_sym(core, last_t, sym, cfg)
                    except Exception:
                        dlog("step %s: %s" % (sym, traceback.format_exc()[-400:].replace("\n", " | ")))
                    try:
                        run_manager(sym)
                    except Exception:
                        dlog("manager %s: %s" % (sym, traceback.format_exc()[-400:].replace("\n", " | ")))
            av2.jsave(HB, dict(ts=av2.now().strftime("%Y-%m-%d %H:%M:%S"), pid=os.getpid(), mode=md))
        except Exception:
            dlog("loop: " + traceback.format_exc()[-400:].replace("\n", " | "))
        time.sleep(LOOP_S)
    try:
        os.remove(HB)
    except Exception:
        pass


def _interval():
    """15 phut khi phien Au/My soi dong, 30 phut ngoai gio (common\\sess_times)."""
    try:
        p = r"C:\GrokWork\common"
        if p not in sys.path: sys.path.insert(0, p)
        import sess_times
        return sess_times.bias_interval()
    except Exception:
        return 1800


def step_sym(core, last_t, sym, cfg):
    j = av2.jload(cfg["bias"], None)
    st = core.st(sym)
    t = epoch_of((j or {}).get("ts"))
    fresh = t is not None and time.time() - t <= STALE_S
    if st["held"] is None:
        bs0 = av2.jload(cfg["bstate"], {}) or {}
        if bs0.get("held") in ("LONG", "SHORT"):
            st.update(held=bs0["held"], since=epoch_of(bs0.get("since")) or time.time(), last_dir=bs0["held"])
            bias_sm.save(os.path.join(SM_DIR, "sm_%s.json" % sym), st)
            dlog("%s init tu bias cu: %s" % (sym, bs0["held"]))
    I = _interval()
    slot = int((t or 0) // I)
    if fresh and j.get("raw") not in (None, "KHÔNG CÓ") and last_t.get(sym) != slot:
        last_t[sym] = slot
        core.cfg["hold_s"] = I - 60; core.cfg["neutral_exit_s"] = I - 60   # = 2 lan doc lien tiep cung huong
        dlog("%s doc bias %s nhip %dp" % (sym, j.get("raw"), I // 60))
        bs = av2.jload(cfg["bstate"], {}) or {}
        book = av2.book_load()
        price = j.get("price")
        ev, msgs = core.handle(sym, t, j.get("raw"), price, read_vwap(sym), cfd_price(sym), j.get("conf"), j.get("reason"), book,
                               bs.get("held"), epoch_of(bs.get("since")))
        bias_sm.save(os.path.join(SM_DIR, "sm_%s.json" % sym), st)
        av2.jsave(os.path.join(SM_DIR, "bars_%s.json" % sym), core.bars.get(sym, []))
        if ev:
            dlog("%s event %s" % (sym, json.dumps(ev, ensure_ascii=False)))
        for kind, text in msgs:
            send(sym, kind, text)
    if st.get("held"):
        av2.jsave(os.path.join(SM_DIR, "bias_%s.json" % sym), dict(
            ts=av2.now().strftime("%Y-%m-%d %H:%M:%S"), held=st["held"],
            since=dt.datetime.fromtimestamp(st["since"]).strftime("%Y-%m-%d %H:%M:%S") if st.get("since") else None,
            raw=(j or {}).get("raw"), conf=(j or {}).get("conf"), neutral_reason=st.get("neutral_reason"),
            flips_today=st.get("day_flips", 0), fresh=bool(fresh)))


def run_manager(sym):
    px = cfd_price(sym)
    if px is None:
        return
    with av2.lock():
        b = av2.book_load()
        evs = av2.manager_events(b, sym, px)
        if evs:
            av2.book_save(b)
    for e in evs:
        send(sym, "v2_follow", e["text"])


if __name__ == "__main__":
    main()
