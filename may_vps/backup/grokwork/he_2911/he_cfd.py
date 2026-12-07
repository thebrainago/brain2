# -*- coding: utf-8 -*-
"""he_cfd.py - doc nen M1 + gia CFD tu terminal MT5 DEMO Exness (C:\\Program Files\\MetaTrader 5) qua goi MetaTrader5. CHI DOC:
khong dang nhap, khong gui lenh, khong khoi dong terminal (neu terminal demo khong chay -> None).
Tu choi chay neu tai khoan dang mo KHONG phai tai khoan demo cau hinh (bao ve tai khoan real).
Gio server Exness = GMT+0; offset do bang tick (round gio) va ghi vao status."""
import os, time, subprocess, numpy as np, pandas as pd
EXE = r"C:\Program Files\MetaTrader 5\terminal64.exe"
_m = {"m": None, "t": 0.0, "off_h": 0, "err": None, "off_meas": None}
FIXED_OFF = 0   # gio server Exness demo = GMT+0 (da kiem 07/12/2026: tick.time - utc = 0.00h). he_run.main() co the ghi de bang cfg["server_off_h"].

def demo_running():
    try:
        out = subprocess.check_output(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
            "Get-CimInstance Win32_Process -Filter \"Name='terminal64.exe'\" | ForEach-Object { $_.ExecutablePath }"],
            stderr=subprocess.DEVNULL, timeout=20, creationflags=0x08000000).decode("utf-8", "replace")
        return any(l.strip().lower() == EXE.lower() for l in out.splitlines())
    except Exception:
        return False

def connect(login, symbols):
    m = _m["m"]
    try:
        if m is not None and m.terminal_info() is not None and m.account_info() is not None and m.account_info().login == login:
            return m
    except Exception:
        pass
    if time.time() - _m["t"] < 20: return None
    _m["t"] = time.time(); _m["m"] = None
    if not demo_running(): _m["err"] = "terminal demo khong chay"; return None
    try:
        import MetaTrader5 as mt5
        if not mt5.initialize(path=EXE, timeout=20000): _m["err"] = "initialize %s" % (mt5.last_error(),); return None
        a = mt5.account_info()
        if a is None or a.login != login or a.trade_mode != 0:   # 0 = ACCOUNT_TRADE_MODE_DEMO
            _m["err"] = "tai khoan khong phai demo cau hinh"; mt5.shutdown(); return None
        for s in symbols:
            if mt5.symbol_info(s) is None: _m["err"] = "thieu symbol %s" % s; return None
            if not mt5.symbol_info(s).visible: mt5.symbol_select(s, True)
        _m["m"] = mt5; _m["err"] = None
        t = mt5.symbol_info_tick(symbols[0])
        if t is not None and t.time > 0:
            # CHI DO de ghi nhan: tick cuoi cua cuoi tuan/ngoai gio la tick CU nen (tick.time - utc) co the = -22h (loi 07/12/2026).
            _m["off_meas"] = int(round((t.time - time.time()) / 3600.0))
        if FIXED_OFF is not None: _m["off_h"] = int(FIXED_OFF)
        elif _m["off_meas"] is not None and -1 <= _m["off_meas"] <= 3: _m["off_h"] = _m["off_meas"]
        return mt5
    except Exception as e:
        _m["err"] = repr(e); return None

def server_offset_h(): return _m["off_h"]

def fetch(m, sym, count, pos=1):
    try:
        r = m.copy_rates_from_pos(sym, m.TIMEFRAME_M1, pos, int(count))
    except Exception:
        return None
    if r is None or len(r) == 0: return None
    idx = pd.to_datetime(np.asarray(r["time"]) - _m["off_h"] * 3600, unit="s", utc=True)
    df = pd.DataFrame({"open": r["open"], "high": r["high"], "low": r["low"], "close": r["close"],
                       "spread": r["spread"].astype(float), "tick_volume": r["tick_volume"].astype(float)}, index=idx)
    return df[~df.index.duplicated()].sort_index()

def tick(m, sym):
    try:
        t = m.symbol_info_tick(sym)
        if t is None or not (t.bid > 0 and t.ask > 0): return None
        return dict(bid=float(t.bid), ask=float(t.ask), time=int(t.time))
    except Exception:
        return None

def open_by_magic(m, sym, magic):
    try:
        ps = m.positions_get(symbol=sym) or ()
        return [p for p in ps if p.magic == magic]
    except Exception:
        return None

def maxbars(m):
    try: return int(m.terminal_info().maxbars)
    except Exception: return 5000

def update(m, sym, days, cache_path):
    """Cache nen M1 tren dia (gioi han 'Max bars in chart' cua terminal): lan dau lay toi da co the, sau do chi lay phan moi."""
    try: c = pd.read_pickle(cache_path)
    except Exception: c = None
    cap = max(maxbars(m) - 10, 100)
    if c is None or len(c) < 100:
        n = fetch(m, sym, min(int(days * 1440 * 1.05), cap))
    else:
        gap_min = int((pd.Timestamp.now(tz="UTC") - c.index[-1]).total_seconds() / 60) + 5
        n = fetch(m, sym, min(max(gap_min, 30), cap))
    if n is None: return c
    c2 = n if c is None else pd.concat([c[c.index < n.index[0]], n])
    c2 = c2[~c2.index.duplicated(keep="last")].sort_index()
    c2 = c2[c2.index >= c2.index[-1] - pd.Timedelta(days=days + 2)]
    tmp = cache_path + ".tmp"; c2.to_pickle(tmp); os.replace(tmp, cache_path)
    return c2

def last_out_utc(m, magic, hours=3):
    """gio (UTC, epoch giay) cua deal DONG gan nhat cua magic trong 'hours' gio; None neu khong co."""
    try:
        import datetime as _dt
        now = _dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(hours=_m["off_h"])
        ds = m.history_deals_get(now - _dt.timedelta(hours=hours), now + _dt.timedelta(hours=1)) or ()
        t = [d.time for d in ds if d.magic == magic and d.entry in (1, 2)]
        return (max(t) - _m["off_h"] * 3600) if t else None
    except Exception:
        return None
