# -*- coding: utf-8 -*-
"""cfd_quotes.py (VPS 01/12/2026) - gia CFD cho tin Telegram lay tu terminal MT5 DEMO Exness (CHI DOC).
Thay idx_mt5_quotes.py (XM) cua may nha. Ghi C:\\GrokWork\\idx_alerts\\mt5_quotes.json cung schema cu
(quotes.XAU / quotes.US500: ok, symbol, px=mid, bid, ask, t=gio tick UTC+7, ...) de alert_fmt / xm_basis / idx_basis /
tg_sender*.ps1 doc nhu truoc, va them khoi "basis": basis = gia futures live (scid gc_feed/es_feed, hop dong active)
- mid CFD Exness, do TUNG LAN (khong offset co dinh). Thieu / cu (>60 s) / lech gio -> ok=false, ghi "KHÔNG CÓ".
An toan: chi gan vao C:\\Program Files\\MetaTrader 5\\terminal64.exe; tu choi neu tai khoan dang mo khong phai demo __REDACTED_ACCOUNT__
(trade_mode != DEMO). Khong dang nhap, khong gui lenh, khong khoi dong terminal (he_watch lo viec do). Khong doc mat khau.
Dung: tao file STOP_CFD canh file nay.
Binh thuong he_run.py (he_2911) goi write() moi 5 s (dung chung ket noi MT5, khong ton them RAM); chay rieng file nay chi khi he_run khong chay."""
import os, sys, json, time, struct, subprocess, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "mt5_quotes.json")
LOG = os.path.join(HERE, "cfd_quotes.log")
HIST = os.path.join(HERE, "cfd_basis_log.jsonl")
STOP = os.path.join(HERE, "STOP_CFD")
EXE = r"C:\Program Files\MetaTrader 5\terminal64.exe"
DEMO_LOGIN = __REDACTED__
SYMS = {"XAU": "XAUUSDm", "US500": "US500m"}
FUT = {"XAU": ("gc", 10.0), "US500": ("es", 100.0)}
LIM = {"XAU": (-20.0, 80.0), "US500": (-80.0, 80.0)}    # GC/ES - CFD hop ly; ngoai khoang -> khong dung
MAX_AGE = 60
FUT_AGE = 150   # 04/12 Anh: bot hay bao KHONG CO gia CFD vi tick futures lech >60s; basis troi cham nen nhan 150s
INTERVAL = 5
EPOCH_US = 2209161600 * 1000000
UTC7 = dt.timedelta(hours=7)
sys.path.insert(0, r"C:\GrokWork\roll")

def now(): return dt.datetime.now()
def log(m):
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 500_000: os.replace(LOG, LOG + ".1")
        with open(LOG, "a", encoding="utf-8") as f: f.write("%s %s\n" % (now().strftime("%Y-%m-%d %H:%M:%S"), m))
    except Exception: pass
def jsave(p, o):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(o, f, ensure_ascii=False, indent=1, default=str)
    for _i in range(5):   # VPS 01/12: file dang bi doc (Windows khoa) -> thu lai, tranh PermissionError
        try:
            os.replace(tmp, p); break
        except PermissionError:
            if _i == 4: raise
            time.sleep(0.1 * (_i + 1))

def demo_running():
    try:
        out = subprocess.check_output(["powershell", "-NoProfile", "-Command",
            "Get-CimInstance Win32_Process -Filter \"Name='terminal64.exe'\" | ForEach-Object { $_.ExecutablePath }"],
            stderr=subprocess.DEVNULL, timeout=20, creationflags=0x08000000).decode("utf-8", "replace")
        return any(l.strip().lower() == EXE.lower() for l in out.splitlines())
    except Exception:
        return False

_M = {"m": None, "t": 0.0, "err": None}
def connect():
    m = _M["m"]
    try:
        if m is not None and m.account_info() is not None and m.account_info().login == DEMO_LOGIN: return m
    except Exception: pass
    if time.time() - _M["t"] < 30: return None
    _M["t"] = time.time(); _M["m"] = None
    if not demo_running(): _M["err"] = "terminal demo khong chay"; return None
    import MetaTrader5 as mt5
    if not mt5.initialize(path=EXE, timeout=20000): _M["err"] = "initialize %s" % (mt5.last_error(),); return None
    a = mt5.account_info()
    if a is None or a.login != DEMO_LOGIN or a.trade_mode != 0:
        _M["err"] = "tai khoan khong phai demo cau hinh -> tu choi"; mt5.shutdown(); return None
    for s in SYMS.values():
        if mt5.symbol_info(s) is not None and not mt5.symbol_info(s).visible: mt5.symbol_select(s, True)
    _M["m"] = mt5; _M["err"] = None; log("ket noi demo %s %s" % (a.login, a.server))
    return mt5

