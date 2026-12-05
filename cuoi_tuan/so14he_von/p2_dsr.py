import numpy as np, pandas as pd
from scipy.stats import norm, skew, kurtosis
from base import *
Bc=pd.read_parquet('/workspace/brain2-task/pl/lab/B_ordermgmt.parquet')
cols=['cap_g','cap_u','bk_mode','tr_start','tr_dist','bk_sl','max_hold','day_stop','max_same']
def sr_of(kwd):
    r=B.sim(kwd); d=daily(r[0]); d=d[d.index.dayofweek<5]; return d.mean()/d.std(), d
k0=dict(B.L2); s0,d0=sr_of(k0)
rng=np.random.default_rng(0); smp=Bc.sample(600,random_state=1)
SR=[]
for _,row in smp.iterrows():
    k={c:float(row[c]) for c in cols}; SR.append(sr_of(k)[0])
SR=np.array(SR); T=len(d0); g3=skew(d0); g4=kurtosis(d0,fisher=False)
print('SR ngay hien tai %.3f (nam hoa %.2f), T=%d ngay, skew %.2f, kurt %.2f; SR trials: mean %.3f std %.3f'%(s0,s0*np.sqrt(252),T,g3,g4,SR.mean(),SR.std()))
em=0.5772156649
for N in (15195,1000,100,20):
    sr0=SR.std()*((1-em)*norm.ppf(1-1/N)+em*norm.ppf(1-1/(N*np.e)))
    z=(s0-sr0)*np.sqrt(T-1)/np.sqrt(1-g3*s0+(g4-1)/4*s0**2)
    print('  N=%5d: nguong SR0 %.3f -> DSR = %.3f'%(N,sr0,norm.cdf(z)))
# PSR vs 0
z=(s0)*np.sqrt(T-1)/np.sqrt(1-g3*s0+(g4-1)/4*s0**2); print('PSR(SR>0) = %.4f'%norm.cdf(z))
d0.to_csv('/workspace/brain2-task/r14/book_daily.csv')
