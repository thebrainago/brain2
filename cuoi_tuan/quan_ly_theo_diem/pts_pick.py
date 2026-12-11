import pandas as pd, numpy as np, sys
def pick(df):
    """moi (sys,fam): o maximin(dIS,dOOS) (an toan hai nua), o chon theo IS -> OOS (walk-forward), so o ok (hon goc ca 2 nua)."""
    out = []
    for s, g in df.groupby('sys', sort=False):
        b = g[g.fam == 'BASE'].iloc[0]
        for fam, h in g[g.fam != 'BASE'].groupby('fam'):
            h = h.copy(); h['dIS'] = h.IS - b.IS; h['dOOS'] = h.OOS - b.OOS; h['mm'] = np.minimum(h.dIS, h.dOOS)
            r = h.sort_values('mm', ascending=False).iloc[0]; w = h.sort_values('dIS', ascending=False).iloc[0]
            out.append(dict(sys=s, fam=fam, base=b.net, best=r.cell, net=r.net, IS=r.IS, OOS=r.OOS, dnet=r.net-b.net, mm=r.mm, DD=r.DD, bDD=b.DD, hits=r.hits,
                            wf_cell=w.cell, wf_dOOS=w.dOOS, ok=int((h.mm > 0).sum()), ncell=len(h), top_net=h.net.max()-b.net))
    return pd.DataFrame(out)
if __name__ == '__main__':
    df = pd.read_csv(sys.argv[1]); R = pick(df); pd.set_option('display.width', 300); pd.set_option('display.max_colwidth', 40)
    R.to_csv('pts_pick.csv', index=False)
    print(R.round(0).to_string(index=False))
