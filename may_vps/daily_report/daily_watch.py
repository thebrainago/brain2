# -*- coding: utf-8 -*-
"""daily_watch.py - moi 5 phut: tao/bat lai task HE-DailyReport neu mat/tat;
neu ca 07:30 hom nay that bai hoac bo lo thi chay bu. Khong khoi dong khi RAM thap.
Khong gui token. Khong dung process song khac."""
from __future__ import annotations
import os, sys, json, subprocess, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import daily_report as R

TASK = "HE-DailyReport"
WATCH = "HE-DailyReport-Watch"
INSTALL = os.path.join(HERE, "install_tasks.ps1")
WLOG = os.path.join(HERE, "daily_watch.log")
RUN_HOUR, RUN_MIN = 7, 30
PS = ["powershell.exe", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass"]

def wlog(m):
    try:
        if os.path.exists(WLOG) and os.path.getsize(WLOG) > 500_000:
            os.replace(WLOG, WLOG + ".1")
        with open(WLOG, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), m))
    except Exception:
        pass

def schtasks(*args):
    try:
        out = subprocess.check_output(["schtasks"] + list(args), stderr=subprocess.STDOUT,
                                      creationflags=0x08000000, timeout=30)
        return 0, out.decode("utf-8", "replace")
    except subprocess.CalledProcessError as e:
        return e.returncode, (e.output or b"").decode("utf-8", "replace")
    except Exception as e:
        return 1, type(e).__name__

def task_state(name):
    code, out = schtasks("/query", "/tn", name, "/fo", "LIST")
    if code != 0:
        return "MISSING"
    low = out.lower()
    if "disabled" in low or "vô hiệu" in low:
        return "DISABLED"
    if "running" in low or "đang chạy" in low:
        return "RUNNING"
    return "READY"

def ensure_tasks():
    st = task_state(TASK)
    if st == "MISSING":
        if os.path.exists(INSTALL):
            try:
                subprocess.check_call(PS + ["-File", INSTALL], creationflags=0x08000000, timeout=60)
                wlog("task %s mat -> chay install_tasks.ps1" % TASK)
            except Exception as e:
                wlog("cai lai task loi: %s" % type(e).__name__)
        else:
            wlog("thieu install_tasks.ps1, khong tao lai duoc")
        return
    if st == "DISABLED":
        code, out = schtasks("/change", "/tn", TASK, "/enable")
        wlog("task %s dang tat -> bat lai code=%s" % (TASK, code))
    # watchdog task itself
    if task_state(WATCH) == "MISSING" and os.path.exists(INSTALL):
        try:
            subprocess.check_call(PS + ["-File", INSTALL], creationflags=0x08000000, timeout=60)
            wlog("task %s mat -> chay install_tasks.ps1" % WATCH)
        except Exception as e:
            wlog("cai lai watch loi: %s" % type(e).__name__)

def last():
    return R.jload(R.LAST_RUN, {}) or {}

def today_done(rec, today):
    ts = rec.get("ts")
    t = R.parse_dt(ts) if ts else None
    if not t or t.date() != today:
        return False
    kind = rec.get("kind") or ""
    # test/dry khong thay ca 07:30; live thanh cong thi xong
    return bool(rec.get("ok")) and kind == "live"

def catchup_allowed(rec, today):
    """Sau khi cai moi, khong bu ca 07:30 cua chinh ngay cai (tranh gui lan hai sau tin thu)."""
    first = rec.get("first_scheduled") or rec.get("skip_catchup_before")
    if first:
        try:
            d = dt.datetime.strptime(str(first)[:10], "%Y-%m-%d").date()
            return today >= d
        except Exception:
            return True
    return True

def need_catchup():
    t = dt.datetime.now()
    if (t.hour, t.minute) < (RUN_HOUR, RUN_MIN):
        return False
    rec = last()
    today = t.date()
    if not catchup_allowed(rec, today):
        return False
    if today_done(rec, today):
        return False
    # neu dang thu/kho hom nay, van coi la chua chay live
    return True

def main():
    ensure_tasks()
    ok, free, commit = R.ram_ok()
    rec = last()
    if not need_catchup():
        wlog("ok watch free=%s commit=%s last=%s kind=%s" % (free, commit, rec.get("ts"), rec.get("kind")))
        return 0
    if not ok:
        wlog("can chay bu nhung RAM thap free=%s commit=%s -> cho lan sau" % (free, commit))
        rec = rec or {}
        rec.update(watch_pending=True, watch_note="ram", watch_ts=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                   free_mb=free, commit_pct=commit)
        R.jdump(R.LAST_RUN, rec)
        return 0
    wlog("chay bu bao cao ngay free=%s commit=%s" % (free, commit))
    code, out = R.run(dry=False, test=False)
    wlog("chay bu xong code=%s ok=%s" % (code, (out or {}).get("ok")))
    return code

if __name__ == "__main__":
    sys.exit(main() or 0)
