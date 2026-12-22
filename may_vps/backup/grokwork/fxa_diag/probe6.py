import asyncio, json, sys, time, os, shutil
sys.path.insert(0, r"C:\GrokWork\fxa")
from fxa_lib import connect
D=os.path.expandvars(r"%LOCALAPPDATA%\FxaurumRithmic")
def tree():
    tot=0; newest=[]
    for r,_,fs in os.walk(D):
        for f in fs:
            p=os.path.join(r,f)
            try: tot+=os.path.getsize(p)
            except: pass
    return tot
def free(): return round(shutil.disk_usage("C:\\").free/1e6,1)
async def main():
    ws, g = await connect()
    t0=time.time(); b0=tree(); print("before: free MB",free(),"fxa dir MB",round(b0/1e6,1))
    r = await g.rpc("domRecord", {"on":True}, timeout=15); print("domRecord on ->", json.dumps(r)[:300])
    for i in range(8):
        await asyncio.sleep(15)
        r = await g.rpc("recStatus", {}, timeout=15); res=r.get("result",{})
        print(i, "on",res.get("on"),"written",res.get("written"),"dropped",res.get("dropped"),"syms",json.dumps(res.get("syms")), "free",free(),"growth MB",round((tree()-b0)/1e6,2))
        if tree()-b0 > 60e6:
            print("ABORT growth"); await g.rpc("domRecord", {"on":False}, timeout=15); break
    await ws.close()
asyncio.run(main())
