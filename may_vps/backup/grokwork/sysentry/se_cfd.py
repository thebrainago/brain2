# -*- coding: utf-8 -*-
"""se_cfd.py - nen M1 CFD vang, CHI DOC (copy_rates / symbol_info_tick). Khong dang nhap, khong gui lenh, khong khoi dong terminal.
VPS 01/12/2026: nguon = terminal DEMO Exness (C:\\Program Files\\MetaTrader 5, XAUUSDm, tai khoan demo __REDACTED_ACCOUNT__, tu choi neu khong phai demo).
Gio server Exness = UTC+0 (do 01/12) -> nen da la UTC (khong doi Europe/Athens nhu XM). load_csv giu nguyen cho replay CSV XM cu."""
import os, time, subprocess, numpy as np, pandas as pd
EXE = r"C:\Program Files\MetaTrader 5\terminal64.exe"   # VPS: terminal demo Exness
SYMBOL = "XAUUSDm"
DEMO_LOGIN = __REDACTED__
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache", "cfd_m1.pkl")
_mt5 = {"m": None, "t": 0.0}

def xm_running():
    try:
        out = subprocess.check_output(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
            "Get-CimInstance Win32_Process -Filter \"Name='terminal64.exe'\" | ForEach-Object { $_.ExecutablePath }"],
            stderr=subprocess.DEVNULL, timeout=15, creationflags=0x08000000).decode("utf-8", "replace")
        return any(l.strip().lower() == EXE.lower() for l in out.splitlines())
    except Exception:
        return False

def connect():
    """-> module MetaTrader5 da noi vao terminal DANG CHAY, hoac None."""
    m = _mt5["m"]
    try:
        if m is not None and m.terminal_info() is not None and m.symbol_info(SYMBOL) is not None:
            return m
    except Exception:
        pass
    if time.time() - _mt5["t"] < 20: return None
    _mt5["t"] = time.time(); _mt5["m"] = None
    if not xm_running(): return None
    try:
        import MetaTrader5 as mt5
        if not mt5.initialize(path=EXE, timeout=20000): return None
        a = mt5.account_info()
        if a is None or a.login != DEMO_LOGIN or a.trade_mode != 0: mt5.shutdown(); return None   # chi demo
        if mt5.symbol_info(SYMBOL) is None: return None
        if not mt5.symbol_info(SYMBOL).visible: mt5.symbol_select(SYMBOL, True)
        _mt5["m"] = mt5; return mt5
    except Exception:
        return None

def to_utc_index(t_epoch):
    return pd.DatetimeIndex(pd.to_datetime(np.asarray(t_epoch), unit="s", utc=True))   # Exness server = UTC+0

def fetch(count, pos=1):
    """count nen M1 da dong gan nhat (pos=1 bo nen dang chay). -> DataFrame (UTC index) open high low close spread tick_volume | None"""
    m = connect()
    if m is None: return None
    try:
        r = m.copy_rates_from_pos(SYMBOL, m.TIMEFRAME_M1, pos, int(count))
    except Exception:
        return None
    if r is None or len(r) == 0: return None
    idx = to_utc_index(r["time"])
    df = pd.DataFrame({"open": r["open"], "high": r["high"], "low": r["low"], "close": r["close"], "spread": r["spread"].astype(float), "tick_volume": r["tick_volume"].astype(float)}, index=idx)
    df = df[~df.index.isna()]
    df = df[~df.index.duplicated()].sort_index()
    return df

def tick():
    m = connect()
    if m is None: return None
    try:
        t = m.symbol_info_tick(SYMBOL)
        if t is None or not (t.bid > 0 and t.ask > 0): return None
        return dict(bid=float(t.bid), ask=float(t.ask), time=int(t.time))
    except Exception:
        return None

def load_cache():
    try: return pd.read_pickle(CACHE)
    except Exception: return None

def save_cache(df):
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    tmp = CACHE + ".tmp"; df.to_pickle(tmp); os.replace(tmp, CACHE)

def update(days=23):
    """Cap nhat cache M1: lan dau lay ~days ngay, sau do chi lay phan thieu (backfill sau khi may tat). -> (DataFrame|None, info)"""
    c = load_cache(); info = {}
    need = int(days * 1440 * 1.05)
    if c is None or len(c) < 1000:
        n = fetch(need)
        if n is None: return c, dict(err="mt5")
        save_cache(n); return n, dict(full=len(n))
    gap_min = int((pd.Timestamp.now(tz="UTC") - c.index[-1]).total_seconds() / 60) + 5
    n = fetch(min(max(gap_min, 30), need))
    if n is None: return c, dict(err="mt5")
    c2 = pd.concat([c[c.index < n.index[0]], n]) if len(n) else c
    c2 = c2[~c2.index.duplicated(keep="last")].sort_index()
    cut = c2.index[-1] - pd.Timedelta(days=days + 2)
    c2 = c2[c2.index >= cut]
    save_cache(c2); return c2, dict(added=len(n))

def load_csv(fn, start=None):
    """nhu prep_v3.cfd_utc (replay tu CSV xuat tu XM)"""
    x = pd.read_csv(fn, parse_dates=["time"])
    x["t"] = x.time.dt.tz_localize("Europe/Athens", ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC")
    x = x.dropna(subset=["t"]).drop_duplicates("t").set_index("t").sort_index()
    if start: x = x[x.index >= start]
    return x[["open", "high", "low", "close", "spread", "tick_volume"]]
