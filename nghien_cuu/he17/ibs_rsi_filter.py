# ibs_rsi_filter.py - IBS US500 (R6b: IBS<0,2, thoat khi dong cua > dong cua hom truoc, giu toi da 5 ngay, MA200 tat)
# so voi cac bien the loc/tang co bang xac nhan Connors RSI25 (RSI(4,Wilder) < nguong va Close > SMA200 tren nen tin hieu).
# Du lieu: D1 US500m cua terminal demo (file d1.csv co dong '#SYM'). Chi phi: spread 0,40; swap mua -1,578 USD/lot/dem, x3 thu Sau.
# Lot co so = 1,0 lot co dinh (InpLotCoDinh demo). Khong lai kep.
import sys, json, numpy as np, pandas as pd
CSV = sys.argv[1]; SPREAD = 0.40; SWAP = 1.578; TRI = 4  # thu Sau
def load(sym='US500m'):
    df = pd.read_csv(CSV, header=None, names=['t','o','h','l','c','sp'], dtype=str)
    idx = {s: df.index[df.t=='#'+s][0] for s in ('US500m','XAUUSDm') if (df.t=='#'+s).any()}
    i0 = idx[sym]; later = [v for v in idx.values() if v > i0]; i1 = min(later) if later else len(df)
    d = df.iloc[i0+1:i1].copy()
    for k in d.columns: d[k] = d[k].astype(float)
    d['date'] = pd.to_datetime(d.t.astype('int64'), unit='s')
    return d.set_index('date').drop(columns='t').iloc[:-1]
def rsi_wilder(c, n=4):
    ch = np.diff(c, prepend=np.nan); g = np.where(ch>0, ch, 0.0); l = np.where(ch<0, -ch, 0.0)
    ag = np.full(len(c), np.nan); al = np.full(len(c), np.nan)
    ag[n] = g[1:n+1].mean(); al[n] = l[1:n+1].mean()
    for i in range(n+1, len(c)):
        ag[i] = (ag[i-1]*(n-1)+g[i])/n; al[i] = (al[i-1]*(n-1)+l[i])/n
    r = 100-100/(1+ag/np.where(al==0, np.nan, al)); r[(al==0)&(ag>0)] = 100.0
    return r
def run(d, mode, thr=25.0, lots_up=2.0):
    """mode: 'A' IBS mot minh; 'B' chi lay lenh co xac nhan (RSI<thr & C>SMA200); 'C' co so 1 lot, 2 lot khi xac nhan.
    Xac nhan xet tren nen tin hieu (nen i-1) giong luc EA quyet dinh vao."""
    o=d.o.values;h=d.h.values;l=d.l.values;c=d.c.values;n=len(d); wd=d.index.day_of_week.values
    rsi=rsi_wilder(c); ma=pd.Series(c).rolling(200).mean().values
    def conf(i): return (rsi[i-1] < thr) and (c[i-1] > ma[i-1])
    pnl=np.zeros(n); trades=[]; pos=None; held=0
    for i in range(n):
        if pos is not None:
            held += 1
            sw = -SWAP*pos['lots']*(3 if wd[i-1]==TRI else 1)
            pos['swap'] += sw; pnl[i-1] += sw
            if c[i-1] > c[i-2] or held >= 5:
                xp=o[i]; pnl[i] += (xp-c[i-1])*pos['units']
                trades.append(dict(i0=pos['i0'],i1=i,ep=pos['ep'],xp=xp,units=pos['units'],lots=pos['lots'],swap=pos['swap'],conf=pos['conf'])); pos=None
                continue
            pnl[i] += (c[i]-c[i-1])*pos['units']
        else:
            if i < 205: continue
            rg=h[i-1]-l[i-1]
            if rg<=0 or (c[i-1]-l[i-1])/rg >= 0.20: continue
            cf=conf(i)
            if mode=='B' and not cf: continue
            lots = lots_up if (mode=='C' and cf) else 1.0
            ep=o[i]+SPREAD; units=lots
            pos=dict(i0=i,ep=ep,units=units,lots=lots,swap=0.0,conf=cf); held=0
            pnl[i] += (c[i]-ep)*units
    if pos is not None:
        trades.append(dict(i0=pos['i0'],i1=n-1,ep=pos['ep'],xp=c[-1],units=pos['units'],lots=pos['lots'],swap=pos['swap'],conf=pos['conf'],open=True))
    return trades, pnl
