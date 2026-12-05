# Hieu ung gio trong ngay (H1, gio New York), qua dem vs trong phien (chi so My), va kiem dinh IS -> OOS
import sys, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/mr/code'); from lib import *
from scipy import stats as st
def hour_effect(sym):
    h=load(sym,'h1'); h.index=h.index.tz_convert('America/New_York')
    r=np.log(h.c/h.o)  # loi nhuan trong gio (bid->bid), phi tinh rieng
    spr=(h.sp/h.o)
    df=pd.DataFrame({'r':r,'sp':spr,'hr':h.index.hour,'dow':h.index.dayofweek,'t':h.index.tz_localize(None)})
    I=df[df.t<=IS_END]; O=df[(df.t>=OOS_A)&(df.t<=OOS_B)]
    gi=I.groupby('hr').r.agg(['mean','std','count']); gi['t']=gi['mean']/gi['std']*np.sqrt(gi['count'])
    go=O.groupby('hr').r.agg(['mean','std','count']); go['t']=go['mean']/go['std']*np.sqrt(go['count'])
    j=gi[['mean']].join(go[['mean']],rsuffix='o').dropna(); rho=st.spearmanr(j['mean'],j['meano']).correlation
    # chien luoc: giu cac gio co |t_IS|>2.5 (Bonferroni ~24 gio), theo dau; phi = 1 spread moi gio vao lenh
    sel=gi[np.abs(gi.t)>2.5]; rows=[]
    for hr,rw in sel.iterrows():
        sgn=np.sign(rw['mean'])
        for nm,D in (('IS',I),('OOS',O)):
            x=D[D.hr==hr]; pnl=NOTIONAL*(sgn*x.r-x.sp)
            rows.append(dict(sym=sym,hr=hr,sgn=sgn,set=nm,n=len(x),net=pnl.sum(),gross=(NOTIONAL*sgn*x.r).sum(),t=float(sgn*x.r.mean()/x.r.std()*np.sqrt(len(x)))))
    return gi,go,rho,pd.DataFrame(rows)
def on_vs_id(sym):
    # phien tien mat 09:30-16:00 NY: trong phien = mo->dong; qua dem = dong hom truoc -> mo hom nay
    m=pd.read_parquet(f'{BARS}/m1_{sym}.parquet'); m.index=m.index.tz_convert('America/New_York')
    t=m.index; d=t.normalize()
    op=m[(t.hour==9)&(t.minute==30)]; cl=m[(t.hour==15)&(t.minute==59)]
    O=pd.Series(op.o.values,index=op.index.normalize().tz_localize(None)); C=pd.Series(cl.c.values,index=cl.index.normalize().tz_localize(None))
    S=pd.Series(op.sp.values,index=O.index)
    D=pd.DataFrame({'o':O,'c':C,'sp':S}).dropna(); D['intra']=D.c/D.o-1; D['over']=D.o/D.c.shift(1)-1
    out={}
    for nm,a,b in (('IS',D.index[0],IS_END),('OOS',OOS_A,OOS_B)):
        x=D[(D.index>=a)&(D.index<=b)]
        out[nm]=dict(n=len(x),intra_gross=NOTIONAL*x.intra.sum(),over_gross=NOTIONAL*x.over.sum(),cost_per_trip=NOTIONAL*(x.sp/x.o).mean(),
                     intra_net=NOTIONAL*(x.intra-x.sp/x.o).sum(),over_net=NOTIONAL*(x.over-x.sp/x.o).sum())
    return out
if __name__=='__main__':
    allrows=[]; rhos=[]
    for s in sys.argv[1].split(','):
        gi,go,rho,rows=hour_effect(s); rhos.append((s,round(rho,2),int((np.abs(gi.t)>2.5).sum()))); allrows.append(rows)
        gi.join(go,lsuffix='_is',rsuffix='_oos').to_csv(f'/workspace/brain2-task/mr/res/hour_{s}.csv')
    R=pd.concat(allrows); R.to_csv('/workspace/brain2-task/mr/res/hour_strat.csv',index=False)
    print('spearman(IS mean by hour, OOS mean by hour), so gio |t|>2.5:',rhos)
    print(R.pivot_table(index=['sym','hr','sgn'],columns='set',values=['net','gross','t']).round(1).to_string())
    for s in ('US500m','USTECm','US30m'):
        try: print(s,on_vs_id(s))
        except Exception as e: print(s,'skip',e)
