# Do khop danh muc: tuong quan PnL ngay cua ung vien voi so 14 he (12 r5L sim + IBS US500 + IBS vang), va hieu ung cong vao
import sys, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/mr/code'); from lib import *; import deep
def ser(sym,fam,par): df,pos,pnl=deep.get(sym,fam,par); return pd.Series(pnl,df.index.normalize())
def ibs_gold():
    df=load('XAUUSDm'); o,h,l,c=[df[k].values for k in 'ohlc']; rg=h-l; ibs=np.where(rg>0,(c-l)/np.where(rg>0,rg,1),.5); F=np.zeros(len(c),bool)
    pos=run_state(o,c,(ibs<0.25)&(c>sma(c,50)),F,np.r_[False,c[1:]>c[:-1]],F,3,0.,c,l,h); return pd.Series(pnl_from_pos(df,pos,'XAUUSDm'),df.index.normalize())
book12=pd.read_csv('/workspace/brain2-task/mr/res/book12_daily.csv',index_col=0,parse_dates=True).iloc[:,0]
base={'So12he':book12,'IBS_US500':ser('US500m','IBS','thr0.2_h5_ma0_s1'),'IBS_vang':ibs_gold()}
cands={'ThuHai_US500':ser('US500m','DOW','d0_s1'),'ThuHai_USTEC':ser('USTECm','DOW','d0_s1'),'ThuHai_JP225':ser('JP225m','DOW','d0_s1'),
       'IBS_JP225_h3':ser('JP225m','IBS','thr0.2_h3_ma50_s1'),'TOM_vang':ser('XAUUSDm','TOM','last1_first3_s1'),'Pullback_US500':ser('US500m','PULLB','N5_ma100_s1')}
def met(x):
    c=x.cumsum(); dd=(c.cummax().clip(lower=0)-c).max(); return round(x.sum()),round(dd)
out=[]
for lab,a,b,keys in (('06-11/2026 (14 he day du)','2026-06-01','2026-11-30',['So12he','IBS_US500','IBS_vang']),('2024-11/2026 (2 he IBS)','2024-01-01','2026-11-30',['IBS_US500','IBS_vang'])):
    D=pd.DataFrame({k:v[(v.index>=a)&(v.index<=b)] for k,v in {**base,**cands}.items()}).fillna(0)
    B=D[keys].sum(1); bn,bd=met(B)
    for k in cands:
        cn,cd=met(D[k]); tn,td=met(B+D[k])
        out.append(dict(cua_so=lab,ung_vien=k,net_ung_vien=cn,dd_ung_vien=cd,corr_voi_so=round(D[k].corr(B),2),**{f'corr_{j}':round(D[k].corr(D[j]),2) for j in keys},so_net=bn,so_dd=bd,tong_net=tn,tong_dd=td))
    print(lab,'tuong quan giua cac ung vien:'); print(D[list(cands)].corr().round(2).to_string())
R=pd.DataFrame(out); R.to_csv('/workspace/brain2-task/mr/res/portfit.csv',index=False); pd.set_option('display.width',250); print(R.to_string())
