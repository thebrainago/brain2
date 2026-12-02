# -*- coding: utf-8 -*-
"""patch_vps.py - doi duong dan may nha (C:\\Users\\DUNG, E:\\, D:\\, Sierra) sang VPS va doi nguon CFD XM -> Exness demo.
Chay tren box, sua tai cho cac file trong ../GrokWork va ../user_grokwork. Idempotent; moi lan thay that bai -> bao loi."""
import os, sys, io
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel, pairs, count_ok=None):
    p = os.path.join(R, rel); s = io.open(p, encoding="utf-8", newline="").read()
    NL = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n"); o = s
    for a, b in pairs:
        if b in s: continue                         # da va (idempotent)
        if a not in s:
            if "VPS 01/12" in s or "VPS: " in s: print("  bo qua (da va tay?) %s: %r" % (rel, a[:50])); continue
            sys.exit("KHONG THAY trong %s: %r" % (rel, a[:80]))
        s = s.replace(a, b)
    if s != o: io.open(p, "w", encoding="utf-8", newline="").write(s.replace("\n", NL)); print("patched", rel)
    else: print("unchanged", rel)

TG_HOME = r'TGCFG = r"C:\Users\DUNG\GrokWork\tg_config.json"'
TG_VPS = r'TGCFG = r"C:\Users\Administrator\GrokWork\tg_config.json"'
P("GrokWork/zonewatch/zonewatch.py", [(TG_HOME, TG_VPS),
  ('cfg.get("scid") or r"C:\\SierraChart\\Data\\GCZ6.COMEX.scid"', 'cfg.get("scid") or r"C:\\GrokWork\\feeds\\GCG7.COMEX.scid"')])
P("GrokWork/watch/watchdog.py", [
  ('_GA.scid() if _GA else r"C:\\SierraChart\\Data\\GCZ6.COMEX.scid"', '_GA.scid() if _GA else r"C:\\GrokWork\\feeds\\GCG7.COMEX.scid"'),
  ('LEVELS_JSONL = r"E:\\GrokWork\\fxa_levels_hist\\levels.jsonl"', 'LEVELS_JSONL = r"C:\\GrokWork\\data\\fxa_levels_hist\\levels.jsonl"   # VPS: khong co o E'),
  ('_GA.hist_dir() if _GA else r"E:\\GrokWork\\fxa_hist\\GCZ6"', '_GA.hist_dir() if _GA else r"C:\\GrokWork\\data\\fxa_hist\\GCG7"')])
P("GrokWork/idx_alerts/idx_feed.py", [('MBO_TODAY = r"E:\\GrokWork\\mbo_data"', 'MBO_TODAY = r"C:\\GrokWork\\data\\mbo_data"   # VPS: khong co o E')])
P("GrokWork/macro_filter/macro_filter.py", [('p = Path(r"E:\\GrokWork\\macro_filter")', 'p = Path(r"C:\\GrokWork\\data\\macro_filter")')])
P("GrokWork/macro_filter/macro_line.py", [('    Path(r"E:\\GrokWork\\macro_filter"),\n    Path(r"D:\\GrokWork_spill\\macro_filter"),\n',
                                           '    Path(r"C:\\GrokWork\\data\\macro_filter"),\n')])
P("GrokWork/sysentry/se_feat.py", [('SRC=os.environ.get("SE_TICKDB", r\'C:\\Users\\DUNG\\AppData\\Local\\FxaurumRithmic\\TickDb\')',
                                     'SRC=os.environ.get("SE_TICKDB", os.path.join(os.environ.get("LOCALAPPDATA", r"C:\\Users\\Administrator\\AppData\\Local"), "FxaurumRithmic", "TickDb"))')])
P("GrokWork/sysentry/se_watch.py", [(r'C:\Users\DUNG\AppData\Local\Programs\Python\Python312\pythonw.exe', r'C:\Program Files\Python312\pythonw.exe')])

# ---- nguon CFD: XM -> Exness demo (mt5_quotes.json do cfd_quotes.py ghi, cung schema) ----
P("GrokWork/roll/xm_basis.py", [
  ('return (b, ("%s %s" if q.get("fallback") else "XM %s %s") % (q["symbol"], q["t"].strftime("%H:%M")))',
   'return (b, "Exness %s %s" % (q["symbol"], q["t"].strftime("%H:%M:%S")))'),
  ('"symbol": q.get("symbol") or "GOLD.i#"}', '"symbol": q.get("symbol") or "XAUUSDm"}')])
