
import sys, pickle; sys.path.insert(0,'/workspace/brain2-task/bts/rg')
from lib19 import *
pd.set_option('display.width',250); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',500)
KG=[20,25,30,40,50,60,70,100,150,190]
TT=pd.read_csv(f'{OUTD}/19_von_nho_tong.csv'); XD=pickle.load(open(f'{OUTD}/XD.pkl','rb'))
# ---- K min tung he ----
mn_g,mn_u=0.01,0.14
rows=[]
for k,name in enumerate(SYSN):
    v=VOL0[SYSP==k]; mn=mn_g if AST[k]==0 else mn_u
    rows.append(dict(he=name, lot_demo_std=DL[k], vol_nho_nhat=round(v.min(),3), K_min_lot_nho_nhat=round(mn*100/v.min(),1), K_min_lot_demo=round(mn*100/DL[k],1)))
rows.append(dict(he='ibs_us500', K_min_lot_demo=round(0.14*100/1.0,1)))
mv=(DW.vol*0.5642).min(); rows.append(dict(he='dow', vol_nho_nhat=round(mv,3), K_min_lot_nho_nhat=round(0.14*100/mv,1), K_min_lot_demo=round(0.14*100/(DW.vol*0.5642).median(),1)))
pr=GC.max(); rows.append(dict(he='ibs_vang', K_min_lot_demo=round(0.01*GC.mean(),1), K_min_lot_nho_nhat=round(0.01*GC.max(),1)))
sl=V2.sl; rows.append(dict(he='v19', K_min_lot_demo=round(sl.median(),1), K_min_lot_nho_nhat=round(sl.quantile(.9),1), vol_nho_nhat=None))
KM=pd.DataFrame(rows); KM.to_csv(f'{OUTD}/19_k_min_tung_he.csv',index=False); print(KM.to_string())
print('V19 SL USD: ', sl.describe().round(1).to_dict(), 'p90', sl.quantile(.9))
# ---- V19 chi tiet ----
rv=[]
for K in KG:
    for pol in ('round','ideal'):
        x=ex_v19(K,pol); v=V2
        ideal=np.minimum(v.vol.values*100*K/v.bal.values, 0.10*K/100.0)
        forced=(ideal<0.01-1e-9).mean() if pol=='round' else np.nan
        capd=(v.vol.values*100*K/v.bal.values>0.10*K/100.0+1e-9).mean()
        riskt=x.pnl.values*0
        lot=x.lot_c.values; risk=lot*v.sl.values; tgt=0.01*K
        d=dly_from(x); w=d[(d.index>=D0)]
        rv.append(dict(K=K,lot=pol,lot_p10=round(np.percentile(lot,10),3),lot_p50=round(np.percentile(lot,50),3),lot_p90=round(np.percentile(lot,90),3),ty_le_ep_min=round(float(forced),3) if pol=='round' else None,
           ty_le_cham_tran_maxlot=round(float(capd),3),rui_ro_usd_p50=round(float(np.percentile(risk,50)),3),rui_ro_muc_tieu_usd=round(tgt,2),rui_ro_thuc_pct_K_p50=round(100*float(np.percentile(risk,50))/K,2),rui_ro_thuc_pct_K_p90=round(100*float(np.percentile(risk,90))/K,2),
           net_lichsu_usd=round(float(d.sum()),2),dd_lichsu_usd=round(ddser2(d.values),2),net_6th_usd=round(float(w.sum()),2),dd_6th_usd=round(ddser2(w.values),2)))
RV=pd.DataFrame(rv); RV.to_csv(f'{OUTD}/19_v19_lot_nho.csv',index=False); print(RV[RV.lot=='round'].to_string())
# ---- IBS US500 / DOW / IBS vang lot nho ----
ro=[]
for K in KG:
    c=K/100.0; l_ibs=max(math.floor(c/0.01+1e-9)*0.01,0.14); 
    cd=DW.vol.values*0.5642*K/100.0; ld=np.maximum(np.floor(cd/0.01+1e-9)*0.01,0.14)
    for nm,x_r,x_i,lot_r,lot_i in (('ibs_us500',ex_us500(K,'round'),ex_us500(K,'ideal'),l_ibs,c),('dow',ex_dow(K,'round'),ex_dow(K,'ideal'),np.median(ld),np.median(cd))):
        dr=dly_from(x_r); di=dly_from(x_i); w=dr[dr.index>=D0]; wi=di[di.index>=D0]
        ro.append(dict(he=nm,K=K,lot_cent_tb_lamtron=round(float(lot_r),3),lot_cent_ly_tuong=round(float(lot_i),3),lech_lot_pct=round(100*(float(lot_r)/float(lot_i)-1),1),
          ep_lot_min_014=bool(float(lot_i)<0.14) if nm=='ibs_us500' else round(float((cd<0.14).mean()),3),
          net_lichsu=round(float(dr.sum()),2),dd_lichsu=round(ddser2(dr.values),2),dd_lichsu_pct_K=round(100*ddser2(dr.values)/K,1),dd_lichsu_ly_tuong=round(ddser2(di.values),2),net_6th=round(float(w.sum()),2),dd_6th=round(ddser2(w.values),2),so_lenh_lichsu=len(x_r)))
    g=ex_gold(K,'round'); gi=ex_gold(K,'ideal'); gf=ex_gold_full if False else None
RO=pd.DataFrame(ro); RO.to_csv(f'{OUTD}/19_ibs_dow_lot_nho.csv',index=False); print(RO.to_string())
