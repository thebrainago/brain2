# of_live.py - orderflow v1.5 LIVE research logger, LOG-ONLY (never Telegram: push=0, in_window=0). 18/11/2026 (UTC+7).
# Every interval: read last N days of GC/ES/NQ .scid (read-only, rlib_live tail reader), compute the v1.5 features
# (of_features.py: InterestMap level book, TrappedTraders zones, AbsorptionGradient, stop-run detector) and log:
#   - standalone research signals (IM_defend_S4, IM_defend_S4_whale, TT_retest, TT_confirm, SR_PD_IB), simulated like research
#     (TP 2R, SL 30' swing + buffer clamped, hold <= 240', 1 open per setup, SL first on ties)
#   - C_annot: every live-definition C signal with its v1.5 filter flags (to compare against C results later)
#   - of15_state.json: current top levels / active zones / recent stop-runs per symbol (reference for analysis only)
# Does not touch the live v1.4.1 engines, shadow v1.3, senders or Sierra. BelowNormal priority. Single instance via of15.lock.
import os, sys, csv, time, json, traceback, datetime as dt, msvcrt
HERE = os.path.dirname(os.path.abspath(__file__)); RL = r"C:\GrokWork\research_live"
sys.path.insert(0, HERE); sys.path.insert(0, RL)
import numpy as np
import rlib_live as R
import setups as S
import of_features as F
import bs_signals as BS  # Brain Seeker 18/11 log-only

CFG = json.load(open(os.path.join(HERE, "of_config.json"), encoding="utf-8"))
OUT = os.path.join(HERE, "of15_signals.csv"); STATE = os.path.join(HERE, "of15_state.json")
STATUS = os.path.join(HERE, "of15_status.json"); LOG = os.path.join(HERE, "of15.log")
COLS = ["id", "sym", "setup", "dir", "entry_time", "entry", "sl", "tp", "risk_pts", "hold_max_min", "status", "exit", "exit_time",
        "pnl_pts", "R", "maeR", "mfeR", "hold_min", "info", "flags", "window", "data", "first_seen_local", "source", "last_update_local",
        "in_window", "push"]
MIN = R.MIN

def log(msg):
    try:
        with open(LOG, "a", encoding="utf-8") as f: f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n")
    except Exception: pass

def load_rows():
    rows = {}
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f): rows[r["id"]] = r
    return rows

def save_rows(rows):
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore"); w.writeheader()
        for r in sorted(rows.values(), key=lambda x: (x["entry_time"], x["sym"], x["setup"])): w.writerow(r)
    for _ in range(5):
        try: os.replace(tmp, OUT); return
        except PermissionError: time.sleep(0.5)

def eff_risk(D, g): return min(max(g["risk"], D.minr), D.maxr)

def run_setup(D, name, sigs, one_open=True):
    out = []; busy = -1; T = 1.0 / D.T; last_t = int(D.t[-1])
    for g in sorted(sigs, key=lambda x: x["us"]):
        us = g["us"]
        if not D.days[int(D.gid[min(g["a"], len(D.t) - 1)])]["valid"]: continue
        if (one_open and us < busy) or R.close_us(us) - us < 15 * MIN: continue
        risk = g["risk"]
        if risk < D.minr: risk = D.minr
        if risk > D.maxr:
            if g.get("clamp"): risk = D.maxr
            else: continue
        tst = g.get("tstop", 240); end = min(us + tst * MIN, R.close_us(us))
        r = R.sim(D, g["a"], us, g["sg"], g["entry"], risk, 2.0, tst, g.get("tp_px"))
        sg = g["sg"]; tpd = int(round(2.0 * risk)) if g.get("tp_px") is None else sg * (g["tp_px"] - g["entry"])
        row = dict(sym=D.sym, setup=name, dir="long" if sg == 1 else "short", entry_time=R.fl(us), entry=round(g["entry"] * T, 2),
                   sl=round((g["entry"] - sg * risk) * T, 2), tp=round((g["entry"] + sg * tpd) * T, 2), risk_pts=round(risk * T, 2),
                   hold_max_min=tst, info=g.get("info", ""), flags=g.get("flags", ""), window=R.window(us),
                   data="tick" if us >= R.to_us(D.p.get("tick_from", "2000-01-01")) else "1s")
        if r is None or (r["exit"] == "TIME" and last_t < end):
            row.update(status="OPEN", exit="", exit_time="", pnl_pts="", R="", maeR="" if r is None else round(r["maeR"], 2),
                       mfeR="" if r is None else round(r["mfeR"], 2), hold_min=round((last_t - us) / MIN, 1)); busy = end
        else:
            row.update(status="CLOSED", exit=r["exit"], exit_time=R.fl(r["exit_us"]), pnl_pts=round(r["pnl"] * T, 2), R=round(r["R"], 3),
                       maeR=round(r["maeR"], 2), mfeR=round(r["mfeR"], 2), hold_min=round((r["exit_us"] - us) / MIN, 1)); busy = r["exit_us"]
        row["id"] = f'{D.sym}|{name}|{row["entry_time"]}|{row["dir"]}'
        out.append(row)
    return out

