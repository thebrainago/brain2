import numpy as np, pandas as pd, itertools, json
from mg2 import manage2
from ds import *
GRID_ATR=dict(A=[0,0.05,0.1,0.2,0.3],B=[0.3,0.5,0.7,1.0,1.5],K=[0,0.1,0.2,0.3,0.5],S=[0.03,0.1])
GRID_R=dict(A=[0,0.05,0.1,0.25],B=[0.3,0.5,0.75,1.0],K=[0,0.05,0.1,0.15,0.25],S=[0.015,0.05])
def cells(G):
    out=[]
    for ia,a in enumerate(G['A']):
        for ib,b in enumerate(G['B']):
            if a>=b: continue
            for ik,k in enumerate(G['K']):
                for isx,s in enumerate(G['S']):
                    if k==0 and isx>0: continue
                    out.append((ia,ib,ik,isx,a,b,k,s))
    return out
def neigh(c,cs):
    S={x[:4] for x in cs}; ia,ib,ik,isx=c[:4]; r=[]
    for d in ((1,0,0,0),(-1,0,0,0),(0,1,0,0),(0,-1,0,0),(0,0,1,0),(0,0,-1,0),(0,0,0,1),(0,0,0,-1)):
        t=(ia+d[0],ib+d[1],ik+d[2],isx+d[3])
        if t in S: r.append(t)
    return r
def stab(df,okcol='ok'):
    m={(r.ia,r.ib,r.ik,r.isx):r[okcol] for _,r in df.iterrows()}; cs=list(m); res=[]
    for c in cs:
        nb=[t for t in neigh(c,[(x[0],x[1],x[2],x[3]) for x in cs])]
        res.append(np.mean([m[t] for t in nb]) if nb else np.nan)
    return res
