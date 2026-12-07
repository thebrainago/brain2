import json
from pathlib import Path
from datetime import datetime

v2 = json.loads(Path(r"C:\GrokWork\fxa_levels_v2.json").read_text(encoding="utf-8"))
print("updated", v2.get("updated_local"), "note", v2.get("note"))
syms = v2.get("symbols") or {}
print("symbol keys:", list(syms.keys()))
for k,v in syms.items():
    if not isinstance(v, dict):
        print(k, type(v))
        continue
    print("\n====", k, "keys", list(v.keys())[:30])
    # print high-level fields only
    keep = {}
    for fk in ["symbol","underlying","ts","updated","spot","price","futures","gc","es","call_wall","put_wall","max_pain","gamma_flip","net_gex","gex","source","v1","error","age","dte"]:
        if fk in v:
            keep[fk] = v[fk]
    # also nested summary
    for fk, fv in v.items():
        if fk in keep:
            continue
        if isinstance(fv, (int,float,str,bool)) or fv is None:
            keep[fk] = fv
        elif isinstance(fv, dict) and fk in ("summary","walls","gex","levels","meta","header"):
            keep[fk] = fv
    print(json.dumps(keep, ensure_ascii=False, indent=2)[:4000])

# GC_latest / ES_latest top-level
for p in [r"C:\GrokWork\data\fxa_raw\GC_latest.json", r"C:\GrokWork\data\fxa_raw\ES_latest.json"]:
    obj = json.loads(Path(p).read_text(encoding="utf-8"))
    print("\n#####", p, "top keys", list(obj.keys()) if isinstance(obj, dict) else type(obj))
    if isinstance(obj, dict):
        keep = {k: obj[k] for k in obj if not isinstance(obj[k], (list, dict))}
        print("scalars:", json.dumps(keep, ensure_ascii=False, indent=2)[:3000])
        for k,v in obj.items():
            if isinstance(v, dict):
                scalars = {kk:vv for kk,vv in v.items() if not isinstance(vv, (list, dict))}
                print(" dict", k, "scalar keys:", json.dumps(scalars, ensure_ascii=False)[:1500])
            elif isinstance(v, list):
                print(" list", k, "len", len(v), "first", str(v[0])[:200] if v else None)
