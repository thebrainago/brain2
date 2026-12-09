# he17_bt.py - backtest doc lap ung vien he 17 (Connors RSI25) tren D1 cua terminal demo (chi doc CSV xuat tu MT5)
# Luat dong bang theo cuoi_tuan/ea_connors_rsi25. Khong tham so nao duoc chinh sau khi thay ket qua.
import sys, json, numpy as np, pandas as pd
CSV = sys.argv[1]
N_NOTIONAL = 10000.0
CFG = {  # spread co dinh, swap mua USD/lot/dem, contract, ngay nhan 3 (0=Thu2)
 'US500m': dict(spread=0.40, swap=1.578, contract=1.0, tri=4, stopp=10.0),
 'XAUUSDm': dict(spread=0.20, swap=46.92, contract=100.0, tri=2, stopp=8.0),
}
def load(sym):
    df = pd.read_csv(CSV, comment=None, header=None, names=['t','o','h','l','c','sp'], dtype=str)
    # file: dong '#SYM' ngan cach 2 symbol
    idx = {s: df.index[df.t=='#'+s][0] for s in CFG}
    order = sorted(idx, key=idx.get)
    i0 = idx[sym]; nxt = [idx[s] for s in order if idx[s] > i0]
    i1 = nxt[0] if nxt else len(df)
    d = df.iloc[i0+1:i1].copy()
    for k in d.columns: d[k] = d[k].astype(float)
    d['date'] = pd.to_datetime(d.t.astype('int64'), unit='s')
    d = d.set_index('date').drop(columns='t')
    return d.iloc[:-1]  # bo nen D1 hom nay (chua dong)
def rsi_wilder(c, n):
    ch = np.diff(c, prepend=np.nan); g = np.where(ch>0, ch, 0.0); l = np.where(ch<0, -ch, 0.0)
    ag = np.full(len(c), np.nan); al = np.full(len(c), np.nan)
    ag[n] = g[1:n+1].mean(); al[n] = l[1:n+1].mean()
    for i in range(n+1, len(c)):
        ag[i] = (ag[i-1]*(n-1)+g[i])/n; al[i] = (al[i-1]*(n-1)+l[i])/n
    rs = ag/np.where(al==0, np.nan, al); r = 100-100/(1+rs); r[(al==0)&(ag>0)] = 100.0
    return r
def sim(d, sym, entries_fn, exit_fn, spread_mult=1.0, slip=0.0, stopp=0.0, swap_on=True):
    """Quyet dinh tai dau nen i dua tren nen i-1 (giong EA). Vao = open+spread(+slip), thoat = open (bid)."""
    cfg = CFG[sym]; o=d.o.values; l=d.l.values; c=d.c.values; n=len(d)
    wd = d.index.weekday.values
    pnl = np.zeros(n); inpos = np.zeros(n, bool); trades=[]
    pos=None; held=0
    for i in range(n):
        if pos is not None:
            held += 1
            lots = pos['units']/cfg['contract']
            if swap_on:
                sw = -cfg['swap']*lots*(3 if wd[i-1]==cfg['tri'] else 1)
                pos['swap'] += sw; pnl[i-1] += sw
            if exit_fn(i, held):
                xp=o[i]; pnl[i] += (xp-c[i-1])*pos['units']
                trades.append(dict(i0=pos['i0'],i1=i,ep=pos['ep'],xp=xp,units=pos['units'],swap=pos['swap'])); pos=None
                continue   # EA: viec=dong, khong mo lenh moi cung nen
            if pos['stop']>0 and (o[i] <= pos['stop'] or l[i] <= pos['stop']):
                xp=min(o[i],pos['stop']); pnl[i] += (xp-c[i-1])*pos['units']; inpos[i]=True
                trades.append(dict(i0=pos['i0'],i1=i,ep=pos['ep'],xp=xp,units=pos['units'],swap=pos['swap'])); pos=None
                continue
            pnl[i] += (c[i]-c[i-1])*pos['units']; inpos[i]=True
        else:
            if entries_fn(i):
                ep = o[i] + cfg['spread']*spread_mult + slip
                units = N_NOTIONAL/ep
                pos = dict(i0=i, ep=ep, units=units, stop=(ep*(1-stopp/100) if stopp>0 else 0), swap=0.0)
                held=0; inpos[i]=True; pnl[i] += (c[i]-ep)*units
                if pos['stop']>0 and l[i] <= pos['stop']:
                    px=pos['stop']; pnl[i] += (px-c[i])*units
                    trades.append(dict(i0=i,i1=i,ep=ep,xp=px,units=units,swap=0.0)); pos=None
    if pos is not None:
        trades.append(dict(i0=pos['i0'],i1=n-1,ep=pos['ep'],xp=c[-1],units=pos['units'],swap=pos['swap'],open=True))
    return trades, pnl, inpos
