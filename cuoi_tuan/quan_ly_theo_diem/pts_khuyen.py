# Bo khuyen nghi: moi he chon o ben vung nhat (M1 + tick tre SL 5 s deu hon goc ca 2 nua) trong ho DIEM/USD/%TK, keo >=2 diem US500 / >=1 diem vang.
import sys, re, json; sys.path.insert(0, '.'); sys.path.insert(0, '../luoi_3_truc')
import pts_final2 as f
import numpy as np, pandas as pd
def ok(cell, ast):
    m = re.match(r'PTS arm(\S+) dist(\S+)', cell)
    if m: return float(m.group(2)) >= (2 if ast == 1 else 1)
    return cell.split()[0] in ('USD', 'PCT')
a = {}; info = {}
for s, nm in enumerate(f.NAMES):
    ast = f.sys_ast[s]; hm = f.gains(f.GM, nm); ht = f.gains(f.GT5, nm)
    h = hm[hm.fam.isin(['PTS', 'USD', 'PCT'])]; h = h[[ok(c, ast) for c in h.index]]; h = h[h.index.isin(ht.index)]
    sc = np.minimum(np.minimum(h.dIS, h.dOOS), np.minimum(ht.loc[h.index, 'dIS'], ht.loc[h.index, 'dOOS'])).sort_values(ascending=False)
    a[s] = sc.index[0] if sc.iloc[0] > 0 else None; info[nm] = (a[s], round(float(sc.iloc[0])))
rows = []; f.evaluate('KHUYEN NGHI (diem/USD/%, dist>=2 US500 / >=1 vang)', a, rows)
pd.DataFrame(rows).set_index('set').to_csv('pts_khuyen_nghi.csv'); json.dump(info, open('pts_khuyen_nghi.json', 'w'), ensure_ascii=False, indent=1); print(info)
