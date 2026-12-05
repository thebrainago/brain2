# Mo phong EA13_US500L (chi mua, theo trend) tren M1 Exness US500m (gia bid, spread trung binh tung phut).
import glob, numpy as np, pandas as pd
from numba import njit
EX='/workspace/brain2-task/exness/data'
def load(sym='US500m'):
    fs=sorted(glob.glob(f'{EX}/{sym}_*_m1.parquet'))
    D=pd.concat([pd.read_parquet(f) for f in fs]); D=D[~D.index.duplicated()].sort_index()
    return D
def ema(x,n): return pd.Series(x).ewm(span=n,adjust=False).mean().values
def prep(D):
    # H1, D1 tu M1; gia tri cua nen DA DONG gan vao M1 tiep theo
    h=D.resample('1h').agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
    d=D.resample('1D').agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
    def atr(b,n):
        tr=np.maximum(b.h-b.l,np.maximum((b.h-b.c.shift()).abs(),(b.l-b.c.shift()).abs())); return tr.rolling(n).mean()
    F={}
    for n in (34,55,100): F[f'eh{n}']=pd.Series(ema(h.c.values,n),h.index)
    F['ch']=h.c; F['ah']=atr(h,14)
    for n in (50,100,200): F[f'ed{n}']=pd.Series(ema(d.c.values,n),d.index)
    F['cd']=d.c; F['ad']=atr(d,14)
    out={}
    for k,s in F.items():
        step='1h' if k in('ch','ah') or k.startswith('eh') else '1D'
        s2=s.copy(); s2.index=s2.index+pd.Timedelta(step)   # chi dung sau khi nen dong
        out[k]=s2.reindex(D.index,method='ffill').values
    hid=(D.index.floor('1h').values.astype('datetime64[h]').astype(np.int64))
    day=(D.index.floor('1D').values.astype('datetime64[D]').astype(np.int64))
    hr=D.index.hour.values; mn=D.index.minute.values; wd=D.index.dayofweek.values
    return out,hid,day,hr,mn,wd

@njit(cache=True)
def run(o,h,l,c,sp,ah,ad,trD,trH,hid,day,hr,mn,wd,
        lot,maxl,chase,chmax,gap,trail,lock,slatr,slpct,eodh,eodm,brk,swap,dayloss,dep,sh=0,eh=24):
    MAXP=64
    op=np.zeros(MAXP); sl=np.zeros(MAXP); act=np.zeros(MAXP,np.bool_)
    n=len(c); bal=dep; eq=np.zeros(n); lastadd=-10**9; peak=dep; mdd=0.0
    gp=0.0; gl=0.0; ntr=0; lasth=-1; lastday=-1; daystart=dep; stopday=-1
    for i in range(n):
        if day[i]!=lastday:
            # swap qua dem (thu 4 x3) cho lenh dang mo
            if lastday>=0:
                k=0
                for j in range(MAXP):
                    if act[j]: k+=1
                m=3.0 if wd[i]==3 else 1.0
                bal-=swap*lot*k*m
            lastday=day[i]; daystart=bal
            for j in range(MAXP):
                if act[j]: daystart+= (c[i-1]-op[j])*lot
        a=ah[i]; A=ad[i]
        if not (a>0 and A>0):
            eq[i]=bal; continue
        nopen=0; s=0.0; hi=0.0
        for j in range(MAXP):
            if act[j]:
                nopen+=1; s+=op[j]
                if op[j]>hi: hi=op[j]
        # 1) SL tung lenh (trailing) bang low
        for j in range(MAXP):
            if act[j] and sl[j]>0 and l[i]<=sl[j]:
                px=min(sl[j],o[i]) if o[i]<sl[j] else sl[j]
                p=(px-op[j])*lot; bal+=p; ntr+=1
                if p>0: gp+=p
                else: gl-=p
                act[j]=False
        nopen=0; s=0.0; hi=0.0; lo=1e18
        for j in range(MAXP):
            if act[j]:
                nopen+=1; s+=op[j]
                if op[j]>hi: hi=op[j]
                if op[j]<lo: lo=op[j]
        closeall=False; cpx=c[i]
        if nopen>0:
            avg=s/nopen
            pnl_low=(l[i]-avg)*lot*nopen
            if eodh>=0 and (hr[i]>eodh or (hr[i]==eodh and mn[i]>=eodm)): closeall=True; cpx=c[i]
            elif slatr>0 and l[i]<=avg-slatr*A: closeall=True; cpx=min(o[i],avg-slatr*A)
            elif slpct>0 and pnl_low<=-slpct/100.0*bal: closeall=True; cpx=avg-slpct/100.0*bal/(lot*nopen); cpx=min(cpx,o[i])
            elif dayloss>0 and (bal+(l[i]-avg)*lot*nopen)<=daystart*(1-dayloss/100.0): closeall=True; cpx=l[i]; stopday=day[i]
            if not closeall and brk and hid[i]!=lasth and trH[i]==0 and trD[i]==0: closeall=True; cpx=o[i]
        if closeall:
            for j in range(MAXP):
                if act[j]:
                    p=(cpx-op[j])*lot; bal+=p; ntr+=1
                    if p>0: gp+=p
                    else: gl-=p
                    act[j]=False
            nopen=0
        # 2) cap nhat trailing bang high
        if trail>0:
            for j in range(MAXP):
                if act[j] and h[i]-op[j]>=lock*a:
                    ns=h[i]-trail*a
                    if ns>op[j] and ns>sl[j]: sl[j]=ns
        lasth=hid[i]
        # 3) vao lenh tai gia dong nen (ask)
        ok = trD[i]==1 and trH[i]==1 and hr[i]>=sh and hr[i]<eh and not (eodh>=0 and hr[i]>=eodh) and stopday!=day[i] and i-lastadd>=gap
        if ok and (nopen+1)*lot<=maxl+1e-9:
            ask=c[i]+sp[i]
            want = nopen==0 or (chase>0 and nopen-1<chmax and ask>=hi+chase*a)
            if want:
                for j in range(MAXP):
                    if not act[j]:
                        act[j]=True; op[j]=ask; sl[j]=0.0; lastadd=i; break
        fl=0.0
        for j in range(MAXP):
            if act[j]: fl+=(l[i]-op[j])*lot
        e=bal+fl; eq[i]=e
        if e>peak: peak=e
        if bal>peak: peak=bal
        if peak-e>mdd: mdd=peak-e
    return bal-dep, mdd, (gp/gl if gl>0 else 99.0), ntr, eq
