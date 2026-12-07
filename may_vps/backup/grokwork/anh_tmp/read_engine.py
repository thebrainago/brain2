from pathlib import Path
import json
from datetime import datetime

# engine states
for p in [r"C:\GrokWork\engine_state.json", r"C:\GrokWork\engine_ES\engine_state.json"]:
    print("\n==========", p, "==========")
    obj = json.loads(Path(p).read_text(encoding="utf-8", errors="replace"))
    # print keys and compact useful fields
    print("keys:", list(obj.keys()) if isinstance(obj, dict) else type(obj))
    text = json.dumps(obj, ensure_ascii=False, indent=2)
    if len(text) > 12000:
        print(text[:12000])
        print("...[truncated total", len(text), "]")
    else:
        print(text)

print("\n========== fxa_levels_v2.json ==========")
p = Path(r"C:\GrokWork\fxa_levels_v2.json")
print("mtime", datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"), "size", p.stat().st_size)
obj = json.loads(p.read_text(encoding="utf-8", errors="replace"))
print("keys:", list(obj.keys()) if isinstance(obj, dict) else type(obj))
text = json.dumps(obj, ensure_ascii=False, indent=2)
if len(text) > 15000:
    print(text[:15000])
    print("...[truncated total", len(text), "]")
else:
    print(text)
