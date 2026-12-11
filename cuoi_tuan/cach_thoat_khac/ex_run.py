# Luoi cac cach thoat khac chong len bo DIEM khuyen nghi; M1 06-11/2026. Chon tren 06-08, nhan neu hon CA goc va bo diem o ca 2 nua.
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ex_core import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quan_ly_theo_diem'))
from pts_data import load
from pts_core import stats
d = load(); n = len(d['dir']); S = d['S']; T = d['T']; idx = d['idx']; pvp = PV[d['ast']]
LB, LS = levels(d)
# --- tham so bo diem khuyen nghi ---
R = {k: np.full(n, np.inf if k in ('arm', 'arm1') else 0.0) for k in ('arm', 'lock', 'dist', 'frac', 'step', 'arm1', 'lock1')}
for s, nm in enumerate(NAMES):
    if nm not in REC: continue
    m = d['sys'] == s; fam, c = REC[nm]; out = cell_params(fam, c, d['atr_e'], d['vol'], pvp, n)
    for k, v in zip(('arm', 'lock', 'dist', 'frac', 'step', 'arm1', 'lock1'), out): R[k][m] = np.broadcast_to(v, n)[m]
# --- moc dong lenh theo phien / tin (UTC) ---
def ny(ts_list):
    return pd.DatetimeIndex(pd.to_datetime(ts_list)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None)
days = pd.date_range('2026-05-31', '2026-11-28', freq='D')
CAL = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'orderflow_mo_rong', 'ket_qua', 'bls_cpi_nfp.csv'), parse_dates=['t_et'])
FOMC = ['2026-06-17 14:00', '2026-07-29 14:00', '2026-09-16 14:00', '2026-10-28 14:00']   # lich FOMC 2026 da cong bo (quyet dinh 14:00 ET)
wk = days[days.dayofweek < 5]
FL = {'a_1555NY': ny([f'{x.date()} 15:55' for x in wk]), 'b_1650NY': ny([f'{x.date()} 16:50' for x in wk]),
      'c_thu6_1650NY': ny([f'{x.date()} 16:50' for x in days[days.dayofweek == 4]]),
      'd_CPI_NFP_-5p': ny([str(t - pd.Timedelta(minutes=5)) for t in CAL.t_et if '2026-05-31' <= str(t) <= '2026-11-28']),
      'e_FOMC_-5p': ny([str(pd.Timestamp(t) - pd.Timedelta(minutes=5)) for t in FOMC])}
FL['f_tin_CPI_NFP_FOMC'] = FL['d_CPI_NFP_-5p'].append(FL['e_FOMC_-5p']).sort_values()
tin = idx.values[d['ent']]; tout = idx.values[np.minimum(d['ex'], T - 1)]
def flat_idx(times):
    tv = times.values; j = np.searchsorted(tv, tin, side='right'); out = np.full(n, -1, np.int64)
    ok = j < len(tv); ft = np.where(ok, tv[np.clip(j, 0, len(tv) - 1)], np.datetime64('2100-01-01'))
    use = ok & (ft < tout); out[use] = np.searchsorted(idx.values, ft[use], side='left')
    return out, np.where(use, ft.astype('datetime64[ms]').astype(np.int64), 0)
FLI = {k: flat_idx(v) for k, v in FL.items()}
def after(minutes):
    t = d['tmin'][d['ent']] + minutes; return np.searchsorted(d['tmin'], t, side='left').astype(np.int64)
