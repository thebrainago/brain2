import itertools, numpy as np, pandas as pd
from scipy.stats import norm
B=pd.read_parquet('/workspace/brain2-task/pl/lab/B_ordermgmt.parquet'); A=pd.read_parquet('/workspace/brain2-task/pl/lab/A_subsets.parquet')
def pbo(df,name):
    N=df[[f'n{i}' for i in range(6)]].values; D=df[[f'd{i}' for i in range(6)]].values
    lam=[];oosrank=[];deg=[]
    for S in itertools.combinations(range(6),3):
        T=[i for i in range(6) if i not in S]
        isc=N[:,S].sum(1)/(D[:,S].max(1)+100); osc=N[:,T].sum(1)/(D[:,T].max(1)+100)
        b=np.argmax(isc); r=(osc<osc[b]).mean()   # rank percentile OOS of IS-best
        oosrank.append(r); lam.append(np.log(max(r,1e-6)/max(1-r,1e-6))); deg.append(osc[b]-np.median(osc))
    p=np.mean(np.array(oosrank)<0.5)
    print(f'{name}: {len(df)} cau hinh, CSCV 20 cach chia 3/3 thang: PBO={p:.2f}, phan vi OOS trung vi cua bo IS-tot-nhat={np.median(oosrank):.2f}, OOS bo IS-tot - trung vi = {np.median(deg):.2f}')
    return p
pbo(B,'B quan ly lenh'); pbo(A,'A tap con')
cur=B[(B.cap_g.round(2)==0.2)&(B.cap_u==6)&(B.bk_mode==1)&(B.tr_start==1.5)&(B.tr_dist==1)]
print('cau hinh hien tai trong B:',cur[['cap_g','cap_u','bk_mode','tr_start','tr_dist','bk_sl','max_hold','day_stop','max_same','net','dd','nd','is_net','oos_net']].head(3).to_string())
B['ndr']=B.nd.rank(ascending=False); B['isr']=(B.is_net/B.is_dd).rank(ascending=False); B['oosr']=(B.oos_net/B.oos_dd).rank(ascending=False)
c=B.loc[cur.index[0]]; print('hang: toan ky %d, IS %d, OOS %d / %d'%(c.ndr,c.isr,c.oosr,len(B)))
print('so bo OOS net/DD > hien tai: %d; so bo co ca IS va OOS > hien tai: %d'%(((B.oos_net/B.oos_dd)>(c.oos_net/c.oos_dd)).sum(), (((B.oos_net/B.oos_dd)>(c.oos_net/c.oos_dd))&((B.is_net/B.is_dd)>(c.is_net/c.is_dd))).sum()))
