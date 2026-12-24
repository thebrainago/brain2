# -*- coding: utf-8 -*-
"""he_trail.py - TRAILING TUNG LENH (per-trade) cho u13, u12, up1, up2 (US500m) va x1 (XAUUSDm). Duoc Anh duyet 09/12/2026 (chi DEMO).
Chay TRONG tien trinh he_run (he_run goi tick() ~5 s/lan, canh LY.tick). KHONG dong rong: dat/keo SL cua broker theo vi the (SL chi tang, khong bao gio noi long),
nen van hoat dong giua cac vong he_run. KHONG re-entry (khong mo lai gi). Khong doi lop LAYER chung (he_layer.py).
Luat (theo backtest round2, dung high/low M1): lenh lai >= arm_atr x ATR(H1,14) so voi gia mo (BUY: dinh bid, SELL: day ask) -> SL = dinh - back_atr x ATR (SELL: day + back_atr x ATR).
Chi lenh co comment 'XL_B#k' / 'XL_S#k' (cac tang cua ro); KHONG dung toi lenh khoa/hedge (XL_W*, XL_H*) va cac magic ngoai danh sach (u2, g2, xs*, IBS, DOW, V19).
Cau hinh: he_config.json -> 'trail_pertrade': {mode: off|shadow|live, magics:[...], arm_atr, back_atr, min_step_atr, period_s}. Doc lai file moi ~20 s (doi mode khong can restart).
shadow = chi ghi log C:\\GrokWork\\common\\trail_pertrade.jsonl, khong gui lenh.
Moi lenh sua SL kiem login + trade_mode demo (he_layer.demo_ok) truoc khi gui. Khong in/ghi so tai khoan."""
import os, re, json, time, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, "he_config.json")
OUT = r"C:\GrokWork\common\trail_pertrade.jsonl"
DEF = dict(mode="off", magics=[2026112902, 2026112908, 2026112909, 2026112911, 2026112912], arm_atr=1.0, back_atr=0.2, min_step_atr=0.03,
           period_s=5, comment_re=r"^XL_[BS]#\d+", status_every_s=300, atr_n=14, err_backoff_s=30)
NAMES = {2026112901: "g2", 2026112902: "x1", 2026112903: "xs2", 2026112904: "xs4", 2026112905: "xs6", 2026112906: "xs7", 2026112907: "xs10",
         2026112908: "u13", 2026112909: "u12", 2026112910: "u2", 2026112911: "up1", 2026112912: "up2"}
_S = {"t_start": None, "cfg": dict(DEF), "cfg_t": 0.0, "last": 0.0, "pk": {}, "lastsl": {}, "errt": {}, "laststatus": 0.0, "lastlog": {}, "err_n": 0}

def _jl(o):
    try:
        if os.path.exists(OUT) and os.path.getsize(OUT) > 5_000_000: os.replace(OUT, OUT + ".1")
        o = dict(ts=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), **o)
        with open(OUT, "a", encoding="utf-8") as f: f.write(json.dumps(o, ensure_ascii=False) + "\n")
    except Exception: pass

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

def decide(side, entry, peak, atr, bid, ask, sl_cur, arm, back, min_step):
    """Thuan tuy (test duoc). side +1 BUY / -1 SELL. peak = dinh bid (BUY) / day ask (SELL) ke tu khi mo.
    Tra (armed, sl_target, action) voi action: None | 'set' | 'close'."""
    if atr is None or atr <= 0: return False, None, None
    fav = (peak - entry) if side > 0 else (entry - peak)
    if fav < arm * atr: return False, None, None
    tgt = peak - back * atr if side > 0 else peak + back * atr
    px = bid if side > 0 else ask                     # gia thoat
    if side > 0:
        if px <= tgt: return True, tgt, "close"        # da cham muc trail (SL khong dat duoc vi nam tren gia)
        if sl_cur and sl_cur > 0 and tgt < sl_cur + min_step * atr: return True, tgt, None
    else:
        if px >= tgt: return True, tgt, "close"
        if sl_cur and sl_cur > 0 and tgt > sl_cur - min_step * atr: return True, tgt, None
    return True, tgt, "set"

def _peak(m, p, si, side, now_srv, pt, atr, back):
    """Cap nhat dinh/day tu nen M1 (bid; SELL them spread) + gia tick. Lenh CO SAN luc he_trail khoi dong chi tinh tu luc khoi dong
    (khong tinh nguoc lich su -> khong kich/dong lenh lo vi dinh cu); neu da co SL loi do he_trail dat truoc do thi lay dinh = SL +/- back x ATR."""
    k = p.ticket; rec = _S["pk"].get(k)
    t0 = (int(p.time) // 60) * 60 + 60                   # nen sau nen mo lenh (khong dung nen mo, tranh dinh truoc khi vao)
    if rec is None:
        pre = int(p.time) < _S["t_start"]
        if pre: t0 = max(t0, (_S["t_start"] // 60) * 60 + 60)
        rec = dict(peak=None, last=t0); _S["pk"][k] = rec
        if pre and float(p.sl) > 0 and atr:
            if side > 0 and float(p.sl) > float(p.price_open): rec["peak"] = float(p.sl) + back * atr
            if side < 0 and 0 < float(p.sl) < float(p.price_open): rec["peak"] = float(p.sl) - back * atr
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
            side = 1 if p.type == 0 else -1; pt = float(si.point); atr = LY.atr_h1(m, p.symbol, int(cf["atr_n"]))
            pk = _peak(m, p, si, side, int(tk.time), pt, atr, float(cf["back_atr"]))
            if pk is None or not atr: continue
            armed, tgt, act = decide(side, float(p.price_open), pk, atr, float(tk.bid), float(tk.ask), float(p.sl), float(cf["arm_atr"]), float(cf["back_atr"]), float(cf["min_step_atr"]))
            cur = float(tk.bid) if side > 0 else float(tk.ask)
            prof_atr = ((cur - p.price_open) if side > 0 else (p.price_open - cur)) / atr
            row = dict(ticket=int(p.ticket), sys=NAMES.get(int(p.magic), str(p.magic)), sym=p.symbol, side="BUY" if side > 0 else "SELL", vol=float(p.volume), open=float(p.price_open),
                       peak=round(pk, 3), atr=round(atr, 3), prof_atr=round(prof_atr, 2), best_atr=round(((pk - p.price_open) if side > 0 else (p.price_open - pk)) / atr, 2), armed=armed, sl=float(p.sl))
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
        if k not in seen: _S["pk"].pop(k, None); _S["lastlog"].pop(k, None)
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
    print("he_trail logic OK")
