# -*- coding: utf-8 -*-
"""se_signals.py - sao chep NGUYEN VAN ham tin hieu tu code nghien cuu (bt_3m/v3/code: sig_v3, newsig, newsig2, newsig3, newsig4, newsig5, combo, cands)
de bo phat tin hieu live khop dinh nghia backtest. KHONG sua logic. Chi them: PROGS (dinh nghia xs1-xs10) + build_all(D) giong cands.build_sig / sc6 / mk_v7.
"""
import numpy as np, pandas as pd, itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import se_sig_v3 as S
class _NS: pass
N=_NS(); N2=_NS(); C=_NS()
def cool(s,n=10):
    out=np.zeros_like(s); last=-10**9
    for i in np.nonzero(s)[0]:
        if i-last>=n: out[i]=s[i]; last=i
    return out

N.cool=cool

def cross(c): c=np.asarray(c,bool); return c&~np.r_[False,c[:-1]]

N2.cross=cross

cross=N2.cross

def specs1(D):
    C=D.close.values;H=D.high.values;L=D.low.values; g=lambda k: np.nan_to_num(D[k].values); d15=g('d15z'); d30=g('d30z'); atr=np.nan_to_num(D.atrh1.values)+1e-9
    out={}
    def mk(up,dn): return cool((cross(up).astype(np.int64)-cross(dn).astype(np.int64)))
    nh,nl=D.nyor_hi.values,D.nyor_lo.values
    out['orbd_mom']=mk((C>nh)&(d15>0.5),(C<nl)&(d15<-0.5)); out['orbd_fade']=mk((H>nh)&(C<nh)&(d15<-0.5)&~np.isnan(nh),(L<nl)&(C>nl)&(d15>0.5)&~np.isnan(nl))
    out['orbd_fade']=-0*out['orbd_fade']+out['orbd_fade']*0+ (cool(cross((H>nh)&(C<nh)&(d15<-0.5)&~np.isnan(nh)).astype(np.int64)*-1+cross((L<nl)&(C>nl)&(d15>0.5)&~np.isnan(nl)).astype(np.int64)))
    ph,pl=D.pdH.values,D.pdL.values
    out['pd_sweep_flow']=cool(-cross((H>ph)&(C<ph)&(d15<0)).astype(np.int64)+cross((L<pl)&(C>pl)&(d15>0)).astype(np.int64))
    out['pd_break_flow']=mk((C>ph)&(d15>1),(C<pl)&(d15<-1))
    dev=(C-D.poc_p.values)/atr
    for th in (1.2,2.0): out[f'poc_rev_{th}']=cool(-cross((dev>th)&(d15<0)).astype(np.int64)+cross((dev<-th)&(d15>0)).astype(np.int64))
    vz=g('vwap_z')
    for th in (2.2,3.0): out[f'vwapflow_{th}']=cool(-cross((vz>th)&(d15<-0.5)).astype(np.int64)+cross((vz<-th)&(d15>0.5)).astype(np.int64))
    side=D.ema55_side.values; ah,al=D.as_hi.values,D.as_lo.values; lh,ll=D.lnor_hi.values,D.lnor_lo.values
    out['asia_break_trend']=mk((C>ah)&(side>0),(C<al)&(side<0)); out['lnor_break_trend']=mk((C>lh)&(side>0),(C<ll)&(side<0))
    out['asia_fail']=cool(-cross((H>ah)&(C<ah)).astype(np.int64)+cross((L<al)&(C>al)).astype(np.int64))
    vr=g('vr5'); out['volspike_fade']=cool(-cross((vr>3)&(C>D.open.values)&(d15<0)).astype(np.int64)+cross((vr>3)&(C<D.open.values)&(d15>0)).astype(np.int64))
    return {k:np.nan_to_num(v).astype(np.int64) for k,v in out.items()}

