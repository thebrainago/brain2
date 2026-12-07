from pathlib import Path
import json
from datetime import datetime

def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8", errors="replace"))

# --- Gold engine compact ---
e = load(r"C:\GrokWork\engine_state.json")
keep = ["updated_local","status","symbol","last_tick_local","data_age_sec","last_price","session","trading_day","today","prior_day","naked_pocs","walls","levels_above","levels_below","levels_at_price","signals","alerts","confluence","unfinished_auctions"]
out = {k: e.get(k) for k in keep}
# last 5m bars: keep last 8
bars = e.get("last_bars_5m") or []
out["last_bars_5m_n"] = len(bars)
out["last_bars_5m"] = bars[-8:]
print("===== GOLD ENGINE COMPACT =====")
print(json.dumps(out, ensure_ascii=False, indent=2))

print("\n===== ES ENGINE COMPACT =====")
es = load(r"C:\GrokWork\engine_ES\engine_state.json")
print("keys", list(es.keys()))
out2 = {k: es.get(k) for k in keep if k in es or True}
bars2 = es.get("last_bars_5m") or []
out2["last_bars_5m_n"] = len(bars2)
out2["last_bars_5m"] = bars2[-8:]
# also gc_1m equivalent
for extra in ["es_1m_close","gc_1m_close","last_price","today"]:
    if extra in es and extra not in out2:
        out2[extra] = es[extra]
print(json.dumps(out2, ensure_ascii=False, indent=2)[:20000])
