# -*- coding: utf-8 -*-
"""Quét quản lý vốn/vị thế cho sổ 12 hệ trên cache deals tick thật (pl_cache.npz) + pl_sim_fix.
Chọn trên nửa đầu (IS, trước 01/09/2026), báo nửa sau (OOS). Vốn giả định 10.000 USD, lot = pl_prep.DEMO_LOT (bằng 1/2 lot demo).
(c) dừng theo equity và lãi kép là hậu xử lý trên đường equity (xấp xỉ: khi dừng coi như đứng ngoài, mở lại thì đi theo đường gốc)."""
import sys, os, json, itertools, numpy as np
sys.path.insert(0, os.environ.get('PL_DIR', '/workspace/brain2_pl') + '/backtest_portfolio_layer')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'portfolio_layer'))
import pl_run as R, pl_prep, pl_sim_fix as F
SYS = pl_prep.SYSN; N = len(SYS); S = R.SPLIT; T = len(R.idx); CAP0 = 10000.0
DX = dict(cap_g=.25, cap_u=7, bk_mode=1, tr_start=2, tr_dist=1)   # lớp đang chạy (quy về lot sim)
def args(w):
    A = list(R.BASE); A[7] = A[7].copy(); A[9] = A[9].copy(); sy = A[10]
    for i in range(N): m = sy == i; A[7][m] *= w[i]; A[9][m] *= w[i]
    return A
def run(kw, w=None): return F.sim(F.pvec(**kw), *args(np.ones(N) if w is None else w))
def mt(r):
    a = R.metrics(r, 0, T); i = R.metrics(r, 0, S); o = R.metrics(r, S, T)
    return dict(net=a['net'], dd=a['dd_eq'], pf=a['pf'], nd=a['net_dd'], is_nd=i['net_dd'], is_net=i['net'], oos_net=o['net'], oos_dd=o['dd_eq'], oos_nd=o['net_dd'], lg=a['lot_vang_max'], lu=a['lot_spx_max'])
rows = []
def add(fam, name, kw, w=None, r=None):
    r = run(kw, w) if r is None else r; d = dict(ho=fam, ten=name, **mt(r)); rows.append(d); print(fam, name, d['net'], d['dd'], d['nd'], 'IS', d['is_nd'], 'OOS', d['oos_net'], d['oos_dd'], d['oos_nd'], flush=True); return r, d
rb, _ = add('moc', 'nen 12 he', {}); rl, _ = add('moc', 'lop chung dang chay', DX)
# (b) trần + trailing
TRS = {'tr1.5/1': dict(bk_mode=1, tr_start=1.5, tr_dist=1), 'tr2/1': dict(bk_mode=1, tr_start=2, tr_dist=1), 'tr3/1.5': dict(bk_mode=1, tr_start=3, tr_dist=1.5), 'tr_off': {}}
for g, u, (tn, tk) in itertools.product([.15, .2, .25, .3, .35], [5, 6, 7, 8, 9], TRS.items()):
    add('b_tran_trail', 'g%.2f u%d %s' % (g, u, tn), dict(cap_g=g, cap_u=u, **tk))
bb = max([d for d in rows if d['ho'] == 'b_tran_trail'], key=lambda d: d['is_nd'])
g_, u_, tn_ = bb['ten'].split(); BX = dict(cap_g=float(g_[1:]), cap_u=float(u_[1:]), **TRS[tn_]); print('BEST_IS_B', bb['ten'])
# hệ lẻ trên nửa đầu (để lấy trọng số, không nhìn OOS)
solo = []
for i in range(N):
    w = np.zeros(N); w[i] = 1; r = run({}, w); m = R.metrics(r, 0, S)
    d = np.diff(r[0][:S]); dl = np.add.reduceat(d, np.r_[0, np.flatnonzero(np.diff(R.idx[:S].normalize().values.astype('int64'))) + 1][:-0 or None]) if False else None
    ec = r[0][:S]; day = R.idx[:S].normalize().values; ch = np.r_[np.flatnonzero(day[1:] != day[:-1]), S - 1]; dpn = np.diff(np.r_[0, ec[ch]])
    solo.append(dict(he=SYS[i], is_net=m['net'], is_dd=max(m['dd_eq'], 1), is_nd=m['net_dd'], vol=max(dpn.std(), 1)))
    print('solo', solo[-1], flush=True)
def norm(w): w = np.maximum(np.array(w, float), 0); return w * N / w.sum()
WS = {'deu lot (hien tai)': np.ones(N), 'nghich bien dong': norm([1 / s['vol'] for s in solo]),
      'rui ro deu (1/DD)': norm([1 / s['is_dd'] for s in solo]), 'theo Net/DD': norm([max(s['is_nd'], 0) for s in solo]),
      'theo Net/DD can': norm([np.sqrt(max(s['is_nd'], 0)) for s in solo])}
for lay, kw in (('lop', DX), ('tranIS', BX)):
    for n, w in WS.items(): add('a_chia_lot', '%s | %s' % (n, lay), kw, w)
