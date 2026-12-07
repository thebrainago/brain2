import json, datetime as dt, collections
L=[json.loads(x) for x in open(r"C:\GrokWork\he_2911\dry\signals_dry.jsonl",encoding="utf-8") if x.strip()][21:]
X=[e for e in L if e["asset"]=="XAU"]
print("total new", len(L), "XAU", len(X))
c=collections.Counter()
rows=[]
for e in X:
    t=dt.datetime.fromisoformat(e["entry_utc"].replace("+00:00",""))+dt.timedelta(hours=7)
    rows.append((t,e))
rows.sort(key=lambda r:r[0])
for t,e in rows: print(t.strftime("%d/%m %H:%M"), e["sys"], "SELL" if e["dir"]<0 else "BUY", round(e["close"],1), e["lot"], e.get("skip",""))