def specs2(D):
    C=D.close.values;H=D.high.values;L=D.low.values;O=D.open.values; g=lambda k: np.nan_to_num(D[k].values); d15=g('d15z'); d30=g('d30z'); side=D.ema55_side.values
    cool=N.cool; out={}
    def mk(up,dn): return cool(cross(up).astype(np.int64)-cross(dn).astype(np.int64))
    def fade(hi,lo): return cool(-cross(hi).astype(np.int64)+cross(lo).astype(np.int64))
    step=50.0; R=np.round(np.r_[C[0],C[:-1]]/step)*step
    for st in (25.0,50.0):
        R=np.round(np.r_[C[0],C[:-1]]/st)*st
        out[f'rnd_sweep_{int(st)}']=fade((H>R)&(C<R)&(d15<0)&(np.r_[C[0],C[:-1]]<R),(L<R)&(C>R)&(d15>0)&(np.r_[C[0],C[:-1]]>R))
        out[f'rnd_break_{int(st)}']=mk((C>R)&(np.r_[C[0],C[:-1]]<=R)&(d15>0.5),(C<R)&(np.r_[C[0],C[:-1]]>=R)&(d15<-0.5))
    # prior-week high/low (UTC week)
    wk=D.index.to_period('W'); gh=pd.Series(H,index=D.index).groupby(wk).max(); gl=pd.Series(L,index=D.index).groupby(wk).min()
    pwh=pd.Series(wk).map(gh.shift(1)).values; pwl=pd.Series(wk).map(gl.shift(1)).values
    out['pw_break_flow']=mk((C>pwh)&(d15>0.5),(C<pwl)&(d15<-0.5)); out['pw_sweep_flow']=fade((H>pwh)&(C<pwh)&(d15<0),(L<pwl)&(C>pwl)&(d15>0))
    # cvd divergence: new 60-min price extreme but cvd60 below its previous 60-min extreme
    hi60=pd.Series(H).rolling(60).max().shift(1).values; lo60=pd.Series(L).rolling(60).min().shift(1).values
    cv=pd.Series(g('cvd60')); cvhi=cv.rolling(60).max().shift(1).values; cvlo=cv.rolling(60).min().shift(1).values
    out['div_fade']=fade((H>hi60)&(cv.values<cvhi*0.9+0.1*cvlo)&(d15<0),(L<lo60)&(cv.values>cvlo*0.9+0.1*cvhi)&(d15>0))
    out['div_mom']=mk((H>hi60)&(cv.values>=cvhi)&(d15>0.5),(L<lo60)&(cv.values<=cvlo)&(d15<-0.5))
    # squeeze breakout (ATR5 low percentile over 500 bars) with 30m high/low break + flow
    a5=pd.Series(g('atr5')); pr=a5.rolling(500).rank(pct=True).shift(1).values; h30=D.hi30.shift(1).values; l30=D.lo30.shift(1).values
    sq=pr<0.25
    out['squeeze_break']=mk(sq&(C>h30)&(d15>0.3),sq&(C<l30)&(d15<-0.3))
    # trend pullback with flow: ema55 side + pullback through ema20 + flow resumes
    e20=D.ema20.values
    out['pb_flow']=mk((side>0)&(C>e20)&(np.r_[C[0],C[:-1]]<=np.r_[e20[0],e20[:-1]])&(d15>0),(side<0)&(C<e20)&(np.r_[C[0],C[:-1]]>=np.r_[e20[0],e20[:-1]])&(d15<0))
    # basis z (futures-CFD basis) extreme -> fade CFD vs vwap_cfd
    bs=pd.Series(g('basis')); z=((bs-bs.rolling(600).mean())/(bs.rolling(600).std()+1e-9)).fillna(0).values
    out['basis_rev']=fade((z>2.0)&(d15<0),(z<-2.0)&(d15>0)); out['basis_mom']=mk((z>2.0)&(d15>0.5),(z<-2.0)&(d15<-0.5))
    # day-extension fail: late-session break of today's high/low that fails
    out['day_ext_fail']=fade((H>D.dH.shift(1).values)&(C<D.dH.shift(1).values)&(d15<0),(L<D.dL.shift(1).values)&(C>D.dL.shift(1).values)&(d15>0))
    # ibs of prior day: bias continuation at London open
    ib=D.ibs_prev.values; hr=D.hour.values; first=(hr==8)&(np.r_[0,hr[:-1]]!=8)
    out['ibs_rev']=cool(first*(ib<0.2)*1-(first*(ib>0.8)*1))
    return {k:np.nan_to_num(v).astype(np.int64) for k,v in out.items()}

