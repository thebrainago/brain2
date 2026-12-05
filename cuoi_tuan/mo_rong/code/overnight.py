# Chi so My: giu qua dem (mua 15:59 NY, ban 09:30 NY) va lap khoang trong (gap fill) phien tien mat, co phi spread hai dau va swap
import sys, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/mr/code'); from lib import *
def sess(sym):
    m=pd.read_parquet(f'{BARS}/m1_{sym}.parquet'); m.index=m.index.tz_convert('America/New_York'); t=m.index
    op=m[(t.hour==9)&(t.minute>=30)&(t.minute<35)]; op=op[~op.index.normalize().duplicated()]
    cl=m[(t.hour==15)&(t.minute>=55)]; cl=cl[~cl.index.normalize().duplicated(keep='last')]
    d=lambda x:x.index.normalize().tz_localize(None)
    D=pd.DataFrame({'o':pd.Series(op.o.values,d(op)),'spo':pd.Series(op.sp.values,d(op)),'c':pd.Series(cl.c.values,d(cl)),'spc':pd.Series(cl.sp.values,d(cl))}).dropna()
    hi=m[(t.hour*60+t.minute>=570)&(t.hour<16)]; g=hi.groupby(d(hi)); D['h']=g.h.max(); D['l']=g.l.min()
    return D
def overnight(sym,D,cbp=1.5,filt=None):
    pc=D.c.shift(1); cost=0.5*(D.spc.shift(1)+D.spo)/pc
    nights=np.where(D.index.dayofweek==0,3,1)
    r=D.o/pc-1; pnl=NOTIONAL*(r-cost-nights*cbp*1e-4)
    if filt is not None: pnl=pnl.where(filt.shift(1).fillna(False).astype(bool),0.0)
    return pnl.fillna(0)
def gapfill(D,g=0.003,side=1):
    pc=D.c.shift(1); gap=D.o/pc-1; cost=D.spo/D.o
    if side>0: e=gap<-g; tgt=pc; hit=D.h>=tgt; ex=np.where(hit,tgt,D.c); r=ex/D.o-1
    else: e=gap>g; tgt=pc; hit=D.l<=tgt; ex=np.where(hit,tgt,D.c); r=1-ex/D.o
    return pd.Series(np.where(e,NOTIONAL*(r-cost),0.0),D.index).fillna(0),e
def st(p,a,b):
    x=p[(p.index>=a)&(p.index<=b)]; t=x[x!=0]; eq=x.cumsum(); dd=(eq.cummax().clip(lower=0)-eq).max(); gl=-t[t<0].sum()
    return dict(net=round(x.sum()),pf=round(t[t>0].sum()/gl,2) if gl>0 else 99,dd=round(dd),n=len(t),sr=round(x.mean()/x.std()*np.sqrt(252),2) if x.std()>0 else 0)
if __name__=='__main__':
    rows=[]; years={}
    for s in sys.argv[1].split(','):
        D=sess(s); D.to_parquet(f'/workspace/brain2-task/mr/res/sess_{s}.parquet')
        bh=(NOTIONAL*(D.c/D.c.shift(1)-1)).fillna(0)
        intr=(NOTIONAL*(D.c/D.o-1-0.5*(D.spo+D.spc)/D.o)).fillna(0)
        down=D.c<D.o; ibsS=((D.c-D.l)/(D.h-D.l))<0.3
        for nm,p in (('BH_phien(khong phi)',bh),('TRONG_PHIEN',intr),('QUA_DEM',overnight(s,D)),('QUA_DEM_swap0',overnight(s,D,0)),('QUA_DEM_khi_ngay_giam',overnight(s,D,filt=down)),('QUA_DEM_khi_IBSphien<0.3',overnight(s,D,filt=ibsS))):
            rows.append(dict(sym=s,idea=nm,**{'is_'+k:v for k,v in st(p,D.index[0],IS_END).items()},**{'oos_'+k:v for k,v in st(p,OOS_A,OOS_B).items()}))
            if nm=='QUA_DEM': years[s]=p.groupby(p.index.year).sum().round()
        for g in (0.002,0.004,0.006):
            for side in (1,-1):
                p,_=gapfill(D,g,side); rows.append(dict(sym=s,idea=f'GAPFILL_g{g}_s{side}',**{'is_'+k:v for k,v in st(p,D.index[0],IS_END).items()},**{'oos_'+k:v for k,v in st(p,OOS_A,OOS_B).items()}))
    R=pd.DataFrame(rows); R.to_csv('/workspace/brain2-task/mr/res/overnight.csv',index=False); pd.set_option('display.width',250)
    print(R.to_string()); print(pd.DataFrame(years))
