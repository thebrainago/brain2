import sys, numpy as np, pandas as pd, itertools, pickle, sim as S
sym=sys.argv[1]; z=dict(np.load(f'c_{sym}.npz')); cs,L0=S.info(sym,z); W=S.wins(z); usdb=sym in S.USDBASE
pxu=np.median(z['c'][z['t']>=S.OOS0]); units=10000.0 if usdb else 10000.0/pxu
rows=[]; trades={}
def rec(sysn,cfg,eqc,eqw,flat):
    r=dict(sym=sym,sys=sysn,**cfg)
    for k,(a,b) in W.items():
        m,p=S.metrics(eqc,eqw,flat,a,b); r.update({f'{k}_{q}':v for q,v in m.items()})
        if k=='OOS': trades[(sysn,tuple(cfg.values()))]=p
    rows.append(r)
# 1) g2 basket lnor_break_trend
from sim import basket
import fxlib as F
class DD: pass
adxv=z['adx']; hr=z['hour']
def filt(s,adxm,sess):
    s=s.copy()
    if adxm=='gt20': s=np.where(adxv>20,s,0)
    if sess=='ldny': s=np.where((hr>=7)&(hr<20),s,0)
    elif sess=='ny': s=np.where((hr>=13)&(hr<20),s,0)
    return s.astype(np.int64)
for adxm,sess in itertools.product(('none','gt20'),('all','ldny')):
    sg=filt(z['s_lnor'],adxm,sess)
    for kg,kb,mN,hsk in itertools.product((0.12,0.18,0.23,0.35,0.5,0.75),(0.06,0.09,0.12,0.18,0.25,0.35),(2,3,4),(0.0,1.0)):
        eqc,eqw,flat=basket(sym,z,sg,kg,kb,mN,hsk,L0,cs)
        rec('g2_lnor',dict(adx=adxm,sess=sess,kgap=kg,kbtp=kb,maxN=mN,hsk=hsk),eqc,eqw,flat)
# 2) xs7 day_ext_fail (price-only) scalp
for adxm,sess in itertools.product(('none','gt20'),('all','ldny','ny')):
    sg=filt(z['s_def'],adxm,sess)
    for ksl,ktp,hold in itertools.product((0.25,0.35,0.47,0.7,1.0),(0.5,0.75,1.05,1.5,2.0),(15,30,60,120)):
        eq,ew,flat=S.scalp(z['o'],z['h'],z['l'],z['c'],z['sp'],z['atrh1'],sg,ksl,ktp,hold,units)
        if usdb: dq=np.diff(np.r_[0.,eq])/z['c']; dw=(ew-eq)/z['c']; eq=np.cumsum(dq); ew=eq+dw
        rec('xs7_defpx',dict(adx=adxm,sess=sess,ksl=ksl,ktp=ktp,hold=hold),eq,ew,flat)
# 3) IBS daily
d=z['dd_day']; Wd=dict(IS=(0,int(np.searchsorted(d,S.OOS0//1440))),OOS=(int(np.searchsorted(d,S.OOS0//1440)),len(d)))
Wsave=W; W=Wd
for thr,mh,em,ma,side in itertools.product((0.1,0.15,0.2,0.25,0.3),(1,2,3,5,10),(0,1),(0,50,100,200),(1,-1,0)):
    eq,ew,flat=S.ibs(z['do'],z['dh'],z['dl'],z['dc'],z['dsp'],thr,mh,em,ma,side,units,usdb)
    rec('ibs',dict(thr=thr,hold=mh,em=em,ma=ma,side=side),eq,ew,flat)
df=pd.DataFrame(rows); df.to_parquet(f'sw_{sym}.parquet'); pickle.dump(trades,open(f'tr_{sym}.pkl','wb'))
print(sym,'L0',L0,'units',round(units,1),len(df),'days',len(d),'oos_days',Wd['OOS'][1]-Wd['OOS'][0])
