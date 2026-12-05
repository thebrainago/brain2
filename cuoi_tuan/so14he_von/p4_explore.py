import numpy as np, pandas as pd
from series import *
SN=len(SYSN); per={}
for k in range(SN):
    mu=np.zeros(SN); mu[k]=1; per[SYSN[k]]=daily(B.sim(B.L2,mu)[0])
P=pd.DataFrame(per); P=P[P.index.dayofweek<5]
P['IBS_US500']=IBSU.reindex(P.index).fillna(0); P['IBS_XAU']=IBSG.reindex(P.index).fillna(0)
if V19 is not None: P['V19']=V19.reindex(P.index).fillna(0)
C=P.corr(); C.round(2).to_csv('corr_ngay.csv')
off=C.values[np.triu_indices(len(C),1)]
print('tuong quan PnL ngay: trung binh %.2f, max %.2f'%(off.mean(),off.max()))
s=C.stack(); s=s[s.index.get_level_values(0)<s.index.get_level_values(1)].sort_values(); print('cap cao nhat:',s.tail(5).round(2).to_dict()); print('thap nhat:',s.head(3).round(2).to_dict())
print('tuong quan voi so12he:', P[['IBS_US500','IBS_XAU']+(['V19'] if 'V19' in P else [])].corrwith(P[list(SYSN)].sum(1)).round(2).to_dict())
# gio trong ngay & thu trong tuan (PnL M1 cua so12he)
r=B.sim(B.L2); ec=pd.Series(r[0],index=idx); dm=ec.diff().fillna(0)
isn=idx<pd.Timestamp('2026-09-01')
hh=pd.DataFrame({'IS':dm[isn].groupby(idx[isn].hour).sum(),'OOS':dm[~isn].groupby(idx[~isn].hour).sum()}).fillna(0)
print('gio (theo gio may chu deals): cung dau IS/OOS %d/24'%((np.sign(hh.IS)==np.sign(hh.OOS)).sum()), '| gio lo ca 2 nua:',list(hh[(hh.IS<0)&(hh.OOS<0)].index), hh[(hh.IS<0)&(hh.OOS<0)].round(0).to_dict('index'))
hh.round(0).to_csv('gio.csv')
dd_=daily(r[0]); dd_=dd_[dd_.index.dayofweek<5]; isd=dd_.index<pd.Timestamp('2026-09-01')
dw=pd.DataFrame({'IS':dd_[isd].groupby(dd_.index[isd].dayofweek).mean(),'OOS':dd_[~isd].groupby(dd_.index[~isd].dayofweek).mean()}); print('thu (0=T2) TB/ngay:\n',dw.round(0).T.to_string())
from statsmodels.tsa.stattools import acf
a,ci=acf(dd_,nlags=10,alpha=0.05); print('ACF PnL ngay lag1..10:',np.round(a[1:],2), ' nguong 95%% ~ +-%.2f'%(1.96/np.sqrt(len(dd_))))
# pho (chu ky) cua PnL ngay
f=np.fft.rfftfreq(len(dd_)); pw=np.abs(np.fft.rfft(dd_-dd_.mean()))**2; top=np.argsort(pw[1:])[-3:][::-1]+1
print('chu ky manh nhat (ngay):',np.round(1/f[top],1),' ty le cong suat %:',np.round(100*pw[top]/pw[1:].sum(),1))
# bootstrap kiem tra dinh pho co vuot ngau nhien
rng=np.random.default_rng(0); mx=[ (np.abs(np.fft.rfft(rng.permutation(dd_.values)-dd_.mean()))**2)[1:].max()/pw[1:].sum() for _ in range(2000)]
print('dinh pho %.1f%% vs nguong ngau nhien 95%% %.1f%%'%(100*pw[top[0]]/pw[1:].sum(),100*np.quantile(mx,0.95)))
# trong so IBS US500 trong bo 13
d1,_,_=book_daily(1.0)
for w in (0,0.5,1,1.5,2,3):
    D=combo(1.0,d=d1); x=D.book+D.ibsu*w
    for lab,msk in (('IS',x.index<pd.Timestamp('2026-09-01')),('OOS',x.index>=pd.Timestamp('2026-09-01'))):
        y=x[msk]; e=y.cumsum(); print(f'IBS_US500 x{w} {lab}: net {y.sum():.0f} DDngay {(e.cummax().clip(lower=0)-e).max():.0f}', end=' | ')
    print()
# IBS dai han (2016-2026) theo nam
for nm,s in (('IBS_US500',IBSU),('IBS_XAU',IBSG)):
    y=s.groupby(s.index.year).sum(); e=s.cumsum(); print(nm,'2016-2026 net %.0f DD %.0f, nam lo: %s'%(s.sum(),(e.cummax().clip(lower=0)-e).max(),list(y[y<0].index)))
