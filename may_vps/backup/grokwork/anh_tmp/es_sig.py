import json
from pathlib import Path

es = json.loads(Path(r"C:\GrokWork\engine_ES\engine_state.json").read_text(encoding="utf-8"))
print("ES updated", es.get("updated_local"), "price", es.get("last_price"), "age", es.get("data_age_sec"), "sym", es.get("symbol"), "status", es.get("status"))
print("today:", json.dumps(es.get("today"), ensure_ascii=False, indent=2))
print("prior:", json.dumps(es.get("prior_day"), ensure_ascii=False, indent=2))
print("walls:", json.dumps(es.get("walls"), ensure_ascii=False, indent=2))
print("levels_above:", json.dumps(es.get("levels_above"), ensure_ascii=False, indent=2))
print("levels_below:", json.dumps(es.get("levels_below"), ensure_ascii=False, indent=2))
print("levels_at:", es.get("levels_at_price"))
print("confluence:", json.dumps(es.get("confluence"), ensure_ascii=False, indent=2))
print("\nES signals n=", len(es.get("signals") or []))
for s in (es.get("signals") or []):
    print(s.get("time"), s.get("type"), s.get("dir"), s.get("price"), s.get("strength"), s.get("detail"))
print("\nES last_bars_5m:")
for b in (es.get("last_bars_5m") or [])[-12:]:
    print(b)
