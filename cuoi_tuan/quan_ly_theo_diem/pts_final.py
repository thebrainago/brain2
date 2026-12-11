# Chon o ben vung (M1 + tick tre 1s deu hon goc ca 2 nua), so sanh 4 nhom (diem / USD / %TK / ATR) o muc bo 12 he.
import sys, json; sys.path.insert(0, '.')
from pts_run2 import *
sys.path.insert(0, '../luoi_3_truc')
G = {'M1': GR}
for l in (0, 1000, 3000): G[f'T{l}'] = pd.read_csv(f'pts_tick_grid_lat{l}.csv')
TK = {l: pd.read_csv(f'/workspace/pts/tick_lat{l}.csv', parse_dates=['tin', 'tout']) for l in (0, 1000, 3000)}
def mm_tab(df, nm):
    g = df[df.sys == nm]; b = g[g.fam == 'BASE'].iloc[0]; h = g[g.fam != 'BASE'].set_index('cell')
    return (np.minimum(h.IS - b.IS, h.OOS - b.OOS)), h
FAMS = {'DIEM': ['PTS'], 'USD': ['USD'], '%TK': ['PCT'], 'ATR': ['ATR'], 'HYB': ['HYB']}
def robust(fam_list, key=('M1', 'T1000')):
    out = {}; info = {}
    for s, nm in enumerate(NAMES):
        mms = {k: mm_tab(G[k], nm)[0] for k in key}
        cells = [c for c in mms['M1'].index if c in mms[key[1]].index and (c.split()[0] in fam_list if False else True)]
        fam_of = GR[GR.sys == nm].set_index('cell').fam
        cells = [c for c in cells if fam_of.get(c) in fam_list]
        sc = pd.Series({c: min(mms[k][c] for k in key) for c in cells}).sort_values(ascending=False)
        if len(sc) and sc.iloc[0] > 0: out[s] = sc.index[0]; info[nm] = (sc.index[0], round(float(sc.iloc[0])))
        else: out[s] = None
    return out, info
def tick_eval(assign, l):
    T = TK[l]; net = T.net.copy()
    for s, lab in assign.items():
        if lab is None: continue
        nm = NAMES[s]; a = sys_ast[s]; col = f'{a}|{lab}'; m = (T.name == nm).values; net[m] = T.loc[m, col]
    split = pd.Timestamp('2026-09-01'); o = np.argsort(T.tout.values, kind='stable'); eq = np.cumsum(net.values[o])
    dd = float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max())
    return dict(net=float(net.sum()), IS=float(net[T.tin < split].sum()), OOS=float(net[T.tin >= split].sum()), DD=dd)
if __name__ == '__main__':
    SETS = {'BASE': {}}
    SETS['LIVE ATR 1/0.2'] = {s: 'ATR 0/1.0/0.2' for s in (1, 7, 8, 10, 11)}
    SETS['DE XUAT ATR (doc 22)'] = {0: 'ATR 0.2/0.3/0.2', 1: 'ATR 0.05/0.5/0.2', 8: 'ATR 0.05/1.0/0.2', 9: 'ATR 0/1.0/0.2', 10: 'ATR 0.05/0.7/0.2', 11: 'ATR 0.05/1.0/0.2', 7: 'ATR 0.05/0.7/0.2'}
    INFO = {}
    for k, fl in FAMS.items():
        a, info = robust(fl); SETS[f'{k} ben vung'] = a; INFO[k] = info
    a, info = robust(['PTS', 'USD', 'PCT', 'ATR', 'HYB']); SETS['TRON (tot nhat moi he)'] = a; INFO['TRON'] = info
    rows = []
    # lop chung (F.sim) cho so sanh voi doc 22
    from run_lib import load as L0; import trail_sim as F
    idx, A, S0 = L0(); BASEKW = dict(cap_g=0.20, cap_u=6, bk_mode=1, tr_start=1.5, tr_dist=1.0, pool_frac=0.0)
    for k, a in SETS.items():
        ex, net = apply_set(a); r, _, _, _ = port(ex, net); r['set'] = k
        B = list(A); B[9] = net; B[13] = ex; res = F.sim(F.pvec(**BASEKW), *B)
        from run_lib import metrics
        m = metrics(res, idx, 0, len(idx)); mi = metrics(res, idx, 0, S0); mo = metrics(res, idx, S0, len(idx))
        r.update(layer_net=m['net'], layer_DD=m['dd'], layer_IS=mi['net'], layer_OOS=mo['net'])
        for l in (0, 1000, 3000):
            t = tick_eval(a, l); r.update({f't{l}_net': t['net'], f't{l}_IS': t['IS'], f't{l}_OOS': t['OOS'], f't{l}_DD': t['DD']})
        rows.append(r)
    R = pd.DataFrame(rows).set_index('set'); R.to_csv('pts_final_sets.csv'); pd.set_option('display.width', 300)
    print(R[['net', 'IS', 'OOS', 'DD_mtm', 'layer_net', 'layer_DD', 'layer_IS', 'layer_OOS']].round(0).to_string())
    print(R[['t0_net', 't0_IS', 't0_OOS', 't0_DD', 't1000_net', 't1000_IS', 't1000_OOS', 't3000_net', 't3000_IS', 't3000_OOS']].round(0).to_string())
    json.dump({k: {NAMES[s]: v for s, v in a.items() if v} for k, a in SETS.items()}, open('pts_final_sets.json', 'w'), ensure_ascii=False, indent=1)
    for k, v in INFO.items(): print(k, v)
