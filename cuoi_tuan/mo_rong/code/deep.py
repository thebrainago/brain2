# Dao sau ung vien: theo nam, bootstrap, placebo, lang gieng
import sys, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/mr/code'); from lib import *; import fam_daily as F
def get(sym,fam,par):
    df=load(sym)
    for f,p,pos in F.gen(df):
        if f==fam and p==par: pos=np.nan_to_num(np.asarray(pos,float)); return df,pos,pnl_from_pos(df,pos,sym)
def report(sym,fam,par,seed=0):
    df,pos,pnl=get(sym,fam,par); s=pd.Series(pnl,df.index)
    yr=s.groupby(s.index.year).sum().round().astype(int).to_dict()
    oos=s[(s.index>=OOS_A)]; t=trades(pos[df.index>=OOS_A],oos.values)
    rng=np.random.default_rng(seed); bs=np.array([rng.choice(t,len(t)).sum() for _ in range(5000)])
    # placebo: cung so ngay giu, ngay ngau nhien (giu cung phoi nhiem) trong OOS
    m=(df.index>=OOS_A); n_on=int((pos[m]!=0).sum()); full=pnl_from_pos(df,np.ones(len(df)),sym)[m]
    pl=np.array([full[rng.choice(m.sum(),n_on,replace=False)].sum() for _ in range(2000)])
    return dict(sym=sym,fam=fam,par=par,years=yr,oos=round(oos.sum()),oos_trades=len(t),boot_p_loss=float((bs<=0).mean()),boot_p5=round(np.percentile(bs,5)),placebo_med=round(np.median(pl)),placebo_p95=round(np.percentile(pl,95)),beat_placebo_pct=float((pl<oos.sum()).mean()))
if __name__=='__main__':
    for a in [('US500m','DOW','d0_s1'),('USTECm','DOW','d0_s1'),('US30m','DOW','d0_s1'),('JP225m','DOW','d0_s1'),('XAUUSDm','DOW','d0_s1'),('JP225m','IBS','thr0.2_h1_ma50_s1'),('JP225m','IBS','thr0.2_h3_ma50_s1'),('JP225m','IBS','thr0.3_h1_ma50_s1'),('JP225m','IBS','thr0.2_h1_ma0_s1'),('JP225m','IBS','thr0.2_h5_ma0_s1'),('XAUUSDm','IBS','thr0.3_h3_ma50_s1'),('US500m','IBS','thr0.2_h5_ma0_s1'),('US500m','PULLB','N5_ma100_s1'),('XAUUSDm','TOM','last1_first3_s1')]:
        print(report(*a),flush=True)
    for s in ('US500m','USTECm','JP225m','US30m'):
        D=pd.read_csv(f'/workspace/brain2-task/mr/res/daily_{s}.csv'); print(s,D[D.fam=='DOW'][['par','is_net','is_sr','oos_net','oos_pf','oos_sr']].round(2).to_string())
