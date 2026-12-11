import sys,json; sys.path.insert(0,'.')
import numpy as np,pandas as pd
from ds import wilder_atr,h1_from
from mg2 import manage2
R='/workspace/trail16/'; SYM={'XAUUSDm':0,'US500m':1}
def lb(f,d=7):
    x=pd.read_csv(f); x['t']=pd.to_datetime(x.time,unit='s')+pd.Timedelta(hours=d); return x.set_index('t')
M1={s:pd.concat([lb(R+f'raw/m1_{s}.csv'),lb(R+f'sl/m1_{s}.csv')]) for s in SYM}
H1={s:pd.concat([lb(R+f'raw/h1_{s}.csv'),lb(R+f'sl/h1_{s}.csv')]) for s in SYM}
for s in SYM:
    M1[s]=M1[s][~M1[s].index.duplicated()].sort_index(); H1[s]=H1[s][~H1[s].index.duplicated()].sort_index()
    print(s,M1[s].index[0],M1[s].index[-1],len(M1[s]),'H1',H1[s].index[0],H1[s].index[-1])
t0=max(M1[s].index[0] for s in SYM); t1=min(M1[s].index[-1] for s in SYM)
grid=pd.date_range(t0,t1,freq='1min'); T=len(grid)
hi=np.zeros((2,T));lo=np.zeros((2,T));op=np.zeros((2,T));av=np.zeros((2,T),bool)
for s,a in SYM.items():
    m=M1[s].reindex(grid); av[a]=m.close.notna().values; m=m.ffill()
    hi[a]=m.high.values; lo[a]=m.low.values; op[a]=m.open.values
day=(grid.values.astype('datetime64[D]').astype(np.int64))
atrH={s:pd.Series(wilder_atr(H1[s].high.values,H1[s].low.values,H1[s].close.values),index=H1[s].index) for s in SYM}
def atr_entry(s,t):
    a=atrH[s]; i=a.index.searchsorted(t,side='right')-2; return float(a.iloc[max(i,0)])
W=pd.read_csv(R+'week_mfe.csv',parse_dates=['tin']); W['tout_s']=W.tout
W['tout']=pd.to_datetime(W.tout,errors='coerce')
# old basket tickets from positions.csv
P=pd.read_csv(R+'raw/positions.csv'); extra=[]
for tk in (5208193399,5208598879):
    r=P[P.ticket==tk].iloc[0]; extra.append(dict(he='u13',pos=tk,sym='US500m',side='BUY',vol=r.vol,tin=pd.to_datetime(r.time,unit='s')+pd.Timedelta(hours=7),tout=pd.NaT,pin=r.po,ket_qua=r.profit,comment='basket_cu'))
W=pd.concat([W,pd.DataFrame(extra)],ignore_index=True)
W=W[W.tin>=t0].reset_index(drop=True)
W['ent']=grid.searchsorted(W.tin.values.astype('datetime64[ns]'),side='right')-1
W['ex']=[T if pd.isna(x) else grid.searchsorted(np.datetime64(x),side='left') for x in W.tout]
W['ast']=W.sym.map(SYM); W['dir']=np.where(W.side=='BUY',1,-1)
W['atr_e']=[atr_entry(r.sym,r.tin) for r in W.itertuples()]
SPR=np.array([0.2,0.4]); PV=np.array([100.0,1.0]); SWB=np.array([0.0,0.0])
def run(cfgs):
    out=np.full(len(W),np.nan); hit=np.zeros(len(W),bool); extm=np.zeros(len(W),int)
    for he,cfg in cfgs.items():
        ids=np.where(W.he==he)[0].astype(np.int64)
        if len(ids)==0: continue
        um=2.0 if he=='V19' else 1.0
        e,n,_,h=manage2(ids,cfg[0],cfg[1],cfg[2],cfg[3],um,0.2,hi,lo,op,av,W.atr_e.values,W.ent.values.astype(np.int64),W.ex.values.astype(np.int64),W.dir.values.astype(np.int64),W.vol.values,W.pin.values,W.ket_qua.values.astype(float),W.ast.values.astype(np.int64),day,SPR,PV,SWB)
        m=np.zeros(len(W),bool); m[ids]=True; mm=m&h; out[mm]=n[mm]; hit[mm]=True; extm[mm]=e[mm]
    return out,hit,extm
picks=json.load(open('picks.json'))
SETS={'LIVE 1/0.2':picks['1 LIVE 1/0.2 x1,u13,u12,up1,up2'],'REC20':picks['3 REC 20_TRAILING (g2,x1,u13,u12,up1,up2)'],'MOI best':picks['4 LUOI MOI best (ok,stab>=0.6)'],'MOI safe':picks['5 LUOI MOI an toan (K>=0.2)']}
XS={he:(0.05,0.3,0.3,0.03) for he in ('xs2','xs4','xs6','xs7','xs10')}
SETS['xs thu: 0.3/0.3 cho xs']=XS
V19={'V19':(0.05,0.3,0,0.03)}; SETS['V19 BE 0.3R/+0.05R']=V19
rows=[]; det=[]
for nm,c in SETS.items():
    c={k:tuple(v) for k,v in c.items()}
    out,hit,ex=run(c)
    act=W.ket_qua.values; mgd=np.where(hit,out,act)
    d=mgd-act
    rows.append(dict(bo=nm,n_hit=int(hit.sum()),actual=round(float(act[[h in c for h in W.he]].sum()),1),managed=round(float(mgd[[h in c for h in W.he]].sum()),1),delta=round(float(d.sum()),1)))
    for i in np.where(hit)[0]:
        det.append(dict(bo=nm,he=W.he[i],pos=W.pos[i],side=W.side[i],tin=W.tin[i],tout_actual=W.tout_s[i],actual=round(act[i],1),managed=round(out[i],1),exit_managed=str(grid[ex[i]]),delta=round(out[i]-act[i],1)))
R_=pd.DataFrame(rows); D=pd.DataFrame(det); R_.to_csv('replay_tuan.csv',index=False); D.to_csv('replay_tuan_chi_tiet.csv',index=False)
pd.set_option('display.width',250); print(R_.to_string(index=False)); print(D.to_string(index=False))
# key tickets
for tk in (5208193399,5208598879,5254231646,5257581980):
    r=W[W.pos==tk]; print(tk, r[['he','tin','pin','ket_qua','atr_e']].to_dict('records'))
