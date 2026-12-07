import json, datetime as dt
L=[json.loads(x) for x in open(r"C:\GrokWork\he_2911\dry\signals_dry.jsonl",encoding="utf-8") if x.strip()][1:]
for e in L:
    t=dt.datetime.fromisoformat(e["entry_utc"].replace("+00:00",""))+dt.timedelta(hours=7)
    print(t.strftime("%d/%m %H:%M local"), e["asset"], e["sys"], "SELL" if e["dir"]<0 else "BUY", round(e["close"],1), e["lot"], e.get("skip",""))
