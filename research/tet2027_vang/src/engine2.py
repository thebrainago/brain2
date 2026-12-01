"""Basket simulator v2: DCA layers (fixed levels) + risk-budget pyramiding funded by open profit.
Analysis only. u = 0.01 lot XAUUSDc; 1 u = 1 USC per 1 USD move. Stop-out 0% (equity<=0), negative balance protection -> floor 0."""
import numpy as np, math
from dataclasses import dataclass

@dataclass
class V:
    name: str
    dca: tuple = ()               # ((price, u), ...) absolute Exness levels
    guard_eq: float = 0.0         # close all if equity <= guard_eq (USC); 0 = none
    pyr: bool = False
    pyr_arm_above: float = 0.0    # pyramid allowed only after close >= this price (absolute)
    pyr_space_atr: float = 0.5    # min rise between adds
    pyr_cap_u: int = 4            # max u per add
    pyr_max_total_u: int = 40
    trail_atr: float = 2.5        # basket exit if close < max close - trail*ATR (only after armed)
    reserve_frac: float = 0.5     # adds keep equity at trail level >= reserve_frac * start equity
    fixed_pyr: tuple = ()         # alternative: fixed lot adds every pyr_space_atr (no risk budget)
    trail_arm_above: float = 0.0  # trailing armed after close >= this price
    be_close_from: float = 0.0    # close existing positions with entry >= this when price returns to entry (break-even)
    arm_be: bool = False          # arm trailing only when (max close - trail*ATR) >= basket average
    lock_frac: float = 0.5        # adds also keep this share of open gain above start equity

def run(v, bars, ATR, bal0, existing, spread=0.20, swap_u_day=0.62):
    pos=[list(p) for p in existing]; bal=bal0
    P0=bars[0][0]
    filled=[False]*len(v.dca)
    def U(): return sum(u for _,u in pos)
    def opl(px): return sum(u*(px-e) for e,u in pos)
    eq0=bal+opl(P0); peak=eq0; mdd=0.0; minEq=eq0; maxU=U()
    armed=False; maxc=-1; last_add=None; nadd=0; ruined=False; guarded=False; exit_reason='tet'; done=False
    eqs=[]
    for i,(o,h,l,c) in enumerate(bars):
        if done: eqs.append(bal); continue
        seq=[o,l,h,c] if c>=o else [o,h,l,c]
        for px in seq:
            for k,(lv,u) in enumerate(v.dca):
                if not filled[k] and px<=lv and not armed:
                    pos.append([min(px,lv)+spread,u]); filled[k]=True
            if v.be_close_from>0:
                keep=[]
                for e,u in pos:
                    if e>=v.be_close_from and px>=e+0.5: bal+=u*(px-e)
                    else: keep.append([e,u])
                pos=keep
            maxU=max(maxU,U())
            eq=bal+opl(px); minEq=min(minEq,eq); mdd=max(mdd,peak-eq)
            if pos and eq<=0:
                bal=0.0; pos=[]; ruined=True; done=True; exit_reason='stopout'; break
            if armed and pos and px<=maxc-v.trail_atr*ATR:
                xp=min(px,maxc-v.trail_atr*ATR) if px!=seq[0] else px
                bal=bal+opl(xp); pos=[]; done=True; exit_reason='trail'; break
            if v.guard_eq>0 and pos and eq<=v.guard_eq:
                bal=eq; pos=[]; guarded=True; done=True; exit_reason='guard'; break
        if done: eqs.append(bal); continue
        bal-=swap_u_day*U()
        eq=bal+opl(c)
        # arm trailing
        maxc=max(maxc,c)
        if not armed and pos:
            if v.arm_be:
                L=U(); av=sum(e*u for e,u in pos)/L
                if maxc-v.trail_atr*ATR>=av: armed=True
            elif v.trail_arm_above>0 and c>=v.trail_arm_above: armed=True; maxc=c
        # pyramid
        if v.pyr and c>=v.pyr_arm_above and (armed or not v.arm_be) and (last_add is None or c>=last_add+v.pyr_space_atr*ATR) and pos is not None:
            if v.fixed_pyr:
                if nadd<len(v.fixed_pyr):
                    pos.append([c+spread,v.fixed_pyr[nadd]]); nadd+=1; last_add=c
            else:
                floor=(maxc if armed else c)-v.trail_atr*ATR
                allowed=(eq-v.reserve_frac*eq0-v.lock_frac*max(0.0,eq-eq0))/max(1e-9,(c-floor))
                add=min(v.pyr_cap_u, int(math.floor(allowed))-U(), v.pyr_max_total_u-U())
                if add>0:
                    pos.append([c+spread,add]); nadd+=1; last_add=c
        maxU=max(maxU,U())
        eq=bal+opl(c); eqs.append(eq); peak=max(peak,eq)
    if pos: bal=bal+opl(bars[-1][3]); pos=[]
    return dict(final=bal,mult=bal/eq0,eq0=eq0,minEq=minEq,mdd=mdd,ruined=ruined,guarded=guarded,exit=exit_reason,maxU=maxU,eqs=eqs,nadd=nadd)

def ruin_price(eq, price, pos_after):
    """price where equity hits 0 given current equity at `price` and total u (all positions move together)."""
    U=sum(u for _,u in pos_after); return price-eq/U if U else None
