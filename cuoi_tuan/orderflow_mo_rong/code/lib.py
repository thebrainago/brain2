# Thu vien chung: chi bao, may chay trang thai (vao lenh o gia mo cua nen sau), thong ke IS/OOS
import numpy as np, pandas as pd
from numba import njit
BARS='/workspace/brain2-task/mr/bars'
IS_END=pd.Timestamp('2023-12-31'); OOS_A=pd.Timestamp('2024-01-01'); OOS_B=pd.Timestamp('2026-11-30')
NOTIONAL=10000.0
def carry_bp(sym):  # chi phi qua dem uoc tinh (bp tren danh nghia / dem)
    return 3.0 if sym.startswith(('BTC','ETH')) else (0.5 if sym[:6] in ('EURUSD','GBPUSD','USDJPY','AUDUSD','USDCAD','USDCHF','NZDUSD','EURJPY','GBPJPY') else 1.5)
def load(sym, tf='d1'):
    return pd.read_parquet(f'{BARS}/{tf}_{sym}.parquet')
def sma(x,n): return pd.Series(x).rolling(n).mean().values
def ema(x,n): return pd.Series(x).ewm(span=n,adjust=False).mean().values
def atr(h,l,c,n=14):
    pc=np.r_[np.nan,c[:-1]]; tr=np.nanmax(np.c_[h-l,np.abs(h-pc),np.abs(l-pc)],1); return pd.Series(tr).rolling(n).mean().values
def rsi(c,n=2):
    d=np.diff(c,prepend=np.nan); up=pd.Series(np.clip(d,0,None)).ewm(alpha=1/n,adjust=False).mean(); dn=pd.Series(np.clip(-d,0,None)).ewm(alpha=1/n,adjust=False).mean()
    return (100-100/(1+up/dn.replace(0,np.nan))).fillna(50).values
@njit(cache=True)
def run_state(o,c,eL,eS,xL,xS,maxh,stopk,atrv,l,h):
    # tin hieu tinh o gia dong cua nen i -> vao/thoat o gia mo cua nen i+1. stopk>0: dung lo ATR trong ngay
    n=len(c); pos=np.zeros(n); p=0; held=0; ent=0.0
    for i in range(n-1):
        # pos[i+1] la vi the nam giu trong nen i+1
        if p!=0:
            held+=1
            if (p>0 and xL[i]) or (p<0 and xS[i]) or (maxh>0 and held>=maxh): p=0
        if p==0:
            if eL[i]: p=1; held=0
            elif eS[i]: p=-1; held=0
        pos[i+1]=p
    return pos
def pnl_from_pos(df,pos,sym,carry=True):
    # PnL theo ngay (USD) khi giu vi the pos[t] trong nen t: tu gia mo t den gia mo t+1; phi = nua spread moi lan doi vi the
    # thuc thi o gia giua (mid) 120 phut sau dau ngay (19:00 NY) (tranh gian cach spread luc rollover/mo cua tuan); phi = nua spread thuc te phut do
    o=(df.xm.fillna(df.o+df.sp/2)).values if 'xm' in df else df.o.values; sp=df.xsp.fillna(df.sp).values if 'xsp' in df else df.sp.values
    r=np.r_[o[1:]/o[:-1]-1,0.0]
    dpos=np.abs(np.diff(np.r_[0.0,pos]))
    cost=dpos*0.5*sp/o
    pnl=NOTIONAL*(pos*r-cost)
    if carry:
        dow=df.index.dayofweek.values; m=np.where(dow==2,3.0,1.0)
        pnl-=NOTIONAL*np.abs(pos)*m*carry_bp(sym)*1e-4
    return pnl
def trades(pos,pnl):
    # gom PnL theo tung lenh (chuoi vi the lien tuc cung dau)
    out=[]; cur=0.0; on=False; prev=0
    for p,x in zip(pos,pnl):
        if p!=prev and on: out.append(cur); cur=0.0; on=False
        if p!=0: on=True; cur+=x
        elif x!=0: cur+=x  # phi dong lenh
        prev=p
    if on: out.append(cur)
    return np.array(out)
def stats(pnl,pos,idx,a,b):
    m=(idx>=a)&(idx<=b); x=pnl[m]; p=pos[m]
    if len(x)<20: return dict(net=0.,dd=0.,pf=np.nan,n=0,sr=0.,expo=0.)
    eq=np.cumsum(x); dd=float(np.max(np.maximum.accumulate(np.r_[0,eq])[1:]-eq))
    t=trades(p,x); gl=-t[t<0].sum(); sd=x.std()
    return dict(net=float(eq[-1]),dd=dd,pf=float(t[t>0].sum()/gl) if gl>0 else 99.,n=len(t),sr=float(x.mean()/sd*np.sqrt(252)) if sd>0 else 0.,expo=float(np.mean(p!=0)))
def isoos(pnl,pos,idx):
    return stats(pnl,pos,idx,idx[0],IS_END),stats(pnl,pos,idx,OOS_A,OOS_B)

# ---- Chi phi Exness do that tren VPS (ban_giao/THONG_SO_BACKTEST_VPS_2026_12_05.md, commit 9a6db0cf) ----
# swap long theo bp danh nghia/dem: vang -46.92 USD/lot(100oz)/dem ~1.29bp (T4 x3); US500 -1.578 USD/lot/dem ~2.15bp (T6 x3); short = 0.
# USTEC/US30/JP225/DE30 chua do: GIA DINH giong US500 (2.15bp, T6 x3). Stress/lenh: vang +0.30 USD, US500 +0.5 diem (chinh); duoi: 1 USD / 2 diem.
SWAP={'XAUUSDm':(1.29,0.0,2),'US500m':(2.15,0.0,4)}
STRESS={'XAUUSDm':0.30,'US500m':0.5,'USTECm':1.8,'US30m':3.0,'JP225m':4.0,'DE30m':1.5}
def pnl_exness(df,pos,sym,stress=0.0):
    """stress: he so nhan muc STRESS (1=chinh, ~3.3 vang/4 US500 = duoi). Phi spread nua moi lan doi vi the + stress moi lan vao."""
    o=(df.xm.fillna(df.o+df.sp/2)).values if 'xm' in df else df.o.values; sp=df.xsp.fillna(df.sp).values if 'xsp' in df else df.sp.values
    r=np.r_[o[1:]/o[:-1]-1,0.0]; dpos=np.abs(np.diff(np.r_[0.0,pos]))
    ent=np.maximum(np.abs(pos)-np.abs(np.r_[0.0,pos[:-1]]),0)+((pos*np.r_[0.0,pos[:-1]])<0)  # so lan vao lenh moi
    pnl=NOTIONAL*(pos*r-dpos*0.5*sp/o-ent*stress*STRESS.get(sym,0.0)/o)
    lb,sb,tri=SWAP.get(sym,(2.15,0.0,4) if sym in ('USTECm','US30m','JP225m','DE30m') else (carry_bp(sym),carry_bp(sym),2))
    m=np.where(df.index.dayofweek.values==tri,3.0,1.0)
    pnl-=NOTIONAL*m*1e-4*np.where(pos>0,lb,np.where(pos<0,sb,0.0))*np.abs(pos)
    return pnl
