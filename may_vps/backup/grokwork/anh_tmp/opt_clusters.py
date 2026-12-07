import json, gzip
from pathlib import Path
from datetime import datetime

v2 = json.loads(Path(r"C:\GrokWork\fxa_levels_v2.json").read_text(encoding="utf-8"))
for name in ["GC","ES"]:
    s = v2["symbols"][name]
    print("====", name, "ts", s.get("ts"), "spot", s.get("spot"))
    print("zero_dte:", json.dumps(s.get("zero_dte"), ensure_ascii=False)[:2000])
    print("oi_clusters:", json.dumps(s.get("oi_clusters"), ensure_ascii=False)[:2500])
    print("volume:", json.dumps(s.get("volume"), ensure_ascii=False)[:1500])
    print("expiries:", json.dumps(s.get("expiries"), ensure_ascii=False)[:1500])
    print()

# latest quotes + basis log last 8
q = json.loads(Path(r"C:\GrokWork\idx_alerts\mt5_quotes.json").read_text(encoding="utf-8"))
print("==== mt5_quotes ====")
print(json.dumps(q, ensure_ascii=False, indent=2))

print("\n==== cfd_basis_log last 6 ====")
p = Path(r"C:\GrokWork\idx_alerts\cfd_basis_log.jsonl")
lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
for line in lines[-6:]:
    print(line)

# gap_nhoi log last lines / mtime
gp = Path(r"C:\GrokWork\gap_nhoi\log.txt")
print("\n==== gap_nhoi mtime", datetime.fromtimestamp(gp.stat().st_mtime).strftime("%H:%M:%S"), "last 3 ====")
print("\n".join(gp.read_text(encoding="utf-8", errors="replace").splitlines()[-5:]))
