
import sys; sys.path.insert(0,'/workspace/brain2-task/bts/rg')
from lib19 import *
ALL=set(range(12)); K13=ALL-DROP13
win=lambda s: s[(s.index>=pd.Timestamp(D0))&(s.index<=pd.Timestamp(D1)+pd.Timedelta(days=1))]
def trades_extras(K, mode, with_gold):
    out={}
    for nm,f in (('ibs_us500',ex_us500),('v19',ex_v19),('dow',ex_dow)):
        x=f(K,mode); x=x[(x.tout>=D0)&(x.tout<=pd.Timestamp(D1)+pd.Timedelta(days=1))]; out[nm]=x.pnl.values
    if with_gold: out['ibs_vang']=gold_eps(ex_gold(K,mode)[D0:D1]) 
    return out
def build(label, keep, vol_new, capscale, extras_K, mode, with_gold, with_dow=True):
    r,sel=run_r5l(keep, vol_new, capscale)
    m=R.metrics(r,0,len(idx)); mi=R.metrics(r,0,R.SPLIT); mo=R.metrics(r,R.SPLIT,len(idx))
    rd=r5l_daily(r,keep,vol_new)
    tp=r[6]; tp=tp[tp!=0]
    adjtot=float(ADJsum(keep,vol_new).sum())
    ddeq=float(m['dd_eq']); ddd=ddser2(rd.values); HZ=ddeq/ddd
    cols={'r5L':rd}
    Ke=extras_K
    cols['ibs_us500']=dly_from(ex_us500(Ke,mode)).reindex(bd).fillna(0)
    cols['v19']=dly_from(ex_v19(Ke,mode)).reindex(bd).fillna(0)
    if with_dow: cols['dow']=dly_from(ex_dow(Ke,mode)).reindex(bd).fillna(0)
    if with_gold: cols['ibs_vang']=fold(ex_gold(Ke,mode)).reindex(bd).fillna(0)
    X=pd.DataFrame(cols); x=X.sum(1).values
    tr=trades_extras(Ke,mode,with_gold)
    if not with_dow: tr.pop('dow',None)
    alltr=np.concatenate([tp]+list(tr.values()))
    p99,p99h=mc99(x,HZ)
    row=dict(cau_hinh=label, so_he=len(keep)+ (3 if with_dow else 2)+(1 if with_gold else 0)-0, 
      net_6th=round(float(x.sum())), pf_lenh=round(PFof(alltr),2), so_lenh=int(len(alltr)), pf_ngay=round(PFof(x),2),
      dd_ngay=round(ddser2(x)), dd_trong_phien_uoc=round(ddser2(x)*HZ), ngay_lo_nhat=round(float(x.min())),
      mc_dd99=round(p99), mc_dd99_pct=round(100*p99/CAPREF,1), mc_dd99_nua_loi_the=round(p99h), mc_dd99_nua_loi_the_pct=round(100*p99h/CAPREF,1),
      r5L_net_ex=round(float(rd.sum())), r5L_net_xm=m['net'], r5L_pf=m['pf'], r5L_dd_phien=m['dd_eq'], r5L_dd_ngay=round(ddd), r5L_so_lenh=int(len(tp)),
      r5L_is_net=mi['net'], r5L_oos_net=mo['net'], lot_vang_max=m['lot_vang_max'], lot_us_max=m['lot_spx_max'], HZ=round(HZ,3), sharpe_ngay=round(float(x.mean()/x.std()),3))
    for c in X.columns: row['net_'+c]=round(float(X[c].sum()))
    return row, X
rows=[]; Xs={}
def add(label, keep, vol_new, capscale, K, mode, gold):
    row,X=build(label,keep,vol_new,capscale,K,mode,gold); rows.append(row); Xs[label]=X
# A: dong bo m (cung m cho ca so) -- m=2 va m=1.9
for m,cap in ((2.0,'0.40/12'),(1.9,'0.38/11.4')):
    for nm,keep,g in (('16he',ALL,True),('13he',K13,False)):
        add(f'm{m}_{cap}_{nm}', keep, vol_ideal(m), m, m*10000, 'raw', g)
# B: kich ban doc 18 (r5L m=2, cac he them o lot demo cu m=1)
for nm,keep,g in (('16he',ALL,True),('13he',K13,False)):
    add(f'doc18_r5Lm2_extra_m1_{nm}', keep, vol_ideal(2.0), 2.0, 10000, 'raw', g)
# C: lot VPS lam tron theo he (floor 0.01) o m=1.9
lotv=np.floor(DL*1.9/0.01+1e-9)*0.01; mu=lotv/DL; vsc=VOL0*mu[SYSP]
for nm,keep,g in (('16he',ALL,True),('13he',K13,False)):
    add(f'm1.9_lotVPS_lamtron_{nm}', keep, vsc, 1.9, 19000, 'raw', g)
# D: bo tung he rieng le (m=1.9, tran 0.38/11.4)
for nm,keep,g in (('bo_g2',ALL-{0},True),('bo_x1',ALL-{1},True),('bo_g2_x1',K13,True),('bo_ibs_vang_only',ALL,False)):
    add(f'm1.9_{nm}', keep, vol_ideal(1.9), 1.9, 19000, 'raw', g)
T=pd.DataFrame(rows); T.to_csv(f'{OUTD}/19_bo_rut_gon.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.max_columns',60)
print(T[['cau_hinh','so_he','net_6th','pf_lenh','pf_ngay','dd_ngay','dd_trong_phien_uoc','mc_dd99','mc_dd99_nua_loi_the','mc_dd99_nua_loi_the_pct','r5L_pf','r5L_net_ex']].to_string())
print('lot VPS r5L', dict(zip(SYSN,np.round(lotv,2))))
import pickle; pickle.dump(Xs,open(f'{OUTD}/Xs.pkl','wb'))