P("GrokWork/idx_alerts/idx_basis.py", [
  ('    mt = None if fetch_mt5_cfd(cfd) else mt5_cfd_freshness(cfd)\n', '    mt = None   # VPS 01/12: chi Exness (mt5_quotes.json), khong do file lich su XM\n'),
  ('        q_mt5 = None\n        inv = fetch_investing_cfds()\n', '        q_mt5 = None\n        inv = {}   # VPS 01/12: khong dung Investing - khong co gia Exness thi KHONG CO\n'),
  ('    yahoo_sym = INV_CFD.get(cfd, {}).get("yahoo_fut")\n    ybars = fetch_yahoo_futures(yahoo_sym) if yahoo_sym else []\n',
   '    yahoo_sym = INV_CFD.get(cfd, {}).get("yahoo_fut")\n    ybars = []   # VPS 01/12: chan futures lay tu dong ES/engine + scid live\n')])
import json
def J(rel, fn):
    p = os.path.join(R, rel); d = json.load(io.open(p, encoding="utf-8-sig")); fn(d)
    io.open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2)); print("json", rel)
J("GrokWork/idx_alerts/config.json", lambda d: d.update(symbols=["ES"]))            # NAS100 tat tin
J("GrokWork/idx_alerts/config_ES.json", lambda d: d.update(scid=r"C:\GrokWork\feeds\ESZ6.CME.scid"))

