# Chu ky / buoc song: periodogram tren gia da khu xu huong, do on dinh chu ky troi IS vs OOS, tu tuong quan, ty so phuong sai, Hurst; bo loc pha chu ky
import sys, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/mr/code'); from lib import *
from scipy.signal import periodogram, butter, filtfilt, hilbert, lfilter
def dom_periods(x, pmin=5, pmax=120):
    x=x-np.polyval(np.polyfit(np.arange(len(x)),x,1),np.arange(len(x)))
    f,P=periodogram(x*np.hanning(len(x))); m=(f>0)&(1/np.maximum(f,1e-9)>=pmin)&(1/np.maximum(f,1e-9)<=pmax)
    per=1/f[m]; P=P[m]; k=np.argsort(P)[::-1][:3]; return per[k],P[k]/P.sum()
def hurst(r):
    # R/S Hurst tren loi nhuan
    N=len(r); out=[]
    for n in (8,16,32,64,128):
        if n*4>N: break
        rs=[]
        for i in range(0,N-n,n):
            y=r[i:i+n]; z=np.cumsum(y-y.mean()); s=y.std()
            if s>0: rs.append((z.max()-z.min())/s)
        out.append((np.log(n),np.log(np.mean(rs))))
    a=np.array(out); return np.polyfit(a[:,0],a[:,1],1)[0]
def vr(r,q):
    return np.var(pd.Series(r).rolling(q).sum().dropna()[::q])/(q*np.var(r))
def run(sym):
    df=load(sym); lc=np.log(df.c.values); r=np.diff(lc,prepend=np.nan); idx=df.index
    mi=idx<=IS_END; mo=(idx>=OOS_A)&(idx<=OOS_B)
    # chu ky troi theo cua so truot 1 nam (252 nen), buoc 63 nen
    doms=[]
    for i in range(252,len(lc),63):
        p,_=dom_periods(lc[i-252:i]); doms.append((idx[i-1],p[0]))
    D=pd.DataFrame(doms,columns=['t','p']); 
    pis,wis=dom_periods(lc[mi]); poos,woos=dom_periods(lc[mo])
    # ACF loi nhuan ngay lag 1..20, IS vs OOS
    ri=r[mi][1:]; ro=r[mo]
    acf=lambda x,k: np.corrcoef(x[:-k],x[k:])[0,1]
    ai=np.array([acf(ri,k) for k in range(1,21)]); ao=np.array([acf(ro,k) for k in range(1,21)])
    res=dict(sym=sym,dom_IS=np.round(pis,1).tolist(),dom_OOS=np.round(poos,1).tolist(),
             roll_dom_med=float(D.p.median()),roll_dom_iqr=f'{D.p.quantile(.25):.0f}-{D.p.quantile(.75):.0f}',
             acf1_IS=round(ai[0],3),acf1_OOS=round(ao[0],3),acf_corr_IS_OOS=round(np.corrcoef(ai,ao)[0,1],2),
             sig_lags_IS=[k+1 for k in np.nonzero(np.abs(ai)>2/np.sqrt(len(ri)))[0]],sig_lags_OOS=[k+1 for k in np.nonzero(np.abs(ao)>2/np.sqrt(len(ro)))[0]],
             hurst_IS=round(hurst(ri),3),hurst_OOS=round(hurst(ro),3),VR5_IS=round(vr(ri,5),3),VR5_OOS=round(vr(ro,5),3),VR20_IS=round(vr(ri,20),3),VR20_OOS=round(vr(ro,20),3))
    # Chien luoc pha chu ky: loc thong dai quanh chu ky P (chon tren IS), loc nhan qua (lfilter, khong nhin tuong lai) -> pha Hilbert tren cua so truot -> mua o day pha
    rows=[]
    c=df.c.values
    for P in (10,15,20,30,40,60):
        lo,hi=1/(P*1.4),1/(P/1.4); b,a=butter(2,[lo*2,hi*2],btype='band'); y=lfilter(b,a,lc-pd.Series(lc).rolling(2*P,min_periods=1).mean().values)
        # pha tinh nhan qua: dau cua y va dao ham
        dy=np.r_[0,np.diff(y)]
        for side in (1,-1,0):
            p=np.where((y<0)&(dy>0),1.,np.where((y>0)&(dy<0),-1.,0.))
            if side==1: p=np.clip(p,0,1)
            if side==-1: p=np.clip(p,-1,0)
            p=np.r_[0,p[:-1]]; p[:4*P]=0
            pnl=pnl_from_pos(df,p,sym); a1,b1=isoos(pnl,p,idx)
            rows.append(dict(sym=sym,fam='CYCLE',par=f'P{P}_s{side}',**{'is_'+k:v for k,v in a1.items()},**{'oos_'+k:v for k,v in b1.items()}))
    return res,pd.DataFrame(rows)
if __name__=='__main__':
    R=[];T=[]
    for s in sys.argv[1].split(','):
        a,b=run(s); R.append(a); T.append(b)
    pd.DataFrame(R).to_csv('/workspace/brain2-task/mr/res/cycles_stats.csv',index=False); pd.concat(T).to_csv('/workspace/brain2-task/mr/res/cycles_strat.csv',index=False)
    pd.set_option('display.width',250); print(pd.DataFrame(R).to_string())
    t=pd.concat(T); print(t.sort_values('is_sr',ascending=False).groupby('sym').head(2)[['sym','par','is_net','is_sr','oos_net','oos_pf','oos_dd','oos_n']].to_string())
