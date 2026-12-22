import json,datetime as dt,collections,sys
f=r"C:\GrokWork\data\flow_archive\%s\GC_%s.jsonl"
day=dt.datetime.now().strftime("%Y%m%d")
ice=collections.defaultdict(lambda:[0,0]); last={}
for l in open(f%(day,"iceberg"),encoding="utf-8"):
    try: d=json.loads(l)["d"]
    except: continue
    if d.get("closed"): last[d["oid"]]=d
for d in last.values():
    t=dt.datetime.fromtimestamp(d["lastMs"]/1000)
    if t<dt.datetime.now()-dt.timedelta(hours=6): continue
    b=round(d["price"]/5)*5; ice[(b,d["side"])][0]+=d["filled"]; ice[(b,d["side"])][1]+=1
print("ICEBERG last6h bucket5 side filled n (GC)")
for k in sorted(ice): 
    if ice[k][0]>=10: print(k,ice[k])
tot={"B":0,"S":0}
for k,v in ice.items(): tot[k[1]]+=v[0]
print("tot",tot)
walls=[]
for l in open(f%(day,"liquidity"),encoding="utf-8"):
    try: d=json.loads(l)["d"]
    except: continue
    if d.get("peak",0)>=40: walls.append((dt.datetime.fromtimestamp(d["t1"]/1000).strftime("%H:%M"),d["side"],d["price"],d["peak"],d.get("executed"),d.get("outcome")))
print("LIQ walls peak>=40, last 25:")
for w in walls[-25:]: print(w)
