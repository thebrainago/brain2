from pathlib import Path
from datetime import datetime
import json

# list fxa_raw, mbo data, gap_nhoi, alerts_v2 state, idx feed
dirs = [
 r"C:\GrokWork\data\fxa_raw",
 r"C:\GrokWork\data\fxa_flow",
 r"C:\GrokWork\mbo_vps\data",
 r"C:\GrokWork\gap_nhoi",
 r"C:\GrokWork\alerts_v2\state",
 r"C:\GrokWork\idx_alerts\feed",
 r"C:\GrokWork\idx_alerts\watch",
]
for d in dirs:
    p = Path(d)
    print("\n====", d, "exists=", p.exists(), "====")
    if not p.exists():
        continue
    items = list(p.iterdir())
    def mt(x):
        try:
            return x.stat().st_mtime
        except Exception:
            return 0
    for c in sorted(items, key=mt, reverse=True)[:30]:
        try:
            st = c.stat()
            kind = "DIR" if c.is_dir() else str(st.st_size)
            print(datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"), kind, c.name)
        except Exception as e:
            print("err", e, c)