def c_flags(D, g, i5, im, zones, srev, ag, B5=None):
    r = eff_risk(D, g); e = g["entry"]; sg = g["sg"]; us = g["us"]; fl = []
    for Smin in (1.0, 2.0):
        sup = blk = False
        for lo, hi, side, sc, tch, dfn in im["snaps"].get(i5, []):
            if sc < Smin: continue
            if side == sg and (hi >= e - r and lo <= e if sg == 1 else lo <= e + r and hi >= e): sup = True
            if side == -sg and (lo <= e + 2 * r and hi > e if sg == 1 else hi >= e - 2 * r and lo < e): blk = True
        if sup: fl.append("IM_support_S%g" % Smin)
        if not blk: fl.append("IM_noblock_S%g" % Smin)
    against = any(tc <= us < te and side == -sg and (bot <= e + 2 * r and top > e if sg == 1 else top >= e - 2 * r and bot < e) for side, bot, top, tc, te in zones)
    if not against: fl.append("TT_noagainst")
    if ag["trap"][i5] != -sg: fl.append("AG_notrap_against")
    if ag["sg0"][i5] >= 70: fl.append("AG_abs>=70")
    if not any(s == -sg and us - 30 * MIN < t <= us for t, s in srev): fl.append("SR_noagainst30")
    # chartbook flags (log-only, 18/11/2026): ODR15 side, session VWAP side, delta dominance of last 3x5m bars
    try:
        idx = g["a"] - 1; k = int(D.gid[idx]); o = None
        for nm in ("london", "ny"):
            ib = D.ib(k, nm, 15)
            if ib is not None and ib["t1"] <= us: o = ib
        if o is not None and ((sg == 1 and e > o["h"]) or (sg == -1 and e < o["l"])): fl.append("cb_ODR15_with")
        if sg * (e - D.vwap[idx]) > 0: fl.append("cb_sVWAP_with")
        if B5 is not None:
            b0 = i5
            while b0 > i5 - 2 and b0 > 0 and B5["dk"][b0 - 1] == B5["dk"][i5]: b0 -= 1
            v = B5["v"][b0:i5 + 1].sum(); d = B5["d"][b0:i5 + 1].sum()
            if v > 0 and sg * d / v >= 0.05: fl.append("cb_DD3_with")
    except Exception as ex:
        fl.append("cb_err")
    try:  # Brain Seeker 18/11 (log-only): no price/CVD divergence against C over last 12x5m
        if B5 is not None and BS.no_cvd_div(B5, i5, sg): fl.append("bs_noCVDdiv")
    except Exception:
        fl.append("bs_err")
    try:  # FXAURUM flow 18/11 (log-only): iceberg / liq pull / sweep near entry in last N min
        import fxa_annot
        fl.extend(fxa_annot.flags_near(D.sym, g, D))
    except Exception:
        fl.append("fxa_err")
    return ";".join(fl)

