# Ho 7: phia vao lenh cua cac he US (u13...): nghi N phut / doi hoi Z ATR sau khi lenh bi trail dong; tran so tang mo toi da k. Lenh bi chan -> net 0.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ex_run import *
def f7_mask(nm, e0, h0, N=None, Z=None, k=None):
    s = NAMES.index(nm); ids = np.where(d['sys'] == s)[0]; ids = ids[np.argsort(d['ent'][ids], kind='stable')]
    a = int(d['ast'][ids[0]]); keep = np.ones(n, bool); tm = d['tmin']
    closes = []  # (thoi diem dong, gia dong, chieu) cua lenh trail
    openx = []   # thoi diem thoat cua lenh dang giu
    for i in ids:
        t = tm[d['ent'][i]]; blk = False
        for (tc, pc, dc) in closes:
            if tc > t: continue
            if N is not None and t - tc < N: blk = True
            if Z is not None and dc == d['dir'][i] and t - tc < 1440 and d['dir'][i] * (d['pin'][i] - pc) > -Z * d['atr_e'][i]: blk = True
        if k is not None and sum(1 for x in openx if x > d['ent'][i]) >= k: blk = True
        if blk: keep[i] = False; continue
        openx.append(e0[i])
        if h0[i] == 1: closes.append((tm[min(e0[i], T - 1)], d['cl'][a, min(e0[i], T - 1)], d['dir'][i]))
    return keep
if __name__ == '__main__':
    allids = np.arange(n, dtype=np.int64); e0, n0, _, h0 = run(allids, P0); rows = []
    for nm in ('u13', 'u12', 'u2', 'up1', 'up2'):
        s = NAMES.index(nm); m = d['sys'] == s
        b = stats(d['net'][m], d['ex'][m], d['ent'][m], S); r0 = stats(n0[m], e0[m], d['ent'][m], S)
        rows += [dict(sys=nm, fam='BASE', cell='BASE', **b), dict(sys=nm, fam='REC', cell='REC (bo diem)', **r0)]
        C = [(f'Nghi {N}p sau trail', dict(N=N)) for N in (15, 30, 60, 120, 240)] + [(f'Cho hoi {Z}ATR sau trail', dict(Z=Z)) for Z in (0.3, 0.5, 1.0)] + [(f'Toi da {k} tang mo', dict(k=k)) for k in (1, 2, 3)]
        for lab, c in C:
            kp = f7_mask(nm, e0, h0, **c); nt = np.where(kp, n0, 0.0); st = stats(nt[m], e0[m], d['ent'][m], S)
            rows.append(dict(sys=nm, fam='F7', cell=lab, cut=int((~kp & m).sum()), **st))
    df = pd.DataFrame(rows); df.to_csv('ex_f7_m1.csv', index=False)
    from ex_pick import pick; print(pick(df, ('F7',)).to_string(index=False))
    print(df[df.fam == 'F7'][['sys', 'cell', 'cut', 'IS', 'OOS', 'DD']].to_string(index=False))
