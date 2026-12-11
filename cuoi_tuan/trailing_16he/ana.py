import pandas as pd, numpy as np, json, glob
D=pd.concat([pd.read_csv(f) for f in glob.glob('out/grid_*.csv')])
B=D[D.kieu=='KHONG'].iloc[0]
for c in ('net','IS','OOS','DD'): D['d_'+c]=D[c]-B[c]
D['ok']=(D.d_IS>0)&(D.d_OOS>0)&(D.DD<=B.DD*1.02)
# neighbour support for trail grid
def nb(r):
    if r.kieu!='trail': return np.nan
    c=json.loads(r.cfg); A=[0.3,0.5,0.7,1.0,1.5,2.0]; Dd=[0.1,0.2,0.3,0.5,0.75,1.0]
    ia=A.index(c[1]); idd=Dd.index(c[2]); n=0; k=0
    for da,dd in ((-1,0),(1,0),(0,-1),(0,1)):
        j=ia+da; l=idd+dd
        if 0<=j<6 and 0<=l<6:
            k+=1; x=D[(D.he==r.he)&(D.cfg==json.dumps([1,A[j],Dd[l],0,0]))]
            n+=int(x.ok.iloc[0])
    return f'{n}/{k}'
D['lan_can']=D.apply(nb,axis=1)
D.to_csv('out/grid_all.csv',index=False)
pd.set_option('display.width',250)
cols=['he','kieu','cfg','net','d_net','d_IS','d_OOS','DD','PF','net_rieng','PF_rieng','win_rieng','giu_dinh','lan_can']
for h,g in D.groupby('he'):
    base=g[g.kieu=='KHONG'][['net_rieng','PF_rieng','win_rieng','giu_dinh']].iloc[0].to_dict()
    print('\n==',h,'goc rieng',base, 'n',g.n.iloc[0])
    print(g[g.ok].sort_values('d_net',ascending=False)[cols].head(6).to_string(index=False))
    # best by kieu
    print(g.sort_values('d_net',ascending=False).groupby('kieu').head(1)[['kieu','cfg','d_net','d_IS','d_OOS','DD']].to_string(index=False))
