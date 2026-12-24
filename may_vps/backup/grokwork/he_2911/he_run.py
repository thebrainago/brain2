# -*- coding: utf-8 -*-
"""he_run.py - bo sinh tin hieu LIVE cho 'He giao dich da chot 29/11/2026' (sach CAN BANG) -> CSV diem vao cho EA BRAIN_XuLiLenh_r5L
tren terminal MT5 DEMO Exness. Khong gui Telegram, khong dat lenh (EA tren demo moi dat lenh).
Luong: TickDb Fxaurum GC/ES (chi doc, he_feat tang dan) + nen M1 CFD Exness demo (he_cfd, chi doc) -> se_table.build_table (y research)
-> tin hieu tung he (se_signals / se_sig_v3, nguyen van research) -> loc adx/phien/tin tuc + fut_ok -> CSV Common\\Files\\he2911\\<he>.csv.
Chay:  pythonw he_run.py            (live)
       python  he_run.py --dry 24   (replay 24 gio gan nhat, ghi CSV vao .\\dry\\, khong dung CSV live)"""
import os, sys, json, time, traceback, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import se_signals as SG, se_sig_v3 as S3, se_table as T, se_feat as F, he_feat as HF, he_cfd as C
from he_systems import SYSTEMS
import he_layer as LY   # lop quan ly chung: tran lot + trailing theo symbol (02/12/2026)
try:
    import he_trail as TR   # trailing tung lenh (09/12/2026, config trail_pertrade, mode off/shadow/live)
except Exception:
    TR = None

STATE_DIR = os.path.join(HERE, "state"); os.makedirs(STATE_DIR, exist_ok=True)
STATE = os.path.join(STATE_DIR, "he_state.json"); STATUS = os.path.join(STATE_DIR, "status.json"); LOCK = os.path.join(STATE_DIR, "he_run.lock")
LOG = os.path.join(HERE, "he_run.log"); SIGLOG = os.path.join(STATE_DIR, "signals.jsonl")

def cfg():
    return json.load(open(os.path.join(HERE, "he_config.json"), encoding="utf-8"))
def lots():
    try: return json.load(open(os.path.join(HERE, "he_lots.json"), encoding="utf-8"))["lots"]
    except Exception: return {}
def log(msg):
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 3_000_000: os.replace(LOG, LOG + ".1")
        with open(LOG, "a", encoding="utf-8") as f: f.write("%s %s\n" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg))
    except Exception: pass
def jdump(p, o):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(o, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)
def jload(p, d=None):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d

def common_dir():
    return os.path.join(os.environ.get("APPDATA", ""), "MetaQuotes", "Terminal", "Common", "Files")

# ------------------------------------------------------------------ tin hieu tung he (giong cands.build_sig)
def build_sigs(D, asset):
    out = {}; cache = {}; v3 = None
    for nm, p in SYSTEMS.items():
        if p["asset"] != asset: continue
        k = p["kind"]
        if k in ("single", "pair"):
            if v3 is None: v3 = {n: f for n, f in S3.specs(asset)}
            raw = lambda n: np.asarray(v3[n](D), dtype=np.int8)
            s = raw(p["a"]) if k == "single" else SG.combine(raw(p["a"]), raw(p["b"]), p["W"])
        elif k == "pair5":
            s = SG.pair_sig(D, p["a"], p["b"], asset)
        else:
            fn = {"new": SG.specs1, "new2": SG.specs2, "new3": SG.specs3, "new4": SG.specs4}[k]
            if k not in cache: cache[k] = fn(D)
            s = cache[k][p["a"]]
        s = S3.filters(D, s, p["adx"], p["sess"], asset)
        ok = D.fut_ok.values.astype(bool)
        out[nm] = np.where(ok, s, 0).astype(np.int64)
    return out

# ------------------------------------------------------------------ CSV
HDR = "thoi_gian,ma,chieu,gia,nguon,lot\r\n"
def csv_path(c, nm, dry):
    d = os.path.join(HERE, "dry") if dry else os.path.join(common_dir(), c["csv_subdir"])
    os.makedirs(d, exist_ok=True); return os.path.join(d, nm + ".csv")
def csv_append(path, row):
    new = not os.path.exists(path)
    for _ in range(20):
        try:
            with open(path, "a", newline="") as f:
                if new: f.write(HDR)
                f.write(row + "\r\n")
            return True
        except PermissionError:
            time.sleep(0.2)
    return False

