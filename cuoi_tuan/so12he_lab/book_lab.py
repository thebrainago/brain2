# Phong thi nghiem so 12 he: tap con / quan ly lenh / quan ly von, chon tren IS (06-08) hoac walk-forward theo thang, bao OOS.
import itertools, json, time, numpy as np, pandas as pd
from multiprocessing import Pool
from book_lib import *
OUT = os.environ.get('OUT', '/workspace/brain2-task/pl/lab'); os.makedirs(OUT, exist_ok=True)
def job_subset(mask):
    m = [(mask >> i) & 1 for i in range(NS)]
    r = {'mask': mask, 'k': sum(m), 'he': '+'.join(SYSN[i] for i in range(NS) if m[i])}
    r.update(summ(sim(L2, m))); return r
def job_om(kw):
    r = dict(kw); r.update(summ(sim(kw))); return r
def wf_month(df, score_cols=('n', 'd'), min_k=None):
    """chon tren cac thang truoc (tong net / DD max), test thang sau; thang test 2..5 (08..11)"""
    rows = []
    for k in range(2, 6):
        s = df[[f'n{j}' for j in range(k)]].sum(axis=1) / df[[f'd{j}' for j in range(k)]].max(axis=1).clip(lower=50)
        b = df.loc[s.idxmax()]; rows.append((k, b.name, round(s.max(), 2), round(b[f'n{k}']), round(b[f'd{k}'])))
    return rows