def snapshot(D, B5, B1, im, tt, sr, ag):
    T = 1.0 / D.T; last5 = B5["n"] - 1; price = int(D.c[-1])
    lv = sorted(im["snaps"].get(last5, []), key=lambda x: -x[3])[:10]
    lv = [dict(lo=round(lo * T, 2), hi=round((hi + 1) * T - T, 2), side="buy/support" if s == 1 else "sell/resistance", score=round(sc, 2),
               touches=t, defends=d, dist_pts=round(((lo + hi) / 2 - price) * T, 2)) for lo, hi, s, sc, t, d in lv]
    zn = [dict(side="long zone (trapped shorts)" if z["side"] == 1 else "sell zone (trapped longs)", bot=round(z["bot"] * T, 2), top=round(z["top"] * T, 2),
               confirmed=R.fl(int(B1["tend"][z["conf"]])), delta=round(z["delta"], 0)) for z in tt["zones"] if z["erase"] is None][-8:]
    srl = [dict(time=R.fl(int(B1["tend"][e["bar"]])), dir="long" if e["sg"] == 1 else "short", level=e["name"], price=round(e["level"] * T, 2)) for e in sr[-5:]]
    return dict(last_tick_local=R.fl(int(D.t[-1])), last_price=round(price * T, 2), interest_levels=lv, trapped_zones_active=zn, stop_runs_recent=srl,
                absorption_gradient=dict(sg0=round(float(ag["sg0"][last5]), 1), slope=round(float(ag["slope"][last5]), 1), trap=int(ag["trap"][last5])))

# ---------------- CL tracker (log-only, 18/11/2026): NY OR30 (09:00-09:30 ET) break -> retest limit, + DD3 flag; roll-aware contract pick
import re, glob
CL_STATE = {}
class CLD(R.Data):
    def open_us(s, k, name):
        if name == "ny":
            d = s.date(k); return R.us_of(dt.datetime(d.year, d.month, d.day, 9, 0, tzinfo=R.NYZ))
        return R.Data.open_us(s, k, name)

def cl_pick():
    """front = CL contract file with the largest volume in the last 24h of its own data (roll-aware)."""
    best = None
    for f in glob.glob(os.path.join(R.DATA, "CL*.NYMEX.scid")):
        nm = os.path.basename(f)
        if not re.match(r"CL[FGHJKMNQUVXZ]\d\.NYMEX\.scid$", nm): continue
        nrec = (os.path.getsize(f) - 56) // 40; n = min(300000, nrec)
        if n <= 0: continue
        a = np.fromfile(f, dtype=R.DT, offset=56 + (nrec - n) * 40, count=n)
        if not len(a): continue
        cut = int(a["t"].max()) - 24 * 3600 * 1_000_000; vol = int(a["v"][a["t"] >= cut].sum())
        if best is None or vol > best[1]: best = (f, vol, nm, R.fl(int(a["t"].max())))
    return best

def cl_dd3(B5, idx, sg):
    bi = int(np.searchsorted(B5["i0"], idx, "right") - 1); b0 = bi
    while b0 > bi - 2 and b0 > 0 and B5["dk"][b0 - 1] == B5["dk"][bi]: b0 -= 1
    v = B5["v"][b0:bi + 1].sum(); d = B5["d"][b0:bi + 1].sum()
    return bool(v > 0 and sg * d / v >= 0.05)

