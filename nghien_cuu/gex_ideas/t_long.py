"""Y tuong 4,5,6 tren lich su dai ES (gex-levels.com daily 2014-2026 + ES=F OHLC, VIX)."""
import numpy as np, pandas as pd, json, sys
from gexlib import *
D = '/workspace/gex_bt/data/'
lv = pd.read_csv(D + 'es_levels_daily.csv', parse_dates=['date']).set_index('date')
es = pd.read_csv(D + 'es_d.csv', index_col=0, parse_dates=True)[['open', 'high', 'low', 'close']]
vix = pd.read_csv(D + 'vix_d.csv', index_col=0, parse_dates=True)['close']
COST0 = 0.4; BUF = 0.0004; DMIN = 0.001
def cost(p): return COST0 * p / 7000.0

# bang ngay: muc cua ngay t (biet sau dong cua t), gia cua ngay t+1
dates = [d for d in lv.index if d in es.index]
es = es.loc[dates[0]:]
idx = list(es.index)
rows = []
for i in range(len(idx) - 1):
    t, t1 = idx[i], idx[i + 1]
    if t not in lv.index: continue
    L = lv.loc[t]; b = es.loc[t1]
    rows.append(dict(t=t, date=t1, o=b.open, h=b.high, l=b.low, c=b.close, c0=es.loc[t].close, h0=es.loc[t].high,
                     cw=L.call_wall, pw=L.put_wall, flip=L.gamma_flip, ng=L.net_gex_musd,
                     vix=vix.get(t, np.nan)))
B = pd.DataFrame(rows).set_index('t')
B['lg'] = B.ng > 0
B['lg_flip'] = np.where(B.flip.notna(), B.c0 > B.flip, np.nan)
print('ngay', len(B), B.date.min().date(), B.date.max().date())
res = {}; P = {}   # ket qua, p tho

def fmt(name, df, extra=None):
    s = summ(df); s['name'] = name
    if extra: s.update(extra)
    return s

# ---------- Y TUONG 4 ----------
ev = []
for t, r in B.iterrows():
    cs = cost(r.o)
    if r.cw == r.cw and r.cw - r.o >= DMIN * r.o:
        if r.h >= r.cw: ev.append(dict(day=t, date=r.date, kind='fade', side='C', lg=r.lg, lgf=r.lg_flip, pnl=r.cw - r.c - cs))
        bk = r.cw * (1 + BUF)
        if r.h >= bk: ev.append(dict(day=t, date=r.date, kind='brk', side='C', lg=r.lg, lgf=r.lg_flip, pnl=r.c - bk - cs))
    if r.pw == r.pw and r.o - r.pw >= DMIN * r.o:
        if r.l <= r.pw: ev.append(dict(day=t, date=r.date, kind='fade', side='P', lg=r.lg, lgf=r.lg_flip, pnl=r.c - r.pw - cs))
        bk = r.pw * (1 - BUF)
        if r.l <= bk: ev.append(dict(day=t, date=r.date, kind='brk', side='P', lg=r.lg, lgf=r.lg_flip, pnl=bk - r.c - cs))
E = pd.DataFrame(ev)
E.to_pickle('/workspace/gex_bt/data/ev4.pkl')
tab4 = []
fade = E[E.kind == 'fade']; brk = E[E.kind == 'brk']
for nm, df in (('fade_all', fade), ('fade_LG', fade[fade.lg]), ('fade_SG', fade[~fade.lg]),
               ('brk_all', brk), ('brk_LG', brk[brk.lg]), ('brk_SG', brk[~brk.lg])):
    tab4.append(fmt(nm, df))
pa = perm_pool(fade.pnl, int(fade.lg.sum()), fade[fade.lg].pnl.mean(), alt='greater')
pb = perm_pool(brk.pnl, int((~brk.lg).sum()), brk[~brk.lg].pnl.mean(), alt='greater')
tab4[1]['p'] = pa; tab4[5]['p'] = pb
# ket hop: fade|LG + brk|SG -- hoan vi nhan LG theo ngay
comb = pd.concat([fade[fade.lg], brk[~brk.lg]])
days = B.index.values; lgv = B.lg.values
pos = {d: i for i, d in enumerate(days)}
ei = E.day.map(pos).values; ek = (E.kind == 'fade').values; ep = E.pnl.values
def tstat(lgvec):
    l = lgvec[ei]; sel = (ek & l) | (~ek & ~l)
    return ep[sel].mean() if sel.any() else np.nan
