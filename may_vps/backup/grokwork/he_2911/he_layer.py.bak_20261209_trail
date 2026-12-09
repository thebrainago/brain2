# -*- coding: utf-8 -*-
"""he_layer.py - LOP QUAN LY CHUNG cho 12 he sach Can bang 29/11 (de xuat backtest_portfolio_layer, duoc duyet 02/12/2026).
Chay TRONG tien trinh he_run (khong them process). Chi tac dong tai khoan DEMO cau hinh (kiem login + trade_mode truoc moi lenh).
 1) cap_block(): he_run khong ghi tin hieu vao ro MOI neu TONG lot (moi lenh dang mo magic 2026112901..99 tren symbol + lenh vua ghi chua kip mo) + lot moi > tran.
    Tran: XAUUSDm 0,50 lot, US500m 14 lot. Bi chan = bo ca ro (khong thu lai). (EA r5L co tran lot rieng cho tang nhoi + ro moi.)
 2) tick(): moi ~5 s tinh lai/lo tha noi TONG theo symbol cua cac lenh magic 20261129xx. X = ATR(H1,14) x tong lot x contract.
    Dinh (peak) >= 2 X  VA  lai tut khoi dinh >= 1 X  -> dong HET lenh 20261129xx cua symbol do. Khong co SL chung, khong gioi han thoi gian.
Cau hinh: he_config.json -> 'layer' {on, cap_XAU, cap_US500, arm_atr, giveback_atr, magic_from, magic_to}."""
import os, sys, json, time, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "state", "layer_state.json")
LOG = os.path.join(HERE, "he_run.log")
DEF = dict(on=True, cap_XAU=0.50, cap_US500=14.0, arm_atr=2.0, giveback_atr=1.0, magic_from=2026112901, magic_to=2026112999,
           period_s=5, atr_n=14, log_every_s=300, trail_on=True)
_S = {"peak": {}, "atr": {}, "last": 0.0, "lastlog": {}, "pend": [], "loaded": False}

def L(c):
    d = dict(DEF); d.update((c or {}).get("layer") or {}); return d
def log(msg):
    try:
        with open(LOG, "a", encoding="utf-8") as f: f.write("%s %s\n" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg))
    except Exception: pass
def _load():
    if _S["loaded"]: return
    _S["loaded"] = True
    try: _S["peak"] = {k: float(v) for k, v in json.load(open(STATE, encoding="utf-8")).get("peak", {}).items()}
    except Exception: pass
def _save():
    try:
        os.makedirs(os.path.dirname(STATE), exist_ok=True); tmp = STATE + ".tmp"
        json.dump({"peak": _S["peak"], "ts": dt.datetime.now().isoformat(timespec="seconds")}, open(tmp, "w")); os.replace(tmp, STATE)
    except Exception: pass

def mine(m, sym, lay):
    try: ps = m.positions_get(symbol=sym) or ()
    except Exception: return None
    return [p for p in ps if lay["magic_from"] <= p.magic <= lay["magic_to"]]

# ------------------------------------------------------------------ 1) tran lot
def cap_decide(open_lots, pending_lots, new_lot, cap):
    """True = duoc vao. cap<=0 = tat."""
    return cap <= 0 or open_lots + pending_lots + new_lot <= cap + 1e-9

def cap_block(c, m, asset, sym, lot, now_s=None):
    """None neu duoc vao, nguoc lai chuoi ly do 'tran_lot ...'. Co ghi lenh vua ghi (pending) de khong vuot khi 2 he ra cung luc."""
    lay = L(c)
    if not lay["on"]: return None
    cap = float(lay.get("cap_" + asset, 0) or 0)
    ps = mine(m, sym, lay)
    if ps is None: return None      # khong doc duoc vi the -> EA van co tran rieng
    t = now_s or time.time()
    _S["pend"] = [x for x in _S["pend"] if t - x[0] < 45]
    open_l = sum(p.volume for p in ps); pend = sum(x[2] for x in _S["pend"] if x[1] == asset)
    if cap_decide(open_l, pend, lot, cap): return None
    return "tran_lot %.2f+%.2f+%.2f>%.2f" % (open_l, pend, lot, cap)
