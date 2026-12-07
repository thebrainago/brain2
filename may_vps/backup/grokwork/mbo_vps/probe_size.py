# Read-only 60s size measurement of @mbo/@trade streams (02/12/2026). Nothing written except stdout.
import asyncio, json, sys, time, gzip, io
sys.path.insert(0, r"C:\GrokWork\fxa")
from fxa_lib import connect, set_below_normal
ST = ["CME.ESZ6@mbo", "COMEX.GCG7@mbo", "CME.NQZ6@mbo", "CME.ESZ6@trade", "COMEX.GCG7@trade", "CME.NQZ6@trade"]
async def main():
    set_below_normal()
    ws, g = await connect()
    await g.rpc("SUBSCRIBE", ST, timeout=10)
    t0 = time.time(); await g.drain(60); dt = time.time() - t0
    out = {}
    for k, v in list((g.streams or {}).items()):
        raw = "\n".join(json.dumps(x, separators=(",", ":"), default=str) for x in v).encode()
        bio = io.BytesIO(); 
        with gzip.GzipFile(fileobj=bio, mode="wb", compresslevel=6) as z: z.write(raw)
        lv = [len(x.get("bids", [])) + len(x.get("asks", [])) for x in v if isinstance(x, dict)]
        out[k] = dict(n=len(v), raw_kb_s=round(len(raw)/1024/dt, 1), gz_kb_s=round(len(bio.getvalue())/1024/dt, 2), levels=max(lv) if lv else 0, keys=list(v[-1].keys()) if v and isinstance(v[-1], dict) else None)
    try: await g.rpc("UNSUBSCRIBE", ST, timeout=10)
    except Exception: pass
    await ws.close()
    print(json.dumps(out, indent=1))
asyncio.run(main())