obs = tstat(lgv); nul = np.array([tstat(RNG.permutation(lgv)) for _ in range(5000)])
pc = pval(nul[~np.isnan(nul)], obs, 'greater')
c = fmt('combined', comb); c['p'] = pc; tab4.append(c)
# nhay cam: dung 'tren/duoi flip' thay net_gex
Ef = E.dropna(subset=['lgf']); Ef = Ef.assign(lgf=Ef.lgf.astype(bool))
for nm, df in (('fade_aboveFlip', Ef[(Ef.kind == 'fade') & Ef.lgf]), ('fade_belowFlip', Ef[(Ef.kind == 'fade') & ~Ef.lgf]),
               ('brk_belowFlip', Ef[(Ef.kind == 'brk') & ~Ef.lgf]), ('brk_aboveFlip', Ef[(Ef.kind == 'brk') & Ef.lgf])):
    tab4.append(fmt('sens_' + nm, df))
res['4'] = tab4

# ---- ho 4 theo flip (dung dinh nghia cua Anh: tren/duoi gamma flip) ----
tab4f = []
Ef = Ef.copy(); fadef = Ef[Ef.kind == 'fade']; brkf = Ef[Ef.kind == 'brk']
for nm, df in (('fade_all(flip-defined)', fadef), ('fade_aboveFlip', fadef[fadef.lgf]), ('fade_belowFlip', fadef[~fadef.lgf]),
               ('brk_all(flip-defined)', brkf), ('brk_aboveFlip', brkf[brkf.lgf]), ('brk_belowFlip', brkf[~brkf.lgf])):
    tab4f.append(fmt(nm, df))
tab4f[1]['p'] = perm_pool(fadef.pnl, int(fadef.lgf.sum()), fadef[fadef.lgf].pnl.mean())
tab4f[5]['p'] = perm_pool(brkf.pnl, int((~brkf.lgf).sum()), brkf[~brkf.lgf].pnl.mean())
Bf = B[B.flip.notna()]; dayf = Bf.index.values; lgfv = Bf.lg_flip.values.astype(bool)
posf = {d: i for i, d in enumerate(dayf)}
eif = Ef.day.map(posf).values; ekf = (Ef.kind == 'fade').values; epf = Ef.pnl.values
def tstat_f(v):
    l = v[eif]; sel = (ekf & l) | (~ekf & ~l); return epf[sel].mean()
obsf = tstat_f(lgfv); nulf = np.array([tstat_f(RNG.permutation(lgfv)) for _ in range(5000)])
cf = fmt('combined(flip)', pd.concat([fadef[fadef.lgf], brkf[~brkf.lgf]])); cf['p'] = pval(nulf, obsf, 'greater')
tab4f.append(cf); res['4f'] = tab4f

# ---------- Y TUONG 5 ----------
bd = B.copy(); prev = bd.shift(1)  # hang t: muc cua t; prev: muc cua t-1
ev5 = []
idx_list = list(B.index)
for j in range(1, len(idx_list) - 1):
    t = idx_list[j]; tp = idx_list[j - 1]; tn = idx_list[j + 1]
    r = B.loc[t]; rp = B.loc[tp]; rn = B.loc[tn]
    cw0 = rp.cw
    if cw0 != cw0 or r.cw != r.cw: continue
    # dong cua t-1: o hang tp, 'c' la dong cua phien tp+1 = t. Dong cua phien t-1 = B.loc[tp].c0
    close_tm1 = B.loc[tp].c0; close_t = B.loc[t].c0
    if not (cw0 - close_tm1 >= DMIN * close_tm1 and close_t >= cw0): continue
    shifted = (r.cw - cw0) >= 0.0005 * close_t
    nxt_o, nxt_l, nxt_c = rn.o, rn.l, rn.c
    cs = cost(close_t)
    base = dict(day=t, date=rn.date, shifted=shifted)
    ev5.append(dict(base, kind='cc', pnl=(nxt_c - close_t - cs) if shifted else (close_t - nxt_c - cs)))
    if shifted and nxt_l <= cw0:
        ev5.append(dict(base, kind='retest', pnl=nxt_c - cw0 - cs, dist=close_t - cw0))