def cl_cycle(rows, now, stamp, start):
    p = CFG["cl_tracker"]; t0 = time.time(); pick = cl_pick()
    if pick is None: return False, {"error": "no CL*.NYMEX.scid"}
    f, vol, nm, last = pick
    R.SY["CL"] = dict(scid=f, div=p["div"], tick=p["tick"], cost=1, buf=p["buf"], minr=p["minr"], maxr=p["maxr"], imb=p["imb"], big=p["big"], split="2026-10-20")
    if CL_STATE.get("contract") not in (None, nm): log(f"CL ROLL {CL_STATE['contract']} -> {nm}")
    CL_STATE["contract"] = nm
    D = CLD("CL", start)
    if len(D.days) >= 2 and D.days[-2]["valid"]: D.days[-1]["valid"] = True
    B5 = D.bars(300)
    sigs = S.setup_orb(D, B5, L=30, flow=False, names=("ny",))
    for g in sigs:
        g["tstop"] = 240; dd = cl_dd3(B5, g["a"] - 1, g["sg"])
        g["flags"] = ("DD3_with;" if dd else "") + "contract=" + nm.split(".")[0]; g["dd3"] = dd
    res = run_setup(D, "CL_OR30NY_retest", sigs) + run_setup(D, "CL_OR30NY_retest_DD3", [g for g in sigs if g["dd3"]])
    changed = False; n_new = 0
    for row in res:
        if row["entry_time"] < CFG["log_from"]: continue
        old = rows.get(row["id"])
        if old and old.get("status") == "CLOSED": continue
        row["first_seen_local"] = old["first_seen_local"] if old else stamp
        if old: row["source"] = old["source"]
        else:
            age = (now - dt.datetime.fromisoformat(row["entry_time"])).total_seconds()
            row["source"] = "live" if age <= 600 else "backfill"; n_new += 1
            log(f"NEW {row['source']} {row['id']} entry {row['entry']} sl {row['sl']} tp {row['tp']} info {row['info']} flags {row['flags']}")
        row["last_update_local"] = stamp; row["in_window"] = 0; row["push"] = 0
        if old is None or any(str(old.get(k, "")) != str(row.get(k, "")) for k in ("status", "exit", "R", "maeR", "mfeR", "flags")):
            changed = True
            if old and row["status"] == "CLOSED": log(f"CLOSED {row['id']} {row['exit']} R={row['R']}")
        rows[row["id"]] = row
    return changed, {"contract": nm, "vol_24h": vol, "last_tick_local": last, "days": len(D.days), "or30_signals": len(sigs), "new": n_new,
                     "roll_note": "CLF7 het han ~17/12/2026; can mo chart CLG7.NYMEX truoc ~10/12 de file .scid co du lieu, tracker tu chon hop dong volume lon nhat 24h",
                     "secs": round(time.time() - t0, 2)}


