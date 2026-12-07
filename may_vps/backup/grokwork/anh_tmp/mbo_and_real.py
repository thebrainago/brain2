from pathlib import Path
from datetime import datetime
import json, os

# MBO open files
for d in [r"C:\GrokWork\mbo_vps\data\open", r"C:\GrokWork\mbo_vps\data\ready"]:
    p = Path(d)
    print("====", d, "====")
    if not p.exists():
        print("missing")
        continue
    items = list(p.rglob("*"))
    def mt(x):
        try:
            return x.stat().st_mtime
        except Exception:
            return 0
    files = [c for c in items if c.is_file()]
    for c in sorted(files, key=mt, reverse=True)[:40]:
        st = c.stat()
        rel = c.relative_to(p)
        print(datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"), st.st_size, rel)

print("\n==== search XAUUSDc recent files under GrokWork (names only) ====")
root = Path(r"C:\GrokWork")
hits = []
# only scan shallow + likely folders, not huge binaries
cands = []
for sub in [root, root/"gap_nhoi", root/"idx_alerts", root/"common", root/"he_2911", root/"watch", root/"real_dca"]:
    if sub.exists():
        for c in sub.rglob("*"):
            if c.is_file() and c.stat().st_mtime > datetime(2026,12,7).timestamp() and c.suffix.lower() in {".json",".jsonl",".txt",".log",".csv"} and c.stat().st_size < 5_000_000:
                cands.append(c)
# also he_2911 one level
print("candidate text files today:", len(cands))
for c in cands:
    try:
        txt = c.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue
    if "XAUUSDc" in txt or "US500c" in txt or "US500\"" in txt:
        hits.append((datetime.fromtimestamp(c.stat().st_mtime).strftime("%H:%M:%S"), c, txt.lower().count("xauusdc")))
for h in sorted(hits, reverse=True)[:30]:
    print(h[0], h[2], h[1])
