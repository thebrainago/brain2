import sys, numpy as np, pandas as pd, fxlib as F
sym=sys.argv[1]
X=F.load(sym); X=X[X.index<F.END]; D=F.features(X); S=F.sig_raw(D)
d=D.nyday.values
g=pd.DataFrame({'o':D.open,'h':D.high,'l':D.low,'c':D.close,'sp':D.sp,'day':d}).groupby('day').agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),sp=('sp','median'),n=('o','size'))
g=g[g.n>=60]
np.savez(f'/workspace/brain2-task/fx/c_{sym}.npz',t=D.index.values.astype('datetime64[m]').astype(np.int64),o=D.open.values,h=D.high.values,l=D.low.values,c=D.close.values,sp=D.sp.values,
  atr5=np.nan_to_num(D.atr5.values),atrh1=np.nan_to_num(D.atrh1.values),adx=np.nan_to_num(D.adx.values),hour=D.hour.values,dow=D.dow.values,roll=D.rollover.values,fl=D.fl.values,
  s_lnor=S['lnor_break_trend'],s_def=S['day_ext_fail_px'],dd_day=pd.to_datetime(g.index).values.astype('datetime64[D]').astype(np.int64),do=g.o.values,dh=g.h.values,dl=g.l.values,dc=g.c.values,dsp=g.sp.values)
print(sym,len(D),D.index.min(),D.index.max(),'days',len(g),'sp_med',np.nanmedian(D.sp.values),'atrh1_med',np.nanmedian(D.atrh1.values),'nsig',int((S['lnor_break_trend']!=0).sum()),int((S['day_ext_fail_px']!=0).sum()))