# ---- alert_fmt: basis Exness tung luc + dong Goc/offset + chu KHONG CO gia CFD ----
P("GrokWork/common/alert_fmt.py", [
  ('def live_basis(sym):\n    c, f = cfd_px(sym), fut_px(sym)\n',
   'def basis_block(sym, max_age=60):\n'
   '    """VPS 01/12: khoi basis do cfd_quotes.py (Exness demo) ghi: futures live - mid CFD, do tung lan. -> dict hoac None."""\n'
   '    q = _jload(MT5_QUOTES, {}) or {}\n'
   '    b = (q.get("basis") or {}).get(sym) or {}\n'
   '    try:\n'
   '        t = dt.datetime.strptime(str(b.get("t"))[:19], "%Y-%m-%d %H:%M:%S")\n'
   '        if b.get("ok") and b.get("basis") is not None and (now_local() - t).total_seconds() <= max_age:\n'
   '            return b\n'
   '    except Exception:\n'
   '        pass\n'
   '    return None\n\n\n'
   'def live_basis(sym):\n'
   '    bb = basis_block(sym)\n'
   '    if bb is not None:\n'
   '        return float(bb["basis"])\n'
   '    c, f = cfd_px(sym), fut_px(sym)\n'),
  ('    lim = {"XAU": 15, "US500": 80, "NAS100": 400}.get(sym, 0)\n    return b if abs(b) <= lim else None\n',
   '    lo, hi = {"XAU": (-20, 80), "US500": (-80, 80), "NAS100": (-400, 400)}.get(sym, (0, 0))   # VPS: GCG7 contango ~+25\n    return b if lo <= b <= hi else None\n'),
  ('            if b is not None:\n                e, sl, tp = conv(e, b), conv(sl, b), conv(tp, b)\n',
   '            if b is not None:\n                e, sl, tp = conv(e, b), conv(sl, b), conv(tp, b)\n                res["basis_used"] = b; res["fut_entry"] = P["entry"]\n'),
  ('"Giá CFD KHÔNG CÓ · MT5 và TradingView chưa trả giá · không vào lệnh theo tin này"',
   '"KHÔNG CÓ giá CFD · Exness chưa trả giá · không vào lệnh theo tin này"'),
  ('    res = _render_legacy(symbol, text, kind)\n    try:\n        m = _av2_load()\n        if m is not None:\n            res = m.post(symbol, text, res, kind) or res\n    except Exception as e:\n        flog("av2 hook error %s: %s" % (type(e).__name__, str(e)[:160]))\n    return res\n',
   '    res = _render_legacy(symbol, text, kind)\n    try:\n        m = _av2_load()\n        if m is not None:\n            res = m.post(symbol, text, res, kind) or res\n    except Exception as e:\n        flog("av2 hook error %s: %s" % (type(e).__name__, str(e)[:160]))\n'
   '    try:\n        res = _basis_line(res, text)\n    except Exception as e:\n        flog("basis line error %s: %s" % (type(e).__name__, str(e)[:160]))\n    return res\n\n\n'
   'PRICE_FAMS = ("zone", "break", "engine", "watch", "add", "event", "pre_dca")\n'
   'FUT_NAME = {"XAU": "GC", "US500": "ES"}\n\n\n'
   'def _basis_line(res, orig):\n'
   '    """VPS 01/12: them 1 dong Goc futures + basis dung + nguon Exness vao tin co gia (truoc dong bot). Toi da 9 dong."""\n'
   '    if not isinstance(res, dict) or res.get("action") != "send":\n        return res\n'
   '    sym = res.get("sym"); txt = res.get("text") or ""\n'
   '    if sym not in FUT_NAME or res.get("family") not in PRICE_FAMS or "KHÔNG CÓ" in txt or "Gốc " in txt:\n        return res\n'
   '    fn = FUT_NAME[sym]; o = "" if orig is None else str(orig)\n'
   '    used = res.get("basis_used")\n'
   '    if used is None:\n'
   '        mb = re.search(r"Basis GC\\S*CFD:\\s*(-?" + NUM + r")", o)\n'
   '        used = fnum(mb.group(1)) if mb else None\n'
   '    bb = basis_block(sym, 120)\n'
   '    if used is None and bb is not None:\n        used = float(bb["basis"])\n'
   '    if used is None:\n        return res\n'
   '    goc = None\n'
   '    if res.get("fut_entry"):                       # tin goc in gia futures -> lay dung muc goc\n'
   '        goc = "%s %s" % (fn, res["fut_entry"])\n'
   '    else:                                          # tin da o gia CFD -> goc = CFD + basis dung\n'
   '        mv = re.search(r"Vào(?: thêm)?\\s+(" + RNG + r")", txt)\n'
   '        if mv:\n'
   '            goc = "%s %s" % (fn, conv(mv.group(1), -float(used)))\n'
   '        elif bb and bb.get("fut"):\n'
   '            goc = "%s hiện %s" % (fn, g(float(bb["fut"]), sym))\n'
   '    src = (bb or {}).get("src") or "Exness"\n'
   '    line = " · ".join([x for x in (("Gốc " + goc) if goc else None, "basis %s" % g(float(used), sym), src) if x])\n'
   '    L = txt.split("\\n")\n'
   '    if len(L) >= 9:\n        return res\n'
   '    k = next((i for i, l in enumerate(L) if l.startswith("\\U0001F916")), len(L))\n'
   '    L.insert(k, line)\n'
   '    res["text"] = "\\n".join(L)\n'
   '    return res\n'),
])
P("GrokWork/alerts_v2/av2.py", [('"Giá CFD KHÔNG CÓ · MT5 và TradingView chưa trả giá · không vào lệnh theo tin này"',
                                  '"KHÔNG CÓ giá CFD · Exness chưa trả giá · không vào lệnh theo tin này"')])

P("GrokWork/common/alert_fmt.py", [
  ('                    if (now_local() - t).total_seconds() <= 120:\n                        return float(r["last_price"])\n    except Exception:\n        pass\n    return None\n',
   '                    if (now_local() - t).total_seconds() <= 120:\n                        return float(r["last_price"])\n    except Exception:\n        pass\n'
   '    try:   # VPS 01/12: du phong = engine_state (GC: C:\\\\GrokWork\\\\engine_state.json, ES: engine_ES)\n'
   '        p = {"XAU": r"C:\\GrokWork\\engine_state.json", "US500": r"C:\\GrokWork\\engine_ES\\engine_state.json"}.get(sym)\n'
   '        st = _jload(p, {}) if p else {}\n'
   '        t = dt.datetime.strptime(str(st.get("last_tick_local"))[:19], "%Y-%m-%d %H:%M:%S")\n'
   '        if st.get("last_price") and (now_local() - t).total_seconds() <= 120:\n'
   '            return float(st["last_price"])\n'
   '    except Exception:\n        pass\n    return None\n')])

