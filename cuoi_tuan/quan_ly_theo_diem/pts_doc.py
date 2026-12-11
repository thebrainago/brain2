# Sinh bang cho 23_QUAN_LY_THEO_DIEM.md tu cac CSV (khong tinh lai).
import sys; sys.path.insert(0, '.'); sys.path.insert(0, '../luoi_3_truc')
import pandas as pd, numpy as np, json
S = pd.read_csv('pts_final2_sets.csv').set_index('set'); K = pd.read_csv('pts_khuyen_nghi.csv').set_index('set').iloc[0]
def r0(x): return f'{x:,.0f}'.replace(',', '.')
out = []
def tbl(df, cols, heads):
    out.append('| ' + ' | '.join(heads) + ' |'); out.append('|' + '---|' * len(heads))
    for _, r in df.iterrows(): out.append('| ' + ' | '.join(str(r[c]) for c in cols) + ' |')
    out.append('')
# --- bang 4 nhom cạnh nhau ---
rows = []
lab = [('BASE', 'Gốc (không quản lý)'), ('LIVE ATR 1/0.2', 'ĐANG CHẠY ATR 1/0,2 (5 hệ)'), ('DE XUAT ATR (doc 22)', 'ĐỀ XUẤT ATR (doc 22)'),
       ('A | ATR', 'ATR – lưới 3 trục, chọn trên 06–08'), ('A | DIEM', 'THEO ĐIỂM – chọn trên 06–08'), ('A | USD', 'THEO USD/lệnh – chọn trên 06–08'), ('A | %TK', 'THEO %TÀI KHOẢN – chọn trên 06–08'),
       ('A | HYB', 'Hybrid min(ATR, điểm) – chọn trên 06–08'), ('A | TOHOP (A+B)', 'Tổ hợp linh hoạt – chọn trên 06–08')]
for k, nm in lab:
    r = S.loc[k]; rows.append(dict(n=nm, ns=int(r.nsys), t5=f'{r0(r.t5_net)} ({r0(r.t5_IS)}/{r0(r.t5_OOS)})', m1=f'{r0(r.net)} ({r0(r.IS)}/{r0(r.OOS)})', ly=f'{r0(r.layer_net)} ({r0(r.layer_IS)}/{r0(r.layer_OOS)})', dd=f'{r0(r.DD_mtm)} / {r0(r.layer_DD)}'))
out.append('<!--T4NHOM-->'); tbl(pd.DataFrame(rows), ['n', 'ns', 't5', 'm1', 'ly', 'dd'], ['Nhóm (giao thức A)', 'số hệ được quản lý', 'TICK Exness, trễ SL 5 s: lãi (06–08 / 09–11)', 'M1: lãi (06–08 / 09–11)', 'M1 + lớp chung: lãi (06–08 / 09–11)', 'DD M1 không lớp / có lớp'])
rows = []
lab2 = [('B | ATR', 'ATR'), ('B | DIEM', 'ĐIỂM'), ('B | USD', 'USD'), ('B | %TK', '%TK'), ('B | HYB', 'Hybrid'), ('B | TOHOP (A+B)', 'Tổ hợp'), ('B | TAT CA (ben vung)', 'Tất cả họ (bền vững)')]
for k, nm in lab2:
    r = S.loc[k]; rows.append(dict(n=nm, t5=f'{r0(r.t5_net)} ({r0(r.t5_IS)}/{r0(r.t5_OOS)})', m1=f'{r0(r.net)} ({r0(r.IS)}/{r0(r.OOS)})', ly=f'{r0(r.layer_net)} ({r0(r.layer_IS)}/{r0(r.layer_OOS)})'))
r = K; rows.append(dict(n='**Khuyến nghị** (điểm/USD/%, kéo ≥2 điểm US500, ≥1 điểm vàng)', t5=f'{r0(r.t5_net)} ({r0(r.t5_IS)}/{r0(r.t5_OOS)})', m1=f'{r0(r.net)} ({r0(r.IS)}/{r0(r.OOS)})', ly=f'{r0(r.layer_net)} ({r0(r.layer_IS)}/{r0(r.layer_OOS)})'))
out.append('<!--T4NHOM_B-->'); tbl(pd.DataFrame(rows), ['n', 't5', 'm1', 'ly'], ['Nhóm (giao thức B: bền vững M1 + tick)', 'TICK trễ SL 5 s', 'M1', 'M1 + lớp chung'])
# --- tung he ---
R = pd.read_csv('pts_ben_vung_tung_he.csv'); R = R[R.he.isin(['g2', 'x1', 'u13', 'u12', 'u2', 'up1', 'up2'])]
rows = []
for he in ['g2', 'x1', 'u13', 'u12', 'u2', 'up1', 'up2']:
    row = {'he': he}
    for g in ['DIEM', 'USD', '%TK', 'ATR', 'TOHOP (A+B)']:
        x = R[(R.he == he) & (R.nhom == g)].iloc[0]; row[g] = f'{x.cell} · M1 {x.m1} · tick {x.t5}'
    rows.append(row)
out.append('<!--TUNGHE-->'); tbl(pd.DataFrame(rows), ['he', 'DIEM', 'USD', '%TK', 'ATR', 'TOHOP (A+B)'], ['Hệ', 'Theo điểm', 'Theo USD', 'Theo %TK', 'Theo ATR', 'Tổ hợp linh hoạt'])
# --- ro ---
B = pd.read_csv('pts_basket.csv'); rows = []
for nm in ['u13', 'u12', 'u2', 'up1', 'up2', 'x1', 'g2']:
    g = B[B.sys == nm]; b = g[g.cell == 'BASE'].iloc[0]; h = g[g.cell != 'BASE'].copy(); h['dIS'] = h.IS - b.IS; h['dOOS'] = h.OOS - b.OOS; h['mm'] = np.minimum(h.dIS, h.dOOS)
    r = h.sort_values('dIS', ascending=False).iloc[0]
    rows.append(dict(he=nm, base=f'{r0(b.net)} / DD {r0(b.DD)}', best=r.cell, net=f'{r0(r.net)} / DD {r0(r.DD)}', d=f'{r0(r.dIS)} / {r0(r.dOOS)}', ok=f'{int((h.mm > 0).sum())}/{len(h)}'))