def cap_note(asset, lot, now_s=None): _S["pend"].append((now_s or time.time(), asset, lot))

# ------------------------------------------------------------------ 2) trailing chung
def trail_decide(peak, F, X, arm, give):
    """Tra (peak_moi, dong?)."""
    peak = max(peak, F)
    return peak, (X > 0 and peak > 0 and peak >= arm * X and F <= peak - give * X)

def atr_h1(m, sym, n=14):
    t = time.time(); c = _S["atr"].get(sym)
    if c and t - c[0] < 120: return c[1]
    try: r = m.copy_rates_from_pos(sym, m.TIMEFRAME_H1, 1, n + 1)
    except Exception: r = None
    if r is None or len(r) < n + 1: return c[1] if c else None
    tr = [max(float(r[i]["high"]) - float(r[i]["low"]), abs(float(r["high"][i]) - float(r["close"][i - 1])), abs(float(r["low"][i]) - float(r["close"][i - 1]))) for i in range(1, len(r))]
    a = sum(tr[-n:]) / n; _S["atr"][sym] = (t, a); return a

def demo_ok(c, m):
    try:
        a = m.account_info()
        return a is not None and a.login == int(c["demo_login"]) and a.trade_mode == 0
    except Exception: return False

def close_all(c, m, sym, ps, why):
    if not demo_ok(c, m): log("LAYER TU CHOI dong: khong phai demo cau hinh"); return 0
    n = 0
    for p in ps:
        try:
            t = m.symbol_info_tick(sym); si = m.symbol_info(sym)
            if t is None or si is None: continue
            buy = (p.type == 0)
            fm = int(getattr(si, "filling_mode", 0))
            fill = m.ORDER_FILLING_IOC if fm & 2 else (m.ORDER_FILLING_FOK if fm & 1 else m.ORDER_FILLING_RETURN)
            req = dict(action=m.TRADE_ACTION_DEAL, symbol=sym, volume=float(p.volume), type=m.ORDER_TYPE_SELL if buy else m.ORDER_TYPE_BUY,
                       position=int(p.ticket), price=float(t.bid if buy else t.ask), deviation=50, magic=int(p.magic), comment="layer_trail", type_filling=fill)
            r = m.order_send(req)
            ok = r is not None and r.retcode in (m.TRADE_RETCODE_DONE, m.TRADE_RETCODE_PLACED)
            log("LAYER dong #%d %s %.2f magic=%d -> %s %s" % (p.ticket, sym, p.volume, p.magic, "OK" if ok else "LOI", "" if ok else getattr(r, "retcode", m.last_error())))
            n += 1 if ok else 0
        except Exception as e:
            log("LAYER loi dong #%s: %s" % (getattr(p, "ticket", "?"), repr(e)[:200]))
    return n

def status(c, m, asset, sym, lay):
    ps = mine(m, sym, lay)
    if ps is None: return None
    if not ps: return dict(asset=asset, n=0, lots=0.0, F=0.0, peak=0.0, X=0.0, atr=None, ps=ps)
    si = m.symbol_info(sym); ct = float(si.trade_contract_size) if si else 1.0
    lots = sum(p.volume for p in ps); F = sum(p.profit + p.swap for p in ps); a = atr_h1(m, sym, int(lay["atr_n"]))
    X = (a or 0.0) * lots * ct
    return dict(asset=asset, n=len(ps), lots=lots, F=F, X=X, atr=a, ps=ps)