# --- o luoi ---
def cells(ast):
    C = []
    pts = (10, 15, 20) if ast == 1 else (3, 5, 8)
    for X in (0.3, 0.5, 0.7, 1.0):
        for f in (0.33, 0.5):
            for md in (0, 1): C.append(('F1', dict(pXa=X, pf=f, pmode=md), f'Chot {int(f*100)}% o +{X}ATR, con lai {"diem" if md == 0 else "BE"}'))
    for X in pts:
        for f in (0.33, 0.5):
            for md in (0, 1): C.append(('F1', dict(pXp=X, pf=f, pmode=md), f'Chot {int(f*100)}% o +{X}d, con lai {"diem" if md == 0 else "BE"}'))
    for X in (0.5, 0.75, 1.0, 1.5, 2.0, 3.0): C.append(('F2', dict(tpa=X), f'TP {X}ATR'))
    for X in ((10, 15, 20, 30, 50) if ast == 1 else (3, 5, 8, 12, 20)): C.append(('F2', dict(tpp=X), f'TP {X}d'))
    for k, nm in enumerate(['nen truoc M5', 'nen truoc M15', 'nen truoc H1', 'swing M5', 'swing M15', 'PSAR M5', 'PSAR M15']):
        C.append(('F3', dict(sk=k, smode=0), f'{nm} (tu luc vao, chi khi co lai)')); C.append(('F3', dict(sk=k, smode=1), f'{nm} (sau khi kich hoat diem)'))
    for N in (30, 60, 120, 240, 480):
        C.append(('F4', dict(tsN=N, tsY=0.0), f'Dong neu sau {N}p chua tung lai')); C.append(('F4', dict(tsN=N, tsYa=0.3), f'Dong neu sau {N}p chua tung lai 0.3ATR'))
    for H in (240, 480, 1440, 2880, 4320): C.append(('F4', dict(mh=H), f'Giu toi da {H//60}h'))
    for k in FL: C.append(('F6', dict(fl=k), f'Dong truoc {k}'))
    return C
def params(c):
    P = dict(tp=np.full(n, np.inf), tsI=np.full(n, -1, np.int64), tsY=np.zeros(n), mhI=np.full(n, -1, np.int64), flI=np.full(n, -1, np.int64),
             pX=np.full(n, np.inf), pf=np.zeros(n), pmode=np.zeros(n, np.int64), sk=np.full(n, -1, np.int64), smode=np.zeros(n, np.int64))
    u = d['atr_e']
    if 'pXa' in c: P['pX'] = c['pXa'] * u
    if 'pXp' in c: P['pX'] = np.full(n, float(c['pXp']))
    if 'pf' in c: P['pf'][:] = c['pf']; P['pmode'][:] = c['pmode']
    if 'tpa' in c: P['tp'] = c['tpa'] * u
    if 'tpp' in c: P['tp'] = np.full(n, float(c['tpp']))
    if 'sk' in c: P['sk'][:] = c['sk']; P['smode'][:] = c['smode']
    if 'tsN' in c: P['tsI'] = after(c['tsN']); P['tsY'] = c['tsYa'] * u if 'tsYa' in c else np.full(n, c.get('tsY', 0.0)) + 1e-9
    if 'mh' in c: P['mhI'] = after(c['mh'])
    if 'fl' in c: P['flI'] = FLI[c['fl']][0]
    return P
def run(ids, P, slip=0.2, rec=R):
    return mge(ids, rec['arm'], rec['lock'], rec['dist'], rec['frac'], rec['step'], rec['arm1'], rec['lock1'], P['tp'], P['tsI'], P['tsY'], P['mhI'], P['flI'], P['pX'], P['pf'], P['pmode'], P['sk'], P['smode'], LB, LS,
               slip, d['hi'], d['lo'], d['op'], d['cl'], d['av'], d['ent'], d['ex'], d['dir'], d['vol'], d['pin'], d['net'], d['ast'], d['day'], SPR, PV, SWB)
P0 = params({})
if __name__ == '__main__':
    allids = np.arange(n, dtype=np.int64)
    e0, n0, _, _ = run(allids, P0)
    rows = []
    for s, nm in enumerate(NAMES):
        m = d['sys'] == s; ids = np.where(m)[0].astype(np.int64); ast = int(d['ast'][m][0])
        b = stats(d['net'][m], d['ex'][m], d['ent'][m], S); r0 = stats(n0[m], e0[m], d['ent'][m], S)
        rows.append(dict(sys=nm, fam='BASE', cell='BASE', hits=0, **b)); rows.append(dict(sys=nm, fam='REC', cell='REC (bo diem)', hits=0, **r0))
        for fam, c, lab in cells(ast):
            e, nt, _, h = run(ids, params(c)); st = stats(nt[m], e[m], d['ent'][m], S)
            rows.append(dict(sys=nm, fam=fam, cell=lab, params=json.dumps(c), hits=int((h[m] > 0).sum()), **st))
        print(nm, flush=True)
    df = pd.DataFrame(rows); df.to_csv('ex_grid_m1.csv', index=False); print(len(df))