def specs3(D):
    C=D.close.values;H=D.high.values;L=D.low.values;O=D.open.values; g=lambda k: np.nan_to_num(D[k].values); cool=N.cool; out={}
    d15=g('d15z'); hr=D.hour.values; mi=D.minute.values
    def mk(up,dn): return cool(cross(up).astype(np.int64)-cross(dn).astype(np.int64))
    for nm in ('g1_15z','g2_15z','g3_15z','sw30z','fz15z','ar15z','ad15z','imb15z'):
        z=g(nm)
        for th in (2.0,3.0):
            out[f'{nm}_mom{th}']=mk(z>th,z<-th); out[f'{nm}_fade{th}']=mk(z<-th,z>th)
    # news drift / fade 10 min after news bar
    nw=D.news.values.astype(bool); lag=np.r_[np.zeros(10,bool),nw[:-10]]; ret10=C-pd.Series(C).shift(10).values
    out['news_mom']=mk(lag&(ret10>0)&(d15>0),lag&(ret10<0)&(d15<0)); out['news_fade']=mk(lag&(ret10<0)&(d15>0),lag&(ret10>0)&(d15<0))
    # session open drives: first 30 min of London (08:00-08:30 utc-ish via hour) direction continuation at +30m / fade
    sess=((hr==8)&(mi==30))|((hr==13)&(mi==0)); r30=C-pd.Series(O).shift(30).values
    out['open_drive']=cool(sess*np.sign(np.nan_to_num(r30))*(np.abs(d15)>0.5)).astype(np.int64); out['open_fade']=-out['open_drive']
    vc=D.vwap_cfd.values; px=C; out['vwap_cross_flow']=mk((px>vc)&(np.r_[px[0],px[:-1]]<=np.r_[vc[0],vc[:-1]])&(d15>0.5),(px<vc)&(np.r_[px[0],px[:-1]]>=np.r_[vc[0],vc[:-1]])&(d15<-0.5))
    hi60=pd.Series(H).rolling(60).max().shift(1).values; lo60=pd.Series(L).rolling(60).min().shift(1).values
    out['hl60_break_flow']=mk((C>hi60)&(d15>0.5),(C<lo60)&(d15<-0.5)); out['hl60_sweep_flow']=cool(-cross((H>hi60)&(C<hi60)&(d15<0)).astype(np.int64)+cross((L<lo60)&(C>lo60)&(d15>0)).astype(np.int64))
    return {k:np.nan_to_num(v).astype(np.int64) for k,v in out.items()}

def first_per_day(s,day):
    out=np.zeros_like(s); seen=set()
    for i in np.nonzero(s)[0]:
        k=(day[i],int(np.sign(s[i])))
        if k not in seen: seen.add(k); out[i]=s[i]
    return out

