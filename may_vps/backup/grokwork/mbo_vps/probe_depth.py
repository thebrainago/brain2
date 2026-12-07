# Read-only gateway probe (02/12/2026): which depth/MBO streams does the VPS gateway serve? No orders, no settings.
import asyncio, json, sys, time
sys.path.insert(0, r"C:\GrokWork\fxa")
from fxa_lib import connect, set_below_normal
CANDS = ["CME.ESZ6@trade", "CME.ESZ6@bookTicker", "CME.ESZ6@depth", "CME.ESZ6@depth10", "CME.ESZ6@mbo", "CME.ESZ6@orderbook",
         "COMEX.GCG7@depth", "COMEX.GCG7@mbo", "CME.NQZ6@trade", "CME.NQZ6@depth", "CME.ESZ6@iceberg", "CME.ESZ6@absorption"]
async def main():
    set_below_normal()
    ws, g = await connect()
    rep = {"logged_in": g.logged_in, "notices": [str(n)[:200] for n in g.notices[-3:]], "subs": {}, "counts": {}}
    for st in CANDS:
        r = await g.rpc("SUBSCRIBE", [st], timeout=10)
        rep["subs"][st] = str(r.get("error") or r.get("result"))[:200]
    t0 = time.time(); await g.drain(10); dt = time.time() - t0
    for k, v in list((g.streams or {}).items()):
        s = v[-1] if v else None
        rep["counts"][k] = {"n": len(v), "per_sec": round(len(v) / dt, 1), "bytes_sample": len(json.dumps(s, default=str)) if s else 0, "sample": json.dumps(s, default=str)[:300]}
    try: await g.rpc("UNSUBSCRIBE", CANDS, timeout=10)
    except Exception as e: rep["unsub_err"] = str(e)
    try: await ws.close()
    except Exception: pass
    print(json.dumps(rep, ensure_ascii=False, indent=1))
asyncio.run(main())
