# ML-lite: Gradient boosting du bao dau loi nhuan ngay mai (mo->mo), walk-forward theo nam co embargo 5 ngay. Nguong co dinh truoc (0.55/0.45).
import sys, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/mr/code'); from lib import *; from extdata import vix
from sklearn.ensemble import HistGradientBoostingClassifier
CROSS=['XAUUSDm','US500m','EURUSDm','USDJPYm','XAGUSDm','USOILm']
def feats(sym):
    df=load(sym); o,h,l,c=[df[k].values for k in 'ohlc']; idx=df.index; X=pd.DataFrame(index=idx)
    lc=np.log(c)
    for k in (1,2,5,10,20,60): X[f'r{k}']=pd.Series(lc,index=idx).diff(k)
    rg=h-l; X['ibs']=np.where(rg>0,(c-l)/np.where(rg>0,rg,1),.5); X['rsi2']=rsi(c,2); A=atr(h,l,c,14); X['atrp']=A/c
    for m in (20,50,200): X[f'd{m}']=(c-sma(c,m))/A
    X['volr']=pd.Series(A/c,index=idx).rolling(252,min_periods=60).rank(pct=True)
    X['dow']=idx.dayofweek; X['dom']=idx.day; X['mon']=idx.month
    v=vix().reindex(idx).ffill(); X['vix']=v; X['vixc']=np.log(v).diff()
    for s in CROSS:
        if s==sym: continue
        try: cc=load(s).c.reindex(idx).ffill(); X[f'{s}_r1']=np.log(cc).diff(); X[f'{s}_r5']=np.log(cc).diff(5)
        except Exception: pass
    y=np.r_[o[2:]/o[1:-1]-1,np.nan,np.nan]  # vi the giu trong nen t+1 (vao mo t+1, ra mo t+2), tin hieu tai dong cua t
    return df,X,pd.Series(y,index=idx)
def run(sym):
    df,X,y=feats(sym); idx=df.index; prob=pd.Series(np.nan,index=idx)
    for Y in range(2021,2027):
        tr=(idx<pd.Timestamp(f'{Y}-01-01')-pd.Timedelta(days=7))&y.notna().values; te=(idx.year==Y)
        if tr.sum()<500: continue
        m=HistGradientBoostingClassifier(max_depth=3,learning_rate=0.05,max_iter=200,l2_regularization=1.0,min_samples_leaf=50,random_state=0)
        m.fit(X[tr],(y[tr]>0).astype(int)); prob[te]=m.predict_proba(X[te])[:,1]
    rows=[]
    for side in (0,1):
        p=np.where(prob>0.55,1.,np.where((prob<0.45)&(side==0),-1.,0.)); p[np.isnan(prob.values)]=0
        pos=np.r_[0,p[:-1]]; pnl=pnl_from_pos(df,pos,sym)
        wf=stats(pnl,pos,idx,pd.Timestamp('2021-01-01'),IS_END); oo=stats(pnl,pos,idx,OOS_A,OOS_B)
        rows.append(dict(sym=sym,fam='ML_GBM',par=f'p55_s{1 if side else 0}',**{'is_'+k:v for k,v in wf.items()},**{'oos_'+k:v for k,v in oo.items()}))
    pr=prob[(idx>=OOS_A)]; yy=y[(idx>=OOS_A)]; ok=pr.notna()&yy.notna()
    acc=float(((pr[ok]>0.5)==(yy[ok]>0)).mean()); rows[0]['acc_oos']=acc; rows[1]['acc_oos']=acc
    return pd.DataFrame(rows)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: R=pd.concat(list(ex.map(run,sys.argv[1].split(','))))
    R.to_csv('/workspace/brain2-task/mr/res/ml.csv',index=False); pd.set_option('display.width',250)
    print(R[['sym','par','is_net','is_pf','is_n','oos_net','oos_pf','oos_dd','oos_n','acc_oos']].round(3).to_string())
