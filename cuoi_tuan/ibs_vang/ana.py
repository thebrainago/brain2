import sys,pickle,numpy as np,pandas as pd, ibs2 as I
sym=sys.argv[1]; SWL=float(sys.argv[2]); d=pd.read_parquet(f'g_{sym}.parquet'); tr=pickle.load(open(f'tr_{sym}.pkl','rb'))
d=d[d.swl==SWL].reset_index(drop=True); Y=[int(c[1:]) for c in d.columns if c.startswith('y')]
K=I.K; V=d[K].values; M=(V[:,None,:]==V[None,:,:]).sum(2)>=len(K)-1
d['sc']=d.IS_net/np.maximum(d.IS_dd,1); d['plat']=[np.median(d.sc.values[M[i]]) for i in range(len(d))]
d['yrpos']=sum((d[f'y{y}']>0).astype(int) for y in Y)
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
r6=d[(d.thr==0.2)&(d.hold==5)&(d.em==1)&(d.ma==0)&(d.side==1)].iloc[0]
def show(lab,b):
    p=tr[(SWL,'OOS')+tuple(b[K])]; rng=np.random.default_rng(3); s=rng.choice(p,(5000,len(p))).sum(1)
    nb=d[M[b.name]]
    print(f"{lab}: {dict(b[K])} IS {b.IS_net:.0f}/DD {b.IS_dd:.0f}/PF {b.IS_pf:.2f}/n {b.IS_n} | OOS25-26 {b.OOS_net:.0f}/DD {b.OOS_dd:.0f}/PF {b.OOS_pf:.2f}/n {b.OOS_n} | OOS2(09/25-11/26) {b.OOS2_net:.0f}/DD {b.OOS2_dd:.0f}/PF {b.OOS2_pf:.2f}/n {b.OOS2_n} | MC P>0 {np.mean(s>0):.2f} p5 {np.percentile(s,5):.0f} | lang gieng OOS med {nb.OOS_net.median():.0f} ({(nb.OOS_net>0).mean():.0%} duong, {len(nb)}) | nam lai {b.yrpos}/{len(Y)}")
    print('   theo nam:',{y:round(b[f'y{y}']) for y in Y})
print(f'== {sym} swap long {SWL}')
show('R6b',r6)
L=d[(d.side==1)&(d.IS_n>=80)]
c1=L.sort_values('plat',ascending=False).iloc[0]; show('Ung vien (long, plateau IS 2016-24)',c1)
c2=d[d.IS_n>=80].sort_values('plat',ascending=False).iloc[0]; show('Ung vien (moi phia, plateau)',c2)
print('Luoi OOS25-26 duong: tat ca %.0f%%, long %.0f%%; median OOS tat ca %.0f long %.0f'%((d.OOS_net>0).mean()*100,(d[d.side==1].OOS_net>0).mean()*100,d.OOS_net.median(),d[d.side==1].OOS_net.median()))
# walk-forward per year (expanding), long-only and all
for lab,S in (('long',d[d.side==1]),('all',d)):
    tot=0;totb=0;out=[]
    for y in range(2018,max(Y)+1):
        pr=[t for t in Y if t<y]; s=S[[f'y{t}' for t in pr]].sum(axis=1)/(S[[f'y{t}' for t in pr]].clip(upper=0).abs().sum(axis=1)+1000)
        b=S.loc[s.idxmax()]; tot+=b[f'y{y}']; totb+=r6[f'y{y}']; out.append(f"{y}:{b[f'y{y}']:.0f}")
    print(f'WF theo nam ({lab}) 2018-2026: {tot:.0f} vs R6b co dinh {totb:.0f} |',' '.join(out))
d.to_parquet(f'ana_{sym}_{int(SWL)}.parquet')
