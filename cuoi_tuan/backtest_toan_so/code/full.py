# bts/full.py - so toan bo m=2 (06/12/2026)
import sys, json, pickle, numpy as np, pandas as pd
from book import *
from swap_ex import adj_daily
OUT='/workspace/brain2-task/bts/out'; os.makedirs(OUT,exist_ok=True)
D0,D1='2026-06-01','2026-11-25'
res={}
# ---------- 1. sim lop chung r5L ----------
AX=list(R.BASE); AS=A_with('net', slip=True)
SPC=P.spr_cr.values
def A_spr():
    A=list(R.BASE); A[9]=R.BASE[9]+SPC; return A
mu2=np.full(len(SYSN),2.0)
runs={'m2_0.40/12':simA(AX,2,mu2), 'm2_0.50/14':simA(AX,2,mu2,cap_g=0.50,cap_u=14), 'm2_khong_tran':simA(AX,2,mu2,cap_g=0,cap_u=0),
      'm2_truot':simA(AS,2,mu2), 'm2_spreadEx':simA(A_spr(),2,mu2), 'm1_0.20/6':simA(AX,1,np.ones(len(SYSN)))}
ADJ=adj_daily(); adj1=pd.concat([ADJ[k] for k in SYSN],axis=1).fillna(0).sum(1).sort_index()
def dser(r): return daily(r[0])
rows=[]
for k,r in runs.items():
    m=R.metrics(r,0,len(R.idx)); i=R.metrics(r,0,R.SPLIT); o=R.metrics(r,R.SPLIT,len(R.idx))
    mm=1 if k.startswith('m1') else 2
    sw=float(adj1.sum())*mm
    rows.append(dict(cau_hinh=k,net_xm=m['net'],dieu_chinh_swap_ex=round(sw),net_ex=round(m['net']+sw),dd_eq=m['dd_eq'],pf=m['pf'],
       is_net=i['net'],oos_net=o['net'],is_dd=i['dd_eq'],oos_dd=o['dd_eq'],lot_vang_max=m['lot_vang_max'],lot_us_max=m['lot_spx_max'],
       vi_the_max=int(r[7][5]),bo=int(r[7][1]),dong_som=int(r[7][4]),ky_quy_dinh=m['ky_quy_dinh']))
T1=pd.DataFrame(rows); T1.to_csv(f'{OUT}/r5L_lop_chung.csv',index=False); print(T1.to_string(index=False))
# ---------- 2. thanh phan ngoai lop ----------
def deals_tr(f):
    d=pd.read_csv(f); d['t']=pd.to_datetime(d.time,format='%Y.%m.%d %H:%M:%S'); q=[]; out=[]
    for r in d.itertuples():
        if r.dir=='in': q.append(r)
        else:
            p=q.pop(0); out.append(dict(tin=p.t,tout=r.t,dir=1 if p.type=='buy' else -1,vol=p.vol,profit=r.profit,swap_old=r.swap))
    return pd.DataFrame(out)
def nightsN(tin,tout,tri):
    n=0
    for d in pd.date_range(tin.normalize(), tout.normalize()-pd.Timedelta(days=1)):
        if d.dayofweek<5: n+=3 if d.dayofweek==tri else 1
    return n
# IBS US500: deals danh nghia 10.000 -> demo InpLotCoDinh=1.0 lot; swap Exness -1.578/lot/dem, T6 x3
IU=deals_tr('/workspace/brain2-task/ibs/e1_h5_m0_i2.csv'); IU['lot']=1.0
IU['sw']=[-1.578*nightsN(a,b,4) for a,b in zip(IU.tin,IU.tout)]; IU['pnl']=IU.profit/IU.vol*IU.lot+IU.sw
# V19: deals Exness (rui ro 1%, max 0.10); swap mua -46.92/lot/dem, T4 x3
VV=deals_tr('/workspace/brain2-task/pl/deals_new/v19g_r10_d1_deals.csv')
VV['sw']=[(-46.92*v*nightsN(a,b,2) if d==1 else 0.0) for a,b,v,d in zip(VV.tin,VV.tout,VV.vol,VV.dir)]; VV['pnl']=VV.profit+VV.sw
# IBS vang: chuoi equity Exness (danh nghia 10.000 = InpDanhNghia demo), swap -46.11 (~-46.92)
t,dl=pickle.load(open('/workspace/brain2-task/gold/eq_XAUUSDm.pkl','rb')); IG=pd.Series(dl[(-46.11,0.25,3,1,50,1)],index=pd.DatetimeIndex(t)).diff().fillna(0)
# DOW (tuy chon): danh nghia 10.000 -> de xuat 5642
DW=pd.read_csv('/workspace/brain2-task/dow_retest/trades_mon24.csv',parse_dates=['entry','exit']); DW['tin']=DW.entry.dt.tz_localize(None); DW['tout']=DW.exit.dt.tz_localize(None); DW['pnl']=DW.net*0.5642
def fold(x):
    x=x.copy(); i=x.index; sh=np.where(i.dayofweek==5,2,np.where(i.dayofweek==6,1,0)); x.index=i+pd.to_timedelta(sh,unit='D'); return x.groupby(level=0).sum()
