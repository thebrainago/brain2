# Post-hoc follow-up on the only BH-survivor family: B (absorption) in US session read in REVERSE (= follow the aggressor, "absorption failure").
# Hypothesis generated from GC first60/last40; ES is the independent check. Declustered 5m/10m variants to remove overlap.
import os, sys, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fwdlib import *
root=sys.argv[1]; C=Ctx(root); ab=C.ab
AB_THR={'GC':[20,50],'ES':[50,150]}[root]
rows=[]
for thr in AB_THR:
    s=ab[ab.vol>=thr]; t=s.t0.values+300; d=np.where(s.side=='B',1,-1)   # follow aggressor
    for gap,name in ((0,'raw'),(5,'declust5m'),(10,'declust10m')):
        if gap:
            k=declust(t,d,gap*60000); tt,dd=t[k],d[k]
        else: tt,dd=t,d
        for sess in ('US','ALL'):
            for r in C.evaluate(tt,dd,f'B-REV absorb vol>={thr} follow-aggressor {name}',sess): r['family']='Brev'; rows.append(r)
pd.DataFrame(rows).to_csv(f'/workspace/rithmic_api/study/extra_{root}.csv',index=False)
cols=['set','sess','part','N','ndays','win%_3/3' if root=='GC' else 'win%_2/2','avgnet_3/3' if root=='GC' else 'avgnet_2/2','pf_3/3' if root=='GC' else 'pf_2/2','excess_r5','net_r5','p_r5','excess_r15','p_r15']
pd.set_option('display.width',300,'display.max_columns',30,'display.max_colwidth',70)
D=pd.DataFrame(rows); print(D[[c for c in cols if c in D.columns]].to_string(index=False))
