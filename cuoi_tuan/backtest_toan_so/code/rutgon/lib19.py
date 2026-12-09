# rg/lib19.py - bo rut gon + von nho (09/12/2026). Tai dung full.py (mo phong lop chung r5L, deals IBS/V19/DOW), khong dung MT5 tester.
import sys, io, contextlib, json, math
sys.path.insert(0,'/workspace/brain2-task/bts')
with contextlib.redirect_stdout(io.StringIO()):
    from full import *
from collections import namedtuple
OUTD='/workspace/brain2-task/bts/rg/out'; os.makedirs(OUTD,exist_ok=True)
CAPREF=11283.0
GOLD=[0,1,2,3,4,5,6]; US=[7,8,9,10,11]
DROP13={0,1}           # g2, x1 (index trong SYSN); IBS vang bo o tang extras
BASE=R.BASE
NPOS=len(BASE[6]); VOL0=BASE[7].copy(); NET0=BASE[9].copy(); SYSP=BASE[10]; ASTP=BASE[11]
def build_args(keep, vol_new):
    sel=np.where(np.isin(SYSP, list(keep)))[0]
    A=list(BASE)
    for j in range(6,15): A[j]=np.ascontiguousarray(BASE[j][sel])
    vn=np.ascontiguousarray(vol_new[sel].astype(np.float64)); A[7]=vn; A[9]=np.ascontiguousarray(NET0[sel]*vn/VOL0[sel])
    ep=A[14]; first=np.full(A[16],-1,np.int64)
    for i in range(len(ep)-1,-1,-1): first[ep[i]]=i
    A[15]=first
    return A, sel
def run_r5l(keep, vol_new, capscale):
    A,sel=build_args(keep, vol_new)
    r=B.F.sim(B.F.pvec(**kw(capscale)),*A)
    return r, sel
def vol_ideal(scale): return VOL0*scale
def vol_cent(K, policy='round'):
    c=VOL0*K/100.0                    # lot cent ly tuong
    if policy=='ideal': return c/100.0
    lot=np.floor(c/0.01+1e-9)*0.01; mn=np.where(ASTP==0,0.01,0.14); lot=np.maximum(lot,mn); return lot/100.0
def ADJsum(keep, vol_new):
    out=None
    for k,name in enumerate(SYSN):
        if k not in keep: continue
        m=SYSP==k; s=vol_new[m].sum()/VOL0[m].sum()
        x=ADJ[name]*s; out=x if out is None else out.add(x,fill_value=0)
    return out
def r5l_daily(r, keep, vol_new):
    d=fold(dser(r)).reindex(bd).fillna(0)
    a=ADJsum(keep,vol_new); d=d+fold(a).reindex(bd).fillna(0)
    return d
def PFof(x):
    x=np.asarray(x,float); g=x[x>0].sum(); l=-x[x<0].sum(); return float(g/l) if l>0 else float('inf')
def ddser2(x): e=np.cumsum(x); return float((np.maximum.accumulate(np.maximum(e,0))-e).max())
def mc99(x, hz=1.0, seed=7, NP_=20000, H_=252, BL_=5):
    x=np.asarray(x,float); n=len(x); rng=np.random.default_rng(seed); nb=H_//BL_+1
    st=rng.integers(0,n-BL_,(NP_,nb)); ix=(st[:,:,None]+np.arange(BL_)).reshape(NP_,-1)[:,:H_]
    out=[]
    for xx in (x, x-0.5*x.mean()):
        e=np.cumsum(xx[ix],1); dd=(np.maximum.accumulate(np.maximum(e,0),1)-e).max(1); out.append(float(np.percentile(dd,99)*hz))
    return out   # [99% full edge, 99% half edge]
# ---------- extras ----------
def gold_daily_close():
    cl=BASE[1][0]; s=pd.Series(cl,index=idx); d=s.groupby(idx.normalize()).last(); return d
GC=gold_daily_close()
try:
    _g=pd.read_parquet('/workspace/brain2-task/gold/d1_XAUUSDm.parquet'); GP=_g