def fut_last(asset):
    """-> (gia, gio UTC+7, ma) ban ghi cuoi cua file scid live (gc_feed/es_feed)."""
    try:
        if asset == "XAU":
            import gc_active as GA; fn = GA.feed_file(); sym = GA.symbol()
        else:
            import idx_active as IA; fn = IA.scid("ES"); sym = os.path.basename(fn).split(".")[0]
        div = FUT[asset][1]; sz = os.path.getsize(fn)
        if sz < 96: return None
        with open(fn, "rb") as f:
            f.seek(56 + ((sz - 56) // 40 - 1) * 40); r = struct.unpack("<qffffIIII", f.read(40))
        t = dt.datetime(1970, 1, 1) + dt.timedelta(microseconds=r[0] - EPOCH_US) + UTC7
        return round(r[4] / div, 2), t, sym
    except Exception as e:
        return None

_last_hist = {}
def build(m, err=None, writer="cfd_quotes"):
    """Anh chup gia Exness + basis futures tung luc. m = module MetaTrader5 da noi (demo) hoac None."""
    d = dict(ts=now().strftime("%Y-%m-%d %H:%M:%S"), tz="UTC+7", source="Exness demo %d" % DEMO_LOGIN, writer=writer, pid=os.getpid(),
             connected=False, server=None, quotes={}, resolved=dict(SYMS), basis={})
    try:
        if m is not None:
            a = m.account_info()
            if a is None or a.login != DEMO_LOGIN or a.trade_mode != 0: raise RuntimeError("khong phai demo")
            d["connected"] = True; d["server"] = a.server
            for asset, sym in SYMS.items():
                q = dict(ok=False, symbol=sym, src="Exness " + sym)
                tk = m.symbol_info_tick(sym)
                if tk is not None and tk.bid > 0 and tk.ask > 0:
                    tt = dt.datetime(1970, 1, 1) + dt.timedelta(milliseconds=int(tk.time_msc)) + UTC7   # server Exness = UTC+0
                    age = (now() - tt).total_seconds()
                    q.update(ok=age <= MAX_AGE, px=round((tk.bid + tk.ask) / 2, 3), bid=tk.bid, ask=tk.ask, last=tk.last,
                             t=tt.strftime("%Y-%m-%d %H:%M:%S"), minute=tt.strftime("%Y-%m-%d %H:%M"), age_s=round(age, 1),
                             broker_tick_time=int(tk.time))
                d["quotes"][asset] = q
        else:
            d["error"] = err or "chua noi terminal demo"
    except Exception as e:
        d["error"] = "loi %s" % type(e).__name__; d["connected"] = False; d["quotes"] = {}
    for asset in SYMS:
        q = d["quotes"].get(asset) or {}; f = fut_last(asset)
        b = dict(ok=False, src="KHÔNG CÓ")
        if f is not None: b.update(fut=f[0], fut_t=f[1].strftime("%Y-%m-%d %H:%M:%S"), fut_sym=f[2])
        if q.get("ok") and f is not None:
            tq = dt.datetime.strptime(q["t"], "%Y-%m-%d %H:%M:%S")
            if (now() - f[1]).total_seconds() <= FUT_AGE and abs((tq - f[1]).total_seconds()) <= FUT_AGE:
                v = round(f[0] - q["px"], 2); lo, hi = LIM[asset]
                if lo <= v <= hi:
                    b.update(ok=True, basis=v, cfd=q["px"], t=q["t"], src="Exness %s %s" % (q["symbol"], tq.strftime("%H:%M:%S")))
                else: b["reason"] = "basis %s ngoai khoang" % v
            else: b["reason"] = "lech gio futures/CFD"
        d["basis"][asset] = b
        mk = now().strftime("%Y-%m-%d %H:%M")
        if b.get("ok") and _last_hist.get(asset) != mk:   # 1 dong/phut de kiem toan basis
            _last_hist[asset] = mk
            try:
                with open(HIST, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(dict(ts=d["ts"], asset=asset, fut=b["fut"], fut_sym=b["fut_sym"], cfd=b["cfd"], basis=b["basis"]), ensure_ascii=False) + "\n")
                if os.path.getsize(HIST) > 3_000_000: os.replace(HIST, HIST + ".1")
            except Exception: pass
    return d

def write(m, err=None, writer="cfd_quotes"):
    d = build(m, err, writer); jsave(OUT, d); return d

def fresh_by_other(max_s=20):
    try:
        d = json.load(open(OUT, encoding="utf-8"))
        return d.get("writer") != "cfd_quotes" and time.time() - os.path.getmtime(OUT) < max_s
    except Exception: return False

def main():
    log("start pid=%s" % os.getpid())
    while not os.path.exists(STOP):
        t0 = time.time()
        if fresh_by_other():          # he_run (he_2911) da ghi gia -> khong noi MT5 lan nua (tiet kiem RAM)
            log("he_run dang ghi gia CFD -> thoat"); return
        try:
            m = connect(); write(m, _M["err"])
        except Exception as e:
            _M["m"] = None; log("loi %s" % type(e).__name__)
        time.sleep(max(0.5, INTERVAL - (time.time() - t0)))
    log("STOP")

if __name__ == "__main__":
    lock = os.path.join(HERE, "cfd_quotes.lock")
    import msvcrt
    fh = open(lock, "a+")
    try: msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError: sys.exit(0)
    try:
        import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception: pass
    main()
