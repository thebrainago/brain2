# Generic per-position management with 3-axis grid. ATR measured at ENTRY; SL never below entry (+A) once triggered.
import numpy as np
from numba import njit
@njit(cache=True)
def manage2(idxs, A, B, K, STEP, um, slip, hi, lo, op, av, atr_e, ent, ex, p_dir, p_vol, p_pin, p_net, p_ast, day, SPR, PV, SWB):
    n = p_dir.shape[0]; T = hi.shape[1]
    exo = ex.copy(); net = p_net.copy(); hit = np.zeros(n, np.bool_); mfe = np.zeros(n)
    for ii in range(idxs.shape[0]):
        q = idxs[ii]; a = p_ast[q]; d = p_dir[q]; u = um * atr_e[q]
        if u <= 0: continue
        pin = p_pin[q]; pk = 0.0; trig = False; sl = -1e18
        end = min(ex[q], T)
        for t in range(ent[q] + 1, end):
            if not av[a, t]: continue
            if d > 0:
                fav = hi[a, t] - pin; adv = lo[a, t] - pin; fo = op[a, t] - pin
            else:
                fav = pin - (lo[a, t] + SPR[a]); adv = pin - (hi[a, t] + SPR[a]); fo = pin - (op[a, t] + SPR[a])
            if trig and adv <= sl:
                xx = min(sl, fo) - slip
                nights = day[t] - day[ent[q]]
                net[q] = xx * p_vol[q] * PV[a] - (SWB[a] * nights * p_vol[q] if d > 0 else 0.0)
                exo[q] = t; hit[q] = True; break
            if fav > pk: pk = fav
            if not trig:
                if pk >= B * u:
                    trig = True; sl = A * u
                    if K > 0:
                        c = pk - K * u
                        if c > sl: sl = c
            elif K > 0:
                c = pk - K * u
                if c >= sl + STEP * u: sl = c
        mfe[q] = pk
    return exo, net, mfe, hit
