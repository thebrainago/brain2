import os, sys, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fwdlib import bh,holm
pd.set_option('display.width',250,'display.max_columns',40,'display.max_colwidth',90,'display.max_rows',500)
roots=sys.argv[1:] or ['GC','ES']
df=pd.concat([pd.read_csv(f'/workspace/rithmic_api/study/ideas_{r}.csv').assign(root=r) for r in roots])
keys=[c[2:] for c in df.columns if c.startswith('p_')]
long=[]
for _,r in df[df.part=='ALL'].iterrows():
    for k in keys:
        if pd.notna(r.get('p_'+k)): long.append(dict(root=r.root,set=r.set,sess=r.sess,fam=r.family,pilot=r.pilot,key=k,N=r.N,excess=r['excess_'+k],net=r['net_'+k],p=r['p_'+k],
            p1=df[(df.set==r.set)&(df.sess==r.sess)&(df.part=='first60')&(df.root==r.root)]['p_'+k].values,e1=df[(df.set==r.set)&(df.sess==r.sess)&(df.part=='first60')&(df.root==r.root)]['excess_'+k].values,
            p2=df[(df.set==r.set)&(df.sess==r.sess)&(df.part=='last40')&(df.root==r.root)]['p_'+k].values,e2=df[(df.set==r.set)&(df.sess==r.sess)&(df.part=='last40')&(df.root==r.root)]['excess_'+k].values))
L=pd.DataFrame(long)
for c in ('p1','e1','p2','e2'): L[c]=L[c].apply(lambda a: a[0] if len(a) else np.nan)
fam=L[~L.pilot].copy(); fam['p_bh']=bh(fam.p.values); fam['p_holm']=holm(fam.p.values)
print('90d-family tests:',len(fam),'| raw p<0.05:',int((fam.p<0.05).sum()),'| BH<0.05:',int((fam.p_bh<0.05).sum()),'| Holm<0.05:',int((fam.p_holm<0.05).sum()),'| expected false positives at 5%:',round(0.05*len(fam),1))
fam['same_sign']=np.sign(fam.e1)==np.sign(fam.e2); fam['rep']=(fam.p2<0.05)&fam.same_sign
sv=fam[(fam.p_bh<0.1)].sort_values('p')
print('\nSURVIVORS BH<0.10 (90d family):'); print(sv[['root','fam','set','sess','key','N','excess','net','p','p_bh','p_holm','e1','p1','e2','p2','rep']].to_string(index=False))
fam.to_csv('/workspace/rithmic_api/study/family_tests.csv',index=False); L[L.pilot].to_csv('/workspace/rithmic_api/study/pilot_tests.csv',index=False)
