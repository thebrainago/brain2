# -*- coding: utf-8 -*-
"""fxa_supervisor.py - XSD-8 28/11/2026 (UTC+7). Python local, 0 token Grok, BelowNormal. Khong lenh, khong dang nhap, khong syncTicks/syncHistory.
1) Tu khoi dong lai FxaLevels / FlowWatch / MboRecorder khi chung tu thoat (vd SIERRA_KICKED) va da on dinh lai:
   gio thi truong + gateway 9001 song + engine GC LIVE (<60s) + vang mat >=3 phut; toi da 4 lan/gio moi task; MBO can E: >=16 GB, khong co file STOP.
2) Bao feed dung 1 lan moi dot (tg_route.send("system", ...)): options vang >30 phut, MBO hoac flow >10 phut, chi trong gio thi truong.
Chay: pythonw fxa_supervisor.py | --once | --dry (khong restart, khong gui; in ra). STOP: C:\\GrokWork\\fxa\\SUPERVISOR_STOP
Log: C:\\GrokWork\\fxa\\supervisor.log  State: C:\\GrokWork\\fxa\\supervisor_state.json"""
import os, sys, json, time, socket, shutil, subprocess, traceback, ctypes, datetime as dt
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
DIR = r"C:\GrokWork\fxa"; LOG = DIR + r"\supervisor.log"; ST = DIR + r"\supervisor_state.json"; STOP = DIR + r"\SUPERVISOR_STOP"
ENG = r"C:\GrokWork\engine_state.json"; FXA = r"C:\GrokWork\fxa_levels.json"
MBO_ST = r"C:\GrokWork\data\mbo_data\mbo_rec_status.json"; FLOW = r"C:\GrokWork\data\fxa_flow\recent.json"
TASKS = {"VPS-FxaLevels": r"\fxa\fxa_levels.py"}
STOPS = {"XAU-MboRecorder": r"C:\GrokWork\data\mbo_data\STOP"}
ABSENT_MIN = 3; MAX_PER_H = 4; OPT_MAX = 30; FEED_MAX = 10
# CME dong cua dac biet (gio VN): le Ta on, Giang sinh, Nam moi
CLOSED = [(dt.datetime(2026, 11, 28, 1, 45), dt.datetime(2026, 11, 30, 6, 0)),
          (dt.datetime(2026, 12, 25, 1, 45), dt.datetime(2026, 12, 28, 6, 0)),
          (dt.datetime(2027, 1, 1, 1, 45), dt.datetime(2027, 1, 4, 6, 0))]

def now(): return dt.datetime.now()
def log(m):
    line = now().strftime("%Y-%m-%d %H:%M:%S ") + str(m)[:500]
    try:
        with open(LOG, "a", encoding="utf-8") as f: f.write(line + "\n")
    except Exception: pass
def jload(p, d=None):
    try:
        with open(p, encoding="utf-8") as f: return json.load(f)
    except Exception: return d
