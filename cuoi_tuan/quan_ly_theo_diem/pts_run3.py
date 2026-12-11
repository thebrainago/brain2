# Ro theo %TK (arm/khoa/cat lo) tung he + danh muc (tut equity trong ngay). M1.
import sys; sys.path.insert(0,'.')
from pts_run2 import *
import json
# --- ro ---
epv = d['ep']; rows = []
def run_basket(s, arm_pct, frac, cut_pct, base_assign=None):
    ids = np.where(d['sys'] == s)[0]; e = epv[ids]
    o = np.argsort(e, kind='stable'); ids_s = ids[o].astype(np.int64); es = e[o]
    st = np.r_[0, np.flatnonzero(np.diff(es)) + 1]; en = np.r_[st[1:], len(es)]
    return basket(arm_pct/100*BAL, frac, cut_pct/100*BAL, ids_s, st.astype(np.int64), en.astype(np.int64), d['ent'], d['ex'], d['dir'], d['vol'], d['pin'], d['net'], d['ast'], d['cl'], d['av'], d['day'], SPR, PV, SWB, LOTX)
for s, nm in enumerate(NAMES):
    m = d['sys'] == s; b = stats(d['net'][m], d['ex'][m], d['ent'][m], S); rows.append(dict(sys=nm, cell='BASE', arm=0, frac=0, cut=0, fired=0, **b))
    for arm in (0, 0.25, 0.5, 0.75, 1.0):
        for frac in ((0.5, 0.6, 0.7) if arm > 0 else (0,)):
            for cut in (0, 3, 5, 8):
                if arm == 0 and cut == 0: continue
                ex, net, al, fired = run_basket(s, arm, frac, cut)
                st = stats(net[m], ex[m], d['ent'][m], S)
                rows.append(dict(sys=nm, cell=f'RO arm{arm}% khoa{int(frac*100)}% cat{cut}%', arm=arm, frac=frac, cut=cut, fired=int(fired[m].sum()), **st))
B = pd.DataFrame(rows); B.to_csv('pts_basket.csv', index=False)
pd.set_option('display.width', 250)
for nm in NAMES:
    g = B[B.sys == nm]; b = g[g.cell == 'BASE'].iloc[0]; h = g[g.cell != 'BASE'].copy()
    h['dIS'] = h.IS - b.IS; h['dOOS'] = h.OOS - b.OOS; h['mm'] = np.minimum(h.dIS, h.dOOS)
    t = h.sort_values('mm', ascending=False).head(2)
    print(nm, 'base', round(b.net), 'DD', round(b.DD), '| ok', int((h.mm > 0).sum()), '/', len(h), '| best:', [(r.cell, round(r.net), round(r.IS), round(r.OOS), round(r.DD), r.fired) for r in t.itertuples()])
# --- cat lo u13 chi tiet ---
print(B[(B.sys == 'u13') & (B.arm == 0)][['cell', 'net', 'IS', 'OOS', 'DD', 'fired']].round(0).to_string(index=False))
# --- danh muc ---
prop = json.load(open('pts_final_sets.json'))
tests = {'BASE': {}, 'DE XUAT ATR': {s: prop['DE XUAT ATR (doc 22)'][NAMES[s]] for s in range(12) if NAMES[s] in prop['DE XUAT ATR (doc 22)']},
         'DIEM ben vung': {s: prop['DIEM ben vung'][NAMES[s]] for s in range(12) if NAMES[s] in prop['DIEM ben vung']}}
prow = []
for k, a in tests.items():
    ex, net = apply_set(a)
    for x in (0, 1, 1.5, 2, 3, 5, 8, 12, 16, 20):
        for blk in ((1, 0) if x else (1,)):
            r, _, _, _ = port(ex, net, None, x, blk); r.update(set=k, x_pct=x, block=blk); prow.append(r)
P = pd.DataFrame(prow); P.to_csv('pts_portfolio.csv', index=False)
print(P[['set', 'x_pct', 'block', 'net', 'IS', 'OOS', 'DD_mtm', 'worst_day_dd', 'fires', 'n']].round(0).to_string(index=False))
