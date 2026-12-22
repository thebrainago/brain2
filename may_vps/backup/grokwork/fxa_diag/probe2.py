import asyncio, json, sys, time, collections
sys.path.insert(0, r"C:\GrokWork\fxa")
from fxa_lib import connect
async def main():
    ws, g = await connect()
    print("md", g.logged_in)
    streams = ["COMEX.GCG7@trade","COMEX.GCG7@sweeps","COMEX.GCG7@stops","COMEX.GCG7@absorption","COMEX.GCG7@bigTrade"]
    r = await g.rpc("SUBSCRIBE", streams, timeout=15); print("SUB", json.dumps(r)[:400])
    cnt = collections.Counter(); first = {}
    t0 = time.time()
    while time.time()-t0 < 75:
        try: raw = await asyncio.wait_for(ws.recv(), timeout=5)
        except asyncio.TimeoutError: continue
        m = json.loads(raw); st = str(m.get("stream")); 
        cnt[st] += 1
        if st not in first: first[st] = (round(time.time()-t0,1), json.dumps(m.get("data"))[:200])
    print(dict(cnt)); print(first)
    r = await g.rpc("LIST_SUBSCRIPTIONS", None, timeout=15); print("LIST", json.dumps(r)[:600])
    await g.rpc("UNSUBSCRIBE", streams, timeout=10)
    await ws.close()
asyncio.run(main())
