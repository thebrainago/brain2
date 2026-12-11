# So sanh 4 nhom (diem / USD / %TK / ATR) + hybrid + to hop linh hoat: giao thuc A = chon tren IS, nhan neu OOS>0 ; giao thuc B = ben vung (M1 va tick tre cap nhat SL 5s deu hon goc ca 2 nua)
import sys, json; sys.path.insert(0, '.'); sys.path.insert(0, '../luoi_3_truc')
from pts_run2 import *
from run_lib import load as L0, metrics; import trail_sim as F
C = pd.read_csv('pts_cmb_grid.csv'); GM = pd.concat([GR, C[C.fam != 'BASE']], ignore_index=True)
T0 = pd.read_csv('pts_tick_cmb_lat0.csv'); T5b = pd.read_csv('pts_tick_grid_lag5000.csv'); T5c = pd.read_csv('pts_tick_cmb_lag5000.csv')
GT0 = T0; GT5 = pd.concat([T5b, T5c[T5c.fam != 'BASE']], ignore_index=True)
P0 = pd.read_csv('/workspace/pts/tick_cmb_lat0.csv', parse_dates=['tin', 'tout'])
P5 = pd.concat([pd.read_csv('/workspace/pts/tick_lag5000.csv', parse_dates=['tin', 'tout']), pd.read_csv('/workspace/pts/tick_cmb_lag5000.csv').filter(like='|')], axis=1)
GT0 = pd.read_csv('pts_tick_cmb_lat0.csv')
FAM = {'DIEM': ['PTS'], 'USD': ['USD'], '%TK': ['PCT'], 'ATR': ['ATR'], 'HYB': ['HYB'], 'TOHOP-A': ['CMB-A', 'CMB-AR'], 'TOHOP-B': ['CMB-B', 'CMB-BR'], 'TOHOP (A+B)': ['CMB-A', 'CMB-AR', 'CMB-B', 'CMB-BR']}
def gains(df, nm):
    g = df[df.sys == nm]; b = g[g.fam == 'BASE'].iloc[0]; h = g[g.fam != 'BASE'].set_index('cell')
    return pd.DataFrame(dict(fam=h.fam, dIS=h.IS - b.IS, dOOS=h.OOS - b.OOS, dnet=h.net - b.net))
def protoA(fl):
    out = {}
    for s, nm in enumerate(NAMES):
        h = gains(GM, nm); h = h[h.fam.isin(fl)]
        if not len(h): out[s] = None; continue
        r = h.sort_values('dIS', ascending=False).iloc[0]; out[s] = r.name if (r.dIS > 0 and r.dOOS > 0) else None
    return out
def protoB(fl):
    out = {}
    for s, nm in enumerate(NAMES):
        hm = gains(GM, nm); ht = gains(GT5, nm); h = hm[hm.fam.isin(fl)]
        h = h[h.index.isin(ht.index)]
        if not len(h): out[s] = None; continue
        sc = np.minimum(np.minimum(h.dIS, h.dOOS), np.minimum(ht.loc[h.index, 'dIS'], ht.loc[h.index, 'dOOS'])).sort_values(ascending=False)
        out[s] = sc.index[0] if sc.iloc[0] > 0 else None
    return out
