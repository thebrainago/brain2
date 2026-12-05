# Quet cac ho chien luoc theo ngay cho 1 ma: IBS, RSI2, Bollinger, Donchian, TSMOM, MA cross, pullback, vol breakout, lich (thu, dau thang, thang, FOMC)
import sys, itertools, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/mr/code'); from lib import *
FOMC=pd.to_datetime(pd.read_csv('/workspace/brain2-task/mr/ext/fomc_dates.csv').date)
def gen(df):
    o,h,l,c=[df[k].values for k in 'ohlc']; n=len(c); F=np.zeros(n,bool)
    rg=h-l; ibs=np.where(rg>0,(c-l)/np.where(rg>0,rg,1),0.5); up=np.r_[False,c[1:]>c[:-1]]; dn=np.r_[False,c[1:]<c[:-1]]
    A=atr(h,l,c,14); MA={m:(sma(c,m) if m else None) for m in (0,50,100,200)}
    def trend(m,s): 
        if m==0: return np.ones(n,bool)
        return (c>MA[m]) if s>0 else (c<MA[m])
    # 1 IBS
    for thr,mh,m in itertools.product((0.1,0.2,0.3),(1,3,5),(0,50,200)):
        for side in (1,-1):
            eL=(ibs<thr)&trend(m,1) if side>0 else F; eS=(ibs>1-thr)&trend(m,-1) if side<0 else F
            yield 'IBS',f'thr{thr}_h{mh}_ma{m}_s{side}',run_state(o,c,eL,eS,up,dn,mh,0.,A,l,h)
    # 2 RSI2
    R2=rsi(c,2); s5=sma(c,5)
    for lo,ex,m in itertools.product((5,10,20),(50,70),(0,200)):
        for side in (1,-1):
            eL=(R2<lo)&trend(m,1) if side>0 else F; eS=(R2>100-lo)&trend(m,-1) if side<0 else F
            yield 'RSI2',f'lo{lo}_ex{ex}_ma{m}_s{side}',run_state(o,c,eL,eS,R2>ex,R2<100-ex,10,0.,A,l,h)
    # 3 Bollinger
    m20=sma(c,20); sd20=pd.Series(c).rolling(20).std().values
    for k,m in itertools.product((1.5,2.0,2.5),(0,200)):
        for side in (1,-1):
            eL=(c<m20-k*sd20)&trend(m,1) if side>0 else F; eS=(c>m20+k*sd20)&trend(m,-1) if side<0 else F
            yield 'BB_MR',f'k{k}_ma{m}_s{side}',run_state(o,c,eL,eS,c>m20,c<m20,15,0.,A,l,h)
    # 4 Donchian
    for N,M in ((20,10),(55,20),(100,50),(20,5),(55,55)):
        hi=pd.Series(h).rolling(N).max().shift(1).values; lo_=pd.Series(l).rolling(N).min().shift(1).values
        xl=pd.Series(l).rolling(M).min().shift(1).values; xh=pd.Series(h).rolling(M).max().shift(1).values
        for side in (1,-1,0):
            eL=(c>hi) if side>=0 else F; eS=(c<lo_) if side<=0 else F
            yield 'DONCH',f'N{N}_M{M}_s{side}',run_state(o,c,eL,eS,c<xl,c>xh,0,0.,A,l,h)
    # 5 TSMOM / MA cross (vi the theo dau, doi hang ngay)
    for L in (20,60,120,250):
        mom=c/np.r_[np.full(L,np.nan),c[:-L]]-1
        for side in (1,0):
            p=np.where(mom>0,1.,(-1. if side==0 else 0.)); p[np.isnan(mom)]=0; yield 'TSMOM',f'L{L}_s{side}',np.r_[0,p[:-1]]
    for f_,s_ in ((10,50),(20,100),(50,200)):
        a=ema(c,f_); b=ema(c,s_)
        for side in (1,0):
            p=np.where(a>b,1.,(-1. if side==0 else 0.)); p[:s_]=0; yield 'MAX',f'{f_}_{s_}_s{side}',np.r_[0,p[:-1]]
    # 6 Pullback trong xu huong: dong cua thap nhat N ngay khi tren SMA200, thoat khi dong cua > SMA5
    for N,m in itertools.product((3,5,7),(100,200)):
        lowN=c<=pd.Series(c).rolling(N).min().values; hiN=c>=pd.Series(c).rolling(N).max().values
        yield 'PULLB',f'N{N}_ma{m}_s1',run_state(o,c,lowN&trend(m,1),F,c>s5,F,10,0.,A,l,h)
        yield 'PULLB',f'N{N}_ma{m}_s-1',run_state(o,c,F,hiN&trend(m,-1),F,c<s5,10,0.,A,l,h)
    # 7 Lich: thu trong tuan (giu 1 nen), quanh dau thang, FOMC
    dow=df.index.dayofweek.values
    for d in range(5):
        for side in (1,-1): yield 'DOW',f'd{d}_s{side}',np.where(dow==d,side,0.)
    ym=df.index.to_period('M'); last=pd.Series(df.index).groupby(ym).transform('max').values; first_k=pd.Series(np.arange(n)).groupby(ym).cumcount().values
    is_last=df.index.values==last
    for k in (1,3,5):
        for side in (1,-1): yield 'TOM',f'last1_first{k}_s{side}',np.where(is_last|(first_k<k),side,0.)
    days=pd.DatetimeIndex(df.index).normalize(); fo=np.isin(days,FOMC); fo_prev=np.r_[fo[1:],False]
    for nm,msk in (('Dm1',fo_prev),('D0',fo),('Dm1D0',fo|fo_prev),('Dp1',np.r_[False,fo[:-1]])):
        for side in (1,-1): yield 'FOMC',f'{nm}_s{side}',np.where(msk,side,0.)
