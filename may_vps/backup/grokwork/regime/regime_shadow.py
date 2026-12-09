# regime_shadow.py - market-regime filter, SHADOW watcher (read-only). Runs every 5 min via task "Regime-Shadow".
# Regime: Kaufman efficiency ratio on completed H1 closes, ER = |C_t - C_t-N| / sum|dC| (N=24); trend if ER >= th (0.30), else range.
# Never sends, modifies or closes orders. In mode "live" it only writes flag files that a patched EA could read.
import json, os, sys, time, datetime as dt
import MetaTrader5 as mt5
C = r"C:\GrokWork\common"; CFG = os.path.join(C, "regime_config.json")
SH = os.path.join(C, "regime_shadow.jsonl"); EN = os.path.join(C, "regime_entries.jsonl")
ST = os.path.join(C, "regime_state.json"); LOG = r"C:\GrokWork\regime\regime_shadow.log"
SYSN = ['g2','x1','xs2','xs4','xs6','xs7','xs10','u13','u12','u2','up1','up2']
MAG = {2026112901 + i: s for i, s in enumerate(SYSN)}
MAG.update({20261219: 'V19', 20261220: 'IBS_US500', 20261222: 'IBS_gold', 20261230: 'DOW'})
def log(m):
    with open(LOG, "a") as f: f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {m}\n")
def jl(p, o):
    with open(p, "a") as f: f.write(json.dumps(o) + "\n")
def er_series(sym, n):
    r = mt5.copy_rates_from_pos(sym, mt5.TIMEFRAME_H1, 1, n * 3 + 5)   # pos 1 = last COMPLETED bar
    if r is None or len(r) < n + 2: return None
    return [(int(x['time']) + 3600, float(x['close'])) for x in r]       # stamp at bar close (server time)
def er_at(ser, ts, n):
    cs = [c for t, c in ser if t <= ts]
    if len(cs) < n + 1: return None
    w = cs[-(n + 1):]; ch = abs(w[-1] - w[0]); v = sum(abs(w[i] - w[i - 1]) for i in range(1, len(w)))
    return ch / v if v > 0 else 0.0
def main():
    cfg = json.load(open(CFG)); mode = cfg.get("mode", "shadow")
    if mode == "off": return
    n, th = int(cfg["er_n"]), float(cfg["er_th"])
    if not mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe"):
        log(f"init fail {mt5.last_error()}"); return
    try:
        if mt5.account_info().trade_mode != 0: log("not demo -> stop"); return
        st = json.load(open(ST)) if os.path.exists(ST) else {}
        now = int(time.time())
        ser = {s: er_series(s, n) for s in ("XAUUSDm", "US500m")}
        reg_now = {}
        for s, v in ser.items():
            if v: e = er_at(v, 10**12, n); reg_now[s] = dict(er=round(e, 3), regime="trend" if e >= th else "range", bar_close=v[-1][0])
        since = st.get("last_deal_time", now - 3600)
        D = mt5.history_deals_get(dt.datetime.fromtimestamp(since - 120), dt.datetime.now() + dt.timedelta(days=1)) or []
        seen = set(st.get("seen", []))
        rules = {r["magic"]: r for r in cfg.get("rules", [])}
        for x in D:
            if x.entry != 0 or x.magic not in MAG or x.ticket in seen: continue
            seen.add(x.ticket); sym = x.symbol
            e = er_at(ser.get(sym) or [], x.time, n)    # deal.time is server time, same clock as bars
            reg = None if e is None else ("trend" if e >= th else "range")
            rec = dict(ts=dt.datetime.now().isoformat(timespec="seconds"), sys=MAG[x.magic], symbol=sym,
                       deal_time_server=dt.datetime.utcfromtimestamp(x.time).strftime("%Y-%m-%d %H:%M:%S"),
                       dir="buy" if x.type == 0 else "sell", volume=x.volume, price=x.price, position=x.position_id,
                       er=None if e is None else round(e, 3), regime=reg, mode=mode)
            r = rules.get(x.magic); rec["would_block"] = bool(r and reg == r["block_when"])
            jl(EN, rec)
            if rec["would_block"]:
                rec["rule"] = f'{r["sys"]} off in {r["block_when"]}'; rec["apply_in_live"] = r.get("apply_in_live", False); jl(SH, rec)
            since = max(since, int(x.time))
        if mode == "live":   # flag files only; the EA must be patched to honour them
            fd = os.path.join(os.environ["APPDATA"], r"MetaQuotes\Terminal\Common\Files\regime"); os.makedirs(fd, exist_ok=True)
            for m, r in rules.items():
                rn = reg_now.get(r["symbol"])
                if not rn: continue   # no fresh bars -> leave old flag; EA treats a stale flag as allow
                blk = 1 if (r.get("apply_in_live") and rn["regime"] == r["block_when"]) else 0
                open(os.path.join(fd, f"block_{r['sys']}.txt"), "w").write(f"{blk}\n{rn['bar_close']}\n{rn['regime']} er={rn['er']}\n")
        st.update(last_deal_time=since, seen=sorted(seen)[-500:], regime_now=reg_now, mode=mode, ts=dt.datetime.now().isoformat(timespec="seconds"))
        json.dump(st, open(ST, "w"), indent=1)
    finally:
        mt5.shutdown()
if __name__ == "__main__":
    try: main()
    except Exception as ex: log(f"error {ex!r}")