def tick(c, m, force_log=False):
    """Goi tu vong cho cua he_run (~5 s). Tra danh sach chuoi nhat ky."""
    lay = L(c)
    if not lay["on"] or m is None: return []
    t = time.time()
    if not force_log and t - _S["last"] < float(lay["period_s"]): return []
    _S["last"] = t; _load(); out = []
    for asset, sym in c["symbols"].items():
        try:
            s = status(c, m, asset, sym, lay)
            if s is None: continue
            pk = _S["peak"].get(asset, 0.0)
            if s["n"] == 0:
                if pk: _S["peak"][asset] = 0.0; _save()
                continue
            pk, hit = trail_decide(pk, s["F"], s["X"], float(lay["arm_atr"]), float(lay["giveback_atr"]))
            if abs(pk - _S["peak"].get(asset, 0.0)) > 1e-6: _S["peak"][asset] = pk; _save()
            if t - _S["lastlog"].get(asset, 0) >= float(lay["log_every_s"]) or force_log:
                _S["lastlog"][asset] = t
                log("LAYER %s n=%d lots=%.2f/%.2f F=%.1f peak=%.1f atr=%s X=%.1f arm>=%.1f cho_dong<=%.1f" % (asset, s["n"], s["lots"], float(lay.get("cap_" + asset, 0)), s["F"], pk, ("%.2f" % s["atr"]) if s["atr"] else "?", s["X"],
                    float(lay["arm_atr"]) * s["X"], pk - float(lay["giveback_atr"]) * s["X"]))
            if hit and lay.get("trail_on", True):
                log("LAYER TRAIL %s: F=%.1f peak=%.1f X=%.1f -> dong %d lenh" % (asset, s["F"], pk, s["X"], s["n"]))
                close_all(c, m, sym, s["ps"], "trail"); _S["peak"][asset] = 0.0; _save()
        except Exception as e:
            log("LAYER loi %s: %s" % (asset, repr(e)[:200]))
    return out

if __name__ == "__main__":
    # --check: kiem tra KHONG gui lenh (doc vi the demo, in tran lot + trang thai trailing + thu logic tong hop)
    sys.path.insert(0, HERE)
    import he_cfd as C
    c = json.load(open(os.path.join(HERE, "he_config.json"), encoding="utf-8")); lay = L(c)
    assert cap_decide(0.40, 0.0, 0.06, 0.50) and not cap_decide(0.45, 0.0, 0.06, 0.50) and cap_decide(13.0, 0, 0.9, 14) and not cap_decide(12.0, 1.0, 1.5, 14)
    p, h = trail_decide(0, 50, 100, 2, 1); assert (p, h) == (50, False)
    assert trail_decide(250, 140, 100, 2, 1)[1] and not trail_decide(250, 160, 100, 2, 1)[1] and not trail_decide(150, 40, 100, 2, 1)[1]
    print("logic tong hop OK (cap_decide, trail_decide)")
    m = C.connect(int(c["demo_login"]), list(c["symbols"].values()))
    if m is None: print("MT5 demo chua san sang:", C._m.get("err")); sys.exit(1)
    a = m.account_info(); print("demo login=%s trade_mode=%s balance=%.2f equity=%.2f" % (a.login, a.trade_mode, a.balance, a.equity))
    for asset, sym in c["symbols"].items():
        s = status(c, m, asset, sym, lay)
        cap = float(lay.get("cap_" + asset, 0))
        print(asset, sym, "vi the=%d lots=%.2f tran=%.2f con_trong=%.2f F=%.2f atr_h1=%s X=%.2f" % (s["n"], s["lots"], cap, cap - s["lots"], s["F"], s["atr"], s["X"]))
        if s["n"]:
            print("  trailing: kich >= %.1f ; dong khi tut %.1f tu dinh (hien dinh=0 vi moi khoi dong)" % (lay["arm_atr"] * s["X"], lay["giveback_atr"] * s["X"]))
            for p in s["ps"]: print("  #%d magic=%d %s %.2f @%.3f lai=%.2f" % (p.ticket, p.magic, "BUY" if p.type == 0 else "SELL", p.volume, p.price_open, p.profit))
        for nm, lot in (("thu ro moi 0.24", 0.24), ("thu ro moi 3.34", 3.34)):
            if (asset == "XAU") == (lot < 1): print("  %s -> %s" % (nm, cap_block(c, m, asset, sym, lot) or "duoc vao"))