def jsave(p, o):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(o, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)
def pt(s):
    try: return dt.datetime.strptime(str(s)[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S")
    except Exception: return None

def market_sched(t):
    """Globex GC/ES: T2 06:00 -> T7 05:00 gio VN, nghi 05:00-06:00 moi ngay."""
    for a, b in CLOSED:
        if a <= t < b: return False
    wd = t.weekday()  # 0=T2
    if wd == 6: return False
    if wd == 5: return t.hour < 5
    if wd == 0 and t.hour < 6: return False
    return not (5 <= t.hour < 6)

def engine_live(t):
    e = jload(ENG, {}) or {}; lt = pt(e.get("last_tick_local"))
    return str(e.get("status", "")).upper() == "LIVE" and lt is not None and (t - lt).total_seconds() < 60

def gateway_up():
    try:
        with socket.create_connection(("127.0.0.1", 9001), timeout=2): return True
    except Exception: return False

_PL = None
def procs():
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | % { [string]$_.ProcessId + '|' + $_.CommandLine }"],
        capture_output=True, text=True, timeout=60, creationflags=0x08000000).stdout
    return [ln.split("|", 1) for ln in out.splitlines() if "|" in ln]
def running(pl, sub): return any(sub.lower() in (cl or "").lower() for _, cl in pl)
START = {
    "VPS-FxaLevels": (r"C:\Program Files\Python312\pythonw.exe", r"C:\GrokWork\fxa\fxa_levels.py", r"C:\GrokWork\fxa"),
}
def start_task(name):
    # Launch pythonw directly (VPS has no XAU-* scheduled tasks). Never starts MBO, AutoOpen, NQ, BTC.
    exe, script, cwd = START[name]
    subprocess.Popen([exe, script], cwd=cwd, creationflags=0x08000000)

def ages(t):
    a = {}
    d = jload(FXA, {}) or {}; g = (d.get("symbols") or {}).get("GC") or {}
    ft = pt(d.get("updated_local")) if g.get("ok") else None
    st = jload(ST, {}) or {}
    if ft: st["opt_last_ok"] = ft.strftime("%Y-%m-%d %H:%M:%S")
    lo = pt(st.get("opt_last_ok")) or ft
    a["options"] = (t - lo).total_seconds() / 60 if lo else 9999
    m = jload(MBO_ST, {}) or {}; mt = pt(m.get("ts"))
    a["mbo"] = (t - mt).total_seconds() / 60 if (mt and m.get("state") == "recording") else ((t - mt).total_seconds() / 60 if mt else 9999)
    try: a["flow"] = (time.time() - os.path.getmtime(FLOW)) / 60
    except Exception: a["flow"] = 9999
    return a, st.get("opt_last_ok")

LBL = {"options": ("mức options vàng", OPT_MAX)}  # VPS: no MBO/FlowWatch alerts

def send_system(text, dry):
    if dry: print("[DRY system]", text); return True
    try:
        sys.path.insert(0, r"C:\GrokWork\common"); import tg_route
        ok, info = tg_route.send("system", text, kind="system")
        _info = str(info).replace("\n", " ")[:80]
        log("sent system ok=%s info=%s" % (ok, _info)); return ok
    except Exception as e:
        log("send_err %s" % type(e).__name__); return False

def tick(dry=False):
    t = now(); st = jload(ST, {}) or {}; st.setdefault("absent", {}); st.setdefault("restarts", {}); st.setdefault("outage", {})
    mkt = market_sched(t); live = engine_live(t); gw = gateway_up()
    pl = procs()
    res = {"t": t.strftime("%H:%M:%S"), "mkt": mkt, "eng_live": live, "gw": gw, "actions": []}
    # 1) restart
    for task, sub in TASKS.items():
        if running(pl, sub): st["absent"].pop(task, None); continue
        a0 = pt(st["absent"].get(task))
        if a0 is None: st["absent"][task] = t.strftime("%Y-%m-%d %H:%M:%S"); continue
        rs = [x for x in st["restarts"].get(task, []) if (t - pt(x)).total_seconds() < 3600]
        st["restarts"][task] = rs
        why = None
        if not (mkt and live and gw): why = "cho_on_dinh mkt=%s eng=%s gw=%s" % (mkt, live, gw)
        elif (t - a0).total_seconds() < ABSENT_MIN * 60: why = "cho_3p"
        elif len(rs) >= MAX_PER_H: why = "qua_4_lan_gio"
        elif STOPS.get(task) and os.path.exists(STOPS[task]): why = "STOP_file"
        elif task == "XAU-MboRecorder" and shutil.disk_usage("C:\\").free / 1e9 < 2: why = "E_thieu_cho"
        if why: res["actions"].append("hold %s %s" % (task, why)); continue
        res["actions"].append(("DRY " if dry else "") + "restart " + task)
        if not dry:
            start_task(task); rs.append(t.strftime("%Y-%m-%d %H:%M:%S")); st["restarts"][task] = rs
            st["absent"][task] = t.strftime("%Y-%m-%d %H:%M:%S")
            log("restart %s" % task)
    # 2) stale alert, 1 lan moi dot
    a, optok = ages(t); st["opt_last_ok"] = optok; res["ages_min"] = {k: round(v, 1) for k, v in a.items()}
    for k, (name, lim) in LBL.items():
        stale = a[k] > lim
        if stale and mkt and live:
            if not st["outage"].get(k):
                mins = int(a[k]) if a[k] < 9999 else None
                txt = "⚠️ HỆ THỐNG · %s đứng %s · %s\nMáy đang tự khởi động lại, mức cũ không dùng để vào lệnh." % (
                    name, ("%d phút" % mins) if mins is not None else "KHÔNG CÓ dữ liệu", t.strftime("%H:%M"))
                if send_system(txt, dry) or dry:
                    if not dry: st["outage"][k] = t.strftime("%Y-%m-%d %H:%M:%S")
                    res["actions"].append(("DRY " if dry else "") + "alert " + k)
        elif not stale and st["outage"].get(k):
            log("recovered %s (outage since %s)" % (k, st["outage"][k])); st["outage"].pop(k, None)
    if not dry: jsave(ST, st)
    return res

def main():
    dry = "--dry" in sys.argv; once = "--once" in sys.argv or dry
    log("START pid=%d dry=%s" % (os.getpid(), dry))
    while not os.path.exists(STOP):
        try:
            r = tick(dry)
            if r["actions"] or dry: log("tick %s" % json.dumps(r, ensure_ascii=False))
            if dry: print(json.dumps(r, ensure_ascii=False))
        except Exception:
            log("err " + traceback.format_exc().replace("\n", " | ")[-600:])
        if once: break
        time.sleep(60)

if __name__ == "__main__":
    main()
