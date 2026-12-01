import pandas as pd, numpy as np, json
from tet_dates import TET
from engine2 import V, run
ACC=json.load(open('results/account_snapshot.json'))
P0=3602.9; BAL=ACC['balance']; EXIST=[(p['open'],round(p['vol']*100)) for p in ACC['pos']]
ATR=110.0; VOL_NOW=30.3   # GVZ 30.34 on 30/11/2026
SWAP=0.4457*7/5
CONF=3705.0
d=pd.read_csv('data/gc_daily.csv',index_col=0,parse_dates=True)[['open','high','low','close']].dropna()
rv=np.log(d.close).diff().rolling(20).std()*np.sqrt(252)*100
L27=46
def hist_paths(mode):
    out={}
    for y,t in TET.items():
        if y<2005 or y>2026: continue
        s=pd.Timestamp(f'{y-1}-12-01'); w=d[(d.index>=s)&(d.index<pd.Timestamp(t))]
        prevc=d[d.index<s].close.iloc[-1]
        lr=np.log(w.values/np.r_[prevc,w.close.values[:-1]][:,None])
        k=1.0 if mode=='pct' else min(3.0,VOL_NOW/rv[rv.index<s].iloc[-1])
        lr=lr*k; cl=np.cumsum(lr[:,3]); base=np.r_[0,cl[:-1]]
        px=np.exp(lr+base[:,None]); out[y]=px/px[0,0]*P0
    return out
def mc_paths(n=5000,L=L27,drift='raw',seed=11):
    rng=np.random.default_rng(seed)
    m=d[(d.index.month.isin([12,1,2]))&(d.index>='2004-12-01')]
    prevc=d.close.shift().reindex(m.index); r=rv.shift().reindex(m.index)
    lr=np.log(m.values/prevc.values[:,None])*(VOL_NOW/r.values)[:,None]
    lr=lr[~np.isnan(lr).any(1)]
    if drift=='zero': lr=lr-lr[:,3].mean()
    B=5; out=[]
    for _ in range(n):
        idx=[]
        while len(idx)<L:
            st=rng.integers(0,len(lr)-B); idx+=list(range(st,st+B))
        x=lr[idx[:L]]; cl=np.cumsum(x[:,3]); base=np.r_[0,cl[:-1]]
        px=np.exp(x+base[:,None]); out.append(px/px[0,0]*P0)
    return out
VARS=[V('V0 Giữ 4 lệnh, không làm gì tới Tết'),
 V('V1 Giữ 4 lệnh + nhồi bằng lãi',pyr=True,pyr_arm_above=CONF,reserve_frac=1.0,lock_frac=0.5,trail_atr=2.0,arm_be=True,pyr_cap_u=4),
 V('V2 Cân bằng: 2 tầng DCA nhỏ + nhồi bằng lãi',dca=((3430,1),(3330,1)),pyr=True,pyr_arm_above=CONF,reserve_frac=1.0,lock_frac=0.5,trail_atr=2.0,arm_be=True,pyr_cap_u=4),
 V('V3 Nhân mạnh: DCA dày + nhồi hết lãi',dca=((3500,2),(3430,2),(3330,3)),pyr=True,pyr_arm_above=CONF,reserve_frac=0.0,lock_frac=0.25,trail_atr=2.0,arm_be=True,pyr_cap_u=8),
 V('V4 Lưới cố định kiểu cũ',dca=((3500,2),(3430,3),(3330,4)),pyr=True,pyr_arm_above=CONF,fixed_pyr=(4,4,4,4),trail_atr=3.0,trail_arm_above=CONF),
 V('V5 Giảm tải: 3 lệnh đỉnh về hòa vốn thì đóng, nhồi bằng lãi',be_close_from=3650,dca=((3430,1),(3330,1)),pyr=True,pyr_arm_above=CONF,reserve_frac=1.0,lock_frac=0.5,trail_atr=2.0,arm_be=True,pyr_cap_u=4)]
def stats(res):
    m=np.array([r['mult'] for r in res]); ru=np.array([r['ruined'] for r in res]); g=np.array([r['guarded'] for r in res])
    dd=np.array([r['mdd'] for r in res]); mi=np.array([r['minEq'] for r in res]); mu=np.array([r['maxU'] for r in res])
    return dict(n=len(m),median=round(float(np.median(m)),2),mean=round(float(m.mean()),2),p10=round(float(np.percentile(m,10)),2),p90=round(float(np.percentile(m,90)),2),
       worst=round(float(m.min()),2),best=round(float(m.max()),2),p_stopout=round(float(ru.mean()*100),1),p_guard=round(float(g.mean()*100),1),
       p_loss=round(float((m<1).mean()*100),1),p_x1_5=round(float((m>=1.5).mean()*100),1),p_x2=round(float((m>=2).mean()*100),1),p_x3=round(float((m>=3).mean()*100),1),
       med_dd=round(float(np.median(dd))),max_dd=round(float(dd.max())),med_maxU=int(np.median(mu)),max_U=int(mu.max()))
if __name__=='__main__':
    S=[];PY=[];curves={}
    for mode in ['pct','vol']:
        hp=hist_paths(mode)
        for v in VARS:
            rr=[]
            for y,px in hp.items():
                r=run(v,px,ATR,BAL,EXIST,swap_u_day=SWAP); rr.append(r)
                PY.append(dict(mode=mode,variant=v.name,year=y,mult=round(r['mult'],2),final=round(r['final']),minEq=round(r['minEq']),mdd=round(r['mdd']),exit=r['exit'],maxU=r['maxU'],adds=r['nadd']))
                if mode=='vol': curves.setdefault(v.name,{})[y]=[round(e) for e in r['eqs']]
            S.append(dict(mode=mode,variant=v.name,**stats(rr)))
    for drift in ['raw','zero']:
        ps=mc_paths(drift=drift)
        for v in VARS: S.append(dict(mode='mc_'+drift,variant=v.name,**stats([run(v,px,ATR,BAL,EXIST,swap_u_day=SWAP) for px in ps])))
    S=pd.DataFrame(S); S.to_csv('results/variant_summary.csv',index=False); pd.DataFrame(PY).to_csv('results/variant_by_year.csv',index=False)
    json.dump(curves,open('results/equity_curves_vol.json','w'))
    pd.set_option('display.width',260); print(S.to_string())
