# NV-006: kiem luoi 3 truc tren TICK that Exness (bid/ask) cho 12 he r5L, 06-11/2026. Chay tren may nha, multiprocessing, uu tien thap.
import os, sys, numpy as np, pandas as pd, itertools
from multiprocessing import Pool
TK=r'E:\exness_ticks'; DT=[('msc','<i8'),('bid','<f8'),('ask','<f8')]
SYM={0:'XAUUSDm',1:'US500m'}; PV={0:100.0,1:1.0}; SWB={0:46.92,1:1.578}
CELLS=[(A,B,K) for A in (0,0.05,0.2) for B in (0.3,0.5,0.7,1.0,1.5) for K in (0,0.1,0.2,0.3,0.5) if A<B]
_mm={}
def ticks(a,y,m):
    k=(a,y,m)
    if k not in _mm:
        f=os.path.join(TK,f'{SYM[a]}_{y}_{m:02d}.bin'); _mm[k]=np.memmap(f,dtype=DT,mode='r') if os.path.exists(f) else None
    return _mm[k]
def to_ms(ts,a):
    t=pd.Timestamp(ts)
    if False:  # tin/tout trong pos12 da la UTC (kiem: lech gia vang trung vi 0,05, MAD 0,19)
        ny=t.tz_localize(None)-pd.Timedelta(hours=7); utc=ny.tz_localize('America/New_York').tz_convert('UTC').tz_localize(None); t=utc
    return int(t.value//10**6)
def window(a,t0,t1):
    out=[]
    for p in pd.period_range(pd.Timestamp(t0,unit='ms').to_period('M'),pd.Timestamp(t1,unit='ms').to_period('M'),freq='M'):
        mm=ticks(a,p.year,p.month)
        if mm is None: continue
        i0=np.searchsorted(mm['msc'],t0); i1=np.searchsorted(mm['msc'],t1)
        if i1>i0: out.append(np.array(mm[i0:i1]))
    return np.concatenate(out) if out else None
def work(rows):
    os.nice(0) if hasattr(os,'nice') else None
    res=[]
    for r in rows:
        a=int(r['asset']); d=int(r['dir']); u=float(r['atr_e'])
        t0=to_ms(r['tin'],a); t1=to_ms(r['tout'],a); w=window(a,t0,t1)
        nights=(pd.Timestamp(r['tout']).normalize()-pd.Timestamp(r['tin']).normalize()).days
        base=float(r['net']); out=[base]
        if w is None or len(w)<2 or u<=0 or not np.isfinite(u):
            res.append((r['i'],out*0+[base]*(len(CELLS)+1),0.0,0)); continue
        pin=w['ask'][0] if d>0 else w['bid'][0]
        fav=(w['bid']-pin) if d>0 else (pin-w['ask'])
        pk=np.maximum.accumulate(fav); mfe=float(pk[-1])
        for A,B,K in CELLS:
            tr=np.flatnonzero(pk>=B*u)
            if len(tr)==0: out.append(base); continue
            j0=tr[0]; sl=np.full(len(fav)-j0,A*u)
            if K>0: sl=np.maximum(sl,pk[j0:]-K*u)
            # SL dat tu tick truoc, kiem tu tick sau
            hit=np.flatnonzero(fav[j0+1:]<=sl[:-1])
            if len(hit)==0: out.append(base); continue
            px=fav[j0+1+hit[0]]
            out.append(px*float(r['vol'])*PV[a]-(SWB[a]*nights*float(r['vol']) if d>0 else 0.0))
        res.append((r['i'],out,mfe*float(r['vol'])*PV[a],len(w)))
    return res
if __name__=='__main__':
    try:
        import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)  # BELOW_NORMAL
    except Exception: pass
    P=pd.read_csv(sys.argv[1]); P['i']=range(len(P)); recs=P.to_dict('records')
    chunks=[recs[k::72] for k in range(72)]
    with Pool(int(sys.argv[2]) if len(sys.argv)>2 else 18) as pool:
        R=[x for part in pool.imap_unordered(work,chunks) for x in part]
    R.sort(key=lambda x:x[0])
    cols=['BASE']+[f'{A}/{B}/{K}' for A,B,K in CELLS]
    M=pd.DataFrame([x[1] for x in R],columns=cols); M['mfe']=[x[2] for x in R]; M['nticks']=[x[3] for x in R]
    pd.concat([P.reset_index(drop=True),M],axis=1).to_csv(sys.argv[3],index=False); print('done',len(M),'ticks',int(M.nticks.sum()))