# ---- tg_sender.ps1 (XAU): nhan nguon = Exness ----
P("user_grokwork/tg_sender.ps1", [
  ("if ($b -ge -20 -and $b -le 80) { return @{ Basis = $b; Src = ('XM GOLD.i# ' + $tq.ToString('HH:mm')) } }",
   "if ($b -ge -20 -and $b -le 80) { return @{ Basis = $b; Src = ('Exness ' + [string]$x.symbol + ' ' + $tq.ToString('HH:mm:ss')) } }   # VPS 01/12: nguon Exness demo"),
  ("Write-Log (\"XM basis read failed: \"", "Write-Log (\"Exness basis read failed: \"")])

# ---- tg_sender_idx.ps1 (US500): bo OTL + offset mac dinh, dung Exness US500m + ES engine cung luc ----
OLD_IDX = """function Get-Basis($eng) {
    # basis = GC - CFD. Uses the OTL CFD 1-minute bar matched to the engine's GC close of the same minute (UTC+7).
    $def = 2.0"""
NEW_IDX = """function Get-Basis($eng) {
    # VPS 01/12/2026: basis = ES engine - mid Exness US500m (C:\\GrokWork\\idx_alerts\\mt5_quotes.json, cfd_quotes.py), do tung lan.
    # Khong offset mac dinh, khong OTL: thieu/cu > 60 s -> Basis $null, Src 'KHÔNG CÓ'.
    try {
        $q = ((Read-SharedText 'C:\\GrokWork\\idx_alerts\\mt5_quotes.json') | ConvertFrom-Json)
        $x = $q.quotes.US500
        $e = $eng; if (-not $e) { $e = (Read-SharedText 'C:\\GrokWork\\engine_ES\\engine_state.json') | ConvertFrom-Json }
        $now = Get-Date
        $tq = [datetime]::ParseExact([string]$x.t, 'yyyy-MM-dd HH:mm:ss', $Inv)
        $tt = [datetime]::ParseExact(([string]$e.last_tick_local).Substring(0,19).Replace('T',' '), 'yyyy-MM-dd HH:mm:ss', $Inv)
        if ($q.connected -and $x.ok -and $x.px -and ($now - $tq).TotalSeconds -le 60 -and ($now - $tt).TotalSeconds -le 60 -and [math]::Abs(($tq - $tt).TotalSeconds) -le 60) {
            $b = [math]::Round(([double]$e.last_price - [double]$x.px), 2)
            if ($b -ge -80 -and $b -le 80) { return @{ Basis = $b; Src = ('Exness ' + [string]$x.symbol + ' ' + $tq.ToString('HH:mm:ss')) } }
        }
    } catch {
        Write-Log ("Exness basis read failed: " + $_.Exception.GetType().Name) 'WARN'
    }
    return @{ Basis = $null; Src = 'KHÔNG CÓ' }
}

function Get-BasisOtlOld($eng) {
    # (cu, khong dung tren VPS) basis = GC - CFD tu OTL + offset mac dinh.
    $def = 2.0"""
P("user_grokwork/tg_sender_idx.ps1", [(OLD_IDX, NEW_IDX)])

# tg_sender.ps1: uu tien khoi basis cua cfd_quotes.py (cung nguon voi alert_fmt -> muc goc/offset trong tin khop nhau)
P("user_grokwork/tg_sender.ps1", [
  ("        $q = ((Read-SharedText 'C:\\GrokWork\\idx_alerts\\mt5_quotes.json') | ConvertFrom-Json)\n        $x = $q.quotes.XAU\n",
   "        $q = ((Read-SharedText 'C:\\GrokWork\\idx_alerts\\mt5_quotes.json') | ConvertFrom-Json)\n"
   "        $bb = $q.basis.XAU   # VPS 01/12: basis do tung lan = GC scid live - mid Exness XAUUSDm\n"
   "        if ($bb -and $bb.ok -and $null -ne $bb.basis) {\n"
   "            $tb = [datetime]::ParseExact([string]$bb.t, 'yyyy-MM-dd HH:mm:ss', $Inv)\n"
   "            if (((Get-Date) - $tb).TotalSeconds -le 60) { return @{ Basis = [double]$bb.basis; Src = [string]$bb.src } }\n"
   "        }\n"
   "        $x = $q.quotes.XAU\n")])

