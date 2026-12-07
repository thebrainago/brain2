import json
from pathlib import Path

e = json.loads(Path(r"C:\GrokWork\engine_state.json").read_text(encoding="utf-8"))
# signals after compact cut
sigs = e.get("signals") or []
print("GOLD signals n=", len(sigs))
for s in sigs:
    print(s.get("time"), s.get("type"), s.get("dir"), s.get("price"), s.get("strength"), s.get("detail"))
print("\nGOLD confluence:", json.dumps(e.get("confluence"), ensure_ascii=False, indent=2))
print("\nGOLD alerts n=", len(e.get("alerts") or []))
for a in (e.get("alerts") or [])[-10:]:
    print(a)
print("\nGOLD last_bars_5m:")
for b in (e.get("last_bars_5m") or [])[-12:]:
    print(b)
