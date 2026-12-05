# bang lot cent 100/200/500 USD x 3 che do (k=0,5/1/2) + demo; DD do bang sim lop chung voi lot da lam tron
import numpy as np, pandas as pd
from full import *   # chay lai full (nhanh) de co C, IU, VV, IG, adj1, mc, ddser, HZ
rows=[]
def r5L_daily(mult, me):
    r=simA(AX,me,mult); return fold(dser(r)).reindex(bd).fillna(0)+ fold(pd.concat([ADJ[k]*mult[i] for i,k in enumerate(SYSN)],axis=1).fillna(0).sum(axis=1)).reindex(bd).fillna(0), r
for Cap in (100,200,500):
    for nm,k in (('An toàn',0.5),('Trung bình',1.0),('Rủi ro',2.0)):
        me=k; raw=DL*k*Cap/100.0; lot=np.floor(raw/0.01+1e-9)*0.01; mn=np.where(AST==0,0.01,0.14); hit=lot<mn-1e-9; lot=np.where(hit,mn,lot)
        mult=lot/(DL*Cap/100.0)       # lot cent = lot sim * me (lot cent so tren von C, quy ve 10.000 USD-ref: cung so)
        x,r=r5L_daily(mult, me)
        sc=Cap/10000.0*100   # USC->USD: PnL ref 10.000 USD voi lot sim; lot cent tren von C USD = cung ty le -> nhan Cap/10000
        ibu=(IU.profit*k+IU.sw*k*IU.vol*0+IU.sw*0)   # placeholder
        IUk=IU.copy(); IUk['pnl']=IUk.profit*k+ np.array([-1.578*nightsN(a,b,4) for a,b in zip(IUk.tin,IUk.tout)])*IUk.vol*k
        V=dly(VV)*(0.5*k); G_=fold(IG)*k; U=dly(IUk)
        tot=(x+U.reindex(bd).fillna(0)+G_.reindex(bd).fillna(0)+V.reindex(bd).fillna(0))*Cap/10000.0
        (p50,p95,p99),_=mc(tot.values); xh=tot.values-0.5*tot.values.mean(); (_,_,p99h),_=mc(xh)
        rows.append(dict(von_usd=Cap,che_do=nm,k=k,net_6th_usd=round(tot.sum(),1),dd_ngay_usd=round(ddser(tot.values),1),mc_dd99_usd=round(p99*HZ,1),mc_dd99_pct=round(100*p99*HZ/Cap,1),
             mc_dd99_nua_loi_the_pct=round(100*p99h*HZ/Cap,1),so_he_cham_min=int(hit.sum()),he_cham_min=','.join(s for s,h in zip(SYSN,hit) if h),
             ibs_InpDanhNghia=round(Cap*k),v19_InpRiskPct=round(0.5*k,2),**{f'lot_{s}':round(v,2) for s,v in zip(SYSN,lot)},tran_vang=round(0.20*k*Cap/100,2),tran_us500=round(6*k*Cap/100,2)))
T=pd.DataFrame(rows); T.to_csv(f'{OUT}/bang_lot_cent.csv',index=False); pd.set_option('display.width',300); print(T.to_string(index=False))
