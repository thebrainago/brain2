from pathlib import Path
import json
from datetime import datetime

def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8", errors="replace"))

# biases and gap and fxa GC/ES summaries
for p in [
    r"C:\GrokWork\alerts_v2\state\bias_XAU.json",
    r"C:\GrokWork\alerts_v2\state\bias_US500.json",
    r"C:\GrokWork\alerts_v2\state\sm_XAU.json",
    r"C:\GrokWork\alerts_v2\state\sm_US500.json",
    r"C:\GrokWork\alerts_v2\state\heartbeat.json",
    r"C:\GrokWork\gap_nhoi\state.json",
    r"C:\GrokWork\idx_alerts\feed\ES_quote.json",
    r"C:\GrokWork\idx_alerts\feed\status.json",
]:
    print("\n====", p, "====")
    print(Path(p).read_text(encoding="utf-8", errors="replace"))

print("\n==== gap_nhoi log.txt ====")
print(Path(r"C:\GrokWork\gap_nhoi\log.txt").read_text(encoding="utf-8", errors="replace"))

# fxa levels v2 - summarize GC and ES only
print("\n==== fxa_levels_v2 structure ====")
v2 = load(r"C:\GrokWork\fxa_levels_v2.json")
print("top keys", list(v2.keys()) if isinstance(v2, dict) else type(v2))
# walk to find GC/ES
