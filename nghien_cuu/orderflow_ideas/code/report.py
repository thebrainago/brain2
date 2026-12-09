import sys, numpy as np, pandas as pd
pd.set_option('display.width',300,'display.max_columns',60,'display.max_colwidth',100,'display.max_rows',500)
roots=sys.argv[1:] or ['GC','ES']
D=pd.concat([pd.read_csv(f'/workspace/rithmic_api/study/ideas_{r}.csv').assign(root=r) for r in roots])
rr={'GC':'3/3','ES':'2/2'}
def g(r,sess,part):
    x=D[(D.set==r.set)&(D.root==r.root)&(D.sess==sess)&(D.part==part)]
    return x.iloc[0] if len(x) else None
rows=[]
for _,r in D[(D.part=='ALL')&(D.sess=='ALL')].iterrows():
    k=rr[r.root]; a=g(r,'ALL','first60'); b=g(r,'ALL','last40')
    rows.append(dict(root=r.root,fam=r.family,pilot='PILOT' if r.pilot else '',set=r.set[:95],N=int(r.N),days=r.get('ndays'),win_pct=r.get('win%_'+k),avg_net=r.get('avgnet_'+k),PF=r.get('pf_'+k),p_tpsl=r.get('p_ex'+k.replace('/','_')),
        exc15=r.get('excess_r15'),net15=r.get('net_r15'),p15=r.get('p_r15'),exc5=r.get('excess_r5'),p5=r.get('p_r5'),
        f60=(a.get('excess_r15') if a is not None else np.nan),l40=(b.get('excess_r15') if b is not None else np.nan)))
T=pd.DataFrame(rows).sort_values(['fam','root','set']); T.to_csv('/workspace/rithmic_api/study/report_table_%s.csv'%'_'.join(roots),index=False)
print(T.to_string(index=False))
