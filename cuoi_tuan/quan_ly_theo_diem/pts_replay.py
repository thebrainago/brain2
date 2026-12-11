# Replay 2 lenh US500 hom nay (11/12/2026) theo cac cau hinh quan ly. Chi biet DINH va GIA HIEN TAI -> gia dinh gia di len dinh roi giam (khong co M1 sau 07:43).
import sys; sys.path.insert(0, '.')
import numpy as np, pandas as pd
from pts_params import cell_params, LOTX, BAL
from pts_cells import grid
T = {'u13 BUY 3.34 @7068.06 (18:43)': dict(lots=3.34, atr=24.70, peak=18.46, now_usd=-62.0),
     'IBS BUY 1.9 @7037.5 (07:00)':   dict(lots=1.9,  atr=41.67, peak=49.0,  now_usd=23.0)}
SLIP = 0.2
def replay(t, fam, c):
    arm, lock, dist, frac, step, arm1, lock1 = [float(x[0]) for x in cell_params(fam, c, np.array([t['atr']]), np.array([t['lots'] / LOTX]), 1.0, 1)]
    now = t['now_usd'] / t['lots']
    if t['peak'] < min(arm, arm1): return dict(armed=0, pts=now, usd=t['now_usd'], note='chua kich hoat')
    sl = -1e9
    if t['peak'] >= arm1: sl = max(sl, lock1)
    if t['peak'] >= arm: sl = max(sl, lock, frac * t['peak'], (t['peak'] - dist) if dist > 0 else -1e9)
    if now > sl: return dict(armed=1, pts=now, usd=t['now_usd'], note=f'da kich hoat, SL {sl:.1f}d chua cham')
    return dict(armed=1, pts=sl - SLIP, usd=(sl - SLIP) * t['lots'], note=f'thoat o SL {sl:.1f}d')
G = pd.concat([pd.read_csv('pts_pos_grid_slip0.2_p0.csv'), pd.read_csv('pts_cmb_grid.csv')])
CFG = [('ATR', (0, 1.0, 0.2), 'ATR 0/1.0/0.2'), ('ATR', (0.05, 0.7, 0.2), 'ATR 0.05/0.7/0.2'), ('ATR', (0.05, 0.5, 0.2), 'ATR 0.05/0.5/0.2'),
       ('PTS', (25, 3, 0), 'PTS arm25 dist3'), ('PTS', (20, 3, 0), 'PTS arm20 dist3'), ('PTS', (15, 3, 0), 'PTS arm15 dist3'), ('PTS', (15, 5, 0), 'PTS arm15 dist5'),
       ('PTS', (10, 3, 0), 'PTS arm10 dist3'), ('PTS', (10, 5, 0), 'PTS arm10 dist5'), ('PTS', (8, 3, 0), 'PTS arm8 dist3'), ('PTS', (12, 5, 0), 'PTS arm12 dist5'),
       ('PTS', (30, 2, 0), 'PTS arm30 dist2'), ('PTS', (40, 10, 0), 'PTS arm40 dist10'),
       ('USD', (30, 0.6, 0), 'USD arm30 khoa60%'), ('USD', (50, 0.6, 0), 'USD arm50 khoa60%'), ('USD', (50, 0.7, 0), 'USD arm50 khoa70%'), ('USD', (80, 0, 10), 'USD arm80 giveback10'), ('USD', (50, 0, 20), 'USD arm50 giveback20'),
       ('PCT', (0.25, 0.6, 0), 'PCT arm0.25% khoa60%'), ('PCT', (0.5, 0.6, 0), 'PCT arm0.5% khoa60%'), ('PCT', (0.5, 0.7, 0), 'PCT arm0.5% khoa70%'), ('PCT', (0.75, 0.0, 0.1), 'PCT arm0.75% giveback0.1%'), ('PCT', (1.0, 0.6, 0), 'PCT arm1.0% khoa60%'),
       ('CMB', ('A', 1.0, 0, 0.5, 0.2, 2, 6, 1, 1), 'CMB-A B1.0 P0 Q0.5 K0.2 cap6'), ('CMB', ('A', 1.0, 25, 0.75, 0.2, 2, 0, 1, 1), 'CMB-A B1.0 P25 Q0.75 K0.2 cap0'),
       ('CMB', ('A', 0.7, 15, 0.5, 0.2, 2, 6, 1, 1), 'CMB-A B0.7 P15 Q0.5 K0.2 cap6'),
       ('CMB', ('B', 0.5, 3, 0.7, 0.3, 0.6, 1, 1), 'CMB-B T10.5 L3 T20.7 K0.3 f0.6'), ('CMB', ('B', 0.5, 1, 1.0, 0.2, 0, 1, 1), 'CMB-B T10.5 L1 T21.0 K0.2 f0')]
rows = []
for fam, c, lab in CFG:
    r = dict(cfg=lab, fam=fam)
    for k, t in T.items():
        x = replay(t, fam, c); r[k.split()[0] + '_usd'] = round(x['usd'], 1); r[k.split()[0] + '_armed'] = x['armed']
    for sysn in ('u13', 'up1'):
        g = G[(G.sys == sysn) & (G.cell == lab)]
        if len(g): r[f'{sysn}_net6m'] = round(float(g.net.iloc[0])); r[f'{sysn}_dOOS_dIS_min'] = round(float(min(g.IS.iloc[0] - G[(G.sys == sysn) & (G.cell == 'BASE')].IS.iloc[0], g.OOS.iloc[0] - G[(G.sys == sysn) & (G.cell == 'BASE')].OOS.iloc[0])))
    rows.append(r)
R = pd.DataFrame(rows); R.to_csv('pts_replay.csv', index=False); pd.set_option('display.width', 250); print(R.to_string(index=False))
print('base u13', G[(G.sys == 'u13') & (G.cell == 'BASE')].net.iloc[0])
