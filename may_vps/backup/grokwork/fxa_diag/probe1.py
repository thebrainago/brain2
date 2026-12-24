import asyncio, json, sys, time
sys.path.insert(0, r"C:\GrokWork\fxa")
from fxa_lib import connect
async def main():
    ws, g = await connect()
    print("md", g.logged_in)
    r = await g.rpc("LIST_SUBSCRIPTIONS", None, timeout=15)
    print("LIST", json.dumps(r)[:1500])
    now = int(time.time()*1000)
    for m in ("flowRecs",):
        r = await g.rpc(m, {"exchange":"COMEX","symbol":"GCG7","startTime":now-3600_000*3,"endTime":now}, timeout=30)
        res = r.get("result") or {}
        print(m, "status", r.get("status"), r.get("error"), {k:(len(v) if isinstance(v,list) else v) for k,v in res.items()})
        print("cov", res.get("cov"), "abcov", res.get("abcov"))
    for m in ("recCoverage","heartbeat","diag","gatewayInfo","status"):
        try:
            r = await g.rpc(m, {"exchange":"COMEX","symbol":"GCG7"}, timeout=10)
            print(m, json.dumps(r)[:600])
        except Exception as e: print(m, "ERR", repr(e))
    await ws.close()
asyncio.run(main())
