import numpy as np, pandas as pd, json, itertools
D=np.load('/workspace/portfolio_layer/pl_cache.npz')
P=pd.read_csv('/workspace/portfolio_layer/pl_cache_positions.csv')
N=['g2','x1','xs2','xs4','xs6','xs7','xs10','u13','u12','u2','up1','up2']
PV=[100.,1.]; T=len(D['cl0'])
cl=[D['cl0'],D['cl1']]; lo=[D['lo0'],D['lo1']]; hi=[D['hi0'],D['hi1']]
t=pd.to_datetime(D['idx_ns'])
E_=np.zeros((12,T)); W_=np.zeros((12,T))
for r in P.itertuples():
    a=r.asset; s=slice(r.ent,r.ex)
    f=r.dir*(cl[a][s]-r.pin)*r.vol*PV[a]
    worst=r.dir*((lo[a][s] if r.dir>0 else hi[a][s])-r.pin)*r.vol*PV[a]
    E_[r.sys,s]+=f; W_[r.sys,s]+=worst
    E_[r.sys,r.ex:]+=r.net; W_[r.sys,r.ex:]+=r.net
def dd(eq): return float(np.max(np.maximum.accumulate(np.maximum(eq,0))-eq))
def stats(w,m=slice(None)):
    e=(w[:,None]*E_[:,m]).sum(0); wv=(w[:,None]*W_[:,m]).sum(0)
    e0=e-e[0] if m!=slice(None) else e; wv=wv-(e[0] if m!=slice(None) else 0)
    return dict(net=round(e0[-1]),dd=round(max(dd(np.r_[0,e0]),dd(np.r_[0,wv]))))
isk=t<pd.Timestamp('2026-09-01'); ism=slice(0,int(isk.sum())); oos=slice(int(isk.sum()),T)
one=np.ones(12); out={}
rows=[]
for i,k in enumerate(N):
    w=np.zeros(12); w[i]=1; s=stats(w); so=stats(w,oos)
    g=P[P.sys==i]; pf=g.net[g.net>0].sum()/-g.net[g.net<0].sum()
    rows.append(dict(he=k,lenh=len(g),net=s['net'],dd=s['dd'],net_dd=round(s['net']/s['dd'],2),pf=round(pf,2),oos_net=so['net'],oos_dd=so['dd']))
per=pd.DataFrame(rows); print(per.to_string())
# daily pnl corr
day=pd.Series(t.normalize()); idx=np.r_[np.nonzero(np.diff(day.values.astype('int64')))[0],T-1]
dE=np.diff(E_[:,idx],axis=1,prepend=0)
C=np.corrcoef(dE); cdf=pd.DataFrame(C,index=N,columns=N).round(2); print(cdf.to_string())
base=stats(one); print('base',base,stats(one,ism),stats(one,oos))
loo=[]
for i,k in enumerate(N):
    w=one.copy(); w[i]=0; s=stats(w); loo.append(dict(bo=k,net=s['net'],dd=s['dd'],net_dd=round(s['net']/s['dd'],2)))
loo=pd.DataFrame(loo); print(loo.to_string())
# greedy weights on IS, levels 0,.5,1,1.5
lv=[0,.5,1,1.5]; w=one.copy()
def sc(w,m): s=stats(w,m); return s['net']/max(s['dd'],1), s
bs,_=sc(w,ism); bnet=stats(one,ism)['net']
for it in range(3):
    imp=False
    for i in range(12):
        for v in lv:
            if v==w[i]: continue
            w2=w.copy(); w2[i]=v; r,s=sc(w2,ism)
            if r>bs*1.01 and s['net']>=0.85*bnet: bs,w,imp=r,w2,True
    if not imp: break
print('w',dict(zip(N,w)),'IS',stats(w,ism),'OOS',stats(w,oos),'full',stats(w))
print('baseOOS',stats(one,oos))
# stress
eqs=[]
for mult,lab in [(2/3,'1x sach'),(1,'1.5x (demo)'),(4/3,'2x sach')]:
  for nm,ww in [('12 he',one),('de xuat',w)]:
    s=stats(ww*mult); eqs.append(dict(lot=lab,bo=nm,net=s['net'],dd=s['dd'],dd_pct=round(s['dd']/100,1)))
st=pd.DataFrame(eqs); print(st.to_string())
# monthly
m=pd.Series(t.to_period('M')); mi=np.r_[np.nonzero(np.diff(m.values.astype('int64')))[0],T-1]
for nm,ww in [('12',one),('dx',w)]:
    e=(ww[:,None]*E_).sum(0)[mi]; print(nm,np.diff(np.r_[0,e]).round())
json.dump(dict(per=rows,corr=cdf.to_dict(),loo=loo.to_dict('records'),w=dict(zip(N,w.tolist())),stress=eqs,base=base,
  w_is=stats(w,ism),w_oos=stats(w,oos),w_full=stats(w),b_is=stats(one,ism),b_oos=stats(one,oos)),open('kq.json','w'),ensure_ascii=False)
