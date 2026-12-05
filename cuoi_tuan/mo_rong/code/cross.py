# Lien thi truong: lead-lag D1 va H1, cap/spread hoi quy (vang/bac, US500/USTEC, Brent/WTI)
import sys, itertools, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/mr/code'); from lib import *
SY=[s for s in sys.argv[1].split(',')]
def closes(tf):
    return pd.DataFrame({s:load(s,tf).c for s in SY})
def leadlag_d1():
    C=closes('d1'); R=np.log(C).diff(); rows=[]
    for x,y in itertools.permutations(SY,2):
        d=pd.DataFrame({'x':R[x],'y':R[y].shift(-1)}).dropna()   # x hom nay -> y ngay mai
        I=d[d.index<=IS_END]; O=d[(d.index>=OOS_A)&(d.index<=OOS_B)]
        if len(I)<250 or len(O)<250: continue
        ci=I.x.corr(I.y); co=O.x.corr(O.y)
        # chien luoc: giu y ngay mai theo dau(ci*x), 10k, phi 1 spread y moi ngay (gioi han tren)
        sp=(load(y).sp/load(y).c).reindex(d.index).fillna(0)
        sg=np.sign(ci)*np.sign(d.x); pnl=NOTIONAL*(sg*d.y-sp*np.abs(sg).astype(float)*0.5)
        rows.append(dict(x=x,y=y,n_is=len(I),corr_is=ci,t_is=ci*np.sqrt(len(I)),corr_oos=co,t_oos=co*np.sqrt(len(O)),net_is=pnl[pnl.index<=IS_END].sum(),net_oos=pnl[(pnl.index>=OOS_A)&(pnl.index<=OOS_B)].sum()))
    return pd.DataFrame(rows)
def leadlag_h1():
    C=closes('h1'); R=np.log(C).diff(); rows=[]
    for x,y in itertools.permutations(SY,2):
        d=pd.DataFrame({'x':R[x],'y':R[y].shift(-1)}).dropna(); ti=d.index.tz_localize(None)
        I=d[ti<=IS_END]; O=d[(ti>=OOS_A)&(ti<=OOS_B)]
        if len(I)<2000 or len(O)<2000: continue
        ci=I.x.corr(I.y); co=O.x.corr(O.y)
        rows.append(dict(x=x,y=y,corr_is=ci,t_is=ci*np.sqrt(len(I)),corr_oos=co,t_oos=co*np.sqrt(len(O))))
    return pd.DataFrame(rows)
def pairs():
    C=closes('d1'); rows=[]
    for a,b in (('XAUUSDm','XAGUSDm'),('US500m','USTECm'),('US500m','US30m'),('UKOILm','USOILm'),('XAUUSDm','XPTUSDm'),('EURJPYm','GBPJPYm')):
        if a not in C or b not in C: continue
        d=C[[a,b]].dropna(); sa=load(a).sp.reindex(d.index)/d[a]; sb=load(b).sp.reindex(d.index)/d[b]
        lr=np.log(d[a]/d[b])
        ra=d[a].pct_change().shift(-1); rb=d[b].pct_change().shift(-1)  # vao o gia dong cua (xap xi)
        for L,ze,zx in itertools.product((20,60,120),(1.5,2.0,2.5),(0.0,0.5)):
            z=(lr-lr.rolling(L).mean())/lr.rolling(L).std(); p=np.zeros(len(z)); cur=0
            for i,zz in enumerate(z.values):
                if np.isnan(zz): continue
                if cur==0 and zz>ze: cur=-1
                elif cur==0 and zz<-ze: cur=1
                elif cur==1 and zz>-zx: cur=0
                elif cur==-1 and zz<zx: cur=0
                p[i]=cur
            p=pd.Series(p,index=z.index); dp=p.diff().abs().fillna(0)
            pnl=NOTIONAL*(p*(ra-rb)-dp*0.5*(sa+sb)).fillna(0)
            pos=p.values
            for nm,(lo,hi) in (('is',(d.index[0],IS_END)),('oos',(OOS_A,OOS_B))):
                pass
            st_i=stats(pnl.values,pos,d.index,d.index[0],IS_END); st_o=stats(pnl.values,pos,d.index,OOS_A,OOS_B)
            rows.append(dict(sym=f'{a}/{b}',fam='PAIR_MR',par=f'L{L}_ze{ze}_zx{zx}',**{'is_'+k:v for k,v in st_i.items()},**{'oos_'+k:v for k,v in st_o.items()}))
    return pd.DataFrame(rows)
if __name__=='__main__':
    pd.set_option('display.width',250)
    a=leadlag_d1(); a.to_csv('/workspace/brain2-task/mr/res/leadlag_d1.csv',index=False)
    print('D1 lead-lag |t_is|>3:'); print(a[np.abs(a.t_is)>3].round(3).to_string())
    print('So cap:',len(a),' cung dau IS/OOS va |t_oos|>2:',int(((np.sign(a.t_is)==np.sign(a.t_oos))&(np.abs(a.t_oos)>2)&(np.abs(a.t_is)>2)).sum()))
    b=leadlag_h1(); b.to_csv('/workspace/brain2-task/mr/res/leadlag_h1.csv',index=False)
    print('H1 lead-lag |t_is|>4:'); print(b[np.abs(b.t_is)>4].round(3).to_string())
    c=pairs(); c.to_csv('/workspace/brain2-task/mr/res/pairs.csv',index=False)
    print(c.sort_values('is_sr',ascending=False).groupby('sym').head(2)[['sym','par','is_net','is_sr','is_n','oos_net','oos_pf','oos_dd','oos_n']].round(2).to_string())
