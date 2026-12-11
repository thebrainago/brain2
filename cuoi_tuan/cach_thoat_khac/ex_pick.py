import pandas as pd, numpy as np, sys
def pick(df, fams=('F1','F2','F3','F4','F6')):
    out = []
    for s, g in df.groupby('sys', sort=False):
        b = g[g.fam == 'BASE'].iloc[0]; r = g[g.fam == 'REC'].iloc[0]
        for fam in fams:
            h = g[g.fam == fam].copy()
            if not len(h): continue
            h['dIS'] = h.IS - r.IS; h['dOOS'] = h.OOS - r.OOS; h['bIS'] = h.IS - b.IS; h['bOOS'] = h.OOS - b.OOS
            w = h.sort_values('dIS', ascending=False).iloc[0]
            acc = (w.dIS > 0) and (w.dOOS > 0) and (w.bIS > 0) and (w.bOOS > 0)
            out.append(dict(sys=s, fam=fam, cell=w.cell, acc=int(acc), dIS=round(w.dIS), dOOS=round(w.dOOS), DD=round(w.get('DD', 0)), recDD=round(r.get('DD', 0)), n_ok=int(((h.dIS > 0) & (h.dOOS > 0)).sum()), n=len(h)))
    return pd.DataFrame(out)
if __name__ == '__main__':
    P = pick(pd.read_csv(sys.argv[1])); pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 60); print(P.to_string(index=False)); P.to_csv(sys.argv[2], index=False)
