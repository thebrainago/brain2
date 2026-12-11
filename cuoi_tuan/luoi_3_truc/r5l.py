import sys; sys.path.insert(0,'.')
from core import *
import trail_sim as F
from run_lib import load, metrics
from mg2 import manage2
NAMES=['g2','x1','xs2','xs4','xs6','xs7','xs10','u13','u12','u2','up1','up2']
BASEKW=dict(cap_g=0.20,cap_u=6,bk_mode=1,tr_start=1.5,tr_dist=1.0,pool_frac=0.0)
idx,A,S=load(); T=len(idx)
tmin,cl,lo,hi,av,atr,p_dir,p_vol,p_pin,p_net,p_sys,p_ast,p_ent,p_ex,p_ep,ep_first,NE=A
op=np.hstack([cl[:,:1],cl[:,:-1]]); day=(tmin//1440).astype(np.int64)
SPR=np.array([0.25,0.6]); PV=np.array([100.0,1.0]); SWB=np.array([46.92,1.578]); NP=len(p_dir)
atr_e=atr[p_ast,p_ent]; tin_dt=idx.values[np.clip(p_ent,0,T-1)]
def mg(sys_,a,b,k,s,slip=0.2):
    ids=np.where(p_sys==sys_)[0].astype(np.int64)
    return manage2(ids,a,b,k,s,1.0,slip,hi,lo,op,av,atr_e,p_ent,p_ex,p_dir,p_vol,p_pin,p_net,p_ast,day,SPR,PV,SWB)
MFE0=manage2(np.arange(NP,dtype=np.int64),0,1e9,0,0,1.0,0.2,hi,lo,op,av,atr_e,p_ent,p_ex,p_dir,p_vol,p_pin,p_net,p_ast,day,SPR,PV,SWB)[2]
MFE_USD=MFE0*p_vol*PV[p_ast]
_c={}
def mgc(sys_,cfg,slip=0.2):
    k=(sys_,cfg,slip)
    if k not in _c: _c[k]=mg(sys_,*cfg,slip=slip)
    return _c[k]
def build(assign):
    ex=p_ex.copy(); net=p_net.copy()
    for s,cfg in assign.items():
        if cfg is None: continue
        e,n,_,h=mgc(s,cfg); m=p_sys==s; ex[m]=e[m]; net[m]=n[m]
    return (tmin,cl,lo,hi,av,atr,p_dir,p_vol,p_pin.copy(),net,p_sys,p_ast,p_ent,ex,p_ep,ep_first,NE)
def evalA(B,kw=BASEKW):
    r=F.sim(F.pvec(**kw),*B); a=metrics(r,idx,0,T); i=metrics(r,idx,0,S); o=metrics(r,idx,S,T); tp=r[6]
    return dict(net=round(a['net']),DD=round(a['dd']),PF=round(a['pf'],2),win=round(float((tp>0).mean()*100),1),IS=round(i['net']),OOS=round(o['net']),IS_DD=round(i['dd']),OOS_DD=round(o['dd']))
def stand_sys(s,cfg):
    m=p_sys==s; net=p_net[m] if cfg is None else mgc(s,cfg)[1][m]; mf=MFE_USD[m]; big=mf>0; ent=p_ent[m]
    gl=-net[net<0].sum(); isn=net[ent<S].sum()
    return dict(n_s=int(m.sum()),net_s=round(float(net.sum())),PF_s=round(float(net[net>0].sum()/gl),2) if gl>0 else 99.0,win_s=round(float((net>0).mean()*100),1),kept=round(float(net[big].sum()/mf[big].sum()*100),1),IS_s=round(float(isn)),OOS_s=round(float(net.sum()-isn)))
if __name__=='__main__':
    s=int(sys.argv[1]); rows=[]
    b=evalA(build({})); rows.append(dict(sys=NAMES[s],cell='BASE',**b,**stand_sys(s,None)))
    for c in cells(GRID_ATR):
        ia,ib,ik,isx,a,bb,k,st=c; cfg=(a,bb,k,st)
        r=evalA(build({s:cfg})); r.update(ia=ia,ib=ib,ik=ik,isx=isx,A=a,B=bb,K=k,S=st,hits=int(mgc(s,cfg)[3].sum()))
        r.update(stand_sys(s,cfg)); r['d_net']=r['net']-b['net']; r['d_IS']=r['IS']-b['IS']; r['d_OOS']=r['OOS']-b['OOS']; r['d_DD']=r['DD']-b['DD']
        r['ok']=int(r['d_IS']>0 and r['d_OOS']>0 and r['DD']<=b['DD']*1.02); rows.append(dict(sys=NAMES[s],cell='G',**r))
    df=pd.DataFrame(rows); g=df[df.cell=='G'].copy(); g['stab']=stab(g); df=pd.concat([df[df.cell=='BASE'],g])
    df.to_csv(f'r5l_{NAMES[s]}.csv',index=False); print('done',NAMES[s],len(df),flush=True)
