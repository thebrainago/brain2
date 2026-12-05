import os,sys,pickle,numpy as np,pandas as pd
os.chdir('/workspace/brain2-task/pl'); os.environ.setdefault('PL_DIR',os.getcwd()); os.environ.setdefault('PL_CACHE',os.getcwd()+'/pl_cache.npz')
sys.path.insert(0,'cuoi'); import book_lib as B, pl_run as R
r=B.sim(B.L2); ec=r[0]; idx=pd.DatetimeIndex(R.idx)
book=pd.Series(ec,index=idx); book=book.groupby(idx.tz_localize(None).normalize() if idx.tz is not None else idx.normalize()).last().diff().fillna(book.iloc[0] if False else 0)
def deals(f):
    d=pd.read_csv(f,header=None if not open(f).readline().startswith('time') else 0)
    d.columns=['time','type','dir','vol','price','swap','comm','profit','balance']+list(d.columns[9:])
    o=d[d.dir=='out'].copy(); o['t']=pd.to_datetime(o.time,format='%Y.%m.%d %H:%M:%S').dt.normalize(); o['p']=o.profit+o.swap+o.comm
    return o.groupby('t').p.sum(), o.p
S={}; T={}
S['So12he'],_=book,None
for k,f in (('EA13','deals_new/ea13_sf_base_deals.csv'),('V19','deals_new/v19g_r10_d1_deals.csv'),('IBS_US500','../ibs/e1_h5_m0_i2.csv')):
    S[k],T[k]=deals(f)
t,daily=pickle.load(open('/workspace/brain2-task/gold/eq_XAUUSDm.pkl','rb'))
eq=pd.Series(daily[(-46.11,0.25,3,1,50,1)],index=t); S['IBS_XAU']=eq.diff().fillna(0)
tr=pickle.load(open('/workspace/brain2-task/gold/tr_XAUUSDm.pkl','rb'))
def met(x):
    c=x.cumsum(); dd=(c.cummax().clip(lower=0)-c).max(); gp=x[x>0].sum(); gl=-x[x<0].sum(); return round(x.sum()),round(dd),round(gp/gl,2) if gl>0 else 99
for lab,a,b in (('06-11/2026 (co So12he)','2026-06-01','2026-11-30'),('09/2025-11/2026 (khong So12he)','2025-09-01','2026-11-30')):
    D=pd.DataFrame({k:v[(v.index>=a)&(v.index<=b)] for k,v in S.items()}).fillna(0)
    if 'khong' in lab: D=D.drop(columns='So12he')
    print('==',lab,'| net, DD(ngay), PF(ngay)')
    for k in D: print('  ',k,met(D[k]))
    base=[k for k in D if k!='IBS_XAU']; print('   TONG khong IBS_XAU',met(D[base].sum(1)),' | TONG co IBS_XAU',met(D.sum(1)))
    print('   tuong quan PnL ngay voi IBS_XAU:',D.corr()['IBS_XAU'].drop('IBS_XAU').round(2).to_dict())