# av2 dung lai than tin GOC (gia futures) -> neu alert_fmt da doi futures->CFD thi dua than tin da doi cho av2 (US500 engine in gia ES)
P("GrokWork/common/alert_fmt.py", [
  ('            res = m.post(symbol, text, res, kind) or res\n',
   '            body = None\n'
   '            if res.get("fut_entry") is not None and res.get("basis_used") is not None:   # VPS 01/12\n'
   '                _b = float(res["basis_used"])\n'
   '                body = re.sub(r"(?m)^(Vào(?: thêm)?\\s+)(.+)$", lambda mm: mm.group(1) + conv(mm.group(2), _b), str(text))\n'
   '            res = (m.post(symbol, text, res, kind, body=body) if body is not None else m.post(symbol, text, res, kind)) or res\n')])

# idx_watchdog: VPS doc scid live cua es_feed -> khong mo them ket noi trade stream toi gateway Fxaurum (gateway_off=true)
P("GrokWork/idx_alerts/idx_watchdog.py", [
  ('    if not once:\n        gw.start()\n',
   '    if not once and not g.get("gateway_off"):   # VPS 01/12: scid es_feed live -> khong can stream gateway\n        gw.start()\n')])
J("GrokWork/idx_alerts/config.json", lambda d: d.update(gateway_off=True))

# idx_zone_snapshot: ban may nha chi ghi dryrun -> VPS 01/12 gui that qua idx_send (tg_route -> alert_fmt -> av2) khi khong dry
P("GrokWork/idx_alerts/idx_zone_snapshot.py", [
  ('        write_dry(g, dict(kind="session_"+kind, session=sess, cfd=cfg["cfd"], symbol=cfg["code"],\n                          text=text, would_send=not dry and not g.get("dry_run", True)))\n',
   '        write_dry(g, dict(kind="session_"+kind, session=sess, cfd=cfg["cfd"], symbol=cfg["code"],\n                          text=text, would_send=not dry and not g.get("dry_run", True)))\n'
   '        if not dry and not g.get("dry_run", True):   # VPS 01/12: gui that tin truoc phien US500\n'
   '            try:\n'
   '                import idx_send\n'
   '                ok, via = idx_send.send(cfg["cfd"], text, kind="alert")\n'
   '                log(g, "%s session_%s sent ok=%s %s" % (cfg["cfd"], kind, ok, str(via)[:80]))\n'
   '            except Exception as e:\n'
   '                log(g, "%s session_%s send loi %s" % (cfg["cfd"], kind, type(e).__name__))\n')])

# 01/12: tin truoc phien hien basis dang dung (gia goc + basis + nguon Exness)
P("GrokWork/zone_snapshot/zone_snapshot.py", [
  ('    nb = "" if bb is not None else " · KHÔNG CÓ basis CFD · giá GC"\n',
   '    nb = "" if bb is not None else " · KHÔNG CÓ basis CFD · giá GC"\n'
   '    bl_ = ("Gốc GC %s · basis %s · %s" % (M.g1(price), M.g1(bb), bsrc)) if bb is not None else ""\n'),
  ('\n    ml = _macro_line("XAU")\n    if ml:\n        bias_t = bias_t + "\\n" + ml\n        out.append(ml)\n',
   '\n    if bl_:\n        bias_t = bias_t + "\\n" + bl_\n    ml = _macro_line("XAU")\n    if ml:\n        bias_t = bias_t + "\\n" + ml\n        out.append(ml)\n')])
P("GrokWork/idx_alerts/idx_msgfmt.py", [
  ('    if not real:\n        bias_t += "\\n" + nobasis_line()\n    out = ["📊 KẾ HOẠCH',
   '    if not real:\n        bias_t += "\\n" + nobasis_line()\n    else:\n        try: bias_t += "\\nGốc ES %s · basis %s · %s" % (round(float(price), 2), round(float(bb), 2), bsrc)\n        except Exception: pass\n    out = ["📊 KẾ HOẠCH')])