def cycle(rows):
    now = dt.datetime.now(); stamp = now.strftime("%Y-%m-%d %H:%M:%S")
    start = (now - dt.timedelta(days=CFG["days_back"])).strftime("%Y-%m-%d %H:%M:%S")
    st = {"updated_local": stamp, "mode": "LOG-ONLY", "symbols": {}}; snap = {"updated_local": stamp, "note": "tham khảo phân tích, không phải tín hiệu", "symbols": {}}
    changed = False
    for sym, p in CFG["symbols"].items():
        t0 = time.time()
        try:
            D = R.Data(sym, start)
            if len(D.days) >= 2 and D.days[-2]["valid"]: D.days[-1]["valid"] = True
            B5 = D.bars(300); B1 = D.bars(60)
            csig = S.setup_C(D, B5)
            for g in csig: g["tstop"] = 240
            cb = [int(F.bar_index(B5, g["a"] - 1)) for g in csig]
            q = set(cb) | {B5["n"] - 1}
            im = F.interest_map(D, B5, bw=p["bw"], whale_min=p["whale"], query=q)
            tt = F.trapped_zones(D, B1, min_block=p["tt_min_block"], zone_thr=p["tt_zone_thr"], prox=p["tt_prox"])
            ag = F.absorption_gradient(B5); sr = F.stop_runs(D, B1)
            t1 = B1["tend"]
            zones = [(z["side"], z["bot"], z["top"], int(t1[z["conf"]]), (int(t1[z["erase"]]) if z["erase"] not in (None, -1) else 1 << 62)) for z in tt["zones"]]
            srev = [(int(t1[e["bar"]]), e["sg"]) for e in sr]
            for g, i5 in zip(csig, cb): g["flags"] = c_flags(D, g, i5, im, zones, srev, ag, B5)
            sw = lambda B, i, sg, info: F.swing_sig(D, B, i, sg, info)
            res = run_setup(D, "C_annot", csig)
            res += run_setup(D, "IM_defend_S4", [s for s in (sw(B5, e["bar"], e["side"], "lvl %.2f-%.2f s%.1f" % (e["lo"] / D.T, e["hi"] / D.T, e["score"])) for e in im["defends"] if e["score"] >= 4) if s])
            res += run_setup(D, "IM_defend_S4_whale", [s for s in (sw(B5, e["bar"], e["side"], "lvl %.2f-%.2f s%.1f w%.1f" % (e["lo"] / D.T, e["hi"] / D.T, e["score"], e["whale"])) for e in im["defends"] if e["score"] >= 4 and e["whale"] > 0) if s])
            res += run_setup(D, "TT_retest", [s for s in (sw(B1, e["bar"], e["sg"], "zone %.2f-%.2f" % (e["zone"]["bot"] / D.T, e["zone"]["top"] / D.T)) for e in tt["retests"]) if s])
            res += run_setup(D, "TT_confirm", [s for s in (sw(B1, z["conf"], z["side"], "zone %.2f-%.2f" % (z["bot"] / D.T, z["top"] / D.T)) for z in tt["zones"]) if s])
            bsc = CFG.get("bs_seeker", {})
            if bsc.get("enabled"):
                try:
                    if sym in bsc.get("fvg_syms", []): res += run_setup(D, "BS_LvlFVG_1m", BS.fvg_sigs(D, B1))
                    if sym in bsc.get("lvn_syms", []): res += run_setup(D, "BS_LVN_retest_HVN", BS.lvn_sigs(D, B5))
                except Exception: log(f"{sym} bs_seeker error {traceback.format_exc()}")
            res += run_setup(D, "SR_PD_IB", [s for s in (sw(B1, e["bar"], e["sg"], "%s %.2f" % (e["name"], e["level"] / D.T)) for e in sr if not e["name"].startswith("SW")) if s])
            n_new = 0
            for row in res:
                if row["entry_time"] < CFG["log_from"]: continue
                old = rows.get(row["id"])
                if old and old.get("status") == "CLOSED": continue
                row["first_seen_local"] = old["first_seen_local"] if old else stamp
                if old: row["source"] = old["source"]
                else:
                    age = (now - dt.datetime.fromisoformat(row["entry_time"])).total_seconds()
                    row["source"] = "live" if age <= 600 else "backfill"; n_new += 1
                    log(f"NEW {row['source']} {row['id']} entry {row['entry']} sl {row['sl']} tp {row['tp']} info {row['info']} flags {row['flags']}")
                row["last_update_local"] = stamp; row["in_window"] = 0; row["push"] = 0
                if old is None or any(str(old.get(k, "")) != str(row.get(k, "")) for k in ("status", "exit", "R", "maeR", "mfeR")):
                    changed = True
                    if old and row["status"] == "CLOSED": log(f"CLOSED {row['id']} {row['exit']} R={row['R']}")
                rows[row["id"]] = row
            snap["symbols"][sym] = snapshot(D, B5, B1, im, tt, sr, ag)
            st["symbols"][sym] = {"last_tick_local": R.fl(int(D.t[-1])), "days": len(D.days), "c_signals": len(csig), "im_defends": len(im["defends"]),
                                  "whales": im["n_whales"], "tt_zones": len(tt["zones"]), "stop_runs": len(sr), "new": n_new, "secs": round(time.time() - t0, 2)}
        except Exception as e:
            st["symbols"][sym] = {"error": str(e)}; log(f"{sym} error {traceback.format_exc()}")
    if CFG.get("cl_tracker", {}).get("enabled"):
        try:
            ch, info = cl_cycle(rows, now, stamp, start); changed = changed or ch; st["symbols"]["CL"] = info
        except Exception as e:
            st["symbols"]["CL"] = {"error": str(e)}; log(f"CL error {traceback.format_exc()}")
    if changed or not os.path.exists(OUT): save_rows(rows)
    for path, obj in ((STATUS, st), (STATE, snap)):
        with open(path + ".tmp", "w", encoding="utf-8") as f: json.dump(obj, f, ensure_ascii=False, indent=1)
        os.replace(path + ".tmp", path)

def main():
    lockf = open(os.path.join(HERE, "of15.lock"), "w")
    try: msvcrt.locking(lockf.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError: log("another instance running; exit"); return
    with open(os.path.join(HERE, "of15.pid"), "w") as f: f.write(str(os.getpid()))
    log("of_live v1.5 started (LOG-ONLY, no Telegram)")
    rows = load_rows(); once = "--once" in sys.argv
    while True:
        t = time.time()
        try: cycle(rows)
        except Exception: log(traceback.format_exc())
        if once: break
        time.sleep(max(10, CFG["interval_sec"] - (time.time() - t)))

if __name__ == "__main__": main()
