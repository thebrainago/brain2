# -*- coding: utf-8 -*-
"""se_watch.py - giam sat (Task Scheduler XAU-SysEntryWatch, moi 5 phut, an cua so). Chi lam 2 viec:
 1) engine se_run.py: neu khong chay hoac status.json cu hon 4 phut -> (kill neu treo) va bat lai (CHI che do preview).
 2) feeder XM MT5 quotes (idx_mt5_quotes.py): neu khong chay -> bat lai task XAU-IdxMt5-Quotes (nguyen nhan GC fallback hom 28/11).
Khong cham Fxaurum, khong cham MT5/XM terminal, khong gui gi."""
import os, sys, time, json, subprocess, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "state"); LOG = os.path.join(ST, "watch.log")
PYW = r"C:\Program Files\Python312\pythonw.exe"
NOWIN = 0x08000000
def log(m):
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 500000: os.replace(LOG, LOG + ".1")
        open(LOG, "a", encoding="utf-8").write("%s %s\n" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), m))
    except Exception: pass
def procs(pattern):
    try:
        out = subprocess.check_output(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
            "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*%s*' -and $_.Name -like 'python*' } | ForEach-Object { $_.ProcessId }" % pattern],
            stderr=subprocess.DEVNULL, timeout=30, creationflags=NOWIN).decode("utf-8", "replace")
        return [int(l) for l in out.split() if l.strip().isdigit()]
    except Exception: return None
def age(path):
    try: return time.time() - os.path.getmtime(path)
    except Exception: return None
def main():
    p = procs("se_run.py"); a = age(os.path.join(ST, "status.json"))
    if p is None: log("khong liet ke duoc process"); return
    if p and a is not None and a < 240: pass
    else:
        if p:
            log("engine treo (status %s s) -> kill %s" % (None if a is None else int(a), p))
            for x in p: subprocess.call(["taskkill", "/PID", str(x), "/F"], creationflags=NOWIN, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(2)
        subprocess.Popen([PYW, os.path.join(HERE, "se_run.py")], cwd=HERE, creationflags=NOWIN)
        log("bat engine (preview)")
    f = procs("idx_mt5_quotes.py")
    if f is not None and not f:
        subprocess.call(["schtasks", "/Run", "/TN", "XAU-IdxMt5-Quotes"], creationflags=NOWIN, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log("feeder XM quotes khong chay -> bat lai XAU-IdxMt5-Quotes")
if __name__ == "__main__":
    main()
