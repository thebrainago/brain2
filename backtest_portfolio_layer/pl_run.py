# -*- coding: utf-8 -*-
"""pl_run.py - quét các họ luật quản lý chung, chia IS (01/06–31/08/2026) / OOS (01/09–25/11/2026), walk-forward neo theo tháng,
độ ổn định tham số. Ra ket_qua/*.csv, tong_hop.json, equity_h1.csv (nền vs đề xuất)."""
import os, sys, json, itertools, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pl_sim import sim, pvec, PN, DEF
import pl_prep
OUT = os.path.join(HERE, 'ket_qua'); os.makedirs(OUT, exist_ok=True)
CACHE = os.environ.get('PL_CACHE', '/workspace/portfolio_layer/pl_cache.npz')
if not os.path.exists(CACHE): pl_prep.main(CACHE)
Z = np.load(CACHE)
idx = pd.to_datetime(Z['idx_ns'])
st = lambda n: np.vstack([Z[n + '0'], Z[n + '1']])
ep = Z['p_ep'].astype(np.int64); NE = int(ep.max() + 1); first = np.full(NE, -1, np.int64)
for i in range(len(ep) - 1, -1, -1): first[ep[i]] = i
I64 = lambda n: Z[n].astype(np.int64)
BASE = [Z['tmin'], st('cl'), st('lo'), st('hi'), st('av'), st('atr'), I64('p_dir'), Z['p_vol'].copy(), Z['p_pin'], Z['p_net'].copy(),
        I64('p_sys'), I64('p_asset'), I64('p_ent'), I64('p_ex'), ep, first, NE]
SPLIT = int(np.searchsorted(idx, pd.Timestamp('2026-09-01')))
MON = [int(np.searchsorted(idx, pd.Timestamp(m))) for m in ('2026-06-01', '2026-07-01', '2026-08-01', '2026-09-01', '2026-10-01', '2026-11-01')] + [len(idx)]
DAY = (idx.values.astype('datetime64[D]'))

def run(kw, A=BASE): return sim(pvec(**kw), *A)

def metrics(r, i0, i1):
    ec, ew, bl, mg, lots, tt, tp, cnt = r
    b0 = ec[i0 - 1] if i0 > 0 else 0.0; c0 = bl[i0 - 1] if i0 > 0 else 0.0
    e = ec[i0:i1] - b0; w = ew[i0:i1] - b0; b = bl[i0:i1] - c0
    pk = np.maximum.accumulate(np.maximum(e, 0)); dd = float((pk - w).max())
    pkb = np.maximum.accumulate(np.maximum(b, 0)); cdd = float((pkb - b).max())
    m = (tt >= i0) & (tt < i1); p = tp[m]; gl = -p[p < 0].sum()
    # thời gian hồi phục dài nhất (ngày) giữa hai đỉnh equity
    hi_ = np.maximum.accumulate(e); newpk = np.r_[True, e[1:] > hi_[:-1]]
    ts = idx[i0:i1][newpk].values; ts = np.r_[ts, idx[i1 - 1].to_datetime64()]
    rec = float(np.diff(ts).max() / np.timedelta64(1, 'D')) if len(ts) > 1 else 0.0
    net = float(e[-1])
    return dict(net=round(net, 0), pf=round(float(p[p > 0].sum() / gl), 2) if gl > 0 else 99.0, dd_eq=round(dd, 0), dd_dong=round(cdd, 0),
                net_dd=round(net / dd, 2) if dd > 0 else 99.0, so_lenh=int(m.sum()), ky_quy_dinh=round(float(mg[i0:i1].max()), 0),
                lot_vang_max=round(float(lots[i0:i1, 0].max()), 2), lot_spx_max=round(float(lots[i0:i1, 1].max()), 2), hoi_phuc_ngay=round(rec, 1))

