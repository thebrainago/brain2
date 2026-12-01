# -*- coding: utf-8 -*-
"""se_run.py - bo phat hien tin hieu live xs1-xs10 (PREVIEW ONLY). Python cuc bo, khong goi Grok, khong gui Telegram, khong dat lenh.
Chay: pythonw se_run.py  (Task Scheduler XAU-SysEntry luc dang nhap + XAU-SysEntryWatch giam sat).
Nguon: nen M1 CFD tu XM MT5 (chi doc) + dac trung order-flow tu Fxaurum TickDb (chi doc). Dinh nghia signal/thoat = backtest (se_signals / se_core).
Chiu duoc mat dien: trang thai JSON (vi the mo, cooldown, nen cuoi da xu ly, sent-uid). Bat lai: dien bu nen thieu tu MT5, tinh lai chi bao, tiep tuc
quan ly vi the mo (SL/TP/het gio) va bao ket qua 'bao muon'; tin vao lenh cu hon stale_min bi danh dau 'bo lo khi may tat', khong gui nhu tin moi.
"""
import os, sys, json, time, traceback, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for p in (os.environ.get("AV2_DIR") or r"C:\GrokWork\alerts_v2", r"C:\GrokWork\common"):
    if os.path.isdir(p) and p not in sys.path: sys.path.insert(0, p)
import numpy as np, pandas as pd
import se_signals as SG, se_core as K, se_table as T, se_feat as F, se_cfd as C

STATE_DIR = os.path.join(HERE, "state"); os.makedirs(STATE_DIR, exist_ok=True)
STATE = os.path.join(STATE_DIR, "sysentry_state.json")
STATUS = os.path.join(STATE_DIR, "status.json")
LOCK = os.path.join(STATE_DIR, "engine.lock")
LOG = os.path.join(HERE, "sysentry.log")
SYM = "XAU"
DEF = dict(mode="preview", stale_min=5, poll_s=10, fut_grace_s=20, window_days=22, cfd_days=23,
           gc_contracts=["COMEX.GCZ6", "COMEX.GCG7"], es_contracts=["CME.ESZ6"], missed_log_hours=24, systems=list(SG.PROGS))

def cfg():
    c = dict(DEF)
    try: c.update(json.load(open(os.path.join(HERE, "sysentry.json"), encoding="utf-8")))
    except Exception: pass
    return c

def log(msg):
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 4_000_000:
            os.replace(LOG, LOG + ".1")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg))
    except Exception: pass

def jdump(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)