def dly(tr,col='pnl'): return fold(tr.groupby(tr.tout.dt.normalize())[col].sum())
bd=pd.bdate_range(D0,D1)
book=fold(dser(runs['m2_0.40/12'])).reindex(bd).fillna(0)+ fold(adj1*2).reindex(bd).fillna(0)
C=pd.DataFrame({'r5L_12he':book,'ibs_us500':dly(IU).reindex(bd).fillna(0),'ibs_vang':fold(IG).reindex(bd).fillna(0),'v19':dly(VV).reindex(bd).fillna(0),'dow_tuychon':dly(DW).reindex(bd).fillna(0)})
C.to_csv(f'{OUT}/pnl_ngay_m2.csv')
corr=C.corr().round(2); corr.to_csv(f'{OUT}/tuong_quan.csv'); print(corr)
# tuong quan tung he r5L (PnL ngay theo ngay dong)
PS=P.copy(); PS['d']=PS.tout.dt.normalize(); per=PS.pivot_table(index='d',columns='sys',values='net',aggfunc='sum').reindex(bd).fillna(0); per.columns=[SYSN[c] for c in per.columns]
pc=per.corr(); pv=pc.values.copy(); np.fill_diagonal(pv,np.nan); pc=pd.DataFrame(pv,index=pc.index,columns=pc.columns); res['tq_tb_12he']=round(float(np.nanmean(pv)),3)
s=pc.stack().sort_values(ascending=False); res['tq_cap_cao']=[(a,b,round(v,2)) for (a,b),v in s.iloc[:6:2].items()]
# ---------- 3. danh muc, DD, MC ----------
ew=pd.Series(runs['m2_0.40/12'][1],index=idx); ec=pd.Series(runs['m2_0.40/12'][0],index=idx)
dd_intraday=float((np.maximum.accumulate(np.maximum(ec.values,0))-ew.values).max())
def ddser(x): e=x.cumsum(); return float((np.maximum.accumulate(np.maximum(e,0))-e).max())
dd_book_daily=ddser(book.values); HZ=dd_intraday/dd_book_daily
sets={'so_15he(khong DOW)':['r5L_12he','ibs_us500','ibs_vang','v19'],'so_15he+DOW':['r5L_12he','ibs_us500','ibs_vang','v19','dow_tuychon'],'chi_r5L':['r5L_12he'],'r5L+2IBS(14he)':['r5L_12he','ibs_us500','ibs_vang']}
rng=np.random.default_rng(7); NP=20000; H=252; BL=5
def mc(x):
    x=np.asarray(x); n=len(x); nb=H//BL+1; st=rng.integers(0,n-BL,(NP,nb)); ix=(st[:,:,None]+np.arange(BL)).reshape(NP,-1)[:,:H]
    e=np.cumsum(x[ix],1); dd=(np.maximum.accumulate(np.maximum(e,0),1)-e).max(1); return np.percentile(dd,[50,95,99]), e[:,-1]
rows=[]
for nm,cols in sets.items():
    x=C[cols].sum(1).values; dd_d=ddser(x); (p50,p95,p99),fin=mc(x); ed=None
    for half in (0.5,0.0):
        pass
    xh=x-0.5*x.mean(); (_,_,p99h),_=mc(xh); x0=x-x.mean(); (_,_,p99z),_=mc(x0)
    rows.append(dict(bo=nm,net_6th=round(x.sum()),dd_ngay=round(dd_d),dd_trong_phien_uoc=round(dd_d*HZ),mc_dd95=round(p95*HZ),mc_dd99=round(p99*HZ),mc_dd99_nua_loi_the=round(p99h*HZ),mc_dd99_het_loi_the=round(p99z*HZ),
       pct_von_11283_dd99=round(100*p99*HZ/11283,1),sharpe_ngay=round(x.mean()/x.std(),3)))
