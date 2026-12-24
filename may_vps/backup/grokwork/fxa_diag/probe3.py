import asyncio, json, sys
sys.path.insert(0, r"C:\GrokWork\fxa")
from fxa_lib import connect
async def main():
    ws, g = await connect()
    for m,p in (("recStatus",{}),("recCoverage",{"exchange":"COMEX","symbol":"GCG7"})):
        r = await g.rpc(m, p, timeout=15); print(m, json.dumps(r)[:1500])
    await ws.close()
asyncio.run(main())