def row(name, fam, kw):
    r = run(kw); a = metrics(r, 0, len(idx)); i = metrics(r, 0, SPLIT); o = metrics(r, SPLIT, len(idx))
    d = dict(ten=name, ho=fam, tham_so=json.dumps(kw))
    d.update({k: v for k, v in a.items()}); d.update({'is_' + k: i[k] for k in ('net', 'dd_eq', 'net_dd', 'pf')}); d.update({'oos_' + k: o[k] for k in ('net', 'dd_eq', 'net_dd', 'pf')})
    d.update(bo=int(r[7][1]), giam=int(r[7][2]), gop=int(r[7][3]), dong_som=int(r[7][4]), vi_the_max=int(r[7][5]))
    return d

DIST = [('g1u5', dict(dist_g=1, dist_u=5)), ('g2u10', dict(dist_g=2, dist_u=10)), ('g4u20', dict(dist_g=4, dist_u=20)), ('g8u40', dict(dist_g=8, dist_u=40)),
        ('g12u60', dict(dist_g=12, dist_u=60)), ('atr.25', dict(dist_atr=.25)), ('atr.5', dict(dist_atr=.5)), ('atr1', dict(dist_atr=1)), ('atr2', dict(dist_atr=2))]
def families():
    F = [('nen', 'nen', {})]
    for n in (1, 2, 3, 4, 6): F.append(('max%d' % n, '1_so_lenh_cung_chieu', dict(max_same=n)))
    for nm, d in DIST: F.append(('cach_' + nm, '2_khoang_cach_bo', dict(d, act=0)))
    for nm, d in DIST:
        F.append(('giam50_' + nm, '3_giam_gop', dict(d, act=1, red=.5))); F.append(('gop_' + nm, '3_giam_gop', dict(d, act=2)))
    for m in (1, 2):
        for tp, sl in itertools.product((0, 500, 1000, 2000), (0, 750, 1500, 3000)):
            if tp or sl: F.append(('ro%d_tp%d_sl%d' % (m, tp, sl), '4_dong_ro', dict(bk_mode=m, bk_tp=tp, bk_sl=sl)))
        for s, dd in itertools.product((1, 2, 3), (.5, 1, 1.5)): F.append(('ro%d_trail%g_%g' % (m, s, dd), '4_dong_ro', dict(bk_mode=m, tr_start=s, tr_dist=dd)))
    for h in (720, 1440, 2880, 4320, 7200): F.append(('giu%dh' % (h // 60), '4_dong_ro', dict(max_hold=h)))
    for a_, l_, md in itertools.product((360, 720, 1440, 2880), (150, 300, 600, 1200), (1, 2)):
        F.append(('ket%dh_%d_%s' % (a_ // 60, l_, 'cat' if md == 1 else 'quy'), '5_ket_lenh', dict(stuck_age=a_, stuck_loss=l_, stuck_mode=md)))
    for g, u in itertools.product((0, .2, .25, .3), (0, 4, 6, 8, 10, 12)):
        if g or u: F.append(('tran_g%g_u%g' % (g, u), '6_von_chung', dict(cap_g=g, cap_u=u)))
    for mc in (5, 8, 10, 15): F.append(('kyquy%d' % mc, '6_von_chung', dict(mcap=mc)))
    return F

def combos():
    out = []
    for ms, (dn, dd), ac, cu, cg, bk, mh in itertools.product((99, 2, 3, 4), [('0', {})] + [DIST[i] for i in (2, 3, 6, 7)], (0, 2), (0, 6, 8, 10), (0, .3),
            [{}, dict(bk_mode=2, bk_sl=1500), dict(bk_mode=1, bk_sl=1500), dict(bk_mode=2, tr_start=2, tr_dist=1)], (0, 2880)):
        if dn == '0' and ac == 2: continue
        kw = dict(dd); kw.update(bk)
        if ms != 99: kw['max_same'] = ms
        if dn != '0': kw['act'] = ac
        if cu: kw['cap_u'] = cu
        if cg: kw['cap_g'] = cg
        if mh: kw['max_hold'] = mh
        out.append(kw)
    return out

def main():
    # kiểm: lot đúng tỉ lệ sách (×150, không làm tròn) phải ra ~ sách gốc 211,90×150
    A2 = list(BASE); sc = np.ones(len(ep))
    for i, k in enumerate(pl_prep.SYSN):
        f, l0, lc = pl_prep.G.SYS[k]; sc[Z['p_sys'] == i] = (lc / l0 / 100 * 150) / (pl_prep.DEMO_LOT[k] / l0)
    A2[7] = BASE[7] * sc; A2[9] = BASE[9] * sc
    chk = metrics(run({}, A2), 0, len(idx))
    T = pd.read_csv(f'{OUT}/ho_luat.csv') if os.environ.get('PL_REUSE') else pd.DataFrame([row(n, f, kw) for n, f, kw in families()])
    T; T.to_csv(f'{OUT}/ho_luat.csv', index=False)
    base = T.iloc[0]
    # chọn trên IS: net/DD cao nhất, giữ ≥ 75% lãi IS của nền
    ok = T[T.is_net >= .75 * base.is_net]
    best = ok.sort_values('is_net_dd', ascending=False).groupby('ho').head(1).sort_values('ho')
    C = pd.read_csv(f'{OUT}/to_hop.csv') if os.environ.get('PL_REUSE') else pd.DataFrame([row('combo%d' % i, 'combo', kw) for i, kw in enumerate(combos())])
    C.to_csv(f'{OUT}/to_hop.csv', index=False)
    okc = C[C.is_net >= .75 * base.is_net].sort_values('is_net_dd', ascending=False)
    # walk-forward neo: chọn trên [06..m), thử tháng m (m = 08..11) trong toàn bộ ứng viên (họ + tổ hợp)
    cand = [json.loads(s) for s in pd.concat([T, C]).tham_so]
    MT = []
    for kw in cand:
        r = run(kw); MT.append(([metrics(r, 0, MON[j]) for j in range(2, 6)], [metrics(r, MON[j], MON[j + 1]) for j in range(2, 6)]))
    wf = []
    for jj, j in enumerate(range(2, 6)):
        tr = [m[0][jj] for m in MT]; bn = tr[0]['net']
        sc_ = [t['net_dd'] if t['net'] >= .75 * bn else -9 for t in tr]; b = int(np.argmax(sc_))
        te = MT[b][1][jj]; t0 = MT[0][1][jj]
        wf.append(dict(thang=str(idx[MON[j]])[:7], chon=json.dumps(cand[b]), test_net=te['net'], test_dd=te['dd_eq'], nen_net=t0['net'], nen_dd=t0['dd_eq']))
    W = pd.DataFrame(wf); W.to_csv(f'{OUT}/walk_forward.csv', index=False)
    # đề xuất: tổ hợp đơn giản tốt nhất IS (≤ 3 luật) — in ra để chọn tay, kèm lân cận
    json.dump(dict(kiem_lot_sach=chk, nen=base.to_dict(), tot_nhat_moi_ho=best.to_dict('records'), top_to_hop=okc.head(15).to_dict('records'),
                   walk_forward=wf), open(f'{OUT}/tong_hop_tmp.json', 'w'), ensure_ascii=False, indent=1, default=str)
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
    cols = ['ten', 'net', 'dd_eq', 'net_dd', 'pf', 'is_net', 'is_dd_eq', 'is_net_dd', 'oos_net', 'oos_dd_eq', 'oos_net_dd', 'ky_quy_dinh', 'lot_spx_max', 'lot_vang_max', 'so_lenh']
    print('kiem lot sach', chk); print(T.iloc[:1][cols]); print(best[cols].to_string()); print(okc.head(15)[cols + ['tham_so']].to_string()); print(W.to_string())
if __name__ == '__main__': main()
