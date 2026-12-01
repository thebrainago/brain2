# -*- coding: utf-8 -*-
"""he_watch.py - watchdog (Task Scheduler 5 phut/lan + luc dang nhap): bat lai he_run.py neu chet/treo, bat lai terminal MT5 DEMO
(C:\\Program Files\\MetaTrader 5) neu tat. Khong bao gio dung toi terminal 'MetaTrader 5 EXNESS' (tai khoan real) hay XM.
Khong khoi dong gi neu RAM trong < min_free_mb hoac commit > max_commit_pct."""
import os, sys, json, time, subprocess, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import he_run as R, he_cfd as C
PYW = r"C:\Program Files\Python312\pythonw.exe"
WLOG = os.path.join(R.STATE_DIR, "watch.log")
def wlog(m):
    with open(WLOG, "a", encoding="utf-8") as f: f.write("%s %s\n" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), m))
def main():
    c = R.cfg(); free, commit = R.ram_ok(c)
    ram_ok = free is not None and free >= c["min_free_mb"] and commit <= c["max_commit_pct"]
    if not C.demo_running():
        if ram_ok:
            subprocess.Popen([C.EXE], cwd=os.path.dirname(C.EXE), creationflags=0x00000008); wlog("bat lai terminal demo (free=%d commit=%.1f)" % (free, commit))
        else: wlog("terminal demo tat nhung RAM thap (free=%s commit=%s) -> khong bat" % (free, commit))
    st = R.jload(R.STATUS, {}) or {}
    age = None
    try: age = time.time() - os.path.getmtime(R.STATUS)
    except Exception: pass
    pid = st.get("pid"); alive = bool(pid) and R.pid_alive(pid)
    if alive and age is not None and age > 600:
        try: subprocess.call(["taskkill", "/PID", str(pid), "/F"], creationflags=0x08000000); wlog("he_run treo %ds -> kill %s" % (age, pid)); alive = False
        except Exception: pass
    if not alive:
        if ram_ok:
            subprocess.Popen([PYW, os.path.join(HERE, "he_run.py")], cwd=HERE, creationflags=0x00000008); wlog("bat lai he_run (free=%d commit=%.1f)" % (free, commit))
        else: wlog("he_run chet nhung RAM thap (free=%s commit=%s) -> khong bat" % (free, commit))
if __name__ == "__main__":
    main()
