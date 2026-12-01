import numpy as np, pandas as pd
from run_bt2 import *
L=[('pct',list(hist_paths('pct').values())),('vol',list(hist_paths('vol').values())),('mc_raw',mc_paths(drift='raw',n=3000,seed=31)),('mc_zero',mc_paths(drift='zero',n=3000,seed=31))]
rows=[]
for lock in [0.0,0.5]:
  for tr in [2.0,2.5]:
    v=V('V1',pyr=True,pyr_arm_above=CONF,reserve_frac=1.0,lock_frac=lock,trail_atr=tr,arm_be=True,pyr_cap_u=4)
    for m,ps in L:
        rr=[run(v,px,ATR,BAL,EXIST,swap_u_day=SWAP) for px in ps]; mu=np.array([r['mult'] for r in rr])
        rows.append(dict(lock=lock,trail=tr,mode=m,median=round(np.median(mu),2),p_stop=round(np.mean([r['ruined'] for r in rr])*100,1),p_x2=round((mu>=2).mean()*100,1),p_x3=round((mu>=3).mean()*100,1),medU=np.median([r['maxU'] for r in rr]),p_add=round(np.mean([r['nadd']>0 for r in rr])*100,1)))
print(pd.DataFrame(rows).to_string())
pd.DataFrame(rows).to_csv('results/v1_grid.csv',index=False)
