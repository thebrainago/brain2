import json
from pathlib import Path
from datetime import datetime

q = json.loads(Path(r"C:\GrokWork\idx_alerts\mt5_quotes.json").read_text(encoding="utf-8"))
g = json.loads(Path(r"C:\GrokWork\engine_state.json").read_text(encoding="utf-8"))
e = json.loads(Path(r"C:\GrokWork\engine_ES\engine_state.json").read_text(encoding="utf-8"))
print("now_box", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
print("quotes_ts", q.get("ts"))
print("XAU cfd", q["quotes"]["XAU"])
print("US500 cfd", q["quotes"]["US500"])
print("basis", json.dumps(q.get("basis"), ensure_ascii=False))
print("GC last", g.get("last_price"), "tick", g.get("last_tick_local"), "age", g.get("data_age_sec"), "cvd", (g.get("today") or {}).get("cvd"), "vol", (g.get("today") or {}).get("volume"), "low", (g.get("today") or {}).get("low"), "high", (g.get("today") or {}).get("high"), "vwap", (g.get("today") or {}).get("vwap"))
print("ES last", e.get("last_price"), "tick", e.get("last_tick_local"), "age", e.get("data_age_sec"), "cvd", (e.get("today") or {}).get("cvd"), "vol", (e.get("today") or {}).get("volume"), "low", (e.get("today") or {}).get("low"), "high", (e.get("today") or {}).get("high"), "vwap", (e.get("today") or {}).get("vwap"), "val", (e.get("today") or {}).get("val"))
print("rithmic", Path(r"C:\GrokWork\watch\rithmic_watch_status.json").read_text(encoding="utf-8"))
