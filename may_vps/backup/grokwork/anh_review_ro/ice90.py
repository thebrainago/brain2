import json,datetime as dt,collections
day=dt.datetime.now().strftime("%Y%m%d"); f=r"C:\GrokWork\data\flow_archive\%s\GC_iceberg.jsonl"%day
last={}
for l in open(f,encoding="utf-8"):
    try: d=json.loads(l)["d"]
    except: continue
    if d.get("closed"): last[d["oid"]]=d
c=collections.defaultdict(lambda:[0,0,0]); 
for d in last.values():
    t=dt.datetime.fromtimestamp(d["lastMs"]/1000)
    if t<dt.datetime.now()-dt.timedelta(minutes=90): continue
    b=round(d["price"]/2.5)*2.5; c[(b,d["side"])][0]+=d["filled"]; c[(b,d["side"])][1]+=d.get("hidden",0); c[(b,d["side"])][2]+=1
for k in sorted(c): print(k,c[k])
