# Gom ket qua, chon cau hinh tot nhat theo IS cho moi (ma, ho, chieu), bao cao OOS, so voi mua-giu theo muc phoi nhiem, hieu chinh da kiem dinh Holm
import glob, sys, numpy as np, pandas as pd
sys.path.insert(0,'/workspace/brain2-task/mr/code'); from lib import *
from scipy.stats import norm
R='/workspace/brain2-task/mr/res'
def bh(sym):
    df=load(sym); pos=np.ones(len(df)); pos[0]=0; pnl=pnl_from_pos(df,pos,sym,carry=False); a,b=isoos(pnl,pos,df.index); return a['net'],b['net'],b['dd']
D=pd.concat([pd.read_csv(f) for f in glob.glob(f'{R}/daily_*.csv')]+[pd.read_csv(f'{R}/cycles_strat.csv'),pd.read_csv(f'{R}/pairs.csv'),pd.read_csv(f'{R}/ml.csv')],ignore_index=True)
D['side']=D.par.str.extract(r'_s(-?\d)$')[0].fillna('0')
B={s:bh(s) for s in D.sym.unique() if '/' not in s}
D['bh_is']=D.sym.map(lambda s:B.get(s,(0,0,0))[0]); D['bh_oos']=D.sym.map(lambda s:B.get(s,(0,0,0))[1])
# loi nhuan vuot mua-giu theo phoi nhiem (chi tinh cho chieu mua/ban mot chieu): net - side*expo*BH
sg=D.side.astype(int)
D['oos_excess']=np.where(sg!=0,D.oos_net-sg*D.oos_expo*D.bh_oos,D.oos_net)
D['is_excess']=np.where(sg!=0,D.is_net-sg*D.is_expo*D.bh_is,D.is_net)
D.to_csv(f'{R}/all_configs.csv',index=False)
G=D[(D.is_n>=15)]
grp=G.groupby(['sym','fam','side'])
sel=G.loc[grp.is_sr.idxmax()].copy()
sel['n_cfg']=grp.size().values
sel['grid_oos_pos']=grp.apply(lambda x:(x.oos_net>0).mean()).values
yrs=(OOS_B-OOS_A).days/365.25
sel['p_oos']=1-norm.cdf(sel.oos_sr*np.sqrt(yrs))
# Holm tren toan bo so lua chon
m=len(sel); o=np.argsort(sel.p_oos.values); adj=np.empty(m); run=0
for r,i in enumerate(o): run=max(run,(m-r)*sel.p_oos.values[i]); adj[i]=min(1,run)
sel['p_holm']=adj
sel['verdict']=np.select([(sel.p_holm<0.05)&(sel.oos_excess>0)&(sel.is_excess>0),(sel.oos_net>0)&(sel.oos_pf>1.2)&(sel.oos_excess>0)&(sel.is_excess>0)],['DAT','ung vien yeu'],'loai')
sel=sel.sort_values('oos_sr',ascending=False)
sel.to_csv(f'{R}/selected.csv',index=False)
pd.set_option('display.width',300); pd.set_option('display.max_rows',500)
cols=['sym','fam','par','n_cfg','is_net','is_sr','is_excess','oos_net','oos_pf','oos_dd','oos_n','oos_sr','oos_excess','grid_oos_pos','p_oos','p_holm','verdict']
print('Mua-giu (IS net, OOS net, OOS DD):',{k:tuple(round(x) for x in v) for k,v in B.items()})
print('So lua chon:',m); print(sel[cols].round(2).head(60).to_string())
print(sel.verdict.value_counts())
