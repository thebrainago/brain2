from pathlib import Path
from datetime import datetime
import json

def list_dir(d, n=40):
    p = Path(d)
    print("\n====", d, "====")
    if not p.exists():
        print("MISSING")
        return
    items = list(p.iterdir())
    def mtime(x):
        try:
            return x.stat().st_mtime
        except Exception:
            return 0
    for c in sorted(items, key=mtime, reverse=True)[:n]:
        try:
            st = c.stat()
            kind = "DIR" if c.is_dir() else str(st.st_size)
            print(datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"), kind, c.name)
        except Exception as e:
            print("err", c, e)

for d in [
    r"C:\GrokWork\fxa",
    r"C:\GrokWork\data",
    r"C:\GrokWork\walls_history",
    r"C:\GrokWork\zonewatch",
    r"C:\GrokWork\idx_alerts",
    r"C:\GrokWork\engine_ES",
    r"C:\GrokWork\watch",
    r"C:\GrokWork\tg_cmd",
    r"C:\GrokWork\mbo_vps",
    r"C:\GrokWork\feeds",
    r"C:\GrokWork\engine",
    r"C:\GrokWork\alerts_v2",
]:
    list_dir(d, 25)

print("\n==== engine_levels.txt ====")
print(Path(r"C:\GrokWork\engine_levels.txt").read_text(encoding="utf-8", errors="replace"))
print("\n==== walls.txt ====")
print(Path(r"C:\GrokWork\walls.txt").read_text(encoding="utf-8", errors="replace"))
