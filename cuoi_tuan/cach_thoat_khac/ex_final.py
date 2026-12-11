# Ghep bo: goc / bo diem / bo diem + cach thoat moi duoc nhan; danh gia M1 danh muc + lop chung (trail_sim) + tick lag 5s
import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); QD = os.path.join(HERE, '..', 'quan_ly_theo_diem')
sys.path.insert(0, HERE); from ex_run import *
os.chdir(QD); sys.path.insert(0, QD); sys.path.insert(0, os.path.join(HERE, '..', 'luoi_3_truc'))
from pts_run2 import port
from run_lib import load as L0, metrics; import trail_sim as F
from ex_pick import pick
os.chdir(HERE)
idx0, A, S0 = L0(); BASEKW = dict(cap_g=0.20, cap_u=6, bk_mode=1, tr_start=1.5, tr_dist=1.0, pool_frac=0.0)
G = pd.read_csv('ex_grid_m1.csv'); TK = sys.argv[1] if len(sys.argv) > 1 else '/workspace/pts/tick_exit_lag5000.csv'
TT = pd.read_csv(TK, parse_dates=['tin', 'tout']) if os.path.exists(TK) else None
allids = np.arange(n, dtype=np.int64)
def merge(cs):
    P = params({})
    for c in cs:
        Q = params(c)
        for k in P:
            if not np.array_equal(Q[k], P0[k]): P[k] = Q[k]
    return P
def apply(assign):
    """assign: {ten he: [dict o]} ; he co trong REC dung bo diem; he khong co -> giu goc tru khi co o."""
    e0, n0, _, _ = run(allids, P0); ex = e0.copy(); net = n0.copy()
    for nm, cs in assign.items():
        if not cs: continue
        e, nt, _, _ = run(allids, merge(cs)); m = d['sys'] == NAMES.index(nm); ex[m] = e[m]; net[m] = nt[m]
    return ex, net
def tick_gain():
    if TT is None: return None
    rows = []
    for nm in NAMES:
        m = TT.name == nm; a = int(TT.asset[m].iloc[0]); sp = pd.Timestamp('2026-09-01')
        def st(v): return dict(IS=float(v[(TT.tin < sp)[m]].sum()), OOS=float(v[(TT.tin >= sp)[m]].sum()))
        rows.append(dict(sys=nm, fam='BASE', cell='BASE', **st(TT.net[m]))); rows.append(dict(sys=nm, fam='REC', cell='REC (bo diem)', **st(TT.REC[m])))
        for col in TT.columns:
            if '|' in col:
                fam, lab = col.split('|', 1)
                if (fam, lab) in {(f, l) for f, c, l in cells(a)}: rows.append(dict(sys=nm, fam=fam, cell=lab, **st(TT[col][m])))
    return pd.DataFrame(rows)
def tick_set(assign):
    if TT is None: return {}
    net = TT.REC.copy()
    for nm, cs in assign.items():
        if not cs: continue
        assert len(cs) == 1; m = TT.name == nm; a = int(TT.asset[m].iloc[0]); lab = [l for f, c, l in cells(a) if c == cs[0]]
        col = [k for k in TT.columns if k.endswith('|' + lab[0])] if lab else []
        if not col: return {}
        net[m] = TT.loc[m, col[0]]
    sp = pd.Timestamp('2026-09-01'); o = np.argsort(TT.tout.values, kind='stable'); eq = np.cumsum(net.values[o])
    return dict(t5_net=float(net.sum()), t5_IS=float(net[TT.tin < sp].sum()), t5_OOS=float(net[TT.tin >= sp].sum()), t5_DD=float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()))
def evaluate(name, assign, rows):
    ex, net = apply(assign); r, _, _, _ = port(ex, net); B = list(A); B[9] = net; B[13] = ex; res = F.sim(F.pvec(**BASEKW), *B)
    mm = metrics(res, idx0, 0, len(idx0)); mi = metrics(res, idx0, 0, S0); mo = metrics(res, idx0, S0, len(idx0))
    r.update(set=name, nsys=sum(1 for v in assign.values() if v), layer_net=mm['net'], layer_DD=mm['dd'], layer_IS=mi['net'], layer_OOS=mo['net']); r.update(tick_set(assign))
    r['cells'] = json.dumps({k: v for k, v in assign.items() if v}); rows.append(r)
