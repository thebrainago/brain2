# danh gia luoi tham so tung he (MT5 Model 4 tick that XM, 06-11/2026) voi chi phi Exness: swap that (mua), spread XM giu nguyen (than trong)
import sys, re, glob, os, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/pl/backtest_gop_2911'); import gop_2911 as G
sys.path.insert(0,'/workspace/brain2-task/pl/backtest_portfolio_layer'); import pl_prep as PP
RES=sys.argv[1] if len(sys.argv)>1 else '/workspace/brain2-task/bts/res'
SWL={'XAU':-46.92,'US500':-1.578}; TRI={'XAU':2,'US500':4}; PV={'XAU':100.0,'US500':1.0}; SPRD={'XAU':0.05,'US500':0.2}
SPLIT=pd.Timestamp('2026-09-01')
def load(f):
    d=pd.read_csv(f)
    if len(d)==0: return None
    d['t']=pd.to_datetime(d.time,format='%Y.%m.%d %H:%M:%S').dt.tz_localize('Europe/Athens',ambiguous=False,nonexistent='shift_forward').dt.tz_convert('UTC').dt.tz_localize(None)
    return d.sort_values('t').reset_index(drop=True)
def exswap(d,a):
    sg=np.where((d.dir=='in')&(d.type=='buy'),d.vol,np.where((d.dir=='out')&(d.type=='sell'),-d.vol,0.0)); lv=pd.Series(np.cumsum(sg),index=d.t)
    ex={}
    for D in pd.date_range(d.t.min().normalize(), d.t.max().normalize()):
        if D.dayofweek>=5: continue
        v=lv[lv.index<D+pd.Timedelta(days=1)]; v=float(v.iloc[-1]) if len(v) else 0.0
        if v>1e-9: ex[D]=v*SWL[a]*(3 if D.dayofweek==TRI[a] else 1)
    return pd.Series(ex,dtype=float)
def eqdd(htm):
    try:
        h=open(htm,encoding='utf-16').read(); t=re.sub(r'\s+',' ',re.sub('&nbsp;',' ',re.sub(r'<[^>]+>',' ',h)))
        m=re.search(r'Equity Drawdown Maximal: ([\d ]+\.\d+)',t); return float(m.group(1).replace(' ','')) if m else np.nan
    except Exception: return np.nan
def metr(d,a,k):
    lot_run=G.SYS[k][1]; s=2*PP.DEMO_LOT[k]/lot_run       # quy ve lot demo m=2
    o=d[d.dir=='out']; ex=exswap(d,a)
    day=pd.concat([(o.profit+o.comm).groupby(o.t.dt.normalize()).sum(), ex],axis=1).fillna(0).sum(axis=1).sort_index()*s
    def part(x):
        e=x.cumsum(); dd=float((np.maximum.accumulate(np.maximum(e.values,0))-e.values).max()) if len(e) else 0.0
        return float(x.sum()), dd
    n,dd=part(day); ni,ddi=part(day[day.index<SPLIT]); no,ddo=part(day[day.index>=SPLIT])
    tp=(o.profit+o.comm)*s; pf=float(tp[tp>0].sum()/-tp[tp<0].sum()) if (tp<0).any() else 99
    spr=float((d.dir=='in').sum()*0)+float(d[d.dir=='in'].vol.sum()*SPRD[a]*PV[a]*s)
    return dict(net=round(n),dd_ngay=round(dd),pf=round(pf,2),is_net=round(ni),oos_net=round(no),is_dd=round(ddi),oos_dd=round(ddo),so_lenh_vao=int((d.dir=='in').sum()),
                swap_ex=round(float(ex.sum())*s),swap_xm=round(float(o.swap.sum())*s),spread_credit=round(spr),scale=round(s,3))
KEY={'g2':'v5_G30_g2_003','x1':'v5_G30_x1_004','xs2':'v5_G30_xs2_095','xs4':'v6_xs4_03','xs6':'v6_xs6_03','xs7':'v6_xs7_03','xs10':'v7_xs10_03','u13':'v5_n_u13_30','u12':'v5_n_u12_30','u2':'v5_G30_u2_03','up1':'v7_up1_20','up2':'v7_up2_20'}
EQ={}
if os.path.exists(RES+'/eqdd.txt'):
    e=pd.read_csv(RES+'/eqdd.txt'); EQ=dict(zip(e.ten,e.eq_dd))
rows=[]
for f in sorted(glob.glob(RES+'/*.csv')):
    nm=os.path.basename(f)[:-4]; k=nm.split('_')[0]
    if k not in KEY: continue
    d=load(f)
    if d is None: rows.append(dict(ten=nm,he=k,bien=nm[len(k)+1:],loi='0 deals')); continue
    a=G.asset(k); m=metr(d,a,k); m.update(ten=nm,he=k,bien=nm[len(k)+1:],eq_dd_mt5_lotgoc=EQ.get(nm,np.nan)); m['eq_dd_m2']=round(m['eq_dd_mt5_lotgoc']*m['scale']) if m['eq_dd_mt5_lotgoc']==m['eq_dd_mt5_lotgoc'] else np.nan; rows.append(m)
    if nm.endswith('_base'):   # doi chieu deals cu
        d0=load(os.path.join('/workspace/brain2-task/pl/backtest_gop_2911/deals',KEY[k]+'.csv'))
        o0=d0[d0.dir=='out']; o1=d[d.dir=='out']; m['ref_net_lotgoc']=round(float((o0.profit+o0.swap+o0.comm).sum()),1); m['moi_net_lotgoc']=round(float((o1.profit+o1.swap+o1.comm).sum()),1)
T=pd.DataFrame(rows); cols=['he','bien','net','is_net','oos_net','eq_dd_m2','pf','so_lenh_vao','swap_ex','swap_xm','spread_credit','eq_dd_mt5_lotgoc','ref_net_lotgoc','moi_net_lotgoc','loi','scale']
T=T[[c for c in cols if c in T.columns]]
# so voi base cung he
out=[]
for k,g in T.groupby('he',sort=False):
    b=g[g.bien=='base']
    if len(b)==0 or 'net' not in b or pd.isna(b.net.iloc[0]): out.append(g); continue
    b=b.iloc[0]; g=g.copy()
    g['d_is']=g.is_net-b.is_net; g['d_oos']=g.oos_net-b.oos_net; g['d_dd']=g.eq_dd_m2-b.eq_dd_m2
    g['hon_ca_hai']=(g.d_is>0)&(g.d_oos>0)&(g.d_dd<=0.1*b.eq_dd_m2)&(g.bien!='base')
    out.append(g)
T=pd.concat(out); T.to_csv('/workspace/brain2-task/bts/out/luoi_tham_so.csv',index=False)
pd.set_option('display.width',250); print(T.to_string(index=False))