def specs4(D):
    C=D.close.values;H=D.high.values;L=D.low.values;O=D.open.values; g=lambda k: np.nan_to_num(D[k].values); out={}
    d15=g('d15z'); atr=np.nan_to_num(D.atrh1.values)+1e-9; a5=np.nan_to_num(D.atr5.values)+1e-9; day=D.nyday.values
    def mk(up,dn): return cool(cross(up).astype(np.int64)-cross(dn).astype(np.int64))
    # 1 naked prior-day POC first touch (fade = reject, break = through with flow)
    p=D.poc_p.values; dh=D.dH.values; dl=D.dL.values; naked=(p<dh)==False; nk=~((dl<=p)&(dh>=p))  # not yet touched today (excl current bar)
    tu=(H>=p)&(L<=p)&nk&~np.isnan(p)
    frm_above=C>p
    out['npoc_fade']=cool(np.where(tu&(np.r_[C[0],C[:-1]]>p)&(d15>0),1,np.where(tu&(np.r_[C[0],C[:-1]]<p)&(d15<0),-1,0)))
    out['npoc_break']=cool(np.where(tu&(np.r_[C[0],C[:-1]]>p)&(C<p)&(d15<-0.5),-1,np.where(tu&(np.r_[C[0],C[:-1]]<p)&(C>p)&(d15>0.5),1,0)))
    # 2 value-area 80% rule: re-enter prior VA from outside after open outside -> toward other side
    vah=D.vah_p.values; val=D.val_p.values; dopen=pd.Series(O).groupby(day).transform('first').values
    oa=dopen>vah; ob=dopen<val; inva=(C<vah)&(C>val)
    out['va80_mom']=first_per_day(mk(ob&inva&(d15>0),oa&inva&(d15<0)),day); out['va80_fade']=-out['va80_mom']
    # 3 gap vs prior close at day open
    pdC=D.pdC.values; gp=(dopen-pdC)/atr; isopen=pd.Series(np.arange(len(C))).groupby(day).transform('first').values==np.arange(len(C))
    for k in (1.0,2.0):
        s=np.where(isopen&(gp>k),-1,np.where(isopen&(gp<-k),1,0)); s=np.r_[np.zeros(5,np.int64),s[:-5]]
        out[f'gapfill_{k}']=s; out[f'gapgo_{k}']=-s
    # 4 narrow-range prior day -> break pdH/pdL with flow
    dd=D.groupby('nyday').agg(H=('high','max'),L=('low','min')); rg=(dd.H-dd.L); nr=(rg<0.7*rg.rolling(10,min_periods=5).mean()).shift(1)
    isnr=pd.Series(day).map(nr).fillna(False).values.astype(bool); ph=D.pdH.values; pl=D.pdL.values
    out['nr_break']=first_per_day(mk(isnr&(C>ph)&(d15>0.5),isnr&(C<pl)&(d15<-0.5)),day); out['nr_fail']=first_per_day(cool(-cross(isnr&(H>ph)&(C<ph)).astype(np.int64)+cross(isnr&(L<pl)&(C>pl)).astype(np.int64)),day)
    # 5 weekend/holiday gap at first bar after break >300min
    ts=(D.index.asi8//60_000_000_000) if D.index.asi8[1]-D.index.asi8[0]>1e9 else D.index.asi8//60_000_000; brk=np.r_[False,np.diff(ts)>300]; gw=(O-np.r_[C[0],C[:-1]])/atr
    for k in (0.5,1.0):
        s=np.where(brk&(gw>k),-1,np.where(brk&(gw<-k),1,0)); s=np.r_[np.zeros(3,np.int64),s[:-3]]; out[f'wkgap_fade_{k}']=s; out[f'wkgap_go_{k}']=-s
    # 6 fixed time-of-day anchors: direction of prior 60m at anchor -> mom/fade
    lon=D.index.tz_convert('Europe/London'); lt=lon.hour.values*60+lon.minute.values; nt=D.ny_t.values
    r60=C-pd.Series(C).shift(60).values; r60n=np.nan_to_num(r60/atr)
    anchors={'ldnfix':(lt==15*60),'ldnam':(lt==10*60+30),'nyclose':(nt==15*60),'nymid':(nt==12*60),'asia':(nt==20*60),'nyopen30':(nt==10*60)}
    for an,msk in anchors.items():
        s=np.where(msk&(r60n>0.5),1,np.where(msk&(r60n<-0.5),-1,0)); out[f'tod_{an}_mom']=s; out[f'tod_{an}_fade']=-s
    # 7 range-expansion bar with flow
    rng=H-L; ra=pd.Series(rng).rolling(60).mean().shift(1).values+1e-9
    for k in (3.0,5.0):
        up=(rng>k*ra)&(C>O); dn=(rng>k*ra)&(C<O); out[f'rexp_mom_{int(k)}']=mk(up&(d15>0),dn&(d15<0)); out[f'rexp_fade_{int(k)}']=-out[f'rexp_mom_{int(k)}']
    # 8 volume climax at 60-bar extreme
    hi60=D.hi60.values; lo60=D.lo60.values; vr=g('vr15')
    for k in (2.0,3.0):
        out[f'vclimax_fade_{int(k)}']=cool(-cross((vr>k)&(H>=hi60)).astype(np.int64)+cross((vr>k)&(L<=lo60)).astype(np.int64)); out[f'vclimax_mom_{int(k)}']=-out[f'vclimax_fade_{int(k)}']
    # 9 whale cluster at extremes
    w3=g('g3_30z')
    out['whale_ext_fade']=cool(-cross((w3>2)&(H>=hi60)).astype(np.int64)+cross((w3<-2)&(L<=lo60)).astype(np.int64))
    out['whale_ext_absorb']=cool(-cross((w3<-2)&(H>=hi60)).astype(np.int64)+cross((w3>2)&(L<=lo60)).astype(np.int64))
    # 10 longer/shorter window z extremes (extensions)
    for nm in ('g1_30z','g1_60z','g2_30z','g2_60z','g3_60z','imb30z','imb5z','ar5z','ar30z','fz5z','fz30z','ad5z','ad30z'):
        z=g(nm)
        for th in (2.0,3.0): out[f'{nm}_mom{th}']=mk(z>th,z<-th); out[f'{nm}_fade{th}']=mk(z<-th,z>th)
    # 11 trend-day VWAP pullback: price held one side of VWAP whole session so far, touches VWAP with flow resuming
    vc=D.vwap_cfd.values; side=np.sign(C-vc); fa=pd.Series((side>0).astype(float)).groupby(day).cumsum().values; fb=pd.Series((side<0).astype(float)).groupby(day).cumsum().values; nn=pd.Series(np.ones(len(C))).groupby(day).cumsum().values; ab=fa/nn>0.9; be=fb/nn>0.9
    elapsed=pd.Series(np.ones(len(C))).groupby(day).cumsum().values>120
    tch=np.abs(C-vc)<0.3*a5
    out['vwap_trend_pb']=first_per_day(np.where(np.r_[False,ab[:-1]]&elapsed&tch&(d15>0),1,np.where(np.r_[False,be[:-1]]&elapsed&tch&(d15<0),-1,0)),day)
    # 12 NY initial balance (XAU had none) break/fail
    ih=D.nyib_hi.values; il=D.nyib_lo.values
    out['nyib_break_flow']=first_per_day(mk((C>ih)&(d15>0.5),(C<il)&(d15<-0.5)),day); out['nyib_fail']=first_per_day(cool(-cross((H>ih)&(C<ih)&(d15<0)).astype(np.int64)+cross((L<il)&(C>il)&(d15>0)).astype(np.int64)),day)
    # 13 CVD trend vs price (60m): price flat but CVD trending -> follow CVD
    c60=pd.Series(g('cvd60')); cz=np.nan_to_num((c60/c60.rolling(1440,min_periods=300).std()).values); pr=np.nan_to_num((C-pd.Series(C).shift(60).values)/atr)
    out['cvd_lead']=mk((cz>2)&(np.abs(pr)<0.3),(cz<-2)&(np.abs(pr)<0.3)); out['cvd_lead_fade']=-out['cvd_lead']
    return {k:np.nan_to_num(v).astype(np.int64) for k,v in out.items()}

def rollany(x,W):
    return pd.Series(x).rolling(W,min_periods=1).max().values>0

def combine(sa,sb,W):
    pa=sa==1; na=sa==-1; pb=sb==1; nb=sb==-1
    rpb=rollany(pb,W); rnb=rollany(nb,W); rpa=rollany(pa,W); rna=rollany(na,W)
    long_=(pa&rpb&~rnb)|(pb&rpa&~rna); short_=(na&rnb&~rpb)|(nb&rna&~rpa)
    return np.where(long_&~short_,1,np.where(short_&~long_,-1,0)).astype(np.int8)

C.combine=combine

# ---- specs5 pairs (newsig5): get() = sign(nan_to_num(raw)), combine W=30
def pair_sig(D,a,b,asset='XAU'):
    v3=dict(S.specs(asset)); raw={}
    def get(k):
        if k in raw: return raw[k]
        p,n=k.split(':')
        if p=='v3': x=np.asarray(v3[n](D),dtype=np.int64)
        else:
            if p not in raw: raw[p]={'n1':specs1,'n2':specs2,'n3':specs3,'n4':specs4}[p](D)
            x=raw[p][n]
        raw[k]=np.sign(np.nan_to_num(x)).astype(np.int64); return raw[k]
    return combine(get(a).astype(np.int8),get(b).astype(np.int8),30).astype(np.int64)

# ---- dinh nghia scalp xs1-xs10 (nguon: mt5prep.py xs1/xs2; sc6/mk_v6/mk_v7 + curves pkl cho xs3-xs10). sl/tp theo GIA (USD), hold = so nen M1.
PROGS={
 'xs1':dict(kind='pair',a='xlead_fadeself_5_2.5',b='big2_mom_30_2.5',W=30,adx='gt20',sess='all',sl=8.0,tp=8.0,hold=90,need_a=True),
 'xs2':dict(kind='pair',a='big3_mom_60_2.0',b='emapull',W=30,adx='none',sess='ny',sl=8.0,tp=13.0,hold=90),
 'xs3':dict(kind='new4',a='g1_30z_fade2.0',adx='gt20',sess='all',sl=13.0,tp=8.0,hold=90),
 'xs4':dict(kind='new3',a='imb15z_fade3.0',adx='gt20',sess='all',sl=8.0,tp=10.0,hold=90),
 'xs5':dict(kind='new2',a='basis_rev',adx='gt20',sess='ny',sl=8.0,tp=6.0,hold=90),
 'xs6':dict(kind='new4',a='g3_60z_mom3.0',adx='none',sess='ny',sl=10.0,tp=13.0,hold=90),
 'xs7':dict(kind='new2',a='day_ext_fail',adx='gt20',sess='ny',sl=8.0,tp=18.0,hold=30),
 'xs8':dict(kind='pair5',a='n1:pd_break_flow',b='n2:pw_break_flow',adx='gt20',sess='ny',sl=10.0,tp=18.0,hold=90),
 'xs9':dict(kind='pair5',a='n4:g3_60z_mom3.0',b='v3:big3_mom_60_2.0',adx='none',sess='ny',sl=10.0,tp=18.0,hold=90),
 'xs10':dict(kind='pair5',a='v3:sw_fade_15_1.8',b='v3:big3_mom_60_2.0',adx='gt20',sess='all',sl=10.0,tp=18.0,hold=30),
}
def build_all(D,systems=None,asset='XAU'):
    """-> dict name -> (s:int64 array filtered signal (+1 long/-1 short, 0 none), ok:bool array). Quyet dinh tai dong nen i, vao o open[i+1]."""
    systems=systems or list(PROGS); out={}; cache={}
    v3=None
    for nm in systems:
        p=PROGS[nm]; k=p['kind']
        if k=='pair':
            if v3 is None: v3=S.specs(asset); v3={n:f for n,f in v3}
            raw=lambda n: np.asarray(v3[n](D),dtype=np.int8)
            s=combine(raw(p['a']),raw(p['b']),p['W'])
        elif k=='pair5':
            s=pair_sig(D,p['a'],p['b'],asset)
        else:
            key={'new2':'sp2','new3':'sp3','new4':'sp4'}[k]
            if key not in cache: cache[key]={'new2':specs2,'new3':specs3,'new4':specs4}[k](D)
            s=cache[key][p['a']]
        s=S.filters(D,s,p['adx'],p['sess'],asset)
        ok=D.fut_ok.values.astype(bool)
        if p.get('need_a'): ok=ok&D.a_ok.values.astype(bool)
        if k in ('pair5','new2','new3','new4'): pass
        out[nm]=(np.asarray(s,dtype=np.int64),ok)
    return out