# ------------------------------------------------------------------ feeds
class Feeds:
    def __init__(self, c):
        src = c.get("tickdb") or os.path.join(os.environ.get("LOCALAPPDATA", ""), "FxaurumRithmic", "TickDb")
        d = c["window_days"] + 1
        self.gc = [HF.IncFeed(s, d, src) for s in c["gc_contracts"]]
        self.es = [HF.IncFeed(s, d, src) for s in c["es_contracts"]]
    def refresh(self):
        for fd in self.gc + self.es: fd.refresh()
    def last_ms(self, which):
        v = [fd.last_tick_ms() for fd in (self.gc if which == "gc" else self.es)]; v = [x for x in v if x]
        return max(v) if v else None
    def first_ms(self):
        v = [fd.first_ms() for fd in self.gc + self.es]; v = [x for x in v if x]
        return max(v) if v else None   # can CA HAI co du lieu
    def frames(self):
        g = [(fd.frame(), fd.sym) for fd in self.gc]; g = [(d, n) for d, n in g if d is not None and len(d)]
        e = [(fd.frame(), fd.sym) for fd in self.es]; e = [(d, n) for d, n in e if d is not None and len(d)]
        if not g or not e: return None, None
        return F.stitch(g)[0], F.stitch(e)[0]

def make_table(x, f, fa, end_ts, window_days, tick):
    st = T.window_start(end_ts, window_days)
    x = x[(x.index >= st) & (x.index <= end_ts)]
    return T.build_table(x, f[f.index >= st], fa[fa.index >= st], events=T.load_events(), tick=tick)

# ------------------------------------------------------------------ mot vong
def ram_ok(c):
    try:
        import ctypes
        class MS(ctypes.Structure):
            _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("tp", ctypes.c_ulonglong), ("ap", ctypes.c_ulonglong),
                        ("tf", ctypes.c_ulonglong), ("af", ctypes.c_ulonglong), ("tv", ctypes.c_ulonglong), ("av", ctypes.c_ulonglong), ("ae", ctypes.c_ulonglong)]
        m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        free = m.ap / 2**20; commit = 100.0 * (m.tf - m.af) / max(m.tf, 1)
        return free, commit
    except Exception:
        return None, None

