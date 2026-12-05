# Du lieu ngoai vong 2: cau truc ky han VIX (VIX9D/VIX/VIX3M, CBOE), loi suat UST (treasury.gov, tre 1 ngay), funding BTC (Binance)
import sys, numpy as np, pandas as pd, itertools
sys.path.insert(0,'/workspace/brain2-task/mr/code'); import lib as L
from scipy.stats import norm
EXT=L.BARS.replace('bars','ext')
def cboe(s): v=pd.read_csv(f'{EXT}/cboe_{s}.csv'); v.index=pd.to_datetime(v.DATE,format='%m/%d/%Y'); return v[v.columns[-1]].astype(float)
vx=pd.DataFrame({'v9':cboe('VIX9D'),'v':cboe('VIX'),'v3':cboe('VIX3M'),'vv':cboe('VVIX')}).dropna()
U=pd.concat([pd.read_csv(f) for f in sorted(__import__('glob').glob(f'{EXT}/ust_*.csv'))]); U.index=pd.to_datetime(U.Date,format='%m/%d/%Y'); U=U.sort_index()
y=pd.DataFrame({'y2':U['2 Yr'],'y10':U['10 Yr'],'m3':U['3 Mo']}).astype(float); y=y.shift(1)  # tre 1 ngay cho an toan
fu=pd.read_csv(f'{EXT}/binance_btc_funding.csv'); fu.index=pd.to_datetime(fu.t,utc=True,format='mixed'); fu=fu.fr
fd=fu.resample('1D').sum()  # tong funding 1 ngay UTC; dung tu ngay sau
fd.index=fd.index.tz_localize(None)+pd.Timedelta(days=1)
F=pd.DataFrame(index=pd.date_range('2016-01-01','2026-12-01'))
F['ts']=vx.v/vx.v3; F['ts9']=vx.v9/vx.v; F['vvix']=vx.vv; F['vchg5']=np.log(vx.v).diff(5)
F['slope']=y.y10-y.y2; F['dslope20']=F.slope.diff(20) if False else (y.y10-y.y2).diff(20); F['d10y5']=y.y10.diff(5); F['d10y20']=y.y10.diff(20); F['d2y5']=y.y2.diff(5)
F['fund1']=fd; F['fund7']=fd.rolling(7).sum()
F=F.ffill(limit=3)
def zq(s,isend):  # nguong theo phan vi IS
    x=s[s.index<=isend].dropna(); return {q:x.quantile(q) for q in (0.1,0.2,0.8,0.9)}
TESTS={'ts':['US500m','USTECm','US30m','DE30m','JP225m','XAUUSDm','USDJPYm'],'ts9':['US500m','USTECm','JP225m','XAUUSDm'],'vvix':['US500m','USTECm'],'vchg5':['US500m','USTECm','XAUUSDm'],
       'slope':['XAUUSDm','US500m','USDJPYm'],'dslope20':['XAUUSDm','XAGUSDm','US500m','USTECm','USDJPYm','EURUSDm'],'d10y5':['XAUUSDm','XAGUSDm','US500m','USTECm','USDJPYm','EURUSDm'],
       'd10y20':['XAUUSDm','US500m','USDJPYm'],'d2y5':['XAUUSDm','USDJPYm','US500m'],'fund1':['BTCUSDm'],'fund7':['BTCUSDm']}
rows=[]; keep={}
for feat,syms in TESTS.items():
    for sym in syms:
        df=L.load(sym); idx=df.index; s=F[feat].reindex(idx.tz_localize(None) if idx.tz is not None else idx).values
        Q=zq(F[feat],L.IS_END)
        o=df.o.values; c=df.c.values; z=np.zeros(len(c),bool)
        for side,q in itertools.product(('lo','hi'),(0.1,0.2) ):
            cond=(s<=Q[q]) if side=='lo' else (s>=Q[1-q])
            cond=np.nan_to_num(cond.astype(float)).astype(bool)
            for d,H in itertools.product((1,-1),(1,3,5,10)):
                eL=cond if d>0 else z; eS=cond if d<0 else z
                pos=L.run_state(o,c,eL,eS,~cond if False else z,z,H,0.0,o,o,o)
                pnl=L.pnl_exness(df,pos,sym,1.0); a,b=L.isoos(pnl,pos,idx)
                if a['n']<15: continue
                # exposure-matched buy&hold (dau cung huong)
                bh=L.pnl_exness(df,np.full(len(c),float(d)),sym,1.0); m_is=idx<=L.IS_END
                ex=(a['net']-a['expo']*bh[m_is].sum())
                nm=f'{feat}_{side}{q}_{"L" if d>0 else "S"}_H{H}'
                rows.append(dict(sym=sym,rule=nm,is_net=a['net'],is_sr=a['sr'],is_pf=a['pf'],is_n=a['n'],is_excess=ex,oos_net=b['net'],oos_sr=b['sr'],oos_pf=b['pf'],oos_n=b['n'],oos_dd=b['dd'],expo=a['expo']))
                keep[(sym,nm)]=pd.Series(pnl,idx)
R=pd.DataFrame(rows); R['t_is']=R.is_sr*np.sqrt( (R.is_n*0+1)*8)  # xap xi t ~ SR*sqrt(nam), IS ~8 nam
R['p']=2*(1-norm.cdf(R.t_is.abs())); m=len(R); R=R.sort_values('p'); R['holm']=np.minimum(1,(m-np.arange(m))*R.p).cummax()
R.to_csv('/workspace/brain2-task/mr/res/ext2.csv',index=False); pd.to_pickle(keep,'/workspace/brain2-task/mr/res/ext2_pnl.pkl')
print('so test',m)
G=R[(R.is_sr>0)&(R.is_excess>0)]
print(G.nlargest(15,'is_sr')[['sym','rule','is_net','is_sr','is_pf','is_n','is_excess','oos_net','oos_sr','oos_pf','oos_n','holm']].round(2).to_string())
T=G.nlargest(20,'is_sr'); print('top20 IS -> OOS>0',(T.oos_net>0).sum(),'/20')
