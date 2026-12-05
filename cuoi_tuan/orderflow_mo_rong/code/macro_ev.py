# Hieu ung ngay CPI/NFP (lich BLS). IS <=2023, OOS 2024-01..2026-11. Gia khop: bid M1 + spread that (long mua ask, short ban bid).
import numpy as np, pandas as pd, itertools
B='/workspace/brain2-task/mr/bars'; EXT='/workspace/brain2-task/mr/ext'
EV=pd.read_csv(f'{EXT}/bls_cpi_nfp.csv',parse_dates=['t_et'])
EV=EV[EV.t_et>='2016-01-01']
SYMS=['XAUUSDm','XAGUSDm','US500m','USTECm','US30m','DE30m','JP225m','USOILm','BTCUSDm','EURUSDm','USDJPYm','DXYm']
rows=[]; trades={}
for sym in SYMS:
    C=pd.read_parquet(f'{B}/m1_{sym}.parquet')[['c','sp']]
    def px(ts):
        i=C.index.searchsorted(ts,side='right')-1
        if i<0 or (ts-C.index[i])>pd.Timedelta(minutes=3): return np.nan,np.nan
        return C.c.iat[i],C.sp.iat[i]
    for _,e in EV.iterrows():
        t0=e.t_et.tz_localize('America/New_York').tz_convert('UTC')
        if t0<C.index[0] or t0>C.index[-1]: continue
        def T(mins): return t0+pd.Timedelta(minutes=mins)
        prevclose=(e.t_et.normalize()-pd.Timedelta(hours=8)).tz_localize('America/New_York').tz_convert('UTC') # 16:00 ET hom truoc
        p={k:px(v) for k,v in {'pc':prevclose,'m1':T(-1),'k1':T(1),'k5':T(5),'k15':T(15),'h15':None,'pre5':T(-5)}.items() if v is not None}
        trades.setdefault(sym,[]).append((e.ev,e.t_et,t0,p))
    # tinh cac quy tac
    for ev in ('CPI','NFP'):
        L=[x for x in trades.get(sym,[]) if x[0]==ev]
        def pnl(entry,exitp,d):
            (ce,se),(cx,sx)=entry,exitp
            if np.isnan(ce) or np.isnan(cx): return np.nan
            return 1e4*((cx-(ce+se))/ce if d>0 else (ce-(cx+sx))/ce)
        recs=[]
        for (_,tet,t0,p) in L:
            r={'t':tet}
            # R1 troi truoc tin: 16:00 ET hom truoc -> 08:25 ET
            r['pre_long']=pnl(p['pc'],p['pre5'],1); r['pre_short']=pnl(p['pc'],p['pre5'],-1)
            for k in (1,5,15):
                ck=p[f'k{k}']; c0=p['m1']
                if np.isnan(ck[0]) or np.isnan(c0[0]): 
                    for H in (15,60,210,450): r[f'mom_k{k}_H{H}']=np.nan; r[f'fade_k{k}_H{H}']=np.nan
                    continue
                d=np.sign(ck[0]-c0[0])
                for H in (15,60,210,450):
                    ex=px(t0+pd.Timedelta(minutes=k+H))
                    r[f'mom_k{k}_H{H}']=pnl(ck,ex,d) if d!=0 else 0.; r[f'fade_k{k}_H{H}']=pnl(ck,ex,-d) if d!=0 else 0.
            # R3 giu ca phien sau tin: 08:35 -> 16:00 ET long/short
            ex=px(t0+pd.Timedelta(minutes=450)); r['day_long']=pnl(p['k5'],ex,1); r['day_short']=pnl(p['k5'],ex,-1)
            recs.append(r)
        D=pd.DataFrame(recs).set_index('t'); trades[(sym,ev)]=D
        for col in D.columns:
            x=D[col].dropna(); i=x[x.index<'2024-01-01']; o=x[x.index>='2024-01-01']
            if len(i)<20: continue
            ti=i.mean()/i.std()*np.sqrt(len(i)) if i.std()>0 else 0
            rows.append(dict(sym=sym,ev=ev,rule=col,is_n=len(i),is_net=i.sum(),is_t=ti,is_win=(i>0).mean(),oos_n=len(o),oos_net=o.sum(),oos_t=o.mean()/o.std()*np.sqrt(len(o)) if o.std()>0 else 0,oos_win=(o>0).mean()))
    print(sym,flush=True)
R=pd.DataFrame(rows); R.to_csv('/workspace/brain2-task/mr/res/macro_ev.csv',index=False)
import pickle; pickle.dump({k:v for k,v in trades.items() if isinstance(k,tuple)},open('/workspace/brain2-task/mr/res/macro_ev_trades.pkl','wb'))
from scipy.stats import norm
R['p_is']=2*(1-norm.cdf(R.is_t.abs())); m=len(R); R=R.sort_values('p_is'); R['holm']=np.minimum(1,(m-np.arange(m))*R.p_is).cummax()
print('so test',m); print(R.head(25)[['sym','ev','rule','is_n','is_net','is_t','oos_n','oos_net','oos_t','holm']].round(3).to_string())
S=R[R.is_t>2]; print('IS t>2:',len(S),'OOS>0:',(S.oos_net>0).sum(),'OOS t>1.5:',(S.oos_t>1.5).sum())
