# research_signals.py - LOG-ONLY research signals (never pushed to Telegram), approved 18/11/2026 (UTC+7).
# Setups = exact research definitions (C:\GrokWork\backtest\research_2026-11-18\setups.py, copied here):
#   c_80pct_2R : 80% rule, London 08:00 + NY 09:30 open outside prior-day VA, 2 consecutive 30' closes inside VA,
#                SL beyond extreme since open + buffer (clamped to max), TP 2R, hold up to 240' (or 15:55 CT).
#   a_sweep_1m_IB30 : 1-minute first sweep of PDH/PDL or IB30 (London/NY) high/low, close back inside with delta against
#                the poke, SL beyond the poke + buffer (skip if > max), TP 2R, hold up to 120'.
# Same simulation as research Runner (one open trade per setup/symbol, no entry in last 15' before 15:55 CT, SL-first on ties,
# costs GC 2 ticks/side, ES/NQ 1 tick/side). Output: C:\GrokWork\engine_research_signals.csv (in_window=0, push=0 always).
# Read-only on .scid. BelowNormal priority (set by rlib_live). Single instance via research.lock.
import os, sys, csv, time, json, traceback, datetime as dt, msvcrt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import rlib_live as R
import setups as S

OUT = r"C:\GrokWork\engine_research_signals.csv"
STATUS = os.path.join(HERE, "research_status.json")
LOG = os.path.join(HERE, "research.log")
SYMS = ["GC", "ES", "NQ"]
LOG_FROM = "2026-11-17 00:00:00"   # signals before this are not logged (rows 17/11 = backfill, for sanity)
INTERVAL = 60
DAYS_BACK = 5
COLS = ["id", "sym", "setup", "dir", "entry_time", "entry", "sl", "tp", "risk_pts", "hold_max_min", "status", "exit", "exit_time",
        "pnl_pts", "R", "maeR", "mfeR", "hold_min", "info", "window", "data", "first_seen_local", "source", "last_update_local",
        "in_window", "push"]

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

def run_setup(D, name, sigs, tstop_default):
    """Research Runner semantics, plus OPEN status when the hold window has not finished yet."""
    out = []; busy = -1; T = 1.0 / D.T; last_t = int(D.t[-1])
    for g in sorted(sigs, key=lambda x: x["us"]):
        us = g["us"]
        if not D.days[int(D.gid[min(g["a"], len(D.t) - 1)])]["valid"]: continue
        if us < busy or R.close_us(us) - us < 15 * R.MIN: continue
        risk = g["risk"]
        if risk < D.minr: risk = D.minr
        if risk > D.maxr:
            if g.get("clamp"): risk = D.maxr
            else: continue
        tst = g.get("tstop", tstop_default)
        end = min(us + tst * R.MIN, R.close_us(us))
        r = R.sim(D, g["a"], us, g["sg"], g["entry"], risk, 2.0, tst, None)
        sg = g["sg"]; tpd = int(round(2.0 * risk))
        row = dict(sym=D.sym, setup=name, dir="long" if sg == 1 else "short", entry_time=R.fl(us), entry=round(g["entry"] * T, 2),
                   sl=round((g["entry"] - sg * risk) * T, 2), tp=round((g["entry"] + sg * tpd) * T, 2), risk_pts=round(risk * T, 2),
                   hold_max_min=tst, info=g.get("info", ""), window=R.window(us),
                   data="tick" if us >= R.to_us(D.p.get("tick_from", "2000-01-01")) else "1s")
        if r is None or (r["exit"] == "TIME" and last_t < end):
            row.update(status="OPEN", exit="", exit_time="", pnl_pts="", R="",
                       maeR="" if r is None else round(r["maeR"], 2), mfeR="" if r is None else round(r["mfeR"], 2),
                       hold_min=round((last_t - us) / R.MIN, 1))
            busy = end
        else:
            row.update(status="CLOSED", exit=r["exit"], exit_time=R.fl(r["exit_us"]), pnl_pts=round(r["pnl"] * T, 2), R=round(r["R"], 3),
                       maeR=round(r["maeR"], 2), mfeR=round(r["mfeR"], 2), hold_min=round((r["exit_us"] - us) / R.MIN, 1))
            busy = r["exit_us"]
        row["id"] = f'{D.sym}|{name}|{row["entry_time"]}|{row["dir"]}'
        out.append(row)
    return out

def cycle(rows):
    now = dt.datetime.now(); stamp = now.strftime("%Y-%m-%d %H:%M:%S"); start = (now - dt.timedelta(days=DAYS_BACK)).strftime("%Y-%m-%d %H:%M:%S")
    st = {"updated_local": stamp, "symbols": {}}
    changed = False
    for sym in SYMS:
        t0 = time.time()
        try:
            D = R.Data(sym, start)
            if len(D.days) >= 2 and D.days[-2]["valid"]: D.days[-1]["valid"] = True  # day in progress: volume not complete yet
            B1 = D.bars(60)
            res = run_setup(D, "c_80pct_2R", S.setup_80(D, tp="2R"), 240) + run_setup(D, "a_sweep_1m_IB30", S.setup_sweep(D, B1, L=30), 120)
            n_new = 0
            for row in res:
                if row["entry_time"] < LOG_FROM: continue
                old = rows.get(row["id"])
                if old and old.get("status") == "CLOSED": continue  # frozen once closed
                row["first_seen_local"] = old["first_seen_local"] if old else stamp
                if old: row["source"] = old["source"]
                else:
                    age = (now - dt.datetime.fromisoformat(row["entry_time"])).total_seconds()
                    row["source"] = "live" if age <= 300 else "backfill"; n_new += 1
                    log(f"NEW {row['source']} {row['id']} entry {row['entry']} sl {row['sl']} tp {row['tp']} info {row['info']}")
                row["last_update_local"] = stamp; row["in_window"] = 0; row["push"] = 0
                if old is None or any(str(old.get(k, "")) != str(row.get(k, "")) for k in ("status", "exit", "R", "maeR", "mfeR")):
                    changed = True
                    if old and row["status"] == "CLOSED": log(f"CLOSED {row['id']} {row['exit']} R={row['R']}")
                rows[row["id"]] = row
            st["symbols"][sym] = {"last_tick_local": R.fl(int(D.t[-1])), "days": len(D.days), "signals_since_log_from": sum(1 for r in res if r["entry_time"] >= LOG_FROM),
                                  "new": n_new, "secs": round(time.time() - t0, 2)}
        except Exception as e:
            st["symbols"][sym] = {"error": str(e)}; log(f"{sym} error {traceback.format_exc()}")
    if changed or not os.path.exists(OUT): save_rows(rows)
    with open(STATUS + ".tmp", "w", encoding="utf-8") as f: json.dump(st, f, ensure_ascii=False, indent=1)
    os.replace(STATUS + ".tmp", STATUS)

def main():
    lockf = open(os.path.join(HERE, "research.lock"), "w")
    try: msvcrt.locking(lockf.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError: log("another instance running; exit"); return
    with open(os.path.join(HERE, "research.pid"), "w") as f: f.write(str(os.getpid()))
    log("research_signals started (LOG-ONLY, no Telegram)")
    rows = load_rows()
    once = "--once" in sys.argv
    while True:
        t = time.time()
        try: cycle(rows)
        except Exception: log(traceback.format_exc())
        if once: break
        time.sleep(max(5, INTERVAL - (time.time() - t)))

if __name__ == "__main__": main()
