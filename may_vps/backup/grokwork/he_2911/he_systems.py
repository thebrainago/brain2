# -*- coding: utf-8 -*-
"""he_systems.py - 12 he cua sach CAN BANG (ban chot 29/11/2026). Dinh nghia tin hieu/quan ly lay NGUYEN tu nghien cuu
(grok_systems/v3: lotscale.SYS, r5lib.S, mk_v7, se_signals.PROGS). lot_cent = lot cent trong ban chot (von 100 USD = 10.000 cent).
basket: gap/maxN/btp theo GIA (USD vang, diem US500), gian buoc x1.4, lot deu, khong SL, cooldown 30 phut, khoa W thu Sau.
scalp: sl/tp theo GIA, hold = so nen M1, 1 lenh, khong nhoi."""
SYSTEMS = {
 # ---- VANG (XAU)
 'g2':  dict(asset='XAU', kind='new',  a='lnor_break_trend', adx='gt20', sess='all',  type='basket', gap=4,  maxN=3, btp=2,  lot_cent=0.02),
 'x1':  dict(asset='XAU', kind='single', a='sw_fade_15_1.8', adx='gt20', sess='ldny', type='basket', gap=8,  maxN=4, btp=4,  lot_cent=0.01),
 'xs2': dict(asset='XAU', kind='pair', a='big3_mom_60_2.0', b='emapull', W=30, adx='none', sess='ny', type='scalp', sl=8.0,  tp=13.0, hold=90, lot_cent=0.06),
 'xs4': dict(asset='XAU', kind='new3', a='imb15z_fade3.0', adx='gt20', sess='all', type='scalp', sl=8.0,  tp=10.0, hold=90, lot_cent=0.05),
 'xs6': dict(asset='XAU', kind='new4', a='g3_60z_mom3.0',  adx='none', sess='ny',  type='scalp', sl=10.0, tp=13.0, hold=90, lot_cent=0.05),
 'xs7': dict(asset='XAU', kind='new2', a='day_ext_fail',   adx='gt20', sess='ny',  type='scalp', sl=8.0,  tp=18.0, hold=30, lot_cent=0.08),
 'xs10':dict(asset='XAU', kind='pair5', a='v3:sw_fade_15_1.8', b='v3:big3_mom_60_2.0', adx='gt20', sess='all', type='scalp', sl=10.0, tp=18.0, hold=30, lot_cent=0.08),
 # ---- SP500 (US500)
 'u13': dict(asset='US500', kind='new3', a='imb15z_mom2.0', adx='gt20', sess='all', type='basket', gap=60, maxN=3, btp=6, lot_cent=1.11),
 'u12': dict(asset='US500', kind='new2', a='rnd_break_50',  adx='none', sess='ny',  type='basket', gap=60, maxN=4, btp=8, lot_cent=0.86),
 'u2':  dict(asset='US500', kind='single', a='absorb_fade_5_1.5_1.0', adx='none', sess='ny', type='basket', gap=60, maxN=4, btp=8, lot_cent=0.70),
 'up1': dict(asset='US500', kind='pair5', a='v3:sw_fade_15_1.8', b='v3:sw_fade_15_1.5', adx='none', sess='all', type='basket', gap=60, maxN=4, btp=8, lot_cent=0.94),
 'up2': dict(asset='US500', kind='pair5', a='v3:dz_mom_5_1.5', b='n2:rnd_break_50', adx='none', sess='ny', type='basket', gap=60, maxN=4, btp=8, lot_cent=1.07),
}
MAGIC0 = 2026112900
for i, k in enumerate(SYSTEMS): SYSTEMS[k]['magic'] = MAGIC0 + i + 1
