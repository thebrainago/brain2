
import sys; sys.path.insert(0,'/workspace/brain2-task/bts/rg')
from lib19 import *
ALL=set(range(12)); K13=ALL-DROP13
KG=[20,25,30,40,50,60,70,100,150,190]
GPc=GP.c.copy(); GPc.index=pd.DatetimeIndex(GPc.index)
def ex_gold_full(K,mode):
    s=IG.copy(); 
    if mode=='raw': return s*K/10000.0
    P_=GPc.reindex(s.index.normalize()).ffill().values; c=K/P_
    lot=c if mode=='ideal' else np.maximum(np.floor(c/0.01+1e-9)*0.01,0.01)
    return s*K/10000.0*(lot/c)
def sub_daily(series, full=False):
    return series
def groups_for(K, policy, keep):
    vn=vol_cent(K,policy); cs=K/10000.0; G={}
    rT,_=run_r5l(keep,vn,cs); G['r5L_tong']=(rT,keep,vn)
    kg=keep&set(GOLD); ku=keep&set(US)
    if kg: G['r5L_vang']=(run_r5l(kg,vn,cs)[0],kg,vn)
    if ku: G['r5L_us500']=(run_r5l(ku,vn,cs)[0],ku,vn)
    return G
def grp_metrics(name, x, hz, nl=None, extra=None):
    x=np.asarray(x,float); p99,p99h=mc99(x,hz)
    d=dict(nhom=name, net_6th=round(float(x.sum()),2), dd_ngay=round(ddser2(x),2), dd_phien_uoc=round(ddser2(x)*hz,2), ngay_lo_nhat=round(float(x.min()),2),
           mc_dd99=round(p99,2), mc_dd99_nua=round(p99h,2), pf_ngay=round(PFof(x),2))
    if extra: d.update(extra)
    return d
def full_hist_dd(K,policy):
    out={}
    x=dly_from(ex_us500(K,policy)); out['ibs_us500']=(ddser2(x.values), float(x.sum()), len(x.index.min().strftime('%Y')) and x.index.min().year)
    x=dly_from(ex_dow(K,policy)); out['dow']=(ddser2(x.values), float(x.sum()), x.index.min().year)
    x=dly_from(ex_v19(K,policy)); out['v19']=(ddser2(x.values), float(x.sum()), x.index.min().year)
    g=fold(ex_gold_full(K,policy)); out['ibs_vang']=(ddser2(g.values), float(g.sum()), g.index.min().year)
    return out
rows_tot=[]; rows_grp=[]; rows_hist=[]; XD={}
for K in KG:
  for policy in ('round','ideal'):
    for book,keep,withg in (('16he',ALL,True),('13he',K13,False)):
        G=groups_for(K,policy,keep)
        rT,kT,vn=G['r5L_tong']; m=M2(rT); rd=r5l_daily(rT,kT,vn); ddd=ddser2(rd.values); HZ=m['dd_eq']/ddd
        ex={'ibs_us500':dly_from(ex_us500(K,policy)).reindex(bd).fillna(0),'v19':dly_from(ex_v19(K,policy)).reindex(bd).fillna(0),'dow':dly_from(ex_dow(K,policy)).reindex(bd).fillna(0)}
        if withg: ex['ibs_vang']=fold(ex_gold_full(K,policy)).reindex(bd).fillna(0)
        X=pd.DataFrame({'r5L':rd,**ex}); x=X.sum(axis=1).values; XD[(book,K,policy)]=X
        tp=rT[6]; tp=tp[tp!=0]
        p99,p99h=mc99(x,HZ)
        row=dict(bo=book,K=K,lot=policy,net_6th=round(float(x.sum()),2),pf_ngay=round(PFof(x),2),dd_ngay=round(ddser2(x),2),dd_phien_uoc=round(ddser2(x)*HZ,2),
                 mc_dd99=round(p99,2),mc_dd99_nua_loi_the=round(p99h,2),HZ=round(HZ,3),r5L_net=round(float(rd.sum()),2),r5L_pf=m['pf'],r5L_dd_phien=round(m['dd_eq'],2),
                 lot_vang_max_cent=round(m['lot_vang_max']*100,3),lot_us500_max_cent=round(m['lot_spx_max']*100,2),tran_vang_cent=round(0.2*K/100,3),tran_us500_cent=round(6*K/100,2))
        for xx in (30,50,70):
            row[f'von_dd{xx}_nua']=round(p99h/(xx/100),2); row[f'von_dd{xx}_day']=round(p99/(xx/100),2)
        rows_tot.append(row)
        # nhom
        names={'r5L_tong':rd}
        for gname,(rg,kg_,vg) in G.items():
            if gname=='r5L_tong': continue
            dg=r5l_daily(rg,kg_,vg); mg_=M2(rg); hz=mg_['dd_eq']/ddser2(dg.values)
            rows_grp.append(dict(bo=book,K=K,lot=policy,**grp_metrics(gname,dg.values,hz,extra=dict(pf_lenh=mg_['pf'],dd_phien_quansat=mg_['dd_eq'],hz=round(hz,3)))))
        rows_grp.append(dict(bo=book,K=K,lot=policy,**grp_metrics('r5L_tong',rd.values,HZ,extra=dict(pf_lenh=m['pf'],dd_phien_quansat=m['dd_eq'],hz=round(HZ,3)))))
        for en,es in ex.items(): rows_grp.append(dict(bo=book,K=K,lot=policy,**grp_metrics(en,es.values,1.0)))
        rows_grp.append(dict(bo=book,K=K,lot=policy,**grp_metrics('TONG',x,HZ,extra=dict(hz=round(HZ,3)))))
    if True:
        h=full_hist_dd(K,policy)
        for g,(dd,net,y0) in h.items(): rows_hist.append(dict(K=K,lot=policy,nhom=g,dd_lichsu=round(dd,2),net_lichsu=round(net,2),tu_nam=y0))
TT=pd.DataFrame(rows_tot); TG=pd.DataFrame(rows_grp); TH=pd.DataFrame(rows_hist)
TT.to_csv(f'{OUTD}/19_von_nho_tong.csv',index=False); TG.to_csv(f'{OUTD}/19_von_nho_nhom.csv',index=False); TH.to_csv(f'{OUTD}/19_von_nho_lichsu_dd.csv',index=False)
import pickle; pickle.dump(XD,open(f'{OUTD}/XD.pkl','wb'))
pd.set_option('display.width',250); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',500)
print(TT[TT.lot=='round'][['bo','K','net_6th','pf_ngay','dd_ngay','dd_phien_uoc','mc_dd99','mc_dd99_nua_loi_the','von_dd70_nua','von_dd50_nua','von_dd30_nua','von_dd70_day']].to_string())
print(TT[TT.lot=='ideal'][['bo','K','net_6th','dd_phien_uoc','mc_dd99','mc_dd99_nua_loi_the']].to_string())
