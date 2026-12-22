# -*- coding: utf-8 -*-
"""he_trail.py - TRAILING TUNG LENH (per-trade) cho u13, u12, up1, up2 (US500m) va x1 (XAUUSDm). Duoc Anh duyet 09/12/2026 (chi DEMO).
Chay TRONG tien trinh he_run (he_run goi tick() ~5 s/lan, canh LY.tick). KHONG dong rong: dat/keo SL cua broker theo vi the (SL chi tang, khong bao gio noi long),
nen van hoat dong giua cac vong he_run. KHONG re-entry (khong mo lai gi). Khong doi lop LAYER chung (he_layer.py).
Luat (theo backtest round2, dung high/low M1): lenh lai >= arm_atr x ATR(H1,14) so voi gia mo (BUY: dinh bid, SELL: day ask) -> SL = dinh - back_atr x ATR (SELL: day + back_atr x ATR).
Chi lenh co comment 'XL_B#k' / 'XL_S#k' (cac tang cua ro); KHONG dung toi lenh khoa/hedge (XL_W*, XL_H*) va cac magic ngoai danh sach (u2, g2, xs*, IBS, DOW, V19).
Cau hinh: he_config.json -> 'trail_pertrade': {mode: off|shadow|live, magics:[...], arm_atr, back_atr, min_step_atr, period_s}. Doc lai file moi ~20 s (doi mode khong can restart).
shadow = chi ghi log C:\\GrokWork\\common\\trail_pertrade.jsonl, khong gui lenh.
SUA 11/12/2026 (Anh duyet, loi dong lenh u13 -745 USD luc 15:00): (1) ATR dong bang theo tung lenh (ATR H1 luc mo lenh, tinh lai tu nen H1 neu duoc, khong tinh lai nua; luu trong state\\trail_pertrade_state.json), dung cho ca muc kich hoat lan khoang trail;
(2) chi KICH HOAT khi loi HIEN TAI >= arm x ATR (khong kich hoat nguoc tu lich su); da kich hoat thi giu (latch); (3) chi DONG/dat SL khi gia hien tai da vuot gia vao theo huong loi (BUY bid > gia vao, SELL ask < gia vao) - khong bao gio dong lenh dang lo.
Moi lenh sua SL kiem login + trade_mode demo (he_layer.demo_ok) truoc khi gui. Khong in/ghi so tai khoan."""
import os, re, json, time, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, "he_config.json")
OUT = r"C:\GrokWork\common\trail_pertrade.jsonl"
DEF = dict(mode="off", magics=[2026112902, 2026112908, 2026112909, 2026112911, 2026112912], arm_atr=1.0, back_atr=0.2, min_step_atr=0.03,
           period_s=5, comment_re=r"^XL_[BS]#\d+", status_every_s=300, atr_n=14, err_backoff_s=30)
NAMES = {2026112901: "g2", 2026112902: "x1", 2026112903: "xs2", 2026112904: "xs4", 2026112905: "xs6", 2026112906: "xs7", 2026112907: "xs10",
         2026112908: "u13", 2026112909: "u12", 2026112910: "u2", 2026112911: "up1", 2026112912: "up2"}
STF = os.path.join(HERE, "state", "trail_pertrade_state.json")
_S = {"t_start": None, "cfg": dict(DEF), "cfg_t": 0.0, "last": 0.0, "pk": {}, "lastsl": {}, "errt": {}, "laststatus": 0.0, "lastlog": {}, "err_n": 0, "saved": 0.0, "dirty": False, "loaded": False}

def _jl(o):
    try:
        if os.path.exists(OUT) and os.path.getsize(OUT) > 5_000_000: os.replace(OUT, OUT + ".1")
        o = dict(ts=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), **o)
        with open(OUT, "a", encoding="utf-8") as f: f.write(json.dumps(o, ensure_ascii=False) + "\n")
    except Exception: pass

def _load_state():
    _S["loaded"] = True
    try:
        d = json.load(open(STF, encoding="utf-8"))
        for k, v in d.items(): _S["pk"][int(k)] = v
    except Exception: pass