# ---------------------------------------------------------------- emitter (dung chung live + replay)
class Emitter:
    """Nhan su kien tu se_core, tao tin PREVIEW (ghi file), chong gui lap bang state['sent']. KHONG co duong gui."""
    def __init__(self, state, price_fn, use_bias=True, save_fn=None, now_fn=None, missed_since=None, collect=None):
        import av2_sysentry as AS
        self.AS = AS; self.state = state; self.price_fn = price_fn; self.use_bias = use_bias
        self.save_fn = save_fn; self.collect = collect; self.missed_since = missed_since
        self.n = dict(enter=0, exit=0, missed=0, missed_old=0, dup=0)
    def _once(self, uid):
        s = self.state.setdefault("sent", [])
        if uid in s: self.n["dup"] += 1; return False
        s.append(uid); del s[:-600]; return True
    def __call__(self, ev):
        AS = self.AS; name = ev["system"]; prm = SG.PROGS[name]; pos = ev["pos"]
        side = "long" if pos["dir"] > 0 else "short"
        ts = pd.Timestamp(ev["ts"], tz="UTC")
        if ev["type"] == "ENTER":
            i_ts = pd.Timestamp(pos["i_ts"], tz="UTC")
            if self.collect is not None: self.collect.append(dict(system=name, i_ts=i_ts, dir=pos["dir"], stale=ev["stale"]))
            uid = "%s|%s|E" % (name, pos["i_ts"])
            if ev["stale"]:
                pos["missed"] = True
                if not self._once(uid): return
                self.n["missed"] += 1
                if self.missed_since is None or i_ts >= self.missed_since:
                    text, ok, meta = AS.build_missed(SYM, name, side, i_ts + pd.Timedelta(minutes=1))
                    AS.write(SYM, name, "MISSED", text, ok, meta, AS._local(i_ts))
                else: self.n["missed_old"] += 1
                if self.save_fn: self.save_fn()
                return
            if not self._once(uid): pos["sent"] = True; return
            q = self.price_fn(ev, pos)
            if not q:
                pos["missed"] = True; self.n["missed"] += 1
                text, ok, meta = AS.build_missed(SYM, name, side, i_ts + pd.Timedelta(minutes=1), why="không có giá CFD")
                AS.write(SYM, name, "MISSED", text, ok, meta, AS._local(i_ts)); 
                if self.save_fn: self.save_fn()
                return
            entry = q["ask"] if pos["dir"] > 0 else q["bid"]
            sl = entry - prm["sl"] if pos["dir"] > 0 else entry + prm["sl"]
            tp = entry + prm["tp"] if pos["dir"] > 0 else entry - prm["tp"]
            tnow = i_ts + pd.Timedelta(minutes=1)
            text, ok, meta = AS.build(SYM, name, side, round(entry, 2), round(sl, 2), round(tp, 2), ts=tnow, use_bias=self.use_bias)
            pos["sent"] = True; pos["alert"] = dict(id=meta["id"], entry=round(entry, 2), sl=round(sl, 2), tp=round(tp, 2), src=q.get("src", "MT5"))
            AS.write(SYM, name, "ENTER", text, ok, meta, AS._local(tnow), dict(entry=entry, sl=sl, tp=tp, price_src=q.get("src", "MT5"), bar=pos["i_ts"]))
            self.n["enter"] += 1
            if self.save_fn: self.save_fn()
        elif ev["type"] == "EXIT":
            if pos.get("missed") or not pos.get("alert"): return
            uid = "%s|%s|X" % (name, pos["i_ts"])
            if not self._once(uid): return
            a = pos["alert"]; late = bool(ev.get("late"))
            R = ev["pnl"] / prm["sl"]
            text, ok, meta = AS.build_outcome(SYM, name, side, a["entry"], a["sl"], a["tp"], ev["why"], round(ev["px"], 2), R=R, ts=ts + pd.Timedelta(minutes=1), tid=a["id"], late=late)
            AS.write(SYM, name, "EXIT", text, ok, meta, AS._local(ts + pd.Timedelta(minutes=1)), dict(why=ev["why"], pnl=ev["pnl"], R=R, late=late, px=ev["px"]))
            self.n["exit"] += 1
            if self.save_fn: self.save_fn()

# ---------------------------------------------------------------- gia luc bao (live)
def live_price(ev, pos):
    t = C.tick()
    if t:
        return dict(bid=t["bid"], ask=t["ask"], src="MT5")
    try:
        import cfd_fallback as CF
        q = CF.quote("XAU")
        if q and not q.get("delayed"):
            return dict(bid=q["px"], ask=q["px"], src=q["src"])
    except Exception: pass
    return None

# ---------------------------------------------------------------- feeds
class Feeds:
    def __init__(self, c, tickdb=None):
        if tickdb: F.SRC = tickdb
        self.gc = [F.MinuteFeed(s, days=c["window_days"] + 3) for s in c["gc_contracts"]]
        self.es = [F.MinuteFeed(s, days=c["window_days"] + 3) for s in c["es_contracts"]]
    def refresh(self, upto_ms=None):
        for fd in self.gc + self.es: fd.refresh(upto_ms)
    def fut_last_ms(self):
        v = [fd.last_tick_ms() for fd in self.gc]; v = [x for x in v if x]
        return max(v) if v else None
    def frames(self):
        g = [(fd.frame(), fd.sym) for fd in self.gc]; g = [(d, n) for d, n in g if d is not None]
        e = [(fd.frame(), fd.sym) for fd in self.es]; e = [(d, n) for d, n in e if d is not None]
        if not g or not e: return None, None
        return F.stitch(g)[0], F.stitch(e)[0]

def make_table(x, f, fa, end_ts, window_days=22, events=None):
    st = T.window_start(end_ts, window_days)
    x = x[(x.index >= st) & (x.index <= end_ts)]
    f = f[f.index >= st]; fa = fa[fa.index >= st]
    return T.build_table(x, f, fa, events=events)

# ---------------------------------------------------------------- live
def pid_alive(pid):
    try:
        import ctypes
        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))
        if not h: return False
        ctypes.windll.kernel32.CloseHandle(h); return True
    except Exception: return False

def take_lock():
    try:
        if os.path.exists(LOCK):
            old = int(open(LOCK).read().strip() or 0)
            if old and old != os.getpid() and pid_alive(old):
                return False
        open(LOCK, "w").write(str(os.getpid())); return True
    except Exception: return True

