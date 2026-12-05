# Quet ho tin hieu r5L (delta z, lenh lon g1/g2, imbalance, fz, absorption) x phien x quan ly (scalp/gio DCA) tren CFD Exness
import sys, itertools, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/of/code'); import of_lib as L
def edge(s,cd=10):
    out=np.zeros(len(s),np.int64); last=-10**9; prev=0
    for i,x in enumerate(s):
        if x!=0 and x!=prev and i-last>=cd: out[i]=x; last=i
        prev=x
    return out
def sigs(F):
    S={}; sg=np.sign
    for w,k,m in itertools.product((5,15,30,60),(1.5,2,2.5,3),('fade','mom')):
        x=F[f'd{w}z'].values; S[f'dz_{m}_{w}_{k}']=np.where(np.abs(x)>k,-sg(x) if m=='fade' else sg(x),0)
    for i,w,k,m in itertools.product((1,2),(15,30,60),(1.5,2,2.5,3),('fade','mom')):
        x=F[f'g{i}_{w}z'].values; S[f'g{i}_{m}_{w}_{k}']=np.where(np.abs(x)>k,-sg(x) if m=='fade' else sg(x),0)
    for w,k,m in itertools.product((15,30,60),(2,2.5,3),('fade','mom')):
        x=F[f'imb{w}z'].values; S[f'imb_{m}_{w}_{k}']=np.where(np.abs(x)>k,-sg(x) if m=='fade' else sg(x),0)
    for w,k,m in itertools.product((5,30),(2,3),('fade','mom')):
        x=F[f'fz{w}z'].values; S[f'fz_{m}_{w}_{k}']=np.where(np.abs(x)>k,-sg(x) if m=='fade' else sg(x),0)
    for w,kz,kr,m in itertools.product((5,15),(1.5,2),(0.5,1.0),('fade','mom')):
        x=F[f'd{w}z'].values; ok=(np.abs(x)>kz)&(np.abs(F[f'fret{w}'].values)<kr*F.fvol.values*np.sqrt(w))&(F[f'vr{w}'].values>1)
        S[f'absorb_{m}_{w}_{kz}_{kr}']=np.where(ok,-sg(x) if m=='fade' else sg(x),0)
    return {k:np.nan_to_num(v).astype(np.int64) for k,v in S.items()}
MG=[('sc',9,5),('sc',6,6),('sc',6,10),('sc',12,8),('bk',5,3),('bk',8,4),('bk',5,5)]
def run(key,split=None):
    name,cfdn,tick,start=L.FUT[key]
    F=L.features(key); C=L.cfd(cfdn)
    C=C[(C.index>=pd.Timestamp(start,tz='UTC'))&(C.index<=pd.Timestamp(L.END,tz='UTC')+pd.Timedelta(days=1))]
    F=F.reindex(C.index).ffill(limit=2)
    o,h,l,c,sp=[C[k].values for k in ('o','h','l','c','sp')]
    tr=np.maximum(h-l,np.abs(h-np.r_[c[0],c[:-1]]))
    H=C.resample('1h').agg({'h':'max','l':'min','c':'last'}).dropna()
    up=H.h.diff(); dn=-H.l.diff(); pdm=np.where((up>dn)&(up>0),up,0.); ndm=np.where((dn>up)&(dn>0),dn,0.)
    trh=np.maximum(H.h-H.l,np.maximum((H.h-H.c.shift()).abs(),(H.l-H.c.shift()).abs()))
    at=trh.ewm(alpha=1/14).mean(); pdi=100*pd.Series(pdm,H.index).ewm(alpha=1/14).mean()/at; ndi=100*pd.Series(ndm,H.index).ewm(alpha=1/14).mean()/at
    adx=(100*(pdi-ndi).abs()/(pdi+ndi)).ewm(alpha=1/14).mean(); adx.index=adx.index+pd.Timedelta(hours=1)
    gt20=(adx.reindex(C.index,method='ffill').fillna(0).values>20)
    hr=C.index.hour.values; dow=C.index.dayofweek.values; fri=((dow==4)&(hr>=20))|(dow>=5)
    S0={'all':np.ones(len(C),bool),'ldny':(hr>=7)&(hr<20),'ny':(hr>=13)&(hr<20),'ldn':(hr>=7)&(hr<13)}
    sess={}
    for k_,v_ in S0.items(): sess[k_]=v_; sess[k_+'_gt20']=v_&gt20
    t=C.index; mid=t[0]+(t[-1]-t[0])/2 if split is None else pd.Timestamp(split,tz='UTC')
    isx=t<mid; day=t.normalize(); u=float(np.median(tr[isx])); atr=np.full(len(c),u)
    rows=[]; S=sigs(F)
    rng=np.random.default_rng(1)
    for nm,s in S.items():
        for sn,sm in sess.items():
            e=edge(np.where(sm,s,0))
            if (e!=0).sum()<10: continue
            for mg in MG:
                if mg[0]=='sc': p,n=L.scalp(o,h,l,c,sp,atr,e,float(mg[1]),float(mg[2]),90,10000.0); wst=None
                else: p,n,wst=L.basket(o,h,l,c,sp,atr,e,float(mg[1]),4,float(mg[2]),fri,10000.0)
                d=pd.Series(p,day).groupby(level=0).sum(); di=d[d.index<mid]; do=d[d.index>=mid]
                pi=p[isx]; po=p[~isx]
                def pf(x): x=x[x!=0]; g=-x[x<0].sum(); return x[x>0].sum()/g if g>0 else 99.
                def dd(x): q=np.cumsum(x); return float(np.max(np.maximum.accumulate(np.r_[0,q])[1:]-q)) if len(q) else 0.
                rows.append(dict(key=key,sig=nm,sess=sn,mg=f'{mg[0]}_{mg[1]}_{mg[2]}',is_net=pi.sum(),is_n=int((pi!=0).sum()),is_pf=pf(pi),is_sr=di.mean()/di.std()*np.sqrt(252) if di.std()>0 else 0,
                                 oos_net=po.sum(),oos_n=int((po!=0).sum()),oos_pf=pf(po),oos_dd=dd(po),oos_sr=do.mean()/do.std()*np.sqrt(252) if do.std()>0 else 0,
                                 basket_worst=float(wst.min()) if wst is not None else np.nan))
    R=pd.DataFrame(rows); R.to_csv(f'/workspace/brain2-task/of/res/screen_{key}.csv',index=False)
    return R,str(mid)
if __name__=='__main__':
    for key in sys.argv[1].split(','):
        R,mid=run(key); G=R[R.is_n>=15]
        print(f'== {key} split {mid} cfg={len(R)} | ti le OOS>0 toan luoi: {(R.oos_net>0).mean():.2f} | top20 IS -> OOS>0: {(G.nlargest(20,"is_sr").oos_net>0).mean():.2f}')
        print(G.nlargest(12,'is_sr')[['sig','sess','mg','is_net','is_n','is_pf','oos_net','oos_n','oos_pf','oos_dd']].round(2).to_string())
