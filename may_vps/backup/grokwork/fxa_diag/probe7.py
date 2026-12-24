import asyncio, json, sys
sys.path.insert(0, r"C:\GrokWork\fxa")
from fxa_lib import connect
async def main():
    ws, g = await connect()
    r = await g.rpc("recordSet", {"add":["CME.ESH7"],"remove":[]}, timeout=15); print("recordSet add ES:", json.dumps(r))
    await asyncio.sleep(45)
    r = await g.rpc("recStatus", {}, timeout=15); print(json.dumps(r)[:900])
    await ws.close()
asyncio.run(main())
