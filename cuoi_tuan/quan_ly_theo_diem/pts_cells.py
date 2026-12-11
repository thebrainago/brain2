import itertools
def grid(ast):
    """ast=0 vang, 1 US500. Tra list (fam, tuple, nhan)."""
    C = []
    if ast == 1: arms = [5,8,10,12,15,20,25,30,40,50]; dists = [1,2,3,5,8,10]; locks = [1,3,5]; hp = [10,15,20,30]
    else:        arms = [2,3,5,8,10,15];        dists = [0.5,1,2,3,5,8];  locks = [0.5,1,2]; hp = [3,5,8,10]
    for a in arms:
        for d in dists: C.append(('PTS', (a, d, 0), f'PTS arm{a} dist{d}'))
        for l in locks: C.append(('PTS', (a, 0, l), f'PTS arm{a} lock{l}'))
    for B in (0.5,0.7,1.0):
        for p in hp: C.append(('HYB', (B, p, 0.2), f'HYB min({B}ATR,{p}pt) trail0.2ATR'))
    for X in (20,30,50,80,120):
        for f in (0.5,0.6,0.7): C.append(('USD', (X, f, 0), f'USD arm{X} khoa{int(f*100)}%'))
    for X in (30,50,80):
        for g in (10,20,30,50): C.append(('USD', (X, 0, g), f'USD arm{X} giveback{g}'))
    for p in (0.25,0.5,0.75,1.0):
        for f in (0.5,0.6,0.7): C.append(('PCT', (p, f, 0), f'PCT arm{p}% khoa{int(f*100)}%'))
        for g in (0.1,0.2,0.3): C.append(('PCT', (p, 0, g), f'PCT arm{p}% giveback{g}%'))
    for A in (0,0.05,0.2):
        for B in (0.3,0.5,0.7,1.0,1.5):
            if A >= B: continue
            for K in (0,0.1,0.2,0.3,0.5): C.append(('ATR', (A,B,K), f'ATR {A}/{B}/{K}'))
    return C

def combo_grid(ast, regime=((1, 1),)):
    """To hop linh hoat (gioi han ~120 o/he). A: arm=min(ATR,diem,%TK), dist=clip(K*ATR,san,tran). B: bac thang 2 muc. regime = ((hiM,loM),...)"""
    C = []
    if ast == 1: Ps = (0, 15, 25); fl = 2; caps = (0, 6); l1s = (1, 3); T2s = (0.7, 1.0); T1s = (0.3, 0.5); Bs = (0.7, 1.0); Qs = (0, 0.5, 0.75)
    else:        Ps = (0, 3, 6);   fl = 0.5; caps = (0, 2); l1s = (0.3, 0.6); T2s = (0.5, 1.0); T1s = (0.2, 0.3); Bs = (0.3, 0.5); Qs = (0, 0.25, 0.5)
    for hi, lo in regime:
        rg = '' if (hi, lo) == (1, 1) else f' R({hi},{lo})'
        for B in Bs:
            for P in Ps:
                for Q in Qs:
                    for K in (0.1, 0.2):
                        for cp in caps: C.append(('CMB', ('A', B, P, Q, K, fl, cp, hi, lo), f'CMB-A B{B} P{P} Q{Q} K{K} cap{cp}{rg}'))
        for T1 in T1s:
            for l1 in l1s:
                for T2 in T2s:
                    for K2 in (0.1, 0.2, 0.3):
                        for fr in (0, 0.6): C.append(('CMB', ('B', T1, l1, T2, K2, fr, hi, lo), f'CMB-B T1{T1} L{l1} T2{T2} K{K2} f{fr}{rg}'))
    return C
