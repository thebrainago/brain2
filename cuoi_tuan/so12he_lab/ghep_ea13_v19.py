# Ghep EA13 v2 (vang, sf_base) + V19 Donchian55 (rui ro 1% + D1 EMA200) vao so 12 he: trong / ngoai lop chung, co / khong dung lo ngay.
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ghep_lib import *
import pl_sim_dd as FD
D = sys.argv[1]
def fifo(csv, asset, sysid, norm):
    d = pd.read_csv(csv)
    d['t'] = pd.to_datetime(d.time, format='%Y.%m.%d %H:%M:%S').dt.tz_localize('Europe/Athens', ambiguous=False, nonexistent='shift_forward').dt.tz_convert('UTC').dt.tz_localize(None)
    q = {1: [], -1: []}; out = []
    for r in d.itertuples():
        s = 1 if r.type == 'buy' else -1
        if r.dir == 'in':
            q[s].append([r.t, r.vol, r.price, 10000.0 / r.bal if norm else 1.0])
        else:
            side = -s; rem = r.vol      # deal out 'sell' dong lenh buy
            while rem > 1e-9 and q[side]:
                p = q[side][0]; v = min(p[1], rem); fr = v / r.vol
                out.append((p[0], r.t, side, v * p[3], p[2], r.price, (r.profit + r.swap + r.comm) * fr * p[3]))
                p[1] -= v; rem -= v
                if p[1] <= 1e-9: q[side].pop(0)
    P = pd.DataFrame(out, columns=['tin', 'tout', 'dir', 'vol', 'pin', 'pout', 'net']); P['sys'] = sysid; P['asset'] = asset
    P['ent'] = np.searchsorted(IDX_NS, P.tin.values.astype('datetime64[ns]').astype(np.int64), side='right') - 1
    P['ex'] = np.maximum(np.searchsorted(IDX_NS, P.tout.values.astype('datetime64[ns]').astype(np.int64), side='right') - 1, P.ent)
    return P[(P.ent >= 0) & (P.tin >= IDX[0])].reset_index(drop=True)
E13 = fifo(f'{D}/ea13_sf_base_deals.csv', 0, 12, False)
V19 = fifo(f'{D}/v19g_r10_d1_deals.csv', 0, 13, True)
print('EA13 vi the trong cua so', len(E13), 'net', round(E13.net.sum()), '| V19', len(V19), 'net', round(V19.net.sum()))
def S(kw, A): return FD.sim(FD.pvec(**kw), *A)
def fm(r):
    a = met(r); o = met(r, R.SPLIT); i = met(r, 0, R.SPLIT)
    return 'net %6.0f DD %5.0f PF %.2f ND %5.1f | IS ND %5.1f | OOS net %6.0f DD %5.0f ND %5.1f | vang max %.2f' % (a['net'], a['dd_eq'], a['pf'], a['net_dd'], i['net_dd'], o['net'], o['dd_eq'], o['net_dd'], a['lot_vang_max'])
def sc(P, k): P = P.copy(); P['vol'] *= k; P['net'] *= k; return P
L1 = dict(cap_g=.25, cap_u=7, bk_mode=1, tr_start=2, tr_dist=1); L2 = dict(cap_g=.20, cap_u=6, bk_mode=1, tr_start=1.5, tr_dist=1)
for k in (0.5, 1.0):
    e, v = sc(E13, k), sc(V19, k)
    print(f'\n=== he so lot EA13/V19 = {k} (0,5 = tuong duong demo, vi lot sim = 1/2 lot demo)')
    for ln, L in (('lop moi 0.20/6 tr1.5/1', L2), ('lop cu 0.25/7 tr2/1', L1)):
        A0 = arrays(P0.copy()); r0 = S(L, A0)
        print(f'-- {ln}')
        print('%-36s' % 'so 12 he', fm(r0))
        for nm, X in (('EA13', [e]), ('V19', [v]), ('EA13+V19', [e, v])):
            rx = S({}, arrays(pd.concat(X, ignore_index=True)))
            print('%-36s' % (nm + ' ngoai lop (magic rieng)'), fm(add_sum(r0, rx)))
            print('%-36s' % (nm + ' TRONG lop (chiu tran)'), fm(S(L, arrays(pd.concat([P0] + X, ignore_index=True)))))
        print('%-36s' % 'EA13+V19 trong lop + dung ngay 3%', fm(S(dict(L, day_stop=3), arrays(pd.concat([P0, e, v], ignore_index=True)))))
        for cg in (0.25, 0.30):
            print('%-36s' % f'EA13+V19 trong lop, tran vang {cg}', fm(S(dict(L, cap_g=cg), arrays(pd.concat([P0, e, v], ignore_index=True)))))