def tick_eval(assign, T):
    net = T.net.copy()
    for s, lab in assign.items():
        if lab is None: continue
        m = (T.name == NAMES[s]).values; net[m] = T.loc[m, f'{sys_ast[s]}|{lab}']
    split = pd.Timestamp('2026-09-01'); o = np.argsort(T.tout.values, kind='stable'); eq = np.cumsum(net.values[o])
    return dict(net=float(net.sum()), IS=float(net[T.tin < split].sum()), OOS=float(net[T.tin >= split].sum()), DD=float(( np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()))
idx, A, S0 = L0(); BASEKW = dict(cap_g=0.20, cap_u=6, bk_mode=1, tr_start=1.5, tr_dist=1.0, pool_frac=0.0)
def evaluate(name, a, rows):
    ex, net = apply_set(a); r, _, _, _ = port(ex, net); B = list(A); B[9] = net; B[13] = ex; res = F.sim(F.pvec(**BASEKW), *B)
    m = metrics(res, idx, 0, len(idx)); mi = metrics(res, idx, 0, S0); mo = metrics(res, idx, S0, len(idx))
    r.update(set=name, nsys=sum(v is not None for v in a.values()), layer_net=m['net'], layer_DD=m['dd'], layer_IS=mi['net'], layer_OOS=mo['net'])
    for tag, T in (('t0', P0), ('t5', P5)):
        t = tick_eval(a, T); r.update({f'{tag}_net': t['net'], f'{tag}_IS': t['IS'], f'{tag}_OOS': t['OOS'], f'{tag}_DD': t['DD']})
    rows.append(r)
if __name__ == '__main__':
    rows = []; SETS = {}
    SETS['BASE'] = {}; SETS['LIVE ATR 1/0.2'] = {s: 'ATR 0/1.0/0.2' for s in (1, 7, 8, 10, 11)}
    SETS['DE XUAT ATR (doc 22)'] = {0: 'ATR 0.2/0.3/0.2', 1: 'ATR 0.05/0.5/0.2', 8: 'ATR 0.05/1.0/0.2', 9: 'ATR 0/1.0/0.2', 10: 'ATR 0.05/0.7/0.2', 11: 'ATR 0.05/1.0/0.2', 7: 'ATR 0.05/0.7/0.2'}
    for k, fl in FAM.items(): SETS[f'A | {k}'] = protoA(fl)
    for k, fl in FAM.items(): SETS[f'B | {k}'] = protoB(fl)
    allf = ['PTS', 'USD', 'PCT', 'ATR', 'HYB', 'CMB-A', 'CMB-AR', 'CMB-B', 'CMB-BR']
    SETS['A | TAT CA (chon tren IS)'] = protoA(allf); SETS['B | TAT CA (ben vung)'] = protoB(allf)
    for k, a in SETS.items(): evaluate(k, a, rows)
    R = pd.DataFrame(rows).set_index('set'); R.to_csv('pts_final2_sets.csv'); pd.set_option('display.width', 320); pd.set_option('display.max_columns', 40)
    print(R[['nsys', 'net', 'IS', 'OOS', 'DD_mtm', 'layer_net', 'layer_DD', 'layer_IS', 'layer_OOS', 't0_net', 't0_IS', 't0_OOS', 't5_net', 't5_IS', 't5_OOS', 't5_DD']].round(0).to_string())
    json.dump({k: {NAMES[s]: v for s, v in a.items() if v} for k, a in SETS.items()}, open('pts_final2_sets.json', 'w'), ensure_ascii=False, indent=1)
    # bang tung he: moi nhom -> o (giao thuc A) + lai M1 dIS/dOOS + tick lag5000
    det = []
    for k in ['DIEM', 'USD', '%TK', 'ATR', 'TOHOP (A+B)']:
        a = SETS[f'A | {k}']
        for s, nm in enumerate(NAMES):
            lab = a[s]; hm = gains(GM, nm); ht = gains(GT5, nm); h0 = gains(GT0, nm)
            # o chon tren IS bat ke OOS de cho thay ca truong hop bi loai
            h = hm[hm.fam.isin(FAM[k])]; r = h.sort_values('dIS', ascending=False).iloc[0]
            det.append(dict(nhom=k, he=nm, cell=r.name, nhan=int(lab is not None), dIS=r.dIS, dOOS=r.dOOS, t0_dIS=h0.loc[r.name, 'dIS'] if r.name in h0.index else np.nan, t0_dOOS=h0.loc[r.name, 'dOOS'] if r.name in h0.index else np.nan,
                            t5_dIS=ht.loc[r.name, 'dIS'] if r.name in ht.index else np.nan, t5_dOOS=ht.loc[r.name, 'dOOS'] if r.name in ht.index else np.nan))
    D = pd.DataFrame(det); D.to_csv('pts_final2_tung_he.csv', index=False); print(D.round(0).to_string(index=False))
