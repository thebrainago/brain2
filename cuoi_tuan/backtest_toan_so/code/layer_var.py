# chay bien the tham so qua lop chung (m=2, tran 0,40/12, trailing 1,5/1): thay vi the cua 1 he trong cache, giu nguyen gia M1
import os, sys, subprocess, numpy as np, pandas as pd
var=sys.argv[1]; k=var.split('_')[0]
KEY={'g2':'v5_G30_g2_003','x1':'v5_G30_x1_004','xs2':'v5_G30_xs2_095','xs4':'v6_xs4_03','xs6':'v6_xs6_03','xs7':'v6_xs7_03','xs10':'v7_xs10_03','u13':'v5_n_u13_30','u12':'v5_n_u12_30','u2':'v5_G30_u2_03','up1':'v7_up1_20','up2':'v7_up2_20'}
D=f'/workspace/brain2-task/bts/lv/{var}'; os.makedirs(D,exist_ok=True)
sys.path.insert(0,'/workspace/brain2-task/pl/backtest_gop_2911'); sys.path.insert(0,'/workspace/brain2-task/pl/backtest_portfolio_layer')
import gop_2911 as G, pl_prep as PP
Z=dict(np.load('/workspace/brain2-task/pl/pl_cache.npz')); idx_ns=Z['idx_ns']
cols=['dir','vol','pin','net','sys','asset','ent','ex']
P=pd.DataFrame({c:Z['p_'+c] for c in cols}); si=PP.SYSN.index(k); P=P[P.sys!=si]
if not var.endswith('_ref'):
    os.makedirs(D+'/d',exist_ok=True); import shutil; shutil.copy(f'/workspace/brain2-task/bts/res/{var}.csv',f'{D}/d/{KEY[k]}.csv'); G.DEALS=D+'/d'
Pk=PP.positions(k,idx_ns); Pk=Pk[Pk.ent>=0][cols]
P=pd.concat([P,Pk]).sort_values(['ent','sys'],kind='stable').reset_index(drop=True)
P['ep']=P.groupby(['sys','ex']).ngroup()
for c in cols+['ep']: Z['p_'+c]=P[c].values
np.savez(f'{D}/cache.npz',**Z)
env=dict(os.environ,PL_CACHE=f'{D}/cache.npz',PL_DIR='/workspace/brain2-task/pl')
code='''
import sys,json,numpy as np
sys.path.insert(0,"/workspace/brain2/cuoi_tuan/so14he_von")
from base import *
mu=np.full(len(SYSN),2.0); r=B.F.sim(B.F.pvec(**kw(2.0)),*B.args(mu))
a=R.metrics(r,0,len(R.idx)); i=R.metrics(r,0,R.SPLIT); o=R.metrics(r,R.SPLIT,len(R.idx))
print(json.dumps(dict(net=a["net"],dd=a["dd_eq"],pf=a["pf"],is_net=i["net"],oos_net=o["net"],is_dd=i["dd_eq"],oos_dd=o["dd_eq"])))
'''
out=subprocess.run([sys.executable,'-c',code],env=env,capture_output=True,text=True)
print(var, out.stdout.strip().splitlines()[-1] if out.stdout.strip() else out.stderr[-600:])
