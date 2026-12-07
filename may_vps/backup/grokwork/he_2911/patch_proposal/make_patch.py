import io, re
H = r"C:\GrokWork\he_2911"
def rd(n): return io.open(H + "\\" + n, encoding="utf-8", newline="").read()
def sub(s, old, new):
    nl = "\r\n" if "\r\n" in s else "\n"
    old = old.replace("\n", nl); new = new.replace("\n", nl)
    assert s.count(old) == 1, (old[:60], s.count(old))
    return s.replace(old, new)
# ---- he_cfd.py
s = rd("he_cfd.py")
s = sub(s, '_m = {"m": None, "t": 0.0, "off_h": 0, "err": None}',
 '_m = {"m": None, "t": 0.0, "off_h": 0, "err": None, "off_meas": None}\nFIXED_OFF = 0   # gio server Exness demo = GMT+0 (da kiem 07/12/2026: tick.time - utc = 0.00h). he_run.main() co the ghi de bang cfg["server_off_h"].')
s = sub(s, '''        if t is not None and t.time > 0:
            _m["off_h"] = int(round((t.time - time.time()) / 3600.0))
''', '''        if t is not None and t.time > 0:
            # CHI DO de ghi nhan: tick cuoi cua cuoi tuan/ngoai gio la tick CU nen (tick.time - utc) co the = -22h (loi 07/12/2026).
            _m["off_meas"] = int(round((t.time - time.time()) / 3600.0))
        if FIXED_OFF is not None: _m["off_h"] = int(FIXED_OFF)
        elif _m["off_meas"] is not None and -1 <= _m["off_meas"] <= 3: _m["off_h"] = _m["off_meas"]
''')
io.open("he_cfd.py", "w", encoding="utf-8", newline="").write(s)
# ---- he_run.py
s = rd("he_run.py")
s = sub(s, '''    x = C.update(m, sym, c["cfd_days"], os.path.join(STATE_DIR, "cfd_%s.pkl" % asset))
    if x is None or len(x) == 0: return dict(asset=asset, state="cho_nen_cfd")
''', '''    cpath = os.path.join(STATE_DIR, "cfd_%s.pkl" % asset)
    x = C.update(m, sym, c["cfd_days"], cpath)
    if x is None or len(x) == 0: return dict(asset=asset, state="cho_nen_cfd")
    if x.index[-1] > now + pd.Timedelta(minutes=5):   # nen o tuong lai = lech gio server -> cache hong: xoa de dung lai tu dau
        log("CACHE_HONG %s: nen cuoi %s > now %s (off_h=%s) -> xoa %s" % (asset, x.index[-1], now, C.server_offset_h(), cpath))
        try: os.remove(cpath)
        except Exception: pass
        return dict(asset=asset, state="cache_loi_gio", off_h=C.server_offset_h())
''')
s = sub(s, '''    gc, es = S["frames"]
    if gc is None: return dict(asset=asset, state="thieu_tickdb")
''', '''    gc, es = S["frames"]
    if gc is None: return dict(asset=asset, state="thieu_tickdb")
    fut_age = None if fl is None else (bar_end.value // 10**6 - fl) / 1000.0   # tick futures cuoi cu bao nhieu giay so voi cuoi nen
    fut_stale = dry_from is None and (fut_age is None or fut_age > c.get("fut_max_age_s", 600))
''')
s = sub(s, '''            elif dry_from is None and (now - entry).total_seconds() > c["stale_s"]: ev["skip"] = "tre"
''', '''            elif fut_stale: ev["skip"] = "futures_cu"   # khong vao lenh khi tick futures cu hon fut_max_age_s (mac dinh 600 s)
            elif dry_from is None and (now - entry).total_seconds() > c["stale_s"]: ev["skip"] = "tre"
''')
s = sub(s, '''    return dict(asset=asset, state="chay", last_bar=str(latest), bars=k1 - k0, csv_moi=n_new, fut_ok=bool(D.fut_ok.iloc[-1]), tin_hieu_tu=str(warm))''',
 '''    return dict(asset=asset, state="chay", last_bar=str(latest), bars=k1 - k0, csv_moi=n_new, fut_ok=bool(D.fut_ok.iloc[-1]), fut_cu=bool(fut_stale), tin_hieu_tu=str(warm))''')
s = sub(s, '''    log("START pid=%d mode=%s" % (os.getpid(), c["mode"]));''', '''    C.FIXED_OFF = c.get("server_off_h", 0)   # None = tu do (chi nhan -1..3)
    log("START pid=%d mode=%s server_off_h=%s" % (os.getpid(), c["mode"], C.FIXED_OFF));''')
io.open("he_run.py", "w", encoding="utf-8", newline="").write(s)
print("ok")
