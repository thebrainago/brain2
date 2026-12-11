import sys, json
from run import *
CF=[]
for a in (0.3,0.5,0.7,1.0,1.5,2.0):
    for d_ in (0.1,0.2,0.3,0.5,0.75,1.0): CF.append(('trail',(1,a,d_,0,0)))
for a in (0.5,1.0):
    for l in (0.0,0.05,0.1): CF.append(('BE',(2,a,l,0,0)))
for x in (0.5,1.0,1.5,2.0,3.0): CF.append(('TP',(3,x,0,0,0)))
for a in (0.5,1.0,2.0):
    for k in (0.3,0.5,0.7): CF.append(('giveback',(4,a,k,0,0)))
for a in (0.5,1.0):
    for w in (15,60,240): CF.append(('swing',(5,a,0,0,w)))
for h in (4,12,24,48):
    for c in (0,1): CF.append(('time',(6,h,c,0,0)))
CF.append(('BE+trail',(7,0.5,0.05,1.0,0))); CF.append(('BE+trail',(7,1.0,0.1,1.5,0)))
PART=[('partial50 TP0.5+native',(0.5,(3,0.5,0,0,0),None)),('partial50 TP1+native',(0.5,(3,1.0,0,0,0),None)),
      ('partial50 TP0.5+trail1/0.2',(0.5,(3,0.5,0,0,0),(1,1.0,0.2,0,0))),('partial50 TP1+trail1.5/0.3',(0.5,(3,1.0,0,0,0),(1,1.5,0.3,0,0)))]
if __name__=='__main__':
    s=int(sys.argv[1]); out=[]
    b=evalA(build({})); sa=standalone(s,None)
    out.append(dict(he=NAMES[s],kieu='KHONG',cfg='',**b,**sa))
    for nm,c in CF:
        r=evalA(build({s:c})); out.append(dict(he=NAMES[s],kieu=nm,cfg=json.dumps(c),**r,**standalone(s,c)))
    for nm,(fr,ca,cb) in PART:
        r=evalA(build({},partial={s:(fr,ca,cb)}))
        na=pre(ca)[1]; nb=pre(cb)[1] if cb else p_net; m=p_sys==s; net=fr*na[m]+(1-fr)*nb[m]
        mfe=MFE0[m]*p_vol[m]*PV[p_ast[m]]; isn=net[p_ent[m]<S].sum(); gl=-net[net<0].sum()
        out.append(dict(he=NAMES[s],kieu=nm,cfg=json.dumps([fr,ca,cb]),**r,n=int(m.sum()),net_rieng=round(net.sum()),PF_rieng=round(net[net>0].sum()/gl,2) if gl>0 else 99,win_rieng=round((net>0).mean()*100,1),giu_dinh=round(net[mfe>0].sum()/mfe[mfe>0].sum()*100,1),IS_rieng=round(isn),OOS_rieng=round(net.sum()-isn)))
    pd.DataFrame(out).to_csv(f'out/grid_{NAMES[s]}.csv',index=False); print('done',NAMES[s],len(out))
