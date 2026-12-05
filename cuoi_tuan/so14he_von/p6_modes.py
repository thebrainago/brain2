import numpy as np, pandas as pd
from series import *
exec(open('/workspace/brain2-task/r14/p5_mc.py').read().split("GRID=")[0].split("from series import *")[1])
def ibs_tr(o):  # o: deals out rows; reconstruct in/out times
    pass
base_u=boot(ib_u,NP,H); base_g=boot(ib_g,NP,H)
MODES={'An toàn':0.5,'Trung bình':1.0,'Rủi ro':2.0}
rows=[]
for C in (50,100,200,500,1000):
    for mn,k in MODES.items():
        m=k*C/100; d,r,lot=book_daily(m); s=B.summ(r); bk=fold(d).values; f=s['dd']/ddmax(bk)
        pb=boot(bk,NP,H); x=pb+base_u*m+base_g*m
        res=dict(von=C,che_do=mn,m=m,lot_x1=lot[1],lot_u13=lot[7],net6_backtest=(s['net']+m*(fold(IBSU).loc['2026-06':'2026-11'].sum()+fold(IBSG).loc['2026-06':'2026-11'].sum()))/100,
                 dd_hist=s['dd']/100,mg_peak=(r[3].max()/10+m*10)/100)
        for lab,edge in (('',1.0),('_nua',0.5),('_0',0.0)):
            y=x-(1-edge)*x.mean()
            eq=C*100+np.cumsum(y,1); pk=np.maximum.accumulate(np.maximum(eq,C*100),1); ddp=((pk-eq)/pk).max(1)
            # phong dai intraday: nhan DD tuyet doi voi f
            dda=(pk-eq).max(1)*f; ddp=np.minimum(dda/ pk.max(1),1.0) if False else ddp*f
            res['mc99'+lab]=np.quantile(dda,.99)/100; res['p30'+lab]=(ddp>0.30).mean(); res['p50'+lab]=(ddp>0.50).mean()
            res['ruin'+lab]=((C*100+np.cumsum(y,1)*1).min(1)-0<=0).mean()
        rows.append(res)
T=pd.DataFrame(rows); T.to_csv('/workspace/brain2-task/r14/p6_modes.csv',index=False); pd.set_option('display.width',250); print(T.round(3).to_string())