def vbo(df,sym):
    # Pha vo bien do trong ngay (Larry Williams): mua dung o+k*ATR, ban dung o-k*ATR, dong o gia dong cua
    o,h,l,c=[df[k].values for k in 'ohlc']; A=np.r_[np.nan,atr(h,l,c,14)[:-1]]; sp=df.sp.values
    for k in (0.3,0.5,0.8,1.0):
        for side in (1,-1,0):
            bl=o+k*A; ss=o-k*A; pl=np.zeros(len(c)); ex=np.zeros(len(c))
            if side>=0: hit=h>bl; pl+=np.where(hit,(c-bl)/bl-sp/bl,0); ex+=hit
            if side<=0: hit=l<ss; pl+=np.where(hit,(ss-c)/ss-sp/ss,0); ex+=hit
            pl=np.nan_to_num(pl)*NOTIONAL; yield 'VBO',f'k{k}_s{side}',pl,np.nan_to_num(ex)
def run(sym):
    df=load(sym); idx=df.index; rows=[]
    for fam,par,pos in gen(df):
        pos=np.nan_to_num(np.asarray(pos,float)); pnl=pnl_from_pos(df,pos,sym); a,b=isoos(pnl,pos,idx)
        rows.append(dict(sym=sym,fam=fam,par=par,**{'is_'+k:v for k,v in a.items()},**{'oos_'+k:v for k,v in b.items()}))
    for fam,par,pnl,ex in vbo(df,sym):
        a,b=isoos(pnl,ex,idx); rows.append(dict(sym=sym,fam=fam,par=par,**{'is_'+k:v for k,v in a.items()},**{'oos_'+k:v for k,v in b.items()}))
    pd.DataFrame(rows).to_csv(f'/workspace/brain2-task/mr/res/daily_{sym}.csv',index=False); return sym,len(rows)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv)>2 else 4) as ex:
        for r in ex.map(run,sys.argv[1].split(',')): print(r,flush=True)
