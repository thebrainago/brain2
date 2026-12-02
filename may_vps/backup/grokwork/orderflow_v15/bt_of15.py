# bt_of15.py - backtest orderflow v1.5 features (LOG-ONLY research), 18/11/2026 (UTC+7).
# Same simulation as research (rlib.Runner/sim): TP 2R, SL = 30' swing + buffer (clamp min/max), hold <= 240', 1 open trade per variant,
# no entry in last 15' before 15:55 CT, SL first on ties, costs GC 2 ticks/side, ES/NQ 1 tick/side. Read-only on .scid.
import os, sys, time, json
RES = r"C:\GrokWork\backtest\research_2026-11-18"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, RES); sys.path.insert(0, HERE)
import numpy as np
from rlib import Data, Runner, summarize, write_csv, MIN
import setups as S
import of_features as F

OUT = sys.argv[1] if len(sys.argv) > 1 else HERE
SYMS = sys.argv[2:] or ["GC", "ES", "NQ"]
START = {"GC": "2026-05-14", "ES": "2026-05-14", "NQ": "2026-11-16"}
P = {"GC": dict(bw=4, whale=30, prox=4), "ES": dict(bw=2, whale=200, prox=4), "NQ": dict(bw=4, whale=50, prox=8)}
SCORES = (1.0, 2.0, 4.0)

def eff_risk(D, g):
    r = g["risk"]; r = max(r, D.minr); return min(r, D.maxr)

def calib_tt(D, B1, q=97, mult=3.5):
    """thresholds from the first 40% of bars only (no look-ahead into the later part)"""
    V = F.vap(D, B1, 1); cut = int(B1["n"] * 0.4)
    m = V["bar"] < cut; d = np.abs(V["av"][m] - V["bv"][m]); d = d[d > 0]
    mb = float(np.percentile(d, q)) if len(d) else 10.0
    return max(mb, 3.0), max(mb, 3.0) * mult

