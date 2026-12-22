import asyncio, json, sys
sys.path.insert(0, r"C:\GrokWork\fxa")
from fxa_lib import connect
async def main():
    ws, g = await connect()
    for m,p in (("domRecord",{}),("heatRecord",{}),("setRecordWatchlist",{}),("recStatus",{})):
        r = await g.rpc(m, p, timeout=15); print(m, json.dumps(r)[:700])
    await ws.close()
asyncio.run(main())
