
import sys, pickle; sys.path.insert(0,'/workspace/brain2-task/bts/rg')
from lib19 import *
pd.set_option('display.width',250); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',500)
TT=pd.read_csv(f'{OUTD}/19_von_nho_tong.csv'); XD=pickle.load(open(f'{OUTD}/XD.pkl','rb'))
# ---- IBS US500: DD theo gia hien tai ----
d=pd.read_csv('/workspace/brain2-task/ibs/e1_h5_m0_i2.csv'); d['t']=pd.to_datetime(d.time,format='%Y.%m.%d %H:%M:%S'); q=[]; pin=[]
for r_ in d.itertuples():
    if r_.dir=='in': q.append(r_)
    else: pin.append(q.pop(0).price)
IU2=IU.copy(); IU2['pin']=pin; Pnow=float(BASE[1][1][-1]); print('US500 now',Pnow, IU2.pin.describe().round(0).to_dict())
rows=[]
for K in (20,30,50,100,190):
    c=K/100.0; lot=max(math.floor(c/0.01+1e-9)*0.01,0.14)
    prof=(IU2.profit/IU2.vol)*(Pnow/IU2.pin)+IU2.sw
    x=pd.DataFrame({'tout':IU2.tout,'pnl':prof*lot/100.0}); dd=dly_from(x)
    rows.append(dict(K=K,lot_cent=round(lot,2),net_lichsu_gia_hien_tai=round(float(dd.sum()),2),dd_lichsu_gia_hien_tai=round(ddser2(dd.values),2),dd_pct_K=round(100*ddser2(dd.values)/K,1)))
IB=pd.DataFrame(rows); IB.to_csv(f'{OUTD}/19_ibs_us500_dd_gia_hien_tai.csv',index=False); print(IB.to_string())
# ---- lenh tay vang 0.05 ----
LOT=0.05; SWL_OZ=-0.4692
gd=GC.copy(); gd.index=pd.DatetimeIndex(gd.index)
pnl_cal=(gd.diff().fillna(0)*LOT)
man=fold(pnl_cal).reindex(bd).fillna(0)
sw=pd.Series([ (SWL_OZ*LOT*(3 if d.dayofweek==2 else 1)) for d in bd],index=bd)
man=man+sw
print('manual 6th: net',round(float(man.sum()),2),'ddngay',round(ddser2(man.values),2),'worst day',round(float(man.min()),2),'swap',round(float(sw.sum()),2),'gia dau/cuoi',gd.iloc[0],gd.iloc[-1],'max/min',gd.max(),gd.min())
rm=[]
for book in ('16he','13he'):
  for K in (30,50,100,190):
    X=XD[(book,K,'round')]; base=X.sum(axis=1).values
    row=TT[(TT.bo==book)&(TT.K==K)&(TT.lot=='round')].iloc[0]; HZ=row.HZ
    # cong tay vao tung ngay (co drift that) -> DD quan sat
    comb=base+man.values
    # MC: nhieu tay khu drift
    noise=man.values-man.values.mean(); y=base+noise
    p99,p99h=mc99(y,HZ); p99b,p99hb=mc99(base,HZ)
    # tay + r5L vang: tuong quan
    corr=float(np.corrcoef(X['r5L'].values,man.values)[0,1])
    rm.append(dict(bo=book,K=K,dd_ngay_khong_tay=round(ddser2(base),2),dd_ngay_co_tay=round(ddser2(comb),2),net_khong_tay=round(float(base.sum()),2),net_co_tay=round(float(comb.sum()),2),
      mc99_khong_tay=round(p99b,2),mc99_co_tay=round(p99,2),mc99_nua_khong_tay=round(p99hb,2),mc99_nua_co_tay=round(p99h,2),tang_mc99_nua=round(p99h-p99hb,2),
      tran_vang_cent=round(0.2*K/100,3),tay_tren_tran_pct=round(100*LOT/(0.2*K/100),0),von70_khong_tay=round(p99hb/0.7,2),von70_co_tay=round(p99h/0.7,2),tuong_quan_r5L_tay=round(corr,2)))
RM=pd.DataFrame(rm); RM.to_csv(f'{OUTD}/19_lenh_tay_vang.csv',index=False); print(RM.to_string())
# soc gia
rs=[]
for P0 in (3620,4000):
  for pct in (5,10,15,20,25):
    rs.append(dict(gia_0=P0,giam_pct=pct,lo_usd=round(LOT*P0*pct/100,2),lo_pct_von_25=round(100*LOT*P0*pct/100/25,1),lo_pct_von_30=round(100*LOT*P0*pct/100/30,1),lo_pct_von_50=round(100*LOT*P0*pct/100/50,1),lo_pct_von_100=round(100*LOT*P0*pct/100/100,1)))
RS=pd.DataFrame(rs); RS.to_csv(f'{OUTD}/19_lenh_tay_soc_gia.csv',index=False); print(RS.to_string())
print('luc nhat 1 thang gia vang trong cua so:', round(float(gd.pct_change(21).min()*100),1), 'max DD gia %', ((gd.cummax()-gd)/gd.cummax()).max()*100)