out.append('<!--RO-->'); tbl(pd.DataFrame(rows), ['he', 'base', 'best', 'net', 'd', 'ok'], ['Hệ', 'Gốc (lãi / DD đóng)', 'Ô tốt nhất theo 06–08', 'Lãi / DD', 'Hơn gốc 06–08 / 09–11', 'ô hơn gốc cả 2 nửa'])
g = B[(B.sys == 'u13') & (B.arm == 0) & (B.cut > 0)]; rows = [dict(c=f'Cắt rổ u13 lỗ {int(r.cut)}% TK (~{r0(r.cut/100*11125)} USD)', net=r0(r.net), IS=r0(r.IS), OOS=r0(r.OOS), DD=r0(r.DD), f=int(r.fired)) for r in g.itertuples()]
b = B[(B.sys == 'u13') & (B.cell == 'BASE')].iloc[0]; rows.insert(0, dict(c='Gốc (không cắt)', net=r0(b.net), IS=r0(b.IS), OOS=r0(b.OOS), DD=r0(b.DD), f=0))
out.append('<!--CATLO-->'); tbl(pd.DataFrame(rows), ['c', 'net', 'IS', 'OOS', 'DD', 'f'], ['u13', 'Lãi 6 tháng', '06–08', '09–11', 'DD (lệnh đã đóng)', 'số rổ bị cắt'])
# --- danh muc ---
P = pd.read_csv('pts_portfolio.csv'); rows = []
for st in ['BASE', 'DE XUAT ATR', 'DIEM ben vung']:
    for x in (0, 2, 5, 8, 12, 20):
        for blk in ((1,) if x == 0 else (1, 0)):
            q = P[(P.set == st) & (P.x_pct == x) & (P.block == blk)]
            if len(q) == 0: continue
            q = q.iloc[0]; rows.append(dict(s=st, x=('không' if x == 0 else f'{x}%'), b=('—' if x == 0 else ('nghỉ hết ngày' if blk else 'vào lại')), net=r0(q.net), IS=r0(q.IS), OOS=r0(q.OOS), dd=r0(q.DD_mtm), f=int(q.fires)))
out.append('<!--DANHMUC-->'); tbl(pd.DataFrame(rows), ['s', 'x', 'b', 'net', 'IS', 'OOS', 'dd', 'f'], ['Bộ lệnh', 'Chốt hết khi equity tụt từ đỉnh ngày', 'Sau đó', 'Lãi (sim lot)', '06–08', '09–11', 'DD thả nổi', 'lần kích hoạt'])
# --- IBS ---
I = pd.read_csv('pts_ibs.csv'); rows = []
for lab_ in ['BASE', 'PCT arm1.0% giveback0.1%', 'PCT arm1.0% khoa70%', 'PCT arm0.75% khoa70%', 'PCT arm0.5% khoa70%', 'PTS arm60 dist15', 'PTS arm40 dist10', 'PTS arm25 dist5', 'USD arm120 khoa60%', 'ATR 0.05/1.0/0']:
    row = {'c': lab_}
    for dta, spl, key in (('H1 2016-2026', '2024', 'h24'), ('H1 2016-2026', 'median', 'hmed'), ('M15 2018-05->2026', '2024', 'm24'), ('M15 2018-05->2026', 'median', 'mmed')):
        q = I[(I.cell == lab_) & (I.data == dta) & (I.split == spl)].iloc[0]; row[key] = f'{r0(q.net)} ({r0(q.IS)}/{r0(q.OOS)})' + (f' DD {r0(q.DD)}' if key == 'h24' else '')
    rows.append(row)
out.append('<!--IBS-->'); tbl(pd.DataFrame(rows), ['c', 'h24', 'hmed', 'm24', 'mmed'], ['IBS US500 1,9 lot (USD)', 'H1 2016–26, tách 2024', 'H1, tách giữa (11/2021)', 'M15 05/2018–26, tách 2024', 'M15, tách giữa (08/2022)'])
# --- replay ---
Rp = pd.read_csv('pts_replay.csv'); rows = []
for r in Rp.itertuples():
    rows.append(dict(c=r.cfg, u=f'{r.u13_usd:+.0f}' + ('' if r.u13_armed else ' (chưa kích hoạt)'), i=f'{r.IBS_usd:+.0f}' + ('' if r.IBS_armed else ' (chưa kích hoạt)'), n=(r0(r.u13_net6m) if pd.notna(r.u13_net6m) else '—'), m=(r0(r.u13_dOOS_dIS_min) if pd.notna(r.u13_dOOS_dIS_min) else '—')))
out.append('<!--REPLAY-->'); tbl(pd.DataFrame(rows), ['c', 'u', 'i', 'n', 'm'], ['Cấu hình', 'u13 18:43 (đỉnh +18,46đ) kết thúc', 'IBS 07:00 (đỉnh +49đ) kết thúc', 'u13 lãi 6 tháng (gốc 3.119)', 'u13: mức hơn gốc ở nửa yếu hơn'])
# --- do nhay ---
open('pts_doc_tables.md', 'w').write('\n'.join(out)); print('ok', len(out))