def main():
    allt = []; meta = {}
    for sym in SYMS:
        t0 = time.time(); D = Data(sym, START[sym]); B5 = D.bars(300); B1 = D.bars(60); p = P[sym]
        tickfrac = float(D.tickrec.mean())
        R = Runner(D)
        # ---- baseline C (live definition, hold 240')
        csig = S.setup_C(D, B5)
        for g in csig: g["tstop"] = 240
        cbar = {id(g): int(F.bar_index(B5, g["a"] - 1)) for g in csig}
        R.run("C", "base", csig, tstop=240)
        # ---- features
        im = F.interest_map(D, B5, bw=p["bw"], whale_min=p["whale"], query=set(cbar.values()))
        mb, zt = calib_tt(D, B1)
        tt = F.trapped_zones(D, B1, min_block=mb, zone_thr=zt, prox=p["prox"])
        mb2, zt2 = calib_tt(D, B1, 90, 3.0)
        tt2 = F.trapped_zones(D, B1, min_block=mb2, zone_thr=zt2, prox=p["prox"])
        ag = F.absorption_gradient(B5)
        sr = F.stop_runs(D, B1)
        srd = F.stop_runs(D, B1, need_delta=True)
        meta[sym] = dict(records=int(len(D.t)), tick_record_frac=round(tickfrac, 4), days=len(D.days), valid_days=int(sum(d["valid"] for d in D.days)),
                         im_defends=len(im["defends"]), im_whales=im["n_whales"], tt_min_block=mb, tt_zone_thr=zt, tt_zones=len(tt["zones"]),
                         tt_retests=len(tt["retests"]), tt2_min_block=mb2, tt2_zone_thr=zt2, tt2_zones=len(tt2["zones"]), tt2_retests=len(tt2["retests"]), ag_traps=int((ag["trap"] != 0).sum()), stop_runs=len(sr), stop_runs_delta=len(srd), c_signals=len(csig))
        print(sym, meta[sym], "secs", round(time.time() - t0, 1), flush=True)
        # ---- standalone signals
        def run(name, var, ev, B, f):
            sigs = [s for s in (f(e) for e in ev) if s]
            R.run(name, var, sigs, tstop=240)
        for Smin in SCORES:
            run("IM_defend", "S%g" % Smin, [e for e in im["defends"] if e["score"] >= Smin], B5,
                lambda e: F.swing_sig(D, B5, e["bar"], e["side"], "lvl%d-%d s%.1f" % (e["lo"], e["hi"], e["score"])))
        run("IM_defend", "S4_whale", [e for e in im["defends"] if e["score"] >= 4 and e["whale"] > 0], B5,
            lambda e: F.swing_sig(D, B5, e["bar"], e["side"], "whale"))
        run("TT_retest", "1m", tt["retests"], B1, lambda e: F.swing_sig(D, B1, e["bar"], e["sg"], "zone%d-%d" % (e["zone"]["bot"], e["zone"]["top"])))
        run("TT_confirm", "1m", tt["zones"], B1, lambda z: F.swing_sig(D, B1, z["conf"], z["side"], "zone%d-%d" % (z["bot"], z["top"])))
        run("TT_retest", "1m_q90", tt2["retests"], B1, lambda e: F.swing_sig(D, B1, e["bar"], e["sg"], "zone%d-%d" % (e["zone"]["bot"], e["zone"]["top"])))
        run("TT_confirm", "1m_q90", tt2["zones"], B1, lambda z: F.swing_sig(D, B1, z["conf"], z["side"], "zone%d-%d" % (z["bot"], z["top"])))
        run("AG_trap", "5m", [i for i in range(B5["n"]) if ag["trap"][i] != 0], B5, lambda i: F.swing_sig(D, B5, i, int(ag["trap"][i]), "trap"))
        run("AG_trap", "5m_abs70", [i for i in range(B5["n"]) if ag["trap"][i] != 0 and ag["sg0"][i] >= 70], B5,
            lambda i: F.swing_sig(D, B5, i, int(ag["trap"][i]), "trap_abs"))
        run("SR_stoprun", "all", sr, B1, lambda e: F.swing_sig(D, B1, e["bar"], e["sg"], e["name"]))
        run("SR_stoprun", "PD_IB", [e for e in sr if not e["name"].startswith("SW")], B1, lambda e: F.swing_sig(D, B1, e["bar"], e["sg"], e["name"]))
        run("SR_stoprun", "delta", srd, B1, lambda e: F.swing_sig(D, B1, e["bar"], e["sg"], e["name"]))
        # ---- filters on C
        t1 = B1["tend"]
        mkz = lambda T: [(z["side"], z["bot"], z["top"], int(t1[z["conf"]]), (int(t1[z["erase"]]) if z["erase"] not in (None, -1) else 1 << 62)) for z in T["zones"]]
        zones2 = mkz(tt2)
        zones = [(z["side"], z["bot"], z["top"], int(t1[z["conf"]]), (int(t1[z["erase"]]) if z["erase"] not in (None, -1) else 1 << 62)) for z in tt["zones"]]
        srev = [(int(t1[e["bar"]]), e["sg"]) for e in sr]
        def im_flags(g, Smin):
            i = cbar[id(g)]; r = eff_risk(D, g); e = g["entry"]; sg = g["sg"]; sup = blk = False
            for lo, hi, side, sc, tch, dfn in im["snaps"].get(i, []):
                if sc < Smin: continue
                if side == sg and (hi >= e - r and lo <= e if sg == 1 else lo <= e + r and hi >= e): sup = True
                if side == -sg and (lo <= e + 2 * r and hi > e if sg == 1 else hi >= e - 2 * r and lo < e): blk = True
            return sup, blk
        def tt_flags(g, zones=zones):
            us = g["us"]; r = eff_risk(D, g); e = g["entry"]; sg = g["sg"]; ag_ = wi = False
            for side, bot, top, tc, te in zones:
                if not (tc <= us < te): continue
                if side == -sg and (bot <= e + 2 * r and top > e if sg == 1 else top >= e - 2 * r and bot < e): ag_ = True
                if side == sg and us - tc <= 120 * MIN and (top >= e - r and bot <= e if sg == 1 else bot <= e + r and top >= e): wi = True
            return ag_, wi
        def sr_flags(g):
            us = g["us"]; sg = g["sg"]
            ag_ = any(s == -sg and us - 30 * MIN < t <= us for t, s in srev)
            wi = any(s == sg and us - 60 * MIN < t <= us for t, s in srev)
            return ag_, wi
        F_ = {}
        for g in csig:
            i = cbar[id(g)]; fl = {}
            for Smin in SCORES:
                s_, b_ = im_flags(g, Smin); fl["IM_support_S%g" % Smin] = s_; fl["IM_noblock_S%g" % Smin] = not b_
            a_, w_ = tt_flags(g); fl["TT_noagainst"] = not a_; fl["TT_with"] = w_
            a_, w_ = tt_flags(g, zones2); fl["TT90_noagainst"] = not a_; fl["TT90_with"] = w_
            fl["NOT_IM_support_S2"] = not fl["IM_support_S2"]; fl["NOT_IM_support_S1"] = not fl["IM_support_S1"]
            fl["AG_abs<70"] = ag["sg0"][i] < 70; fl["AG_abs>=70"] = ag["sg0"][i] >= 70; fl["AG_slope<=0"] = ag["slope"][i] <= 0
            fl["AG_notrap_against"] = ag["trap"][i] != -g["sg"]
            a_, w_ = sr_flags(g); fl["SR_noagainst30"] = not a_; fl["SR_with60"] = w_
            F_[id(g)] = fl
        names = list(next(iter(F_.values())).keys()) if F_ else []
        for nm in names:
            R.run("C_filter", nm, [g for g in csig if F_[id(g)][nm]], tstop=240)
        # annotate base C trades with flags (by entry time)
        fmap = {(g["us"], g["sg"]): F_[id(g)] for g in csig}
        for r in R.trades:
            r["split"] = D.p["split"]
            if r["setup"] == "C" and r["variant"] == "base":
                fl = fmap.get((r["us"], 1 if r["dir"] == "long" else -1), {})
                r["flags"] = ";".join(k for k, v in fl.items() if v)
        allt += R.trades
        print(sym, "trades", len(R.trades), "secs", round(time.time() - t0, 1), flush=True)
    summ = []
    for sym in SYMS:
        rows = [r for r in allt if r["sym"] == sym]
        if rows: summ += summarize(rows, rows[0]["split"])
    write_csv(os.path.join(OUT, "of15_trades.csv"), allt)
    write_csv(os.path.join(OUT, "of15_summary.csv"), summ)
    json.dump(meta, open(os.path.join(OUT, "of15_meta.json"), "w"), indent=1, default=float)
    for r in summ:
        if r["window"] in ("ALL", "LDN14-20", "NY20-24"):
            print("%s %-12s %-20s %-10s n=%3d win=%5s avgR=%6s se=%5s sumR=%6s ddR=%5s H1 %3d/%6s H2 %3d/%6s" % (r["sym"], r["setup"], r["variant"], r["window"], r["n"], r["win"], r["avgR"], r["seR"], r["sumR"], r["ddR"], r["h1_n"], r["h1_avgR"], r["h2_n"], r["h2_avgR"]))

if __name__ == "__main__": main()