# (d) tập con: tham lam tiến / lùi theo IS Net/DD, dưới lớp chung
def isnd(sel, w0=None):
    w = np.array([1.0 if i in sel else 0.0 for i in range(N)]); return R.metrics(run(DX, w), 0, S)['net_dd']
cur = set(); best = -9; path_f = []
while True:
    c = [(isnd(cur | {i}), i) for i in range(N) if i not in cur]
    if not c: break
    v, i = max(c)
    if v <= best: break
    best = v; cur |= {i}; path_f.append(SYS[i])
wf = np.array([1.0 if i in cur else 0 for i in range(N)]); add('d_tap_con', 'tien: ' + ','.join(path_f), DX, wf)
cur = set(range(N)); best = isnd(cur); path_b = []
while len(cur) > 2:
    v, i = max((isnd(cur - {i}), i) for i in cur)
    if v <= best: break
    best = v; cur -= {i}; path_b.append(SYS[i])
wb = np.array([1.0 if i in cur else 0 for i in range(N)]); add('d_tap_con', 'lui bo: ' + (','.join(path_b) or '(khong bo)'), DX, wb)
rk = sorted(range(N), key=lambda i: -solo[i]['is_nd'])
for k, x in ((3, 1.5), (5, 1.5), (3, 2), (5, 1.25)):
    w = np.ones(N); w[rk[:k]] = x; add('d_tang_lot', 'top%d x%.2f (%s)' % (k, x, ','.join(SYS[i] for i in rk[:k])), DX, w)
    w2 = w.copy(); w2[rk[-3:]] = 0; add('d_tang_lot', 'top%d x%.2f + bo 3 yeu (%s)' % (k, x, ','.join(SYS[i] for i in rk[-3:])), DX, w2)
# (c) dừng theo equity + lãi kép: hậu xử lý trên đường lớp chung
tmin = R.BASE[0]; dayv = R.idx.normalize().values
def post(r, mode, L=0, pause_d=0):
    ec, ew = r[0], r[1]; d = np.diff(np.r_[0.0, ec]); g = ew - ec; E = 0.0; Eo = np.zeros(T); Wo = np.zeros(T); ds = 0.0; stop = False; pk = 0.0; until = -1
    for t in range(T):
        if t == 0 or dayv[t] != dayv[t - 1]: ds = E; stop = False
        s = (1 + E / CAP0) if mode == 'kep' else (max(1.0, 1 + pk / CAP0) if mode == 'kep_dinh' else 1.0)
        if mode == 'ngay' and stop: Eo[t] = Wo[t] = E; continue
        if mode == 'nghi' and tmin[t] < until: Eo[t] = Wo[t] = E; continue
        E += d[t] * s; W = E + g[t] * s
        if mode == 'ngay' and W - ds <= -L * CAP0 / 100: stop = True; E = W; W = E
        if mode == 'nghi':
            if pk - W >= L * CAP0 / 100: until = tmin[t] + pause_d * 1440; E = W; W = E; pk = E
        pk = max(pk, E); Eo[t] = E; Wo[t] = W
    return Eo, Wo
def ev(E, W, i0, i1):
    b0 = E[i0 - 1] if i0 else 0.0; e = E[i0:i1] - b0; w = W[i0:i1] - b0; dd = float((np.maximum.accumulate(np.maximum(e, 0)) - w).max()); return round(e[-1]), round(dd), round(e[-1] / dd, 2) if dd > 0 else 99
for name, mode, L, pdays in [('dung ngay -2%', 'ngay', 2, 0), ('dung ngay -3%', 'ngay', 3, 0), ('dung ngay -1.5%', 'ngay', 1.5, 0),
                             ('nghi 1 ngay khi DD 5%', 'nghi', 5, 1), ('nghi 3 ngay khi DD 5%', 'nghi', 5, 3), ('nghi 3 ngay khi DD 8%', 'nghi', 8, 3), ('nghi 1 ngay khi DD 3%', 'nghi', 3, 1),
                             ('lai kep theo equity', 'kep', 0, 0), ('lai kep chi tang o dinh', 'kep_dinh', 0, 0)]:
    E, W = post(rl, mode, L, pdays); a = ev(E, W, 0, T); i = ev(E, W, 0, S); o = ev(E, W, S, T)
    d = dict(ho='c_dung_equity', ten=name + ' | lop', net=a[0], dd=a[1], pf=None, nd=a[2], is_nd=i[2], is_net=i[0], oos_net=o[0], oos_dd=o[1], oos_nd=o[2], lg=None, lu=None); rows.append(d); print(d, flush=True)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ket_qua_qlv.json')
json.dump(dict(rows=rows, solo=solo, best_b=bb['ten'], weights={k: [round(x, 2) for x in v] for k, v in WS.items()}, sys=SYS), open(out, 'w'), ensure_ascii=False, indent=0, default=float)