# 08:46 lenh anh: moi tin ra kenh user deu NGAN (common\short_msg.py); ban day du -> tg_full.jsonl, khong gui
P("GrokWork/common/alert_fmt.py", [
  ('        if is_muted(sym):\n            res["action"] = "mute"\n            res["reason"] = "MUTE_NAS100"\n        return res\n    res = _render_legacy(',
   '        if is_muted(sym):\n            res["action"] = "mute"\n            res["reason"] = "MUTE_NAS100"\n        return _short(res, orig)\n    res = _render_legacy('),
  ('    try:\n        res = _basis_line(res, text)\n    except Exception as e:\n        flog("basis line error %s: %s" % (type(e).__name__, str(e)[:160]))\n    return res\n',
   '    return _short(res, text)\n\n\ndef _short(res, orig):\n    """VPS 01/12 08:46: tin ngan chi vung CFD + viec lam (short_msg). Loi -> giu res."""\n'
   '    try:\n        p = os.path.dirname(os.path.abspath(__file__))\n        if p not in sys.path:\n            sys.path.insert(0, p)\n'
   '        import short_msg\n        return short_msg.shorten(res, orig)\n    except Exception as e:\n        flog("short_msg error %s: %s" % (type(e).__name__, str(e)[:160]))\n        return res\n')])

# 09:06 lenh anh: gio tin truoc phien tu theo DST London/New York (common\sess_times.py); task chay ca 2 gio, script tu bo gio sai (>45 phut)
_ST = ('    try:   # VPS 01/12: gio theo DST\n        sys.path.insert(0, r"C:\\GrokWork\\common"); import sess_times as _ST\n'
       '        _s = _ST.sched(a.session, now); hh, mm = _s.hour, _s.minute\n    except Exception:\n        pass\n')
P("GrokWork/zone_snapshot/zone_snapshot.py", [
  ('    a = ap.parse_args(); now = dt.datetime.now(); title, hh, mm = SESS[a.session]\n',
   '    a = ap.parse_args(); now = dt.datetime.now(); title, hh, mm = SESS[a.session]\n' + _ST)])
P("GrokWork/idx_alerts/idx_zone_snapshot.py", [
  ('    title, hh, mm = SESS[a.session]\n    sched =',
   '    title, hh, mm = SESS[a.session]\n' + _ST + '    sched =')])
# nhip bias moi: doc 15 phut khi phien soi dong (London 08:00 -> NY 16:00), 30 phut ngoai gio; doi chieu = 2 lan doc lien tiep; nghi 60 phut giua 2 tin doi
P("GrokWork/alerts_v2/av2_daemon.py", [
  ('SMCFG = dict(hold_s=1800, grace_s=240, cool_s=3600, win_s=14400, max_flips=2, neutral_exit_s=3600,\n             band_k=2.0, chop_n=6, chop_win_s=3600, day_cap=6)\n',
   'SMCFG = dict(hold_s=840, grace_s=240, cool_s=3600, win_s=14400, max_flips=2, neutral_exit_s=840,\n             band_k=0.0, chop_n=None, chop_win_s=3600, day_cap=6)   # VPS 01/12 09:06: xem _slot()\n'),
  ('    if fresh and j.get("raw") not in (None, "KHÔNG CÓ") and last_t.get(sym) != t:\n        last_t[sym] = t\n',
   '    I = _interval()\n    slot = int((t or 0) // I)\n'
   '    if fresh and j.get("raw") not in (None, "KHÔNG CÓ") and last_t.get(sym) != slot:\n        last_t[sym] = slot\n'
   '        core.cfg["hold_s"] = I - 60; core.cfg["neutral_exit_s"] = I - 60   # = 2 lan doc lien tiep cung huong\n'
   '        dlog("%s doc bias %s nhip %dp" % (sym, j.get("raw"), I // 60))\n'),
  ('def step_sym(core, last_t, sym, cfg):\n',
   'def _interval():\n    """15 phut khi phien Au/My soi dong, 30 phut ngoai gio (common\\\\sess_times)."""\n'
   '    try:\n        p = r"C:\\GrokWork\\common"\n        if p not in sys.path: sys.path.insert(0, p)\n        import sess_times\n        return sess_times.bias_interval()\n'
   '    except Exception:\n        return 1800\n\n\ndef step_sym(core, last_t, sym, cfg):\n')])
