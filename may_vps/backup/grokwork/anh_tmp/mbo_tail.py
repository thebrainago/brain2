import gzip, json
from pathlib import Path
from datetime import datetime

def last_jsonl_gz(path, n=8):
    recs = []
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            line=line.strip()
            if line:
                recs.append(line)
                if len(recs) > 5000:
                    recs = recs[-n*20:]
    recs = recs[-n:]
    out=[]
    for line in recs:
        try:
            out.append(json.loads(line))
        except Exception:
            out.append({"raw": line[:300]})
    return out

for path in [
    r"C:\GrokWork\mbo_vps\data\open\MBO_GC_2026-12-07_08h.jsonl.gz",
    r"C:\GrokWork\mbo_vps\data\open\MBO_ES_2026-12-07_08h.jsonl.gz",
]:
    p=Path(path)
    print("====", p.name, "mtime", datetime.fromtimestamp(p.stat().st_mtime).strftime("%H:%M:%S"), "size", p.stat().st_size)
    recs = last_jsonl_gz(path, 3)
    for r in recs:
        # compact: keep time, type, price, bids/asks tops
        if not isinstance(r, dict):
            print(r)
            continue
        keys=list(r.keys())
        print(" keys", keys[:25])
        # print a compact version
        compact={}
        for k,v in r.items():
            if isinstance(v, list) and k.lower() in ("bids","asks","bid","ask","book","levels","b","a"):
                compact[k]=v[:5]
            elif isinstance(v, dict):
                compact[k]={kk:vv for kk,vv in list(v.items())[:15]}
            else:
                compact[k]=v
        print(json.dumps(compact, ensure_ascii=False)[:2000])
        print("---")