T3=pd.DataFrame(rows); T3.to_csv(f'{OUT}/danh_muc_mc.csv',index=False); print(T3.to_string(index=False)); res['HZ']=round(HZ,3); res['dd_intraday_r5L']=round(dd_intraday)
# ---------- 4. dong thoi ----------
iv=[]
for r in P.itertuples(): iv.append((r.tin,r.tout,SYSN[r.sys],r.vol*2))
for r in IU[IU.tout>=D0].itertuples(): iv.append((r.tin,r.tout,'ibs_us500',1.0))
for r in VV[VV.tout>=D0].itertuples(): iv.append((r.tin,r.tout,'v19',r.vol))
gd=IG[D0:D1]; gd=gd[gd!=0]
for d in gd.index: iv.append((d-pd.Timedelta(days=1),d+pd.Timedelta(hours=23),'ibs_vang',0.02))
for r in DW[DW.tout>=D0].itertuples(): iv.append((r.tin,r.tout,'dow',0.76))
ev=[]
for a,b,s,v in iv:
    if b<pd.Timestamp(D0) or a>pd.Timestamp(D1)+pd.Timedelta(days=1): continue
    ev.append((a,1,s)); ev.append((b,-1,s))
ev.sort(key=lambda z:(z[0],z[1]))
from collections import Counter
def sweep(excl):
    cnt=Counter(); npos=0; best=(0,None,None); bestp=(0,None); 
    for t_,k,s in ev:
        if s in excl: continue
        cnt[s]+=k; npos+=k
        if cnt[s]==0: del cnt[s]
        if len(cnt)>best[0]: best=(len(cnt),t_,sorted(cnt))
        if npos>bestp[0]: bestp=(npos,t_)
    return best,bestp
b1,p1=sweep({'dow'}); b2,p2=sweep(set())
res['dong_thoi_max_he']=dict(khong_dow=[b1[0],str(b1[1]),b1[2]],co_dow=[b2[0],str(b2[1]),b2[2]]); res['dong_thoi_max_vi_the']=dict(khong_dow=[p1[0],str(p1[1])],co_dow=[p2[0],str(p2[1])])
# phan bo so he dong thoi theo phut (r5L tu sim tho)
grid=pd.date_range(D0,D1+' 23:59',freq='15min'); M=np.zeros((len(grid),),int); Ms={}
for s in set(z[2] for z in iv):
    arr=np.zeros(len(grid),bool)
    for a,b,ss,v in iv:
        if ss!=s: continue
        i0=np.searchsorted(grid.values,np.datetime64(a)); i1=np.searchsorted(grid.values,np.datetime64(b))
        arr[i0:i1]=True
    Ms[s]=arr
K=[s for s in Ms if s!='dow']; tot=np.sum([Ms[s] for s in K],0)
res['phan_bo_so_he_mo_15p']={int(k):round(float(v),4) for k,v in pd.Series(tot).value_counts(normalize=True).sort_index().items()}
res['ty_le_thoi_gian_co_lenh']={s:round(float(Ms[s].mean()),3) for s in sorted(Ms)}
# lot dong thoi theo tai san sau lop chung (m=2)
L=runs['m2_0.40/12'][4]; res['lot_r5L_max']=dict(vang=round(float(L[:,0].max()),2),us500=round(float(L[:,1].max()),2),vang_p99=round(float(np.percentile(L[:,0],99)),2),us500_p99=round(float(np.percentile(L[:,1],99)),2))
L5=runs['m2_0.50/14'][4]; res['lot_r5L_max_0.50/14']=dict(vang=round(float(L5[:,0].max()),2),us500=round(float(L5[:,1].max()),2))
res['phut_cham_tran']=dict(vang_ge_0_40=int((L[:,0]>=0.40-1e-9).sum()),us_ge_12=int((L[:,1]>=12-1e-9).sum()),vang_gt_0_40_khong_tran=int((runs['m2_khong_tran'][4][:,0]>0.40+1e-9).sum()),us_gt_12_khong_tran=int((runs['m2_khong_tran'][4][:,1]>12+1e-9).sum()))
json.dump(res,open(f'{OUT}/tom_tat.json','w'),ensure_ascii=False,indent=1,default=str); print(json.dumps(res,ensure_ascii=False,indent=1,default=str))
