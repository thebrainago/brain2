# -*- coding: utf-8 -*-
"""se_feat.py - doc DOC-CHI Fxaurum TickDb (*.tick, FXTK) -> dac trung order-flow theo phut. Phan DT/CFG/load/process sao chep NGUYEN VAN feat_v3.py (nghien cuu),
de dac trung live giong het backtest. Khong bao gio ghi vao TickDb. Khong goi syncTicks/syncHistory. Doc duoi file de cap nhat nhanh.
"""
import os, glob, json, time, numpy as np, pandas as pd
SRC=os.environ.get("SE_TICKDB", os.path.join(os.environ.get("LOCALAPPDATA", r"C:\Users\Administrator\AppData\Local"), "FxaurumRithmic", "TickDb"))
DT=np.dtype([('ts','<u8'),('px','<f8'),('q','<u4'),('sd','u1'),('ets','<u8'),('id','<u8')])
# sym: (tick, [big thresholds q1<q2<q3])
CFG={'CME.ESH7':(0.25,[10,30,100]),'CME.ESZ6':(0.25,[10,30,100]),'COMEX.GCZ6':(0.1,[3,8,25]),'CME.NQZ6':(0.25,[5,15,50]),'COMEX.GCG7':(0.1,[3,8,25])}
def load(fn):
    b=open(fn,'rb').read(); assert b[:4]==b'FXTK'
    n=(len(b)-32)//37
    return np.frombuffer(b,dtype=DT,count=n,offset=32)
def one(args):
    sym,fn=args; tk,th=CFG[sym]
    a=load(fn); a=a[(a['sd']==66)|(a['sd']==83)]; a=a[(a['px']>0)&(a['q']>0)]
    if len(a)==0: return None
    d=pd.DataFrame({'ts':a['ts'].astype('int64'),'px':a['px'],'q':a['q'].astype('int64'),'buy':a['sd']==66,'id':a['id'].astype('int64')})
    d=d.drop_duplicates(subset=['ts','id','px','q','buy']).sort_values('ts',kind='stable').reset_index(drop=True)
    return process(d,tk,th,os.path.basename(fn)[:8])
