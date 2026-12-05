# Do khop danh muc vong 2: ung vien VVIX/cau truc ky han VIX (chi so co tren CENT) voi so 14 he
import sys, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/mr/code'); from lib import *; import deep
book12=pd.read_csv('/workspace/brain2-task/mr/res/book12_daily.csv',index_col=0,parse_dates=True).iloc[:,0]
def ibs(sym,thr,H,ma):
    df=load(sym); o,h,l,c=[df[k].values for k in 'ohlc']; rg=h-l; x=np.where(rg>0,(c-l)/np.where(rg>0,rg,1),.5); F=np.zeros(len(c),bool)
    e=(x<thr)&((c>sma(c,ma)) if ma else True); pos=run_state(o,c,e,F,np.r_[False,c[1:]>c[:-1]],F,H,0.,c,l,h)
    s=pd.Series(pnl_exness(df,pos,sym,1.0),df.index); s.index=s.index.tz_localize(None) if s.index.tz is not None else s.index; return s.groupby(s.index.normalize()).sum()
P=pd.read_pickle('/workspace/brain2-task/mr/res/ext2_pnl.pkl')
def cs(k): s=P[k].copy(); s.index=s.index.tz_localize(None) if s.index.tz is not None else s.index; return s.groupby(s.index.normalize()).sum()
base={'So12he':book12,'IBS_US500':ibs('US500m',0.2,5,0),'IBS_vang':ibs('XAUUSDm',0.25,3,50)}
cands={'VVIX_US500_H1':cs(('US500m','vvix_hi0.1_L_H1')),'VVIX_USTEC_H1':cs(('USTECm','vvix_hi0.1_L_H1')),'VIXts_USTEC_H5':cs(('USTECm','ts_hi0.2_L_H5'))}
def met(x): c=x.cumsum(); return round(x.sum()),round((c.cummax().clip(lower=0)-c).max())
out=[]
for lab,a,b,keys in (('06-11/2026',  '2026-06-01','2026-11-30',['So12he','IBS_US500','IBS_vang']),('2024-11/2026','2024-01-01','2026-11-30',['IBS_US500','IBS_vang'])):
    D=pd.DataFrame({k:v[(v.index>=a)&(v.index<=b)] for k,v in {**base,**cands}.items()}).fillna(0); B=D[keys].sum(1)
    for k in cands:
        cn,cd=met(D[k]); bn,bd=met(B); tn,td=met(B+D[k])
        out.append(dict(cua_so=lab,ung_vien=k,net=cn,dd=cd,corr_so=round(D[k].corr(B),2),corr_IBS_US500=round(D[k].corr(D.IBS_US500),2),so_net=bn,so_dd=bd,tong_net=tn,tong_dd=td))
R=pd.DataFrame(out); R.to_csv('/workspace/brain2-task/mr/res/portfit2.csv',index=False); print(R.to_string())