def tr_net(t, sym):
    return (t['xp']-t['ep'])*t['units'] + t['swap']
def stats(trades, pnl, d, sym, lo=None, hi=None):
    idx = d.index
    m = np.ones(len(d), bool)
    if lo is not None: m &= idx >= lo
    if hi is not None: m &= idx < hi
    tt = [t for t in trades if (lo is None or idx[t['i0']]>=lo) and (hi is None or idx[t['i0']]<hi)]
    nets = np.array([tr_net(t, sym) for t in tt]) if tt else np.array([])
    p = pnl[m]; eq = np.cumsum(p); dd = (np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max() if len(p) else 0
    gw = nets[nets>0].sum(); gl = -nets[nets<0].sum()
    yrs = max((idx[m][-1]-idx[m][0]).days/365.25, 1e-9) if m.any() else 1
    return dict(n=len(nets), net=float(nets.sum()), pf=float(gw/gl) if gl>0 else float('inf'), wr=float((nets>0).mean()) if len(nets) else 0,
                exp=float(nets.mean()) if len(nets) else 0, exp_pct=float(np.mean([ (t['xp']-t['ep'])/t['ep']*100 for t in tt])) if tt else 0,
                dd=float(dd), dd_pct=float(dd/N_NOTIONAL*100), net_mtm=float(p.sum()), yrs=yrs)
def run_rsi25(d, sym, **kw):
    c = d.c.values; r = rsi_wilder(c, 4); ma = pd.Series(c).rolling(200).mean().values
    def ent(i):
        if i < 205: return False
        return (c[i-1] > ma[i-1]) and (r[i-1] < 25)
    def ex(i, held): return r[i-1] > 55
    return sim(d, sym, ent, ex, **kw), r, ma
def run_ibs(d, sym, kind, **kw):
    o=d.o.values;h=d.h.values;l=d.l.values;c=d.c.values
    ma50 = pd.Series(c).rolling(50).mean().values
    if kind=='us500': ibs_max, mh, usema = 0.20, 5, False
    else: ibs_max, mh, usema = 0.25, 3, True
    def ent(i):
        if i < 205: return False
        rg = h[i-1]-l[i-1]
        if rg<=0 or (c[i-1]-l[i-1])/rg >= ibs_max: return False
        return (not usema) or c[i-1] > ma50[i-1]
    def ex(i, held): return c[i-1] > c[i-2] or held >= mh
    return sim(d, sym, ent, ex, **kw)
def maxdd(p):
    eq=np.cumsum(p); return (np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()
def placebo(d, sym, trades, nsim=4000, seed=1, ma_filter=False):
    rng=np.random.default_rng(seed); cfg=CFG[sym]; o=d.o.values; c=d.c.values; n=len(d); wd=d.index.weekday.values
    holds=[t['i1']-t['i0'] for t in trades]; actual=sum(tr_net(t,sym) for t in trades)
    ma=pd.Series(c).rolling(200).mean().values
    cand = np.arange(205, n-max(holds)-1) if holds else np.array([])
    if ma_filter: cand = cand[c[cand-1] > ma[cand-1]]
    # cum sum swap per bar
    out=np.zeros(nsim)
    for s in range(nsim):
        tot=0.0
        for hd in holds:
            i=rng.choice(cand); j=i+max(hd,1); ep=o[i]+cfg['spread']; units=N_NOTIONAL/ep
            lots=units/cfg['contract']; mult=np.where(wd[i-1:j-1]==cfg['tri'],3,1).sum() if j-1>i-1 else 1
            tot += (o[j]-ep)*units - cfg['swap']*lots*mult
        out[s]=tot
    return actual, float((out>=actual).mean()), float(out.mean())
def mc_dd(p, nsim=3000, blk=20, seed=2):
    rng=np.random.default_rng(seed); n=len(p); dds=np.zeros(nsim); nb=int(np.ceil(n/blk))
    for s in range(nsim):
        st=rng.integers(0,n-blk,nb); q=np.concatenate([p[a:a+blk] for a in st])[:n]; dds[s]=maxdd(q)
    return float(np.percentile(dds,50)), float(np.percentile(dds,95))
if __name__=='__main__':
    res={}
    for sym, kind in (('US500m','us500'),('XAUUSDm','vang')):
        d=load(sym); n=len(d); split=d.index[int(n*0.6)]
        R={}
        (tr,pnl,inp),rsi,ma = run_rsi25(d,sym)
        R['range']=[str(d.index[0].date()), str(d.index[-1].date()), n]
        R['full']=stats(tr,pnl,d,sym); R['is60']=stats(tr,pnl,d,sym,hi=split); R['oos40']=stats(tr,pnl,d,sym,lo=split); R['split']=str(split.date())
        R['years']={str(y): stats(tr,pnl,d,sym,lo=pd.Timestamp(y,1,1),hi=pd.Timestamp(y+1,1,1)) for y in range(d.index[0].year, d.index[-1].year+1)}
        R['exposure']=float(inp.mean()); R['avg_hold']=float(np.mean([t['i1']-t['i0'] for t in tr]))
        R['open_at_end']=any(t.get('open') for t in tr)
        # chi phi khong swap / spread
        R['noswap']=stats(*sim(d,sym,lambda i: i>=205 and d.c.values[i-1]>ma[i-1] and rsi[i-1]<25, lambda i,h: rsi[i-1]>55, swap_on=False)[:2],d,sym)
        (t2,p2,_),_,_=run_rsi25(d,sym,spread_mult=2.0); R['spread2']=stats(t2,p2,d,sym)
        (t3,p3,_),_,_=run_rsi25(d,sym,spread_mult=1.0,slip=(0.5 if sym=='US500m' else 0.3)); R['slip']=stats(t3,p3,d,sym)
        (t4,p4,_),_,_=run_rsi25(d,sym,stopp=CFG[sym]['stopp']); R['stop']=stats(t4,p4,d,sym); R['stop']['pct']=CFG[sym]['stopp']
        act,pv,pm=placebo(d,sym,tr); R['placebo']=dict(actual=act,p=pv,mean_random=pm)
        act,pv2,pm2=placebo(d,sym,tr,ma_filter=True); R['placebo_ma']=dict(actual=act,p=pv2,mean_random=pm2)
        R['mc_dd']=mc_dd(pnl); R['mc_dd_pct']=[x/N_NOTIONAL*100 for x in R['mc_dd']]
        # tuong quan voi IBS
        ti,pi,ii = run_ibs(d,sym,kind)
        R['ibs_stats']=stats(ti,pi,d,sym)
        R['corr_all']=float(np.corrcoef(pnl,pi)[0,1])
        both=(inp|ii); R['corr_activedays']=float(np.corrcoef(pnl[both],pi[both])[0,1]) if both.sum()>5 else None
        R['overlap_days_frac_of_rsi']=float((inp&ii).sum()/max(inp.sum(),1))
        ibs_in_at_entry=0
        for t in tr:
            if ii[t['i0']] or ii[t['i0']-1]: ibs_in_at_entry+=1
        R['entries_with_ibs_open']=ibs_in_at_entry
        R['monthly_corr']=float(np.corrcoef(pd.Series(pnl,index=d.index).resample('ME').sum(), pd.Series(pi,index=d.index).resample('ME').sum())[0,1])
        R['trades']=[dict(entry=str(d.index[t['i0']].date()), exit=str(d.index[t['i1']].date()), net=round(tr_net(t,sym),2), ret_pct=round((t['xp']-t['ep'])/t['ep']*100,3)) for t in tr]
        res[sym]=R
        pd.Series(pnl,index=d.index).to_csv(f'pnl_{sym}.csv')
    # Holm tren 2 symbol
    ps=sorted([(res[s]['placebo']['p'],s) for s in res]); m=len(ps)
    for k,(p,s) in enumerate(ps): res[s]['holm_p']=min(1.0,max(p*(m-k),0))
    json.dump(res,open('he17_result.json','w'),indent=1,default=float)
    print('done')