def _save_state(force=False):
    t = time.time()
    if not force and not (_S["dirty"] and t - _S["saved"] >= 15) and t - _S["saved"] < 120: return
    try:
        os.makedirs(os.path.dirname(STF), exist_ok=True)
        tmp = STF + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f: json.dump({str(k): v for k, v in _S["pk"].items()}, f)
        os.replace(tmp, STF); _S["saved"] = t; _S["dirty"] = False
    except Exception: pass

def _tr(r, i):
    return max(float(r[i]["high"]) - float(r[i]["low"]), abs(float(r[i]["high"]) - float(r[i - 1]["close"])), abs(float(r[i]["low"]) - float(r[i - 1]["close"])))

def atr_at_open(m, sym, t_open, now_srv, n=14):
    """ATR(H1,n) tu cac nen H1 DA DONG truoc luc mo lenh (cung cach tinh voi he_layer.atr_h1). None neu khong du nen."""
    try:
        cnt = int(min(6000, max(0, (now_srv - t_open) // 3600) + n + 8))
        r = m.copy_rates_from_pos(sym, m.TIMEFRAME_H1, 0, cnt)
        if r is None or len(r) == 0: return None
        idx = [i for i in range(len(r)) if int(r[i]["time"]) + 3600 <= int(t_open)]
        if len(idx) < n + 1: return None
        sub = [r[i] for i in idx[-(n + 1):]]
        tr = [_tr(sub, i) for i in range(1, len(sub))]
        return sum(tr[-n:]) / n
    except Exception: return None

def conf():
    t = time.time()
    if t - _S["cfg_t"] >= 20:
        _S["cfg_t"] = t
        try:
            c = json.load(open(CFG, encoding="utf-8")).get("trail_pertrade") or {}
            d = dict(DEF); d.update(c); d["mode"] = str(d.get("mode", "off")).lower()
            if d != _S["cfg"]: _jl(dict(ev="config", mode=d["mode"], magics=d["magics"], arm_atr=d["arm_atr"], back_atr=d["back_atr"]))
            _S["cfg"] = d
        except Exception as e:
            if t - _S["errt"].get("cfg", 0) > 300: _S["errt"]["cfg"] = t; _jl(dict(ev="loi_doc_config", err=repr(e)[:200]))
    return _S["cfg"]

def decide(side, entry, peak, atr, bid, ask, sl_cur, arm, back, min_step, armed=None):
    """Thuan tuy (test duoc). side +1 BUY / -1 SELL. peak = dinh bid (BUY) / day ask (SELL) ke tu khi theo doi. atr = ATR DONG BANG cua lenh.
    armed: None -> suy ra tu peak (kieu cu, chi de test); True/False -> trang thai kich hoat do nguoi goi giu (kich hoat theo loi HIEN TAI).
    Tra (armed, sl_target, action) voi action: None | 'set' | 'close'. 'close' chi khi gia thoat da vuot gia vao theo huong loi."""
    if atr is None or atr <= 0: return False, None, None
    if armed is None:
        fav = (peak - entry) if side > 0 else (entry - peak)
        armed = fav >= arm * atr
    if not armed: return False, None, None
    tgt = peak - back * atr if side > 0 else peak + back * atr
    px = bid if side > 0 else ask                     # gia thoat
    if side > 0:
        if px <= tgt:                                  # da cham muc trail (SL khong dat duoc vi nam tren gia)
            return True, tgt, ("close" if (px > entry and tgt > entry) else None)   # khong bao gio dong lenh dang lo
        if sl_cur and sl_cur > 0 and tgt < sl_cur + min_step * atr: return True, tgt, None
    else:
        if px >= tgt:
            return True, tgt, ("close" if (px < entry and tgt < entry) else None)
        if sl_cur and sl_cur > 0 and tgt > sl_cur - min_step * atr: return True, tgt, None
    return True, tgt, "set"

def _peak(m, p, si, side, now_srv, pt, atr, back):   # atr = ATR dong bang (chi dung khi tao ban ghi moi)
    """Cap nhat dinh/day tu nen M1 (bid; SELL them spread) + gia tick. Lenh CO SAN luc he_trail khoi dong chi tinh tu luc khoi dong
    (khong tinh nguoc lich su -> khong kich/dong lenh lo vi dinh cu); neu da co SL loi do he_trail dat truoc do thi lay dinh = SL +/- back x ATR."""
    k = p.ticket; rec = _S["pk"].get(k)
    t0 = (int(p.time) // 60) * 60 + 60                   # nen sau nen mo lenh (khong dung nen mo, tranh dinh truoc khi vao)
    if rec is None:
        pre = int(p.time) < _S["t_start"]
        if pre: t0 = max(t0, (_S["t_start"] // 60) * 60 + 60)
        rec = dict(peak=None, last=t0, atr0=float(atr), armed=False); _S["pk"][k] = rec; _S["dirty"] = True
        if pre and float(p.sl) > 0 and atr:      # SL loi do he_trail dat truoc do -> coi nhu da kich hoat that
            if side > 0 and float(p.sl) > float(p.price_open): rec["peak"] = float(p.sl) + back * atr; rec["armed"] = True
            if side < 0 and 0 < float(p.sl) < float(p.price_open): rec["peak"] = float(p.sl) - back * atr; rec["armed"] = True
        rec["t0"] = t0
    t0 = rec["t0"]
    need = int(max(0, (now_srv - rec["last"]) // 60)) + 3
    r = None
    try: r = m.copy_rates_from_pos(p.symbol, m.TIMEFRAME_M1, 0, min(need, 20000))
    except Exception: r = None
    pk = rec["peak"]
    if r is not None and len(r):
        for row in r:
            if int(row["time"]) < t0: continue
            v = float(row["high"]) if side > 0 else float(row["low"]) + float(row["spread"]) * pt
            pk = v if pk is None else (max(pk, v) if side > 0 else min(pk, v))
        rec["last"] = max(rec["last"], int(r[-1]["time"]))
    t = m.symbol_info_tick(p.symbol)
    if t is not None and t.bid > 0 and t.ask > 0:
        v = float(t.bid) if side > 0 else float(t.ask)
        pk = v if pk is None else (max(pk, v) if side > 0 else min(pk, v))
    if rec.get("peak") != pk: _S["dirty"] = True
    rec["peak"] = pk
    return pk

def _send_sl(c, m, p, si, sl, LY):
    if not LY.demo_ok(c, m): return None, "khong_phai_demo"
    req = dict(action=m.TRADE_ACTION_SLTP, position=int(p.ticket), symbol=p.symbol, sl=float(sl), tp=float(p.tp), magic=int(p.magic))
    r = m.order_send(req)
    return r, None

def _close(c, m, p, LY):
    if not LY.demo_ok(c, m): return None
    return LY.close_all(c, m, p.symbol, [p], "trail_pertrade")

def tick(c, m, LY):
    cf = conf()
    if _S["t_start"] is None:
        try:
            tk0 = m.symbol_info_tick(list(c["symbols"].values())[0]) if m is not None else None
            if tk0 is not None and tk0.time > 0: _S["t_start"] = int(tk0.time)
        except Exception: pass
        if _S["t_start"] is None: return
    if cf["mode"] not in ("shadow", "live") or m is None: return
    if not _S["loaded"]: _load_state()
    t = time.time()
    if t - _S["last"] < float(cf["period_s"]): return
    _S["last"] = t
    live = cf["mode"] == "live"; rx = re.compile(cf["comment_re"]); mags = set(int(x) for x in cf["magics"])
    try: ps = m.positions_get() or ()
    except Exception: return
    cand = [p for p in ps if int(p.magic) in mags and p.symbol in c["symbols"].values() and rx.match(p.comment or "")]
    seen = set(); rows = []
    for p in cand:
        try:
            seen.add(p.ticket); si = m.symbol_info(p.symbol); tk = m.symbol_info_tick(p.symbol)
            if si is None or tk is None: continue
            side = 1 if p.type == 0 else -1; pt = float(si.point); atr_now = LY.atr_h1(m, p.symbol, int(cf["atr_n"]))
            if not atr_now: continue
            a0 = None
            if p.ticket not in _S["pk"]:        # lan dau thay lenh: dong bang ATR (luc mo lenh neu tinh duoc, khong thi ATR hien tai) - khong tinh lai nua
                a0 = atr_at_open(m, p.symbol, int(p.time), int(tk.time), int(cf["atr_n"]))
                src = "open" if a0 else "now"; a0 = a0 or atr_now
                _jl(dict(ev="atr_freeze", ticket=int(p.ticket), sys=NAMES.get(int(p.magic), str(p.magic)), atr0=round(a0, 3), atr_now=round(atr_now, 3), src=src))
            pk = _peak(m, p, si, side, int(tk.time), pt, a0 or 0.0, float(cf["back_atr"]))
            rec = _S["pk"].get(p.ticket)
            if pk is None or rec is None: continue
            atr = float(rec["atr0"])
            if not atr: continue
            cur = float(tk.bid) if side > 0 else float(tk.ask)
            cur_fav = (cur - float(p.price_open)) if side > 0 else (float(p.price_open) - cur)
            if not rec.get("armed") and cur_fav >= float(cf["arm_atr"]) * atr:    # kich hoat chi khi loi HIEN TAI dat nguong, theo thoi gian thuc
                rec["armed"] = True; _S["dirty"] = True; _save_state(True)
                _jl(dict(ev="armed", ticket=int(p.ticket), sys=NAMES.get(int(p.magic), str(p.magic)), open=float(p.price_open), cur=cur, atr0=round(atr, 3), peak=round(pk, 3), mode=cf["mode"]))
            armed, tgt, act = decide(side, float(p.price_open), pk, atr, float(tk.bid), float(tk.ask), float(p.sl), float(cf["arm_atr"]), float(cf["back_atr"]), float(cf["min_step_atr"]), armed=bool(rec.get("armed")))
            prof_atr = cur_fav / atr
            row = dict(ticket=int(p.ticket), sys=NAMES.get(int(p.magic), str(p.magic)), sym=p.symbol, side="BUY" if side > 0 else "SELL", vol=float(p.volume), open=float(p.price_open),
                       peak=round(pk, 3), atr=round(atr, 3), atr_now=round(atr_now, 3), prof_atr=round(prof_atr, 2), best_atr=round(((pk - p.price_open) if side > 0 else (p.price_open - pk)) / atr, 2), armed=armed, sl=float(p.sl))
            rows.append(row)
            if not armed or act is None: continue
            if (side > 0 and tgt <= float(p.price_open)) or (side < 0 and tgt >= float(p.price_open)): continue   # khong bao gio dong/dat SL o muc lo
            tgt_r = round(tgt, int(si.digits))
            if act == "set":
                lvl = float(si.trade_stops_level) * pt; dist = (float(tk.bid) - tgt_r) if side > 0 else (tgt_r - float(tk.ask))
                if dist < lvl + 2 * pt: _jl(dict(ev="skip_stops_level", **row, sl_new=tgt_r, dist=round(dist, 3), level=round(lvl, 3))); continue
            key = (p.ticket, act)
            if t - _S["errt"].get(key, 0) < float(cf["err_backoff_s"]): continue
            if not live:
                if _S["lastlog"].get(p.ticket) != (act, tgt_r): _S["lastlog"][p.ticket] = (act, tgt_r); _jl(dict(ev="shadow_" + act, **row, sl_new=tgt_r))
                continue
            if act == "set":
                r, why = _send_sl(c, m, p, si, tgt_r, LY)
                ok = r is not None and r.retcode in (m.TRADE_RETCODE_DONE, m.TRADE_RETCODE_PLACED)
                _jl(dict(ev="set_sl", ok=ok, **row, sl_new=tgt_r, retcode=getattr(r, "retcode", why), comment=getattr(r, "comment", "")))
                if not ok: _S["errt"][key] = t
            else:
                n = _close(c, m, p, LY); _jl(dict(ev="close_at_trail", n=n, **row, sl_new=tgt_r))
                if not n: _S["errt"][key] = t
        except Exception as e:
            _S["err_n"] += 1
            if t - _S["errt"].get("exc", 0) > 60: _S["errt"]["exc"] = t; _jl(dict(ev="loi", err=repr(e)[:300], ticket=int(getattr(p, "ticket", 0))))
    for k in list(_S["pk"]):
        rec = _S["pk"][k]
        if k in seen:
            if rec.pop("gone", None) is not None: _S["dirty"] = True
        else:
            g = rec.setdefault("gone", t)                     # giu them 10 phut phong positions_get tra rong tam thoi
            if t - g > 600: _S["pk"].pop(k, None); _S["lastlog"].pop(k, None); _S["dirty"] = True
    _save_state()
    if t - _S["laststatus"] >= float(cf["status_every_s"]):
        _S["laststatus"] = t; _jl(dict(ev="status", mode=cf["mode"], n=len(cand), positions=rows, err_n=_S["err_n"]))

if __name__ == "__main__":
    # test logic thuan (khong gui lenh)
    assert decide(1, 100, 119, 20, 119, 119.4, 0, 1.0, 0.2, 0.03)[0] is False      # lai 19 < 20 -> chua kich
    a, tg, ac = decide(1, 100, 125, 20, 124, 124.4, 0, 1.0, 0.2, 0.03); assert a and abs(tg - 121) < 1e-9 and ac == "set"
    a, tg, ac = decide(1, 100, 125, 20, 120.5, 120.9, 0, 1.0, 0.2, 0.03); assert a and ac == "close"
    a, tg, ac = decide(1, 100, 125, 20, 124, 124.4, 121.0, 1.0, 0.2, 0.03); assert ac is None                          # khong keo SL neu khong cai thien du
    a, tg, ac = decide(1, 100, 126, 20, 125, 125.4, 121.0, 1.0, 0.2, 0.03); assert ac == "set" and abs(tg - 122) < 1e-9
    a, tg, ac = decide(-1, 100, 75, 20, 75.0, 76, 0, 1.0, 0.2, 0.03); assert a and abs(tg - 79) < 1e-9 and ac == "set"
    a, tg, ac = decide(-1, 100, 75, 20, 78, 79.5, 0, 1.0, 0.2, 0.03); assert ac == "close"
    # --- bo test sau sua 11/12/2026
    # ca u13: vao 7234.33, dinh 7259.68, ATR dong bang 30.58 (0.83 ATR) -> khong kich hoat, du ATR hien tai nho lai
    assert decide(1, 7234.33, 7259.68, 30.58, 7011, 7011.4, 0, 1.0, 0.2, 0.03, armed=False) == (False, None, None)
    # kieu cu (armed suy tu peak) nhung gia dang lo: khong bao gio close
    a, tg, ac = decide(1, 7234.33, 7259.68, 24.83, 7011, 7011.4, 0, 1.0, 0.2, 0.03); assert a and ac is None
    a, tg, ac = decide(-1, 100, 75, 20, 130, 130.4, 0, 1.0, 0.2, 0.03, armed=True); assert ac is None
    # gia da vuot gia vao theo huong loi + cham trail -> close
    a, tg, ac = decide(1, 100, 125, 20, 110, 110.4, 0, 1.0, 0.2, 0.03, armed=True); assert ac == "close"
    a, tg, ac = decide(-1, 100, 75, 20, 90, 90.4, 0, 1.0, 0.2, 0.03, armed=True); assert ac == "close"
    # armed nhung gia roi xuong duoi gia vao (BUY) -> khong close
    a, tg, ac = decide(1, 100, 125, 20, 99, 99.4, 0, 1.0, 0.2, 0.03, armed=True); assert ac is None
    print("he_trail logic OK")
