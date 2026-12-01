import json, numpy as np, pandas as pd
from run_bt2 import *
fan={}
for drift in ['raw','zero']:
    ps=mc_paths(drift=drift,n=3000,seed=23); fan[drift]={}
    for v in [VARS[0],VARS[2],VARS[4]]:
        E=[]
        for px in ps:
            e=run(v,px,ATR,BAL,EXIST,swap_u_day=SWAP)['eqs']; E.append(e+[e[-1]]*(len(px)-len(e)))
        E=np.array(E); fan[drift][v.name[:2]]={q:[round(float(x)) for x in np.percentile(E,q,axis=0)] for q in [10,50,90]}
json.dump(fan,open('results/mc_fan.json','w'))
y=pd.read_csv('results/variant_by_year.csv'); y['v']=y.variant.str[:2]
py=y[y.v.isin(['V0','V2','V4','V5'])].pivot_table(index='year',columns=['mode','v'],values='mult')
print(json.dumps({m:{str(yr):[round(py.loc[yr,(m,v)],2) for v in ['V0','V2','V4','V5']] for yr in py.index} for m in ['pct','vol']}))
s=pd.read_csv('results/variant_summary.csv'); s['v']=s.variant.str[:2]
print(json.dumps({m:{r.v:[r['median'],r.p10,r.p_stopout,r.p_loss,r.p_x2,r.p_x3,int(r.med_dd),int(r.max_U)] for _,r in s[s['mode']==m].iterrows()} for m in s['mode'].unique()}))
print(json.dumps({d:{k:{q:v[q][::5]+[v[q][-1]] for q in v} for k,v in fan[d].items()} for d in fan}))
