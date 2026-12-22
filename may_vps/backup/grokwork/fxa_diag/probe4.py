import asyncio, json, sys, time, os, glob
sys.path.insert(0, r"C:\GrokWork\fxa")
from fxa_lib import connect
def disk():
    import shutil; return round(shutil.disk_usage("C:\\").free/1e6,1)
def fdb():
    d=os.path.expandvars(r"%LOCALAPPDATA%\FxaurumRithmic")
    tot=0
    for r,_,fs in os.walk(os.path.join(d,"FlowDb")):
        for f in fs:
            try: tot+=os.path.getsize(os.path.join(r,f))
            except: pass
    return tot
async def main():
    ws, g = await connect()
    print("free MB before", disk(), "FlowDb bytes", fdb())
    r = await g.rpc("recordSet", {"add":["COMEX.GCG7"],"remove":[]}, timeout=15); print("recordSet add:", json.dumps(r)[:600])
    for i in range(6):
        await asyncio.sleep(20)
        r = await g.rpc("recStatus", {}, timeout=15)
        print(i, "recStatus", json.dumps(r.get("result"))[:700], "freeMB", disk(), "FlowDb", fdb())
    await ws.close()
asyncio.run(main())