except Exception as e: GP=None
def raw_v19():
    d=pd.read_csv('/workspace/brain2-task/pl/deals_new/v19g_r10_d1_deals.csv'); d['t']=pd.to_datetime(d.time,format='%Y.%m.%d %H:%M:%S'); q=[]; out=[]
    for r_ in d.itertuples():
        if r_.dir=='in': q.append(r_)
        else:
            p=q.pop(0); out.append(dict(tin=p.t,tout=r_.t,dir=1 if p.type=='buy' else -1,vol=p.vol,profit=r_.profit,bal=p.bal))
    o=pd.DataFrame(out); o['nn']=[nightsN(a,b,2) for a,b in zip(o.tin,o.tout)]; o['sl']=0.01*o.bal/(o.vol*100); return o
V2=raw_v19()
def ex_us500(K,mode):
    if mode=='raw': f=K/10000.0; x=IU[['tout']].copy(); x['pnl']=IU.pnl*f; x['lot_c']=K/100.0; return x
    c=K/100.0; lot=c if mode=='ideal' else max(math.floor(c/0.01+1e-9)*0.01,0.14)
    x=IU[['tout']].copy(); x['pnl']=IU.pnl*lot/100.0; x['lot_c']=lot; return x
def ex_dow(K,mode):
    x=DW[['tout']].copy()
    if mode=='raw': x['pnl']=DW.net*0.5642*K/10000.0; x['lot_c']=DW.vol*0.5642*K/100.0; return x
    c=DW.vol.values*0.5642*K/100.0; lot=c if mode=='ideal' else np.maximum(np.floor(c/0.01+1e-9)*0.01,0.14)
    x['pnl']=(DW.net.values/DW.vol.values)*lot/100.0; x['lot_c']=lot; return x
def ex_v19(K,mode):
    v=V2; x=v[['tout']].copy()
    if mode=='raw':
        sw=np.where(v.dir==1,-46.92*v.vol*v.nn,0.0); x['pnl']=(v.profit+sw)*K/10000.0; x['lot_c']=v.vol*100*K/10000.0; return x
    ideal=np.minimum(v.vol.values*100*K/v.bal.values, 0.10*K/100.0)
    lot=ideal if mode=='ideal' else np.maximum(np.floor(ideal/0.01+1e-9)*0.01,0.01)
    swp=np.where(v.dir==1,-46.92*(lot/100.0)*v.nn,0.0)
    x['pnl']=v.profit.values/v.vol.values*(lot/100.0)+swp; x['lot_c']=lot; x['risk_usd']=lot*v.sl.values; x['sl']=v.sl.values; return x
def ex_gold(K,mode):
    s=IG.copy()
    if mode=='raw': return s*K/10000.0
    P_=GC.reindex(s.index.normalize()).ffill().values
    if GP is not None and np.isnan(P_).any():
        pass
    c=K/np.where(np.isnan(P_),np.nanmean(P_),P_)
    lot=c if mode=='ideal' else np.maximum(np.floor(c/0.01+1e-9)*0.01,0.01)
    return s*K/10000.0*(lot/c)
def dly_from(x): return fold(x.groupby(x.tout.dt.normalize()).pnl.sum())
def gold_eps(s):
    # xap xi: episodes = chuoi ngay lien tiep co bien dong khac 0
    s=s[s!=0]; eps=[]; cur=0.0; prev=None
    for d,v in s.items():
        if prev is not None and (d-prev).days>4: eps.append(cur); cur=0.0
        cur+=v; prev=d
    if prev is not None: eps.append(cur)
    return np.array(eps)

def M2(r):
    ec,ew=r[0],r[1]; pk=np.maximum.accumulate(np.maximum(ec,0)); dd=float((pk-ew).max())
    tp=r[6]; tp=tp[tp!=0]; g=tp[tp>0].sum(); l=-tp[tp<0].sum()
    return dict(net=float(ec[-1]), pf=round(float(g/l),2) if l>0 else 99.0, dd_eq=dd, lot_vang_max=float(r[4][:,0].max()), lot_spx_max=float(r[4][:,1].max()))
