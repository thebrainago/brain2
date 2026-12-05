# Placebo: dich vong tin hieu ngau nhien (giu mat do & huong) cho top-5 cau hinh IS moi tai san; so OOS that voi phan phoi placebo
import sys, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/of/code'); import of_lib as L, of_screen as S
out=[]
for key in ['GC','SI','CL','NQ']:
    name,cfdn,tick,start=L.FUT[key]; F=L.features(key); C=L.cfd(cfdn)
    C=C[(C.index>=pd.Timestamp(start,tz='UTC'))&(C.index<=pd.Timestamp(L.END,tz='UTC')+pd.Timedelta(days=1))]; F=F.reindex(C.index).ffill(limit=2)
    o,h,l,c,sp=[C[k].values for k in ('o','h','l','c','sp')]; tr=np.maximum(h-l,np.abs(h-np.r_[c[0],c[:-1]]))
    t=C.index; mid=t[0]+(t[-1]-t[0])/2; isx=t<mid; u=float(np.median(tr[isx])); atr=np.full(len(c),u)
    hr=t.hour.values; dow=t.dayofweek.values; fri=((dow==4)&(hr>=20))|(dow>=5)
    R=pd.read_csv(f'res/screen_{key}.csv'); R=R[R.is_n>=15]
    # bo adx: chi lay cau hinh khong gt20 cho placebo don gian
    R=R[~R.sess.str.contains('gt20')]
    sm={'all':np.ones(len(C),bool),'ldny':(hr>=7)&(hr<20),'ny':(hr>=13)&(hr<20),'ldn':(hr>=7)&(hr<13)}
    Sg=S.sigs(F); rng=np.random.default_rng(7)
    for _,r in R.nlargest(5,'is_sr').iterrows():
        typ,a,b=r.mg.split('_'); a=float(a); b=float(b)
        def ev(e):
            p=(L.scalp(o,h,l,c,sp,atr,e,a,b,90,1e4)[0] if typ=='sc' else L.basket(o,h,l,c,sp,atr,e,a,4,b,fri,1e4)[0]); return p[~isx].sum()
        base=np.where(sm[r.sess],Sg[r.sig],0); real=ev(S.edge(base))
        pl=[]
        for _ in range(100):
            sh=np.roll(Sg[r.sig],int(rng.integers(5000,len(c)-5000))); pl.append(ev(S.edge(np.where(sm[r.sess],sh,0))))
        pl=np.array(pl); out.append(dict(key=key,sig=r.sig,sess=r.sess,mg=r.mg,is_net=r.is_net,oos_net=real,placebo_med=np.median(pl),pct=(pl<real).mean()*100))
        print(out[-1],flush=True)
pd.DataFrame(out).to_csv('res/placebo_top5.csv',index=False)