def cell_of(nm, fam, lab):
    a = int(d['ast'][d['sys'] == NAMES.index(nm)][0]); return [c for f, c, l in cells(a) if f == fam and l == lab][0]
if __name__ == '__main__':
    PK = pick(G); TG = tick_gain(); rows = []
    SETS = {'BASE (khong quan ly)': None, 'REC = bo diem khuyen nghi': {}}
    for fam in ('F1', 'F2', 'F3', 'F4', 'F6'):
        SETS[f'A | REC + {fam}'] = {r.sys: [cell_of(r.sys, fam, r.cell)] for r in PK[(PK.fam == fam) & (PK.acc == 1)].itertuples()}
    # A tat ca: moi he lay o nhan duoc co dIS lon nhat
    acc = PK[PK.acc == 1].sort_values('dIS', ascending=False).drop_duplicates('sys')
    SETS['A | REC + tot nhat moi he'] = {r.sys: [cell_of(r.sys, r.fam, r.cell)] for r in acc.itertuples()}
    # B ben vung: maximin(M1 IS, M1 OOS, tick IS, tick OOS) so voi REC, va hon goc
    if TG is not None:
        b = {}
        for nm in NAMES:
            gm = G[G.sys == nm]; gt = TG[TG.sys == nm]; rm = gm[gm.fam == 'REC'].iloc[0]; rt = gt[gt.fam == 'REC'].iloc[0]
            bm = gm[gm.fam == 'BASE'].iloc[0]; bt = gt[gt.fam == 'BASE'].iloc[0]
            h = gm[gm.fam.isin(['F1', 'F2', 'F4', 'F6'])].merge(gt[['fam', 'cell', 'IS', 'OOS']], on=['fam', 'cell'], suffixes=('', '_t'))
            sc = np.minimum.reduce([h.IS - rm.IS, h.OOS - rm.OOS, h.IS_t - rt.IS, h.OOS_t - rt.OOS, h.IS - bm.IS, h.OOS - bm.OOS, h.IS_t - bt.IS, h.OOS_t - bt.OOS])
            if len(h) and sc.max() > 0: w = h.iloc[int(np.argmax(sc))]; b[nm] = [cell_of(nm, w.fam, w.cell)]; print('B', nm, w.fam, w.cell, round(sc.max()))
        SETS['B | REC + ben vung (M1+tick)'] = b
        TG.to_csv('ex_grid_tick5.csv', index=False); pick(TG, ('F1', 'F2', 'F4', 'F6')).to_csv('ex_pick_tick5.csv', index=False)
    for k, a in SETS.items():
        if a is None:
            ex, net = d['ex'].copy(), d['net'].copy(); r, _, _, _ = port(ex, net); B = list(A); res = F.sim(F.pvec(**BASEKW), *B)
            mm = metrics(res, idx0, 0, len(idx0)); mi = metrics(res, idx0, 0, S0); mo = metrics(res, idx0, S0, len(idx0))
            r.update(set=k, nsys=0, layer_net=mm['net'], layer_DD=mm['dd'], layer_IS=mi['net'], layer_OOS=mo['net'])
            if TT is not None:
                sp = pd.Timestamp('2026-09-01'); o = np.argsort(TT.tout.values, kind='stable'); eq = np.cumsum(TT.net.values[o])
                r.update(t5_net=float(TT.net.sum()), t5_IS=float(TT.net[TT.tin < sp].sum()), t5_OOS=float(TT.net[TT.tin >= sp].sum()), t5_DD=float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()))
            rows.append(r)
        else: evaluate(k, a, rows)
    R = pd.DataFrame(rows).set_index('set'); R.to_csv('ex_final_sets.csv'); pd.set_option('display.width', 300); pd.set_option('display.max_columns', 30)
    print(R[[c for c in ['nsys', 'net', 'IS', 'OOS', 'DD_mtm', 'DD_closed', 'layer_net', 'layer_IS', 'layer_OOS', 'layer_DD', 't5_net', 't5_IS', 't5_OOS', 't5_DD'] if c in R]].round(0).to_string())
    for k, a in SETS.items(): print(k, '->', {s: v for s, v in (a or {}).items()})