def process(d,tk,th,day):
    d['m']=d.ts//60000*60000
    d['p']=(d.px/tk).round().astype('int64')
    b=d.buy.values; q=d.q.values
    d['bv']=np.where(b,q,0); d['sv']=np.where(b,0,q); d['pq']=d.px*d.q
    for i,t in enumerate(th,1):
        g=q>=t; d[f'b{i}v']=np.where(g&b,q,0); d[f's{i}v']=np.where(g&~b,q,0)
        d[f'b{i}n']=(g&b).astype(np.int32); d[f's{i}n']=(g&~b).astype(np.int32)
    # sweep: same ms + same side spanning >=3 ticks
    g=d.groupby(['ts','buy']).agg(lo=('p','min'),hi=('p','max'),qq=('q','sum')).reset_index()
    g=g[(g.hi-g.lo)>=3].copy(); g['m']=g.ts//60000*60000
    g['swb_n']=g.buy.astype(int); g['sws_n']=(~g.buy).astype(int); g['swb_q']=np.where(g.buy,g.qq,0); g['sws_q']=np.where(g.buy,0,g.qq)
    sw=g.groupby('m')[['swb_n','sws_n','swb_q','sws_q']].sum()
    agg=dict(o=('px','first'),h=('px','max'),l=('px','min'),c=('px','last'),vol=('q','sum'),bv=('bv','sum'),sv=('sv','sum'),n=('q','size'),maxq=('q','max'),pq=('pq','sum'))
    for i in range(1,len(th)+1):
        for k in ('b','s'):
            agg[f'{k}{i}v']=(f'{k}{i}v','sum'); agg[f'{k}{i}n']=(f'{k}{i}n','sum')
    m=d.groupby('m').agg(**agg).join(sw)
    # footprint per (m,p)
    f=d.groupby(['m','p']).agg(bv=('bv','sum'),sv=('sv','sum')).reset_index()  # bv = ask-lift vol (aggressive buy), sv = bid-hit vol
    # buy imbalance at p: bv[p] vs sv[p-1] ; sell imbalance at p: sv[p] vs bv[p+1]
    key=f.set_index(['m','p'])
    sv_below=key.sv.reindex(pd.MultiIndex.from_arrays([f.m,f.p-1])).values
    bv_above=key.bv.reindex(pd.MultiIndex.from_arrays([f.m,f.p+1])).values
    sv_below=np.nan_to_num(sv_below); bv_above=np.nan_to_num(bv_above)
    thr=3.0; minv=max(1,th[0]//2)
    f['bimb']=((f.bv>=thr*np.maximum(sv_below,0.5))&(f.bv>=minv)).astype(int)
    f['simb']=((f.sv>=thr*np.maximum(bv_above,0.5))&(f.sv>=minv)).astype(int)
    # stacked (>=3 consecutive levels)
    def stacked(col):
        f2=f[['m','p',col]].copy(); f2['g']=(f2[col]!=f2[col].shift())|(f2.m!=f2.m.shift())|(f2.p!=f2.p.shift()+1)
        f2['gid']=f2.g.cumsum(); run=f2.groupby('gid')[col].transform('sum')
        f2['st']=((f2[col]==1)&(run>=3)).astype(int); return f2.groupby('m').st.sum()
    fm=f.groupby('m').agg(bimb=('bimb','sum'),simb=('simb','sum'),lv=('p','size'))
    fm['bstk']=stacked('bimb'); fm['sstk']=stacked('simb')
    # unfinished: ask vol at high, bid vol at low
    hi=f.loc[f.groupby('m').p.idxmax()].set_index('m'); lo=f.loc[f.groupby('m').p.idxmin()].set_index('m')
    fm['ask_at_hi']=hi.bv; fm['bid_at_hi']=hi.sv; fm['ask_at_lo']=lo.bv; fm['bid_at_lo']=lo.sv
    # minute POC and delta at poc
    f['v']=f.bv+f.sv; pocr=f.loc[f.groupby('m').v.idxmax()].set_index('m'); fm['poc']=pocr.p*tk; fm['poc_v']=pocr.v
    m=m.join(fm)
    # profile (session-file day)
    pr=f.groupby('p').agg(bv=('bv','sum'),sv=('sv','sum')).reset_index(); pr['file_day']=day; pr['px']=pr.p*tk
    return m, pr[['file_day','px','bv','sv']], (day,len(d))


# ------------------------------------------------------------------ ben duoi la phan moi (khong thay doi logic process)
HERE=os.path.dirname(os.path.abspath(__file__)); CACHE=os.path.join(HERE,'cache'); os.makedirs(CACHE,exist_ok=True)
AGG_SUM=None
def _recs(fn):
    b=open(fn,'rb').read()
    if b[:4]!=b'FXTK': return None
    n=(len(b)-32)//37
    return np.frombuffer(b,dtype=DT,count=n,offset=32)
def _feat_from_recs(sym,a,day):
    a=a[(a['sd']==66)|(a['sd']==83)]; a=a[(a['px']>0)&(a['q']>0)]
    if len(a)==0: return None
    tk,th=CFG[sym]
    d=pd.DataFrame({'ts':a['ts'].astype('int64'),'px':a['px'],'q':a['q'].astype('int64'),'buy':a['sd']==66,'id':a['id'].astype('int64')})
    d=d.drop_duplicates(subset=['ts','id','px','q','buy']).sort_values('ts',kind='stable').reset_index(drop=True)
    m,pr,_=process(d,tk,th,day)
    return m
def _merge_minutes(frames):
    M=pd.concat(frames)
    sums=[c for c in M.columns if c not in('o','h','l','c','maxq','l','poc','poc_v','ask_at_hi','bid_at_hi','ask_at_lo','bid_at_lo')]
    M=M.groupby(level=0).agg({c:('first' if c=='o' else 'last' if c in('c','poc','poc_v','ask_at_hi','bid_at_hi','ask_at_lo','bid_at_lo') else 'max' if c in('h','maxq') else 'min' if c=='l' else 'sum') for c in M.columns})
    M=M.fillna(0); M.index.name='ts_ms'; M['time_utc']=pd.to_datetime(M.index,unit='ms',utc=True)
    return M
class MinuteFeed:
    """Dac trung theo phut cua 1 hop dong. Cache theo ngay-file; file cuoi (dang ghi) chi parse lai phan duoi."""
    def __init__(self,sym,days=24):
        self.sym=sym; self.days=days; self.dir=os.path.join(SRC,sym); self.day={}   # day -> dict(M=DataFrame,size=int,rows=int)
    def files(self):
        fs=sorted(glob.glob(os.path.join(self.dir,'*.tick')))
        return fs[-(self.days+3):]
    def refresh(self,upto_ms=None):
        """cap nhat cache; upto_ms: bo qua tick sau moc nay (replay). Tra ve so file doi."""
        ch=0
        for fn in self.files():
            day=os.path.basename(fn)[:8]
            try: sz=os.path.getsize(fn)
            except Exception: continue
            c=self.day.get(day)
            if c is not None and c['size']==sz and upto_ms is None: continue
            a=_recs(fn)
            if a is None or len(a)==0: continue
            if upto_ms is not None: a=a[a['ts']<=upto_ms]
            m=_feat_from_recs(self.sym,a,day)
            if m is None: continue
            self.day[day]=dict(M=_merge_minutes([m]),size=sz,rows=len(a)); ch+=1
        return ch
    def last_tick_ms(self):
        fs=self.files()
        if not fs: return None
        a=_recs(fs[-1])
        return None if a is None or len(a)==0 else int(a['ts'].max())
    def frame(self):
        fr=[v['M'].drop(columns='time_utc',errors='ignore') for k,v in sorted(self.day.items())]
        if not fr: return None
        M=_merge_minutes(fr); M.index=pd.DatetimeIndex(M.time_utc); return M.drop(columns='time_utc')
def sess_label(idx): return (idx.tz_convert('America/New_York')+pd.Timedelta(hours=6)).strftime('%Y%m%d')
def choose(segs):
    """sao chep prep_v3.choose: moi ngay giao dich chon hop dong volume lon hon, theo thu tu don dieu."""
    vols=[]
    for d,n in segs:
        s=d.vol.groupby(sess_label(d.index)).sum(); vols.append(s.rename(n))
    V_=pd.concat(vols,axis=1).fillna(0).sort_index()
    pick=[]; cur=0
    for day,row in V_.iterrows():
        nxt=cur+1
        while nxt<len(segs) and row.iloc[nxt]>row.iloc[cur]: cur=nxt; nxt=cur+1
        pick.append(cur)
    return pd.Series(pick,index=V_.index),V_
def stitch(segs):
    """sao chep prep_v3.stitch"""
    segs=[(d,n) for d,n in segs if d is not None and len(d)]
    if len(segs)==1: return segs[0][0].copy(),None,None
    P,V_=choose(segs); parts=[]
    for k,(d,n) in enumerate(segs):
        lab=pd.Series(sess_label(d.index),index=d.index); m=lab.map(P)
        parts.append(d[(m==k).values])
    out=pd.concat(parts).sort_index(); out=out[~out.index.duplicated()]
    return out,P,V_
