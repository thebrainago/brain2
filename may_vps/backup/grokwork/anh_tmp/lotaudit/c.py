import json, collections
c=collections.defaultdict(collections.Counter)
for l in open(r"C:\GrokWork\he_2911\state\signals.jsonl",encoding="utf-8"):
    try: j=json.loads(l)
    except: continue
    c[j["sys"]]["ok" if j.get("ok") else ("skip:"+str(j.get("skip")))] +=1
for s,v in c.items(): print(s, dict(v))
