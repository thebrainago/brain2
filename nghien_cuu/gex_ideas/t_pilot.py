"""PILOT: ES & GC, du lieu Fxaurum tu ghi (levels_v2 + chuoi quyen chon tho), gia 5m ES=F/GC=F (yfinance).
Y tuong 4,5,6,10. Mau rat ngan (~8 phien) -> chi mang tinh thang do."""
import numpy as np, pandas as pd, json, gzip, glob, os
from gexlib import *
D = '/workspace/gex_bt/data/'; V = '/workspace/gex_bt/vps/'
ET = 'America/New_York'
COST = dict(ES=0.4, GC=0.25); HOLD = 12; BUF = 0.0004; DMIN = 0.0005
snaps = {}
for l in open(V + 'levels_v2.jsonl'):
    r = json.loads(l)
    if r['name'] not in COST: continue
    v1 = r.get('v1') or {}
    snaps.setdefault(r['name'], []).append(dict(ts=pd.Timestamp(r['ts']) - pd.Timedelta(hours=7), spot=r['spot'], cw=r['call_wall'],
        pw=r['put_wall'], flip=r['gamma_flip'], reg=r['regime'], mp=v1.get('max_pain')))
out = {}; pool_p = {}
def to_et(ts): return ts.dt.tz_localize('UTC').dt.tz_convert(ET)
for sym, fn in (('ES', 'es_5m.csv'), ('GC', 'gc_5m.csv')):
    S = pd.DataFrame(snaps[sym]); S['t'] = to_et(S.ts); S = S.sort_values('t').dropna(subset=['spot'])
    bars = load_intra(D + fn)
    t0 = S.t.min().floor('D'); bars = bars[bars.index >= t0].copy()
    bars = bars.reset_index().rename(columns={'Datetime': 't', 'index': 't'})
    bars = pd.merge_asof(bars.sort_values('t'), S.drop(columns='ts'), on='t', direction='backward', tolerance=pd.Timedelta(minutes=40), suffixes=('', '_s'))
    bars['sd'] = session_date(pd.DatetimeIndex(bars.t))
    # kiem tra lech gia: snapshot spot vs close 5m
    chk = (bars.close - bars.spot).abs().dropna(); print(sym, 'bars', len(bars), 'lech gia snapshot-vs-5m trung vi %.2f' % chk.median())
    O = bars.open.values; H = bars.high.values; L = bars.low.values; C = bars.close.values; T = bars.t.values
    n = len(bars); cs = COST[sym]
    def ok(i, k): return i + k < n and (T[i + k] - T[i]) <= np.timedelta64(k * 5 + 20, 'm')
    # ---- Y TUONG 4: cham tuong ----
    ev4 = []; last = {}
    for i in range(1, n - HOLD):
        r = bars.iloc[i]
        if r.cw != r.cw or not ok(i, HOLD) or r.reg is None or r.reg != r.reg: continue
        lg = r.reg == 'positive_gamma'
        for side in ('C', 'P'):
            W = r.cw if side == 'C' else r.pw
            if W != W: continue
            key = (r.sd, side)
            if key in last and i - last[key] < 24: continue
            px = C[i - 1]
            if side == 'C':
                if not (W - px >= DMIN * px and H[i] >= W): continue
                bk = W * (1 + BUF)
                last[key] = i
                ev4.append(dict(date=T[i], kind='fade', lg=lg, pnl=W - C[i + HOLD - 1 + 1 - 1] - cs if False else W - C[i + HOLD - 1] - cs))
                if H[i] >= bk: ev4.append(dict(date=T[i], kind='brk', lg=lg, pnl=C[i + HOLD - 1] - bk - cs))
            else:
                if not (px - W >= DMIN * px and L[i] <= W): continue
                bk = W * (1 - BUF)
                last[key] = i
                ev4.append(dict(date=T[i], kind='fade', lg=lg, pnl=C[i + HOLD - 1] - W - cs))
                if L[i] <= bk: ev4.append(dict(date=T[i], kind='brk', lg=lg, pnl=bk - C[i + HOLD - 1] - cs))
    E4 = pd.DataFrame(ev4)
    out[sym] = {}
    tab = []
    if len(E4):
        fd = E4[E4.kind == 'fade']; bk_ = E4[E4.kind == 'brk']
        for nm, df in (('fade_all', fd), ('fade_LG', fd[fd.lg]), ('fade_SG', fd[~fd.lg]), ('brk_all', bk_), ('brk_LG', bk_[bk_.lg]), ('brk_SG', bk_[~bk_.lg])):
            s = summ(df); s['name'] = nm; tab.append(s)
        if len(fd[fd.lg]) >= 8: tab[1]['p'] = perm_pool(fd.pnl, int(fd.lg.sum()), fd[fd.lg].pnl.mean())
        if len(bk_[~bk_.lg]) >= 8: tab[5]['p'] = perm_pool(bk_.pnl, int((~bk_.lg).sum()), bk_[~bk_.lg].pnl.mean())
    out[sym]['4'] = tab
    # ---- Y TUONG 5: cham tuong call roi doi vai ----
    ev5 = []; last5 = {}
    for i in range(1, n - HOLD - 6):
        r = bars.iloc[i]
        if r.cw != r.cw: continue
        if not (C[i - 1] < r.cw <= C[i]): continue
        if not ok(i, 6 + HOLD): continue
        key = r.sd
        if key in last5 and i - last5[key] < 48: continue
        j = i + 6; rj = bars.iloc[j]
        if rj.cw != rj.cw: continue
        last5[key] = i
        shifted = (rj.cw - r.cw) >= 0.0005 * C[j]
        px = C[j]; ex = C[j + HOLD - 1] if j + HOLD - 1 < n else np.nan
        pnl = (ex - px - cs) if shifted else (px - ex - cs)
        ev5.append(dict(date=T[i], shifted=shifted, pnl=pnl))
    E5 = pd.DataFrame(ev5); tab5 = []
    if len(E5):
        for nm, df in (('shifted_long', E5[E5.shifted]), ('notshifted_fade', E5[~E5.shifted])):
            s = summ(df); s['name'] = nm; tab5.append(s)
        fwd = np.array([C[j + HOLD - 1] - C[j] for j in range(n - HOLD)]) if n > HOLD else np.array([])
        for s_, sign, df in ((tab5[0], 1, E5[E5.shifted]), (tab5[1], -1, E5[~E5.shifted])):
            if len(df) >= 8: s_['p'] = perm_pool(sign * fwd - cs, len(df), df.pnl.mean())
    out[sym]['5'] = tab5
    # ---- Y TUONG 6: EM tu strangle 0DTE ----
    raw = {}
    for f in sorted(glob.glob(V + 'raw/%s_raw_*.jsonl.gz' % sym)):
        for l in gzip.open(f, 'rt'):
            r = json.loads(l); r['t'] = (pd.Timestamp(r['ts']) - pd.Timedelta(hours=7)).tz_localize('UTC').tz_convert(ET); raw.setdefault(f, []).append(r)
    chains = sorted([r for v in raw.values() for r in v], key=lambda r: r['t'])
    # moi phien My: chuoi gan 09:30 ET, het han hom nay
    close_h = 16 if sym == 'ES' else 13.5
    ev6 = []; ev10 = []; mp_rows = []
    for sd, g in bars.groupby('sd'):
        if sd.weekday() > 4: continue
        d = pd.Timestamp(sd).tz_localize(ET)
        o_t = d + pd.Timedelta(hours=9, minutes=30 if sym == 'ES' else 0)  # GC: 09:00 ET
        c_t = d + pd.Timedelta(hours=int(close_h), minutes=int((close_h % 1) * 60))
        gg = g.set_index('t')
        if o_t not in gg.index or gg.index.max() < c_t - pd.Timedelta(minutes=5): continue
        o = gg.loc[o_t].open; ce = gg[gg.index < c_t].close.iloc[-1]
        # chuoi 0DTE gan o_t
        cand = [r for r in chains if abs((r['t'] - o_t).total_seconds()) <= 25 * 60]
        exp = sd.strftime('%Y%m%d'); em = None
        if cand:
            r = min(cand, key=lambda r: abs((r['t'] - o_t).total_seconds()))
            its = [i for i in r['items'] if i[0] == exp]
            Fm = r['F']; ks = sorted(set(i[1] for i in its), key=lambda k: abs(k - Fm))
            def mid(i): return (i[4] + i[5]) / 2 if i[4] and i[5] else None
            for k in ks[:3]:
                c = [mid(i) for i in its if i[1] == k and i[2] == 'C']; p = [mid(i) for i in its if i[1] == k and i[2] == 'P']
                if c and p and c[0] and p[0]: em = (c[0] + p[0]) * np.sqrt(np.pi / 2); break
        sn = S[S.t <= o_t].tail(1)
        reg = sn.reg.iloc[0] if len(sn) else None
        if em:
            for side, lvl in (('U', o + em), ('D', o - em)):
                path = gg[(gg.index >= o_t) & (gg.index < c_t)]
                hit = (path.high >= lvl).any() if side == 'U' else (path.low <= lvl).any()
                if hit:
                    pnl = (lvl - ce - cs) if side == 'U' else (ce - lvl - cs)
                    ev6.append(dict(date=o_t, side=side, lg=(reg == 'positive_gamma'), pnl=pnl, em=em))
        mp_rows.append(dict(sd=sd, o=o, em=em, reg=reg))
        # ---- Y TUONG 10: cuoi phien ----
        w0 = c_t - pd.Timedelta(minutes=90)
        if w0 in gg.index:
            P0 = gg.loc[w0].open; P1 = gg[gg.index < c_t].close.iloc[-1]
            cand = [r for r in chains if w0 - pd.Timedelta(hours=4) <= r['t'] <= w0 and any(i[0] == exp for i in r['items'])]
            if cand:
                r = cand[-1]; its = [i for i in r['items'] if i[0] == exp]
                if its:
                    ks = sorted(set(i[1] for i in its))
                    def pain(S_):
                        return sum((i[3] or 0) * (max(S_ - i[1], 0) if i[2] == 'C' else max(i[1] - S_, 0)) for i in its)
                    mpk = min(ks, key=pain)
                    vol = {}
                    for i in its: vol[i[1]] = vol.get(i[1], 0) + (i[7] or 0)
                    vk = max(vol, key=vol.get)
                    sn = S[S.t <= w0].tail(1); reg = sn.reg.iloc[0] if len(sn) else None
                    ev10.append(dict(date=w0, sd=sd, lg=(reg == 'positive_gamma'), P0=P0, P1=P1, mp=mpk, vk=vk, mp_v2=sn.mp.iloc[0] if len(sn) else np.nan))
    E6 = pd.DataFrame(ev6); tab6 = []
    if len(E6):
        for nm, df in (('EMfade_all', E6), ('EMfade_LG', E6[E6.lg]), ('EMfade_SG', E6[~E6.lg])):
            s = summ(df); s['name'] = nm; tab6.append(s)
    out[sym]['6'] = tab6; out[sym]['6_sess'] = len(mp_rows); out[sym]['6_em_mean'] = float(np.nanmean([m['em'] if m['em'] else np.nan for m in mp_rows])) if mp_rows else None
    E10 = pd.DataFrame(ev10); tab10 = []
    if len(E10):
        for tgt in ('mp', 'vk'):
            sgn = np.sign(E10[tgt] - E10.P0); mv = sgn * (E10.P1 - E10.P0) - cs
            df = pd.DataFrame(dict(date=E10.date, pnl=mv, lg=E10.lg))
            for nm, d2 in ((tgt + '_all', df), (tgt + '_LG', df[df.lg])):
                s = summ(d2); s['name'] = nm; s['dist_med'] = float((E10[tgt] - E10.P0).abs().median()); tab10.append(s)
    out[sym]['10'] = tab10; out[sym]['10_sess'] = len(E10); out[sym]['10_lg'] = int(E10.lg.sum()) if len(E10) else 0
    print(sym, 'sessions EM', len(mp_rows), 'sessions w10', len(E10), 'ev4', len(E4), 'ev5', len(E5), 'ev6', len(E6))
    for k in ('4', '5', '6', '10'):
        if out[sym][k]: print('--', sym, k); print(pd.DataFrame(out[sym][k]).round(2).to_string())
json.dump(out, open('/workspace/gex_bt/res_pilot.json', 'w'), default=float, indent=1)
