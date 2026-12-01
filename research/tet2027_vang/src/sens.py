import numpy as np, pandas as pd, json
from run_bt2 import *
out=[]
for drift in ['raw','zero']:
    ps=mc_paths(drift=drift,n=3000,seed=23)
    for extra in [0,1000,2000]:
        v=VARS[2]
        rr=[run(v,px,ATR,BAL+extra,EXIST,swap_u_day=SWAP) for px in ps]
        m=np.array([r['final'] for r in rr])/(1920.7)  # multiple of CURRENT equity (deposit counted as cost below)
        net=(np.array([r['final'] for r in rr])-extra)/1920.7
        out.append(dict(kind='deposit',drift=drift,param=extra,p_stopout=round(np.mean([r['ruined'] for r in rr])*100,1),median_net=round(float(np.median(net)),2),p_x2_net=round(float((net>=2).mean()*100),1)))
    for tr in [1.5,2.0,2.5,3.0]:
        v=V('t',dca=((3430,1),(3330,1)),pyr=True,pyr_arm_above=CONF,reserve_frac=1.0,lock_frac=0.5,trail_atr=tr,arm_be=True,pyr_cap_u=4)
        rr=[run(v,px,ATR,BAL,EXIST,swap_u_day=SWAP) for px in ps]; m=np.array([r['mult'] for r in rr])
        out.append(dict(kind='trail_atr',drift=drift,param=tr,p_stopout=round(np.mean([r['ruined'] for r in rr])*100,1),median_net=round(float(np.median(m)),2),p_x2_net=round(float((m>=2).mean()*100),1)))
    if drift=='raw':
        fan={}
        for v in [VARS[0],VARS[2],VARS[4]]:
            E=[]
            for px in ps:
                e=run(v,px,ATR,BAL,EXIST,swap_u_day=SWAP)['eqs']; E.append(e+[e[-1]]*(len(px)-len(e)))
            E=np.array(E); fan[v.name]={q:[round(float(x)) for x in np.percentile(E,q,axis=0)] for q in [10,25,50,75,90]}
        json.dump(fan,open('results/mc_fan.json','w'))
S=pd.DataFrame(out); S.to_csv('results/sensitivity.csv',index=False); print(S.to_string())
# touch probabilities of key levels within 46 sessions
for drift in ['raw','zero']:
    ps=mc_paths(drift=drift,n=5000,seed=5)
    lows=np.array([p[:,2].min() for p in ps]); highs=np.array([p[:,1].max() for p in ps]); last=np.array([p[-1,3] for p in ps])
    print(drift,{lv:round((lows<=lv).mean()*100,1) for lv in [3500,3430,3330,3209,3123]},{lv:round((highs>=lv).mean()*100,1) for lv in [3705,3800,3945,4125,4300]},'end>P0',round((last>P0).mean()*100,1),'median end',round(np.median(last)))
