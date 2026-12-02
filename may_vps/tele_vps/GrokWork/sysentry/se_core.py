# -*- coding: utf-8 -*-
"""se_core.py - may trang thai scalp xs1-xs10: 1 vi the / he thong, vao o open nen ke tiep, thoat SL/TP/het gio theo dung scalp.sim_one (adverse-first, gap-through,
spread + 0.5 slip). Rule 'free': tin hieu o nen thoat bi bo; chi vao lai khi nen quyet dinh > nen thoat. Khong IO mang, khong gui, khong dat lenh.
Tat ca trang thai la JSON (khoi phuc sau khi may tat)."""
import numpy as np, pandas as pd, json, os, datetime as dt
SLIP = 0.5

def iso(ts): return pd.Timestamp(ts).tz_convert('UTC').strftime('%Y-%m-%d %H:%M:%S')
def parse(s): return pd.Timestamp(s, tz='UTC') if s is not None else None

def new_state():
    return dict(version=1, last_bar_ts=None, systems={}, sent=[], counters={}, started=None)

def sys_state(state, name):
    return state['systems'].setdefault(name, dict(pos=None, skip_ts=None))

def exit_check(d, e, sl, tp, o, h, l, c, sk):
    """-> (exit_px, why) hoac (None, None). Giong scalp.sim_one cho 1 nen k."""
    if d > 0:
        if o <= sl: return o - SLIP*sk, 'SL'
        if l <= sl: return sl - SLIP*sk, 'SL'
        if o >= tp: return o, 'TP'
        if h >= tp: return tp, 'TP'
    else:
        if o + sk >= sl: return o + sk + SLIP*sk, 'SL'
        if h + sk >= sl: return sl + SLIP*sk, 'SL'
        if o + sk <= tp: return o + sk, 'TP'
        if l + sk <= tp: return tp, 'TP'
    return None, None

def step_bar(name, st, prm, ts, o, h, l, c, sp, s_k, ok_k, now_utc, stale_s, emit):
    """Xu ly 1 nen DA DONG (ts = gio mo nen, UTC). emit(ev) nhan dict. Tra ve None."""
    pos = st['pos']
    # (1) nen vao lenh = nen dau tien sau nen quyet dinh
    if pos is not None and pos['j_ts'] is None and ts > parse(pos['i_ts']):
        d = pos['dir']
        if d > 0: e = o + sp + SLIP*sp; sl = e - prm['sl']; tp = e + prm['tp']
        else:     e = o - SLIP*sp;       sl = e + prm['sl']; tp = e - prm['tp']
        pos.update(j_ts=iso(ts), e=float(e), sl=float(sl), tp=float(tp), nb=0, j_open=float(o), j_spr=float(sp))
    # (2) quan ly vi the mo
    if pos is not None and pos['j_ts'] is not None:
        pos['nb'] += 1
        d, e, sl, tp = pos['dir'], pos['e'], pos['sl'], pos['tp']
        px, why = exit_check(d, e, sl, tp, o, h, l, c, sp)
        if px is None and pos['nb'] >= prm['hold']:
            px, why = (c if d > 0 else c + sp), 'TIME'
        if px is not None:
            pnl = (px - e) if d > 0 else (e - px)
            emit(dict(type='EXIT', system=name, why=why, ts=iso(ts), pos=dict(pos), px=float(px), pnl=float(pnl),
                      late=bool((now_utc - (ts + pd.Timedelta(minutes=1))).total_seconds() > stale_s)))
            st['pos'] = None; st['skip_ts'] = iso(ts); pos = None
    # (3) quyet dinh moi
    if pos is None and (st['skip_ts'] is None or ts > parse(st['skip_ts'])) and s_k != 0 and ok_k:
        stale = (now_utc - (ts + pd.Timedelta(minutes=1))).total_seconds() > stale_s
        pos = dict(dir=int(s_k), i_ts=iso(ts), j_ts=None, missed=bool(stale), sent=False, nb=0)
        st['pos'] = pos
        emit(dict(type='ENTER', system=name, ts=iso(ts), dir=int(s_k), stale=bool(stale), pos=pos))

def run_bars(state, D, sigs, progs, k0, k1, now_fn, stale_s, emit, only=None):
    """Xu ly cac nen index k0..k1-1 (da dong) cua bang D. sigs: name->(s,ok). now_fn(ts)-> thoi diem 'hien tai' (UTC) khi xu ly nen do."""
    idx = D.index; O = D.open.values; H = D.high.values; L = D.low.values; C = D.close.values; SP = D.spread_px.values
    for k in range(k0, k1):
        ts = idx[k]; now = now_fn(ts)
        for name, prm in progs.items():
            if only and name not in only: continue
            s, ok = sigs[name]
            step_bar(name, sys_state(state, name), prm, ts, O[k], H[k], L[k], C[k], SP[k], int(s[k]), bool(ok[k]), now, stale_s, emit)
        state['last_bar_ts'] = iso(ts)

def save_state(path, state):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f: json.dump(state, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)

def load_state(path):
    try:
        with open(path, encoding='utf-8') as f: return json.load(f)
    except Exception:
        return None
