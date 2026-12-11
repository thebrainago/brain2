import pandas as pd, numpy as np, json, sys
D=pd.read_csv(sys.argv[1]); D['tout_']=pd.to_datetime(D.tout); IS=pd.to_datetime(D.tin)<'2026-09-01'
M1=pd.read_csv('../b2s/cuoi_tuan/luoi_3_truc/r5l_luoi_12he.csv')
cells=[c for c in D.columns if c.count('/')==2]
def met(x,m):
    v=x[m].values; o=np.argsort(D.tout_[m].values,kind='stable'); eq=np.cumsum(v[o]); dd=float((np.maximum.accumulate(np.maximum(eq,0))-eq).max()) if len(v) else 0
    gl=-v[v<0].sum(); return dict(net=round(v.sum()),PF=round(v[v>0].sum()/gl,2) if gl>0 else 99,DD=round(dd),IS=round(x[m&IS].sum()),OOS=round(x[m&~IS].sum()))
SAFE={'g2':'0.2/0.3/0.2','x1':'0.05/0.5/0.2','u13':'0.05/0.7/0.2','u12':'0.05/1.0/0.2','u2':'0.05/1.5/0.2','up1':'0.05/0.7/0.2','up2':'0.05/1.0/0.2'}
REC20={'g2':'0/0.3/0.2','x1':'0/0.5/0.1','u13':'0/0.7/0.1','u12':'0/1.0/0.2','up1':'0/1.0/0.2','up2':'0/1.0/0.2'}
LIVE={s:'0/1.0/0.2' for s in ('x1','u13','u12','up1','up2')}
out={}; rows=[]
for s in sorted(D.name.unique()):
    m=(D.name==s).values; b=met(D.BASE,m); R={'BASE':b}
    for c in cells:
        r=met(D[c],m); r['ok']=int(r['IS']>b['IS'] and r['OOS']>b['OOS'] and r['DD']<=b['DD']*1.02); R[c]=r
        rows.append(dict(sys=s,cell=c,**r))
    nok=sum(R[c]['ok'] for c in cells)
    def m1(c):
        A,B,K=map(float,c.split('/')); q=M1[(M1.sys==s)&(M1.cell=='G')&(M1.A==A)&(M1.B==B)&(M1.K==K)]
        return None if q.empty else dict(net_s=int(q.net_s.iloc[0]),IS_s=int(q.IS_s.iloc[0]),OOS_s=int(q.OOS_s.iloc[0]))
    mb=M1[(M1.sys==s)&(M1.cell=='BASE')]
    out[s]=dict(n=int(m.sum()),base=b,n_ok=nok,n_cells=len(cells),safe=(SAFE.get(s),R.get(SAFE.get(s)),m1(SAFE[s]) if s in SAFE else None),
                live=R['0/1.0/0.2'],live_m1=m1('0/1.0/0.2'),u13_07=R['0.05/0.7/0.2'] if s=='u13' else None,
                best=max(cells,key=lambda c:R[c]['net']),best_r=R[max(cells,key=lambda c:R[c]['net'])])
pd.DataFrame(rows).to_csv('tick_grid_12he.csv',index=False)
def book(assign):
    tot=np.zeros(len(D))
    for s in D.name.unique():
        m=(D.name==s).values; c=assign.get(s,'BASE'); tot[m]=D[c].values[m]
    return met(pd.Series(tot),np.ones(len(D),bool))
out['_book']={'BASE':book({}),'LIVE':book(LIVE),'REC20':book(REC20),'SAFE_u13_07':book(SAFE)}
json.dump(out,open('tick_summary.json','w'),indent=1,default=float)
for s,v in out.items():
    if s=='_book': continue
    print(s,v['n'],'base',v['base'],'| ok',v['n_ok'],'/',v['n_cells'],'| safe',v['safe'][0],v['safe'][1],'M1',v['safe'][2],'| live',v['live'],'| best',v['best'],v['best_r'])
print(out['_book'])
