from pathlib import Path
import json
from datetime import datetime

def show(path, max_chars=8000):
    p = Path(path)
    print("\n==========", path, "==========")
    if not p.exists():
        print("MISSING")
        return
    st = p.stat()
    print("mtime", datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"), "size", st.st_size)
    text = p.read_text(encoding="utf-8", errors="replace")
    if len(text) > max_chars:
        print(text[:max_chars])
        print("...[truncated, total", len(text), "chars]")
    else:
        print(text)

files = [
    r"C:\GrokWork\idx_alerts\mt5_quotes.json",
    r"C:\GrokWork\idx_alerts\status.json",
    r"C:\GrokWork\idx_alerts\cfd_quotes.log",
    r"C:\GrokWork\watch\state.json",
    r"C:\GrokWork\watch\status.json",
    r"C:\GrokWork\watch\bias_state.json",
    r"C:\GrokWork\watch\bias.json",
    r"C:\GrokWork\watch\rithmic_watch_state.json",
    r"C:\GrokWork\watch\rithmic_watch_status.json",
    r"C:\GrokWork\zonewatch\zonewatch_state.json",
    r"C:\GrokWork\zonewatch\zonewatch_status.json",
    r"C:\GrokWork\mbo_vps\mbo_rec_status.json",
    r"C:\GrokWork\mbo_vps\mbo_upload_status.json",
    r"C:\GrokWork\feeds\es_feed_status.json",
    r"C:\GrokWork\feeds\gc_feed_status.json",
    r"C:\GrokWork\fxa\supervisor_state.json",
    r"C:\GrokWork\engine_ES\engine_levels.txt",
    r"C:\GrokWork\idx_alerts\idx_levels.json",
]
for f in files:
    show(f)
