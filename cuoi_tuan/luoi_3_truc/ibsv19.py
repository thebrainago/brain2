import sys; sys.path.insert(0,'.')
from core import *
# ---------- datasets ----------
def build_v19():
    P=pair_deals('/workspace/ghep/v19g_r10_deals.csv')
    m1=pd.read_csv('/workspace/sp500_sys/GOLD_i_M1.csv',parse_dates=['time']).set_index('time')
    P=P[P.tin>=m1.index[0]].reset_index(drop=True)
    h1=h1_from(m1[['open','high','low','close']]); atr=atr_at(h1,P.tin.values)
    bi=m1.index.values
    ent=np.searchsorted(bi,P.tin.values.astype('datetime64[ns]'),side='right')-1
    ex=np.searchsorted(bi,P.tout.values.astype('datetime64[ns]'),side='right')-1
    day=(m1.index.view('int64')//(86400*10**9)).astype(np.int64)
    spr=0.25  # gold spread (price units) used in replay of sells; deals already include it
    D=dict(hi=m1.high.values[None,:],lo=m1.low.values[None,:],op=m1.open.values[None,:],av=np.ones((1,len(m1)),np.bool_),day=day,
      atr=atr,ent=ent,ex=ex,dir=P.dir.values.astype(np.int64),vol=P.vol.values,pin=P.pin.values,net=P.net.values,ast=np.zeros(len(P),np.int64),
      SPR=np.array([spr]),PV=np.array([100.0]),SWB=np.array([46.92]),tin=P.tin,idx=m1.index,um=2.0)
    return D
def build_ibs():
    P=pair_deals('/workspace/ghep/ibs_h5_deals.csv'); h=load_us500_h1()
    atr=atr_at(h,P.tin.values); bi=h.index.values
    ent=np.searchsorted(bi,P.tin.values.astype('datetime64[ns]'),side='right')-1
    ex=np.searchsorted(bi,P.tout.values.astype('datetime64[ns]'),side='right')-1
    day=(h.index.view('int64')//(86400*10**9)).astype(np.int64)
    # base: fixed 1.0 lot, Exness-like swap -1.578/lot/night (calendar nights), spread already in deal prices
    nights=np.array([ (np.datetime64(b,'D')-np.datetime64(a,'D')).astype(int) for a,b in zip(P.tin.values,P.tout.values)])
    net=(P.pout.values-P.pin.values)*1.0-1.578*nights
    D=dict(hi=h.high.values[None,:],lo=h.low.values[None,:],op=h.open.values[None,:],av=np.ones((1,len(h)),np.bool_),day=day,
      atr=atr,ent=ent,ex=ex,dir=np.ones(len(P),np.int64),vol=np.ones(len(P)),pin=P.pin.values,net=net,ast=np.zeros(len(P),np.int64),
      SPR=np.array([0.0]),PV=np.array([1.0]),SWB=np.array([1.578]),tin=P.tin,idx=h.index,um=1.0)
    return D
def run_cfg(D,A,B,K,S,slip):
    n=len(D['dir']); idxs=np.where(np.isfinite(D['atr'])&(D['ent']>=0))[0].astype(np.int64)
    return manage2(idxs,A,B,K,S,D['um'],slip,D['hi'],D['lo'],D['op'],D['av'],np.nan_to_num(D['atr']),D['ent'],D['ex'],D['dir'],D['vol'],D['pin'],D['net'],D['ast'],D['day'],D['SPR'],D['PV'],D['SWB'])
def stand(net,mask,t_idx,split,mfe_usd):
    n=net[mask]; gl=-n[n<0].sum(); tin=t_idx[mask]
    eq=np.cumsum(n); dd=float((np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()) if len(n) else 0
    isn=n[tin<split].sum(); big=mfe_usd[mask]>0
    return dict(n=int(mask.sum()),net=float(n.sum()),PF=float(n[n>0].sum()/gl) if gl>0 else 99.0,win=float((n>0).mean()*100),dd=dd,IS=float(isn),OOS=float(n.sum()-isn),
        kept=float(n[big].sum()/mfe_usd[mask][big].sum()*100) if big.any() else np.nan)
def grid_ds(name,D,G,split,slip):
    ok=np.isfinite(D['atr'])&(D['ent']>=0); tin=D['tin'].values
    ex0,n0,mfe0,_=run_cfg(D,0,1e9,0,0,slip); mfe_usd=mfe0*D['vol']*D['PV'][D['ast']]
    base=stand(D['net'],ok,tin,split,mfe_usd); rows=[dict(cell='BASE',**base)]
    for c in cells(G):
        ia,ib,ik,isx,a,b,k,s=c
        ex,net,_,hit=run_cfg(D,a,b,k,s,slip)
        r=stand(net,ok,tin,split,mfe_usd); r.update(ia=ia,ib=ib,ik=ik,isx=isx,A=a,B=b,K=k,S=s,hits=int(hit.sum()),d_net=r['net']-base['net'],d_IS=r['IS']-base['IS'],d_OOS=r['OOS']-base['OOS'],d_dd=r['dd']-base['dd'])
        r['ok']=int(r['d_IS']>0 and r['d_OOS']>0 and r['dd']<=base['dd']*1.02+1e-9); rows.append(r)
    df=pd.DataFrame(rows); g=df[df.cell!='BASE'].copy(); g['stab']=stab(g); df=pd.concat([df[df.cell=='BASE'],g]); df.insert(0,'ds',name); return df
if __name__=='__main__':
    out=[]
    D=build_v19(); print('V19 positions',len(D['dir']),'with ATR',int(np.isfinite(D['atr']).sum()),D['tin'].min(),D['tin'].max())
    mid=D['tin'].sort_values().iloc[len(D['tin'])//2]; print('V19 split',mid)
    out.append(grid_ds('V19',D,GRID_R,np.datetime64(mid),0.2))
    D=build_ibs(); print('IBS positions',len(D['dir']),int(np.isfinite(D['atr']).sum()))
    out.append(grid_ds('IBS_US500',D,GRID_ATR,np.datetime64('2024-01-01'),0.2))
    D2=D; 
    pd.concat(out).to_csv('v19_ibs_grid.csv',index=False)
    for df in out:
        b=df[df.cell=='BASE'].iloc[0]; print(df.ds.iloc[0],'BASE',{k:round(b[k],1) for k in ('n','net','PF','win','dd','IS','OOS','kept')})
        g=df[df.cell!='BASE']; print(' cells',len(g),'ok',int(g.ok.sum()))
        print(g.sort_values('d_net',ascending=False).head(6)[['A','B','K','S','net','d_net','d_IS','d_OOS','dd','PF','win','kept','hits','ok','stab']].round(2).to_string(index=False))
