# -*- coding: utf-8 -*-
import io
p = "he_trail.py"
s = io.open(p, encoding="utf-8").read()
def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (s.count(old), old[:60])
    s = s.replace(old, new)

# --- docstring
rep('Moi lenh sua SL kiem login', 'SUA 11/12/2026 (Anh duyet, loi dong lenh u13 -745 USD luc 15:00): (1) ATR dong bang theo tung lenh (ATR H1 luc mo lenh, tinh lai tu nen H1 neu duoc, khong tinh lai nua; luu trong state\\\\trail_pertrade_state.json), dung cho ca muc kich hoat lan khoang trail;\n(2) chi KICH HOAT khi loi HIEN TAI >= arm x ATR (khong kich hoat nguoc tu lich su); da kich hoat thi giu (latch); (3) chi DONG/dat SL khi gia hien tai da vuot gia vao theo huong loi (BUY bid > gia vao, SELL ask < gia vao) - khong bao gio dong lenh dang lo.\nMoi lenh sua SL kiem login')

# --- state
rep('''_S = {"t_start": None,''', '''STF = os.path.join(HERE, "state", "trail_pertrade_state.json")
_S = {"t_start": None,''')
rep('"lastlog": {}, "err_n": 0}', '"lastlog": {}, "err_n": 0, "saved": 0.0, "dirty": False, "loaded": False}')

rep('''def conf():''', '''def _load_state():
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

def conf():''')

# --- decide
old_dec = s[s.index("def decide("):s.index("def _peak(")]
new_dec = '''def decide(side, entry, peak, atr, bid, ask, sl_cur, arm, back, min_step, armed=None):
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

'''
s = s.replace(old_dec, new_dec)

# --- _peak: atr0 / armed in record
rep('def _peak(m, p, si, side, now_srv, pt, atr, back):', 'def _peak(m, p, si, side, now_srv, pt, atr, back):   # atr = ATR dong bang (chi dung khi tao ban ghi moi)')
rep('''        rec = dict(peak=None, last=t0); _S["pk"][k] = rec
        if pre and float(p.sl) > 0 and atr:
            if side > 0 and float(p.sl) > float(p.price_open): rec["peak"] = float(p.sl) + back * atr
            if side < 0 and 0 < float(p.sl) < float(p.price_open): rec["peak"] = float(p.sl) - back * atr
        rec["t0"] = t0''', '''        rec = dict(peak=None, last=t0, atr0=float(atr), armed=False); _S["pk"][k] = rec; _S["dirty"] = True
        if pre and float(p.sl) > 0 and atr:      # SL loi do he_trail dat truoc do -> coi nhu da kich hoat that
            if side > 0 and float(p.sl) > float(p.price_open): rec["peak"] = float(p.sl) + back * atr; rec["armed"] = True
            if side < 0 and 0 < float(p.sl) < float(p.price_open): rec["peak"] = float(p.sl) - back * atr; rec["armed"] = True
        rec["t0"] = t0''')
rep('''    rec["peak"] = pk
    return pk''', '''    if rec.get("peak") != pk: _S["dirty"] = True
    rec["peak"] = pk
    return pk''')

# --- tick
rep('''    if cf["mode"] not in ("shadow", "live") or m is None: return''', '''    if cf["mode"] not in ("shadow", "live") or m is None: return
    if not _S["loaded"]: _load_state()''')
rep('''            side = 1 if p.type == 0 else -1; pt = float(si.point); atr = LY.atr_h1(m, p.symbol, int(cf["atr_n"]))
            pk = _peak(m, p, si, side, int(tk.time), pt, atr, float(cf["back_atr"]))
            if pk is None or not atr: continue
            armed, tgt, act = decide(side, float(p.price_open), pk, atr, float(tk.bid), float(tk.ask), float(p.sl), float(cf["arm_atr"]), float(cf["back_atr"]), float(cf["min_step_atr"]))
            cur = float(tk.bid) if side > 0 else float(tk.ask)
            prof_atr = ((cur - p.price_open) if side > 0 else (p.price_open - cur)) / atr''', '''            side = 1 if p.type == 0 else -1; pt = float(si.point); atr_now = LY.atr_h1(m, p.symbol, int(cf["atr_n"]))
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
            prof_atr = cur_fav / atr''')
rep('peak=round(pk, 3), atr=round(atr, 3), prof_atr', 'peak=round(pk, 3), atr=round(atr, 3), atr_now=round(atr_now, 3), prof_atr')
# cleanup with grace
rep('''    for k in list(_S["pk"]):
        if k not in seen: _S["pk"].pop(k, None); _S["lastlog"].pop(k, None)''', '''    for k in list(_S["pk"]):
        rec = _S["pk"][k]
        if k in seen:
            if rec.pop("gone", None) is not None: _S["dirty"] = True
        else:
            g = rec.setdefault("gone", t)                     # giu them 10 phut phong positions_get tra rong tam thoi
            if t - g > 600: _S["pk"].pop(k, None); _S["lastlog"].pop(k, None); _S["dirty"] = True
    _save_state()''')

# --- self tests
rep('''    print("he_trail logic OK")''', '''    # --- bo test sau sua 11/12/2026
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
    print("he_trail logic OK")''')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