def process_asset(S, asset, now, dry_from=None):
    c = S["cfg"]; m = S["mt5"]; sym = c["symbols"][asset]; st = S["state"]; L = S["lots"]
    cpath = os.path.join(STATE_DIR, "cfd_%s.pkl" % asset)
    x = C.update(m, sym, c["cfd_days"], cpath)
    if x is None or len(x) == 0: return dict(asset=asset, state="cho_nen_cfd")
    if x.index[-1] > now + pd.Timedelta(minutes=5):   # nen o tuong lai = lech gio server -> cache hong: xoa de dung lai tu dau
        log("CACHE_HONG %s: nen cuoi %s > now %s (off_h=%s) -> xoa %s" % (asset, x.index[-1], now, C.server_offset_h(), cpath))
        try: os.remove(cpath)
        except Exception: pass
        return dict(asset=asset, state="cache_loi_gio", off_h=C.server_offset_h())
    last_closed = now.floor("min") - pd.Timedelta(minutes=1)
    x = x[x.index <= last_closed]
    latest = x.index[-1]
    key = "last_bar_" + asset
    lb = pd.Timestamp(st[key]) if st.get(key) else None
    if dry_from is not None: lb = dry_from
    if lb is None:
        st[key] = latest.isoformat(); log("KHOI TAO %s tai nen %s (khong xu ly lich su)" % (asset, latest)); return dict(asset=asset, state="khoi_tao")
    if latest <= lb: return dict(asset=asset, state="cho_nen_moi", last_bar=str(lb))
    bar_end = latest + pd.Timedelta(minutes=1)
    fl = S["feeds"].last_ms("gc" if asset == "XAU" else "es")
    if dry_from is None and (fl is None or fl < bar_end.value // 10**6) and (now - bar_end).total_seconds() < c["fut_grace_s"]:
        return dict(asset=asset, state="cho_tick_futures")
    gc, es = S["frames"]
    if gc is None: return dict(asset=asset, state="thieu_tickdb")
    fut_age = None if fl is None else (bar_end.value // 10**6 - fl) / 1000.0   # tick futures cuoi cu bao nhieu giay so voi cuoi nen
    fut_stale = dry_from is None and (fut_age is None or fut_age > c.get("fut_max_age_s", 600))
    f, fa = (gc, es) if asset == "XAU" else (es, gc)
    tick = S["info"][asset]["point"]
    D = make_table(x, f, fa, latest, c["window_days"], tick)
    sigs = build_sigs(D, asset)
    k0 = int(D.index.searchsorted(lb, side="right")); k1 = len(D)
    fm = S["feeds"].first_ms(); warm = pd.Timestamp(fm, unit="ms", tz="UTC") + pd.Timedelta(minutes=S.get("warm", c["warmup_min"])) if fm else None
    off = C.server_offset_h(); n_new = 0
    for k in range(k0, k1):
        ts = D.index[k]; entry = ts + pd.Timedelta(minutes=1)
        for nm, s in sigs.items():
            d = int(s[k])
            if d == 0: continue
            p = SYSTEMS[nm]; lot = float(L.get(nm, 0) or 0)
            ev = dict(sys=nm, asset=asset, bar=str(ts), entry_utc=str(entry), dir=d, close=float(D.close.values[k]), lot=lot)
            if warm is None or ts < warm: ev["skip"] = "khoi_dong_du_lieu"
            elif fut_stale: ev["skip"] = "futures_cu"   # khong vao lenh khi tick futures cu hon fut_max_age_s (mac dinh 600 s)
            elif dry_from is None and (now - entry).total_seconds() > c["stale_s"]: ev["skip"] = "tre"
            elif lot <= 0: ev["skip"] = "chua_co_lot"
            elif nm in (c.get("disabled_systems") or []): ev["skip"] = "he_tat"   # GB97 24/12/2026: he bi tat qua he_config.json disabled_systems
            elif entry.hour in ((c.get("entry_block_utc_hours") or {}).get(nm) or []): ev["skip"] = "chan_gio"; log("CHAN GIO %s %s entry_utc=%s (chan gio UTC %s)" % (nm, "MUA" if d > 0 else "BAN", entry, (c.get("entry_block_utc_hours") or {}).get(nm)))   # GB97 24/12/2026
            elif dry_from is None:
                ps = C.open_by_magic(m, sym, p["magic"])
                if ps: ev["skip"] = "dang_co_vi_the"   # giong engine: 1 ro/he tai mot thoi diem
                elif p["type"] == "basket":
                    lo = C.last_out_utc(m, p["magic"])
                    if lo is not None and ts.value // 10**9 - lo < 30 * 60: ev["skip"] = "cooldown_30p"   # engine cd=30 sau khi dong ro
            if "skip" not in ev and dry_from is None:
                why = LY.cap_block(c, m, asset, sym, lot)   # tran TONG lot cac he tren symbol; bi chan = bo ca ro
                if why: ev["skip"] = why; log("BO RO %s %s %s: %s" % (nm, "MUA" if d > 0 else "BAN", ts, why))
            if "skip" not in ev:
                srv = (entry + pd.Timedelta(hours=off)).tz_localize(None).strftime("%Y.%m.%d %H:%M:%S")
                row = "%s,%s,%d,%.3f,%s,%.2f" % (srv, sym, d, D.close.values[k], nm, lot)
                ev["csv"] = row; ev["ok"] = csv_append(csv_path(c, nm, dry_from is not None), row); n_new += 1
                if dry_from is None and ev["ok"]: LY.cap_note(asset, lot)
            with open(SIGLOG if dry_from is None else os.path.join(HERE, "dry", "signals_dry.jsonl"), "a", encoding="utf-8") as fh:
                fh.write(json.dumps(ev, ensure_ascii=False) + "\n")
            if "skip" not in ev: log("TIN %s %s %s -> %s" % (nm, "MUA" if d > 0 else "BAN", ts, ev["csv"]))
    if dry_from is None: st[key] = latest.isoformat()
    return dict(asset=asset, state="chay", last_bar=str(latest), bars=k1 - k0, csv_moi=n_new, fut_ok=bool(D.fut_ok.iloc[-1]), fut_cu=bool(fut_stale), tin_hieu_tu=str(warm))

def connect(S):
    c = S["cfg"]; syms = list(c["symbols"].values())
    m = C.connect(int(c["demo_login"]), syms)
    if m is None: return None
    S["mt5"] = m
    for a, sname in c["symbols"].items():
        si = m.symbol_info(sname); S["info"][a] = dict(point=si.point, contract=si.trade_contract_size, vmin=si.volume_min, step=si.volume_step)
    return m

def cycle(S, dry_from=None):
    now = pd.Timestamp.now(tz="UTC")
    if connect(S) is None:
        return dict(state="cho_mt5_demo", note=C._m.get("err"))
    t0 = time.time()
    S["feeds"].refresh(); S["frames"] = S["feeds"].frames()
    S["lots"] = lots()
    if S.get("_lots") != S["lots"]:
        log("LOTS lot_mult=%s %s" % (S["cfg"].get("lot_mult"), json.dumps(S["lots"], ensure_ascii=False)))
        S["_lots"] = dict(S["lots"])
    res = [process_asset(S, a, now, dry_from) for a in ("XAU", "US500")]
    return dict(state="chay", took_s=round(time.time() - t0, 1), assets=res, server_off_h=C.server_offset_h(),
                lots=S["lots"], lot_mult=S["cfg"].get("lot_mult"),
                fut_last={k: (pd.Timestamp(v, unit="ms", tz="UTC").strftime("%H:%M:%S") if v else None) for k, v in (("gc", S["feeds"].last_ms("gc")), ("es", S["feeds"].last_ms("es")))})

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
            if old and old != os.getpid() and pid_alive(old): return False
        open(LOCK, "w").write(str(os.getpid())); return True
    except Exception: return True

_CQ = {"mod": None, "err": 0}
def cfd_quotes_write(c):
    p = c.get("cfd_quotes_py", r"C:\GrokWork\idx_alerts\cfd_quotes.py")
    if not p or not os.path.exists(p): return
    try:
        if _CQ["mod"] is None:
            import importlib.util
            sp = importlib.util.spec_from_file_location("cfd_quotes", p); mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
            _CQ["mod"] = mod
        _CQ["mod"].write(C._m.get("m"), C._m.get("err"), writer="he_run")
    except Exception as e:
        _CQ["err"] += 1
        if _CQ["err"] <= 3: log("cfd_quotes loi: %s" % repr(e)[:300])

def main():
    c = cfg()
    if len(sys.argv) >= 3 and sys.argv[1] == "--dry":
        os.makedirs(os.path.join(HERE, "dry"), exist_ok=True)
        hrs = float(sys.argv[2]); S = dict(cfg=c, state={}, feeds=Feeds(c), info={}, lots={})
        if len(sys.argv) >= 5 and sys.argv[3] == "--warm": S["warm"] = int(sys.argv[4])
        r = cycle(S, dry_from=pd.Timestamp.now(tz="UTC").floor("min") - pd.Timedelta(hours=hrs))
        print(json.dumps(r, ensure_ascii=False, indent=1)); return
    if not take_lock(): print("da co he_run khac"); return
    st = jload(STATE, {}) or {}
    S = dict(cfg=c, state=st, feeds=Feeds(c), info={}, lots={})
    C.FIXED_OFF = c.get("server_off_h", 0)   # None = tu do (chi nhan -1..3)
    log("START pid=%d mode=%s server_off_h=%s" % (os.getpid(), c["mode"], C.FIXED_OFF)); log("LAYER cau hinh %s" % json.dumps(LY.L(c)))
    log("GB97 disabled_systems=%s entry_block_utc_hours=%s" % (json.dumps(c.get("disabled_systems")), json.dumps(c.get("entry_block_utc_hours"))))
    while True:
        try:
            r = cycle(S)
            jdump(STATE, st)
        except Exception as e:
            log("LOI cycle: %s" % traceback.format_exc().replace("\n", " | ")[:1200]); r = dict(state="loi", note=type(e).__name__)
        free, commit = ram_ok(c)
        r.update(ts=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), pid=os.getpid(), free_mb=round(free or 0), commit_pct=round(commit or 0, 1))
        try: jdump(STATUS, r)
        except Exception: pass
        end = time.time() + c["poll_s"]
        while True:                      # gia CFD Exness cho tin Telegram (idx_alerts\cfd_quotes.py), 5 s/lan, dung chung ket noi demo
            cfd_quotes_write(c)
            try: LY.tick(c, C._m.get("m"))              # trailing chung theo symbol (~5 s), chi demo
            except Exception as e: log("layer loi: %s" % repr(e)[:200])
            try:
                if TR is not None: TR.tick(c, C._m.get("m"), LY)   # SL broker theo tung lenh (chi 5 he, khong re-entry)
            except Exception as e: log("trail_pertrade loi: %s" % repr(e)[:200])
            rem = end - time.time()
            if rem <= 0: break
            time.sleep(min(5.0, rem))

if __name__ == "__main__":
    main()