def status(**kw):
    kw.update(ts=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), pid=os.getpid(), mode="preview")
    try: jdump(STATUS, kw)
    except Exception: pass

def cycle(S):
    c = S["cfg"]; now = pd.Timestamp.now(tz="UTC")
    x, info = C.update(days=c["cfd_days"])
    if x is None or len(x) == 0:
        status(state="cho_mt5", note="MT5 chua tra nen M1 (terminal tat hoac chua dang nhap)", last_bar=S["state"].get("last_bar_ts")); return
    last_closed = now.floor("min") - pd.Timedelta(minutes=1)
    x = x[x.index <= last_closed]
    latest = x.index[-1]; st = S["state"]
    lb = K.parse(st["last_bar_ts"]) if st.get("last_bar_ts") else None
    if lb is None:
        st["last_bar_ts"] = K.iso(latest); st["started"] = K.iso(now); K.save_state(STATE, st)
        log("KHOI TAO tai nen %s (khong xu ly lich su)" % st["last_bar_ts"]); lb = latest
    if latest <= lb:
        status(state="cho_nen_moi", last_bar=K.iso(lb), open=_open(st), note="chua co nen M1 moi"); return
    bar_end = latest + pd.Timedelta(minutes=1)
    S["feeds"].refresh()
    fl = S["feeds"].fut_last_ms()
    fut_ok_time = fl is not None and fl >= bar_end.value // 10**6
    if not fut_ok_time and (now - bar_end).total_seconds() < c["fut_grace_s"] and (latest - lb) <= pd.Timedelta(minutes=2):
        return  # cho tick cua phut vua dong ghi xong
    f, fa = S["feeds"].frames()
    if f is None:
        status(state="thieu_tickdb", note="khong co du lieu TickDb GC/ES", last_bar=K.iso(lb)); log("thieu TickDb"); return
    t0 = time.time()
    D = make_table(x, f, fa, latest, c["window_days"], events=T.load_events())
    sigs = SG.build_all(D)
    k0 = int(D.index.searchsorted(lb, side="right")); k1 = len(D)
    if k0 >= k1:
        st["last_bar_ts"] = K.iso(latest); K.save_state(STATE, st); return
    if lb < D.index[0]: log("canh bao: state cu hon cua so bang, xu ly tu dau cua so")
    gap = k1 - k0
    em = S["emitter"]
    p = {k: SG.PROGS[k] for k in c["systems"]}
    K.run_bars(st, D, sigs, p, k0, k1, lambda ts: pd.Timestamp.now(tz="UTC"), c["stale_min"] * 60, em)
    K.save_state(STATE, st)
    fut_ok_last = bool(D.fut_ok.iloc[-1]) if "fut_ok" in D else None
    status(state="chay", last_bar=st["last_bar_ts"], bars=gap, took_s=round(time.time() - t0, 1), fut_ok=fut_ok_last, fut_last_tick=(pd.Timestamp(fl, unit="ms", tz="UTC").strftime("%H:%M:%S") if fl else None),
           open=_open(st), counts=em.n)
    if gap > 3: log("BU %d nen (%s -> %s) enter=%d exit=%d bo_lo=%d" % (gap, D.index[k0], D.index[k1-1], em.n["enter"], em.n["exit"], em.n["missed"]))

def _open(st):
    return {k: dict(dir=v["pos"]["dir"], i_ts=v["pos"]["i_ts"], j_ts=v["pos"]["j_ts"], missed=v["pos"].get("missed")) for k, v in st["systems"].items() if v.get("pos")}

def main():
    if not take_lock(): print("da co engine khac chay"); return
    c = cfg(); log("START pid=%d mode=preview stale=%dm" % (os.getpid(), c["stale_min"]))
    st = K.load_state(STATE) or K.new_state()
    S = dict(cfg=c, state=st, feeds=Feeds(c))
    S["emitter"] = Emitter(st, live_price, use_bias=True, save_fn=lambda: K.save_state(STATE, st),
                           missed_since=pd.Timestamp.now(tz="UTC") - pd.Timedelta(hours=c["missed_log_hours"]))
    last_cfg = 0
    while True:
        try:
            cycle(S)
        except Exception as e:
            log("LOI cycle: %s" % traceback.format_exc().replace("\n", " | ")[:900])
            status(state="loi", note=type(e).__name__)
        time.sleep(S["cfg"]["poll_s"])

if __name__ == "__main__":
    main()
