import json, pandas as pd
from run import *
import run
N={n:i for i,n in enumerate(NAMES)}
T1=(1,1.0,0.2,0,0)
LIVE={N[s]:T1 for s in ('x1','u13','u12','up1','up2')}
REC={N['g2']:(1,0.3,0.2,0,0),N['x1']:(1,0.5,0.1,0,0),N['u13']:(1,0.7,0.1,0,0),N['u12']:T1,N['up1']:T1,N['up2']:T1,N['u2']:(1,2.0,0.2,0,0)}
REC_NOU2={k:v for k,v in REC.items() if k!=N['u2']}
REC_SAFE={N['g2']:(1,0.3,0.2,0,0),N['x1']:(1,0.5,0.2,0,0),N['u13']:T1,N['u12']:T1,N['up1']:T1,N['up2']:T1}
ALL1={i:T1 for i in range(12)}
TPX1={**REC_NOU2, N['x1']:(3,0.5,0,0,0)}
out=[]
def go(nm,asg,kw=BASEKW):
    r=evalA(build(asg),kw); out.append(dict(bo=nm,**r)); print(nm,r,flush=True)
go('0 Khong trail tung lenh (lop chung 0,20/6 + ro 1,5/1)',{})
go('1 Dang chay: trail 1/0,2 cho x1,u13,u12,up1,up2',LIVE)
go('2 Trail 1/0,2 cho ca 12 he',ALL1)
go('3 DE XUAT: rieng tung he (khong u2)',REC_NOU2)
go('3b De xuat + u2 trail 2/0,2',REC)
go('3c De xuat an toan (x1 0,5/0,2, u13 1/0,2)',REC_SAFE)
go('3d De xuat, x1 dung TP 0,5 ATR',TPX1)
go('4 De xuat, bo trailing ro 1,5/1',REC_NOU2,dict(BASEKW,bk_mode=0))
go('5 De xuat, khong tran lot',REC_NOU2,dict(BASEKW,cap_g=0,cap_u=0))
go('6 De xuat, tran 0,25/7',REC_NOU2,dict(BASEKW,cap_g=0.25,cap_u=7))
go('7 Khong gi ca (khong tran, khong ro, khong trail)',{},dict(BASEKW,cap_g=0,cap_u=0,bk_mode=0))
run.SL=0.5; run._cache.clear()
go('8 De xuat, truot 0,5 diem moi lenh trail',REC_NOU2)
go('8b Dang chay, truot 0,5',LIVE)
run.SL=0.2; run._cache.clear()
# walk-forward: chon tren IS (06-08) theo d_IS lon nhat trong luoi tung he, danh gia OOS
D=pd.read_csv('out/grid_all.csv'); D=D[~D.kieu.str.startswith('partial')]
wf={}
for h,g in D.groupby('he'):
    b=g[g.kieu=='KHONG'].iloc[0]; x=g.sort_values('d_IS',ascending=False).iloc[0]
    if x.d_IS>0 and x.kieu!='KHONG': wf[N[h]]=tuple(json.loads(x.cfg))
print('WF chon tren IS:',{NAMES[k]:v for k,v in wf.items()})
go('9 Walk-forward: cau hinh tot nhat IS tung he',wf)
pd.DataFrame(out).to_csv('out/portfolio.csv',index=False)
json.dump({NAMES[k]:v for k,v in wf.items()},open('out/wf_pick.json','w'))