def net(t): return (t['xp']-t['ep'])*t['units'] + t['swap']
def maxdd(p):
    eq=np.cumsum(p); return float((np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max())
def stats(trades,pnl,d,lo=None,hi=None):
    idx=d.index; m=np.ones(len(d),bool)
    if lo is not None: m &= idx>=lo
    if hi is not None: m &= idx<hi
    tt=[t for t in trades if (lo is None or idx[t['i0']]>=lo) and (hi is None or idx[t['i0']]<hi)]
    x=np.array([net(t) for t in tt]) if tt else np.array([0.0])
    p=pnl[m]; dd=maxdd(p); s=float(x.sum())
    gw=x[x>0].sum(); gl=-x[x<0].sum()
    return dict(n=len(tt), wr=float((x>0).mean()) if tt else 0, pf=float(gw/gl) if gl>0 else float('inf'), net=s, dd=dd, ret_dd=(s/dd if dd>0 else float('inf')), exp=float(x.mean()) if tt else 0)
def boot_diff(a,b,nsim=20000,seed=3):
    rng=np.random.default_rng(seed); a=np.asarray(a); b=np.asarray(b)
    obs=a.mean()-b.mean(); diffs=np.empty(nsim)
    for k in range(nsim):
        diffs[k]=rng.choice(a,len(a)).mean()-rng.choice(b,len(b)).mean()
    # permutation (hoan vi nhan)
    pool=np.r_[a,b]; perm=np.empty(nsim)
    for k in range(nsim):
        q=rng.permutation(pool); perm[k]=q[:len(a)].mean()-q[len(a):].mean()
    return dict(n_conf=len(a),n_unconf=len(b),mean_conf=float(a.mean()),mean_unconf=float(b.mean()),diff=float(obs),
                ci95=[float(np.percentile(diffs,2.5)),float(np.percentile(diffs,97.5))],p_perm_one_sided=float((perm>=obs).mean()))
def matched_placebo(trades_all, pnl_unused=None, conf_flags=None, nsim=20000, seed=4):
    pass
if __name__=='__main__':
    d=load(); n=len(d); split=d.index[int(n*0.6)]; out={'range':[str(d.index[0].date()),str(d.index[-1].date()),n],'split':str(split.date())}
    variants=[('A_IBS',('A',25)),('B25',('B',25)),('B30',('B',30)),('B35',('B',35)),('C2x_25',('C',25)),('C2x_30',('C',30))]
    store={}
    for name,(mode,thr) in variants:
        tr,pnl=run(d,mode,thr); store[name]=(tr,pnl)
        out[name]={'full':stats(tr,pnl,d),'is60':stats(tr,pnl,d,hi=split),'oos40':stats(tr,pnl,d,lo=split)}
        out[name]['years']={str(y):round(stats(tr,pnl,d,lo=pd.Timestamp(y,1,1),hi=pd.Timestamp(y+1,1,1))['net']) for y in range(d.index[0].year,d.index[-1].year+1)}
    # kiem y nghia: trong so lenh IBS (A), tap co xac nhan vs khong, theo nguong 25/30/35; loi/lenh tinh tren 1 lot
    trA,_=store['A_IBS']
    for thr in (25,30,35):
        conf=[];unc=[]
        for t in trA:
            key = t['conf'] if thr==25 else None
            # tinh lai co xac nhan theo nguong
            c=d.c.values; rsi=rsi_wilder(c); ma=pd.Series(c).rolling(200).mean().values
            i=t['i0']; cf=(rsi[i-1]<thr) and (c[i-1]>ma[i-1])
            (conf if cf else unc).append(net(t)/t['lots'])
        out[f'sig_{thr}']=boot_diff(conf,unc) if conf and unc else None
        # chia 60/40
        idx=d.index
        for lab,lo,hi in (('is',None,split),('oos',split,None)):
            cc=[];uu=[]
            for t in trA:
                if lo is not None and idx[t['i0']]<lo: continue
                if hi is not None and idx[t['i0']]>=hi: continue
                c=d.c.values; rsi=rsi_wilder(c); ma=pd.Series(c).rolling(200).mean().values
                i=t['i0']; cf=(rsi[i-1]<thr) and (c[i-1]>ma[i-1])
                (cc if cf else uu).append(net(t)/t['lots'])
            out[f'sig_{thr}_{lab}']=boot_diff(cc,uu,nsim=5000) if cc and uu else {'n_conf':len(cc),'n_unconf':len(uu)}
    json.dump(out,open('ibs_rsi_result.json','w'),indent=1,default=float)
    print('done')
