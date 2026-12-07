from pathlib import Path
from datetime import datetime

roots = [
    r"C:\GrokWork",
    r"D:\\",
    r"E:\\",
]

for d in roots:
    p = Path(d)
    print("=== ROOT", d, "exists=", p.exists(), "===")
    if not p.exists():
        continue
    try:
        items = list(p.iterdir())
    except Exception as e:
        print(" list err", e)
        continue
    def mtime(x):
        try:
            return x.stat().st_mtime
        except Exception:
            return 0
    for c in sorted(items, key=mtime, reverse=True)[:30]:
        try:
            st = c.stat()
            kind = "DIR" if c.is_dir() else str(st.st_size)
            print(datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"), kind, c.name)
        except Exception as e:
            print("  err", c, e)
