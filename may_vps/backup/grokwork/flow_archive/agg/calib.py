import sys, asyncio, json, time, collections
from datetime import datetime, timezone, timedelta
sys.path.insert(0, r"C:\GrokWork\fxa"); sys.path.insert(0, r"C:\GrokWork\flow_archive\agg")
import fxa_lib, aggrebuild as A
fxa_lib.set_below_normal()
VN = timezone(timedelta(hours=7))
def ms(s): return int(datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=VN).timestamp()*1000)
def vn(m): return datetime.fromtimestamp(m/1000, VN).strftime("%m-%d %H:%M:%S")
async def calib(g, label, ex, sym, a, b, tick=0.1):
    t0, t1 = ms(a), ms(b)
    fr = await g.rpc("flowRecs", {"exchange":ex,"symbol":sym,"startTime":t0,"endTime":t1}, timeout=120)
    res = fr.get("result") or {}
    sw, cs, ab = res.get("sw") or [], res.get("cs") or [], res.get("ab") or []
    cov = res.get("cov") or []
    rows = []
    for k in range(0, 1):
        r = await g.rpc("aggTrades", {"exchange":ex,"symbol":sym,"startTime":t0,"endTime":t1,"limit":0}, timeout=180); rows = r.get("result") or []
    # restrict to coverage windows
    def incov(t): return any(c[0] <= t <= c[1] for c in cov)
    rows = [x for x in rows if incov(x[0])]
    ev = A.events(rows, tick)
    print("==", label, sym, a, b, "cov", [(vn(c[0]), vn(c[1])) for c in cov], "gateway sw/cs/ab", len(sw), len(cs), len(ab), "| my prints", len(rows), "events", len(ev), "ordId nonempty", sum(1 for x in rows if x[4]))
    # event-level matching to gateway sw: key (side, vol, minP, maxP) and time within 3 ms
    gw = collections.defaultdict(list)
    for x in sw: gw[(x[1], x[2], round(x[3],2), round(x[4],2))].append(x[0])
    mine = collections.defaultdict(list)
    for e in ev:
        if e["side"] in ("B","S"): mine[(e["side"], e["vol"], round(e["minP"],2), round(e["maxP"],2))].append(e["t"])
    exact = 0; timed = 0
    for k, tl in gw.items():
        ml = sorted(mine.get(k, []))
        for t in tl:
            if ml: 
                exact += 1
                if any(abs(t-m) <= 5 for m in ml): timed += 1
    print("  sw match: gateway", len(sw), "| (side,vol,minP,maxP) found in mine", exact, "| + time<=5ms", timed, "| mine events with side", sum(len(v) for v in mine.values()))
    gv = sum(x[2] for x in sw); mv = sum(e["vol"] for e in ev if e["side"] in ("B","S"))
    print("  total vol gateway sw", gv, "mine", mv, "| multi-level events gateway", sum(1 for x in sw if x[3]!=x[4]), "mine", sum(1 for e in ev if e["minP"]!=e["maxP"]))
    # absorption: per (event, price)
    gab = collections.Counter((x["side"], round(x["price"],2), x["vol"], x["count"]) for x in ab)
    mab = collections.Counter()
    for e in ev:
        if e["side"] not in ("B","S"): continue
        for pk,(v,c) in e["px"].items(): mab[(e["side"], round(pk*tick,2), v, c)] += 1
    common = sum((gab & mab).values())
    print("  ab records gateway", sum(gab.values()), "mine", sum(mab.values()), "common(side,price,vol,count)", common, "=> %.1f%% of gateway" % (100*common/max(1,sum(gab.values()))))
    # stops
    sc = A.stop_cascades(ev, tick)
    print("  cs gateway", len(cs), "mine(proxy)", len(sc), "sample gw", cs[:2], "sample mine", [(x["t"],x["side"],x["trigVol"],x["stopVol"],x["stopCount"]) for x in sc[:2]])
    mc = {(x["side"], x["stopCount"]): 0 for x in sc}
    hit = 0
    for x in cs:
        for y in sc:
            if abs(y["t"]-x[0]) <= 5 and y["side"] == x[1] and y["stopCount"] == x[5]: hit += 1; break
    print("  cs matched (time<=5ms, side, stopCount)", hit, "of", len(cs))
async def main():
    ws, g = await fxa_lib.connect()
    await calib(g, "30/11 window", "COMEX", "GCG7", "2026-11-30 23:30", "2026-12-01 00:20")
    await calib(g, "04/12 window", "COMEX", "GCG7", "2026-12-04 14:00", "2026-12-04 14:15")
    await ws.close()
asyncio.run(main())