E5 = pd.DataFrame(ev5)
allret = (B.c - B.c0).values; allclose = B.c0.values; allo = B.o.values; alll = B.l.values; allc = B.c.values
tab5 = []
a = E5[(E5.kind == 'cc') & E5.shifted]; b = E5[(E5.kind == 'cc') & ~E5.shifted]; rt = E5[E5.kind == 'retest']
# placebo A: moi ngay -> long close->close tiep theo
nx_ret = np.array([B.loc[idx_list[j + 1]].c - B.loc[idx_list[j]].c0 for j in range(1, len(idx_list) - 1)])
nx_cs = np.array([cost(B.loc[idx_list[j]].c0) for j in range(1, len(idx_list) - 1)])
poolL = nx_ret - nx_cs; poolS = -nx_ret - nx_cs
s_a = fmt('5a_shifted_long_cc', a); s_a['p'] = perm_pool(poolL, len(a), a.pnl.mean()) if len(a) else np.nan
s_b = fmt('5b_notshifted_fade_cc', b); s_b['p'] = perm_pool(poolS, len(b), b.pnl.mean()) if len(b) else np.nan
# placebo cho retest: ngay ngau nhien + khoang cach ngau nhien tu tap su kien
nxt = [(B.loc[idx_list[j + 1]].l, B.loc[idx_list[j + 1]].c, B.loc[idx_list[j]].c0) for j in range(1, len(idx_list) - 1)]
nxt = np.array(nxt)
def retest_null(dists, iters=5000):
    out = []
    for _ in range(iters):
        k = RNG.integers(0, len(nxt), len(dists)); lvl = nxt[k, 2] - RNG.permutation(dists)
        hit = nxt[k, 0] <= lvl
        pn = nxt[k, 1] - lvl - COST0 * nxt[k, 2] / 7000
        out.append(pn[hit].mean() if hit.any() else np.nan)
    return np.array(out)
s_r = fmt('5a2_shifted_retest_buy', rt)
if len(rt) >= 8:
    nl = retest_null(rt.dist.values); s_r['p'] = pval(nl[~np.isnan(nl)], rt.pnl.mean(), 'greater')
tab5 = [s_a, s_r, s_b]
res['5'] = tab5
res['5_counts'] = dict(closethrough=len(a) + len(b), shifted=len(a), notshifted=len(b), retest=len(rt))
res['n_days'] = len(B)

# ---------- Y TUONG 6 ----------
ev6 = []
for t, r in B.iterrows():
    if r.vix != r.vix: continue
    sg = r.o * r.vix / 100 / np.sqrt(252); cs = cost(r.o)
    up, dn = r.o + sg, r.o - sg
    if r.h >= up: ev6.append(dict(day=t, date=r.date, side='U', lg=r.lg, pnl=up - r.c - cs, sg=sg, lvl=up, o=r.o))
    if r.l <= dn: ev6.append(dict(day=t, date=r.date, side='D', lg=r.lg, pnl=r.c - dn - cs, sg=sg, lvl=dn, o=r.o))
E6 = pd.DataFrame(ev6); E6.to_pickle('/workspace/gex_bt/data/ev6.pkl')
tab6 = []
for nm, df in (('6_EMfade_all', E6), ('6a_EMfade_LG', E6[E6.lg]), ('6b_EMfade_SG', E6[~E6.lg])):
    tab6.append(fmt(nm, df))
tab6[1]['p'] = perm_pool(E6.pnl, int(E6.lg.sum()), E6[E6.lg].pnl.mean(), alt='greater')
tab6[2]['p'] = perm_pool(E6.pnl, int((~E6.lg).sum()), E6[~E6.lg].pnl.mean(), alt='two')
# so sanh LG - SG
res['6'] = tab6
res['6_touch'] = dict(touch_rate=len(E6) / (2 * len(B)))
json.dump(res, open('/workspace/gex_bt/res_long.json', 'w'), default=float, indent=1)
for k in ('4', '4f', '5', '6'):
    print('== ý', k); print(pd.DataFrame(res[k]).round(3).to_string())
print(res['5_counts'], res['6_touch'])