if __name__ == '__main__':
    t0 = time.time(); P = Pool(8)
    base = summ(sim(L2)); nolayer = summ(sim({}))
    print('NEN lop moi 0.20/6 tr1.5/1:', {k: round(v) if isinstance(v, float) else v for k, v in base.items()})
    # ---------- A. tap con ----------
    A = pd.DataFrame(P.map(job_subset, range(1, 2 ** NS), chunksize=32)); A.to_parquet(f'{OUT}/A_subsets.parquet')
    print('\n[A] %d tap con, %.0fs' % (len(A), time.time() - t0))
    grp = {'chi vang (7)': sum(1 << i for i in range(7)), 'chi US500 (5)': sum(1 << i for i in range(7, 12)), 'ca 12': 2 ** NS - 1}
    for n, mk in grp.items():
        x = A[A['mask'] == mk].iloc[0]; print('  %-16s net %6.0f DD %5.0f PF %.2f | IS %6.0f/%5.0f | OOS %6.0f/%5.0f' % (n, x.net, x.dd, x.pf, x.is_net, x.is_dd, x.oos_net, x.oos_dd))
    A['is_nd'] = A.is_net / A.is_dd.clip(lower=50); A['oos_nd'] = A.oos_net / A.oos_dd.clip(lower=50)
    for kk in (2, 3, 4, 6, 8, 10, 11):
        b = A[A.k == kk].sort_values('is_nd', ascending=False).iloc[0]
        print('  tot nhat IS k=%-2d %-40s IS ND %5.1f -> OOS net %6.0f DD %5.0f ND %5.1f' % (kk, b.he, b.is_nd, b.oos_net, b.oos_dd, b.oos_nd))
    print('  Ca 12: OOS ND %.1f; so tap con co OOS ND > ca 12: %d / %d; trong top 50 IS: %d' % (base['oos_net'] / base['oos_dd'], (A.oos_nd > base['oos_net'] / base['oos_dd']).sum(), len(A),
          (A.sort_values('is_nd', ascending=False).head(50).oos_nd > base['oos_net'] / base['oos_dd']).sum()))
    # tuong quan lai ngay tung he (chay rieng, khong lop)
    day = lambda r: pd.Series(np.diff(np.r_[0, r[0]]), index=R.idx).groupby(R.idx.date).sum()
    D = pd.DataFrame({SYSN[i]: day(sim({}, np.eye(NS)[i])) for i in range(NS)})
    D.loc[:pd.Timestamp('2026-08-31').date()].corr().round(2).to_csv(f'{OUT}/corr_is.csv')
    C = D.loc[:pd.Timestamp('2026-08-31').date()].corr()
    import scipy.cluster.hierarchy as H
    Lk = H.linkage(1 - C.values[np.triu_indices(NS, 1)], 'average'); cl = H.fcluster(Lk, 4, 'maxclust')
    print('  cum theo tuong quan IS (4 cum):', {int(c): [SYSN[i] for i in range(NS) if cl[i] == c] for c in set(cl)})
    print('  tuong quan TB giua cac he (IS): %.2f; vang-vang %.2f; US-US %.2f; vang-US %.2f' % (C.values[np.triu_indices(NS, 1)].mean(),
          C.iloc[:7, :7].values[np.triu_indices(7, 1)].mean(), C.iloc[7:, 7:].values[np.triu_indices(5, 1)].mean(), C.iloc[:7, 7:].values.mean()))
    wf = wf_month(A.set_index('he')); tot = 0
    for k, he, s, n, d in wf:
        print('  WF thang %d: chon %-45s -> net %5d DD %4d | ca 12: net %5d DD %4d' % (k + 6, he, n, d, base[f'n{k}'], base[f'd{k}'])); tot += n
    print('  WF tong 08-11: %d so voi ca 12: %d' % (tot, sum(base[f'n{k}'] for k in range(2, 6))))
    # ---------- B. quan ly lenh ----------
    grid = []
    for cg, cu, bk, (ts, td), sl, mh, ds, ms in itertools.product([0, .15, .20, .25, .30], [0, 5, 6, 7, 8], [0, 1, 2], [(1, .5), (1.5, 1), (2, 1), (3, 1), (1.5, .5), (2, 1.5)],
                                                                  [0, 150, 300], [0, 2880, 7200], [0, 3], [99, 3]):
        if bk == 0 and ((ts, td) != (1.5, 1) or sl): continue
        grid.append(dict(cap_g=cg, cap_u=cu, bk_mode=bk, tr_start=ts if bk else 0, tr_dist=td if bk else 0, bk_sl=sl, max_hold=mh, day_stop=ds, max_same=ms))
    t1 = time.time(); B = pd.DataFrame(P.map(job_om, grid, chunksize=16)); B.to_parquet(f'{OUT}/B_ordermgmt.parquet')
    print('\n[B] %d cau hinh quan ly lenh, %.0fs' % (len(B), time.time() - t1))
    B['is_nd'] = B.is_net / B.is_dd.clip(lower=50); B['oos_nd'] = B.oos_net / B.oos_dd.clip(lower=50)
    cols = ['cap_g', 'cap_u', 'bk_mode', 'tr_start', 'tr_dist', 'bk_sl', 'max_hold', 'day_stop', 'max_same']
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
    print('Top 10 theo IS ND (bao OOS):'); print(B.sort_values('is_nd', ascending=False).head(10)[cols + ['net', 'dd', 'pf', 'is_nd', 'oos_net', 'oos_dd', 'oos_nd']].round(2).to_string(index=False))
    for nm, q in (('dung ngay 3%', B.day_stop == 3), ('max_hold 2 ngay', B.max_hold == 2880), ('max_hold 5 ngay', B.max_hold == 7200), ('bk_sl 150', B.bk_sl == 150), ('bk_sl 300', B.bk_sl == 300),
                  ('max_same 3 (tran tuong quan)', B.max_same == 3), ('bk_mode 2 (ca so)', B.bk_mode == 2)):
        print('  %-30s: trung vi OOS ND %.1f (con lai %.1f); tot nhat IS -> OOS ND %.1f' % (nm, B[q].oos_nd.median(), B[~q].oos_nd.median(), B[q].sort_values('is_nd').iloc[-1].oos_nd))
    wf = wf_month(B); tot = 0
    for k, i, s, n, d in wf:
        print('  WF thang %d: chon %s -> net %5d DD %4d | nen %5d/%4d' % (k + 6, {c: B.loc[i, c] for c in cols}, n, d, base[f'n{k}'], base[f'd{k}'])); tot += n
    print('  WF tong 08-11: %d so voi nen: %d' % (tot, sum(base[f'n{k}'] for k in range(2, 6))))
    print('done %.0fs' % (time.time() - t0))
