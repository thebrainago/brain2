# -*- coding: utf-8 -*-
"""rithmic_watch.py - 02/12/2026 (UTC+7). Watchdog 1-shot, chay boi Task Scheduler VPS-RithmicWatch moi 2 phut. 0 token Grok.
Kiem tra: FxaurumRithmicApi song; 5 plant LoginComplete sau ConnectionBroken; >=5 socket ESTABLISHED; FlowDb GC*/ES* moi (gio mo cua);
MBO recorder dang ghi + so luong MBO tang; feeds GC/ES, engines, mbo_rec song.
Khoi phuc: KHONG BAO GIO kill/restart FxaurumRithmicApi dang song. API chet -> mo lai exe (toi da 2 lan/gio, cach >=15 phut, khong thu lai khi AUTH/ForcedLogout).
Consumer chet (feed/engine/mbo_rec) -> Start-ScheduledTask dung task co san (toi da 3 lan/gio moi muc). Khong gui Telegram. Khong dung toi credential.
Dung: pythonw rithmic_watch.py [--dry]   STOP: tao file C:\\GrokWork\\watch\\RITHMIC_WATCH_STOP
Log: C:\\GrokWork\\logs\\rithmic_watch.log  Status: C:\\GrokWork\\watch\\rithmic_watch_status.json"""
import os, sys, re, json, time, glob, subprocess, datetime as dt, traceback, ctypes
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
NOWIN = 0x08000000
LOG = r"C:\GrokWork\logs\rithmic_watch.log"; ST = r"C:\GrokWork\watch\rithmic_watch_state.json"
STATUS = r"C:\GrokWork\watch\rithmic_watch_status.json"; STOP = r"C:\GrokWork\watch\RITHMIC_WATCH_STOP"
LAD = os.environ.get("LOCALAPPDATA", r"C:\Users\Administrator\AppData\Local") + r"\FxaurumRithmic"
GLOG = LAD + r"\gateway.log"; FLOW = LAD + r"\FlowDb"
EXE = r"C:\Users\Administrator\Desktop\FxaurumRithmicApi_v1.13.5.exe"; PROC = "FxaurumRithmicApi"
MBO_ST = r"C:\GrokWork\mbo_vps\mbo_rec_status.json"
PLANTS = ["Repository", "TradingSystem", "PnL", "MarketData", "History"]
# consumer: (cmdline substring, scheduled task)
CONS = {"gc_feed": ("gc_feed.py", "VPS-GcFeed"), "es_feed": ("es_feed.py", "VPS-EsFeed"),
        "xau_engine": ("xau_engine.py", "VPS-XauEngine"), "idx_engine": ("idx_engine.py", "VPS-IdxEngine"),
        "mbo_rec": ("mbo_rec.py", "VPS-MboRec")}
BREAK_GRACE = 180; STALE_SEC = 300; MBO_STALL_SEC = 240
API_MAX_H = 2; API_GAP_MIN = 15; CON_MAX_H = 3
DRY = "--dry" in sys.argv
# CME dong cua dac biet (gio VN)
CLOSED = [(dt.datetime(2026, 12, 25, 1, 45), dt.datetime(2026, 12, 28, 6, 0)),
          (dt.datetime(2027, 1, 1, 1, 45), dt.datetime(2027, 1, 4, 6, 0))]

def now(): return dt.datetime.now()
def fmt(t): return t.strftime("%Y-%m-%d %H:%M:%S")
def log(m):
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 300000:
            with open(LOG, "rb") as f: f.seek(-120000, 2); tail = f.read()
            with open(LOG, "wb") as f: f.write(tail[tail.find(b"\n") + 1:])
        with open(LOG, "a", encoding="utf-8") as f: f.write(fmt(now()) + " " + ("[DRY] " if DRY else "") + str(m)[:400] + "\n")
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
def run(cmd, timeout=40):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, creationflags=NOWIN, errors="replace").stdout

def market_open(t):
    """Globex GC/ES: T2 06:00 -> T7 05:00 gio VN; nghi 05:00-06:00 moi ngay; CN dong."""
    for a, b in CLOSED:
        if a <= t < b: return False
    wd = t.weekday()
    if wd == 6: return False
    if wd == 5: return t.hour < 5
    if wd == 0 and t.hour < 6: return False
    return not (5 <= t.hour < 6)

def api_pids():
    out = run(["tasklist", "/FI", "IMAGENAME eq %s*" % PROC, "/FO", "CSV", "/NH"])
    return [int(m.group(1)) for m in re.finditer(r'"%s[^"]*","(\d+)"' % PROC, out)]
def established(pids):
    out = run(["netstat", "-ano", "-p", "tcp"])
    return sum(1 for ln in out.splitlines() if "ESTABLISHED" in ln and ln.split()[-1].isdigit() and int(ln.split()[-1]) in pids)
def port_9001():
    import socket
    try:
        with socket.create_connection(("127.0.0.1", 9001), timeout=2): return True
    except Exception: return False
def py_cmdlines():
    out = run(["powershell", "-NoProfile", "-Command",
               "Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | ForEach-Object { [string]$_.ProcessId + '|' + $_.CommandLine }"], 60)
    return [ln.split("|", 1) for ln in out.splitlines() if "|" in ln]

EV = re.compile(r"^(\d\d):(\d\d):(\d\d)\.\d+\s+\[session [^\]]*\]\s+alert\s+(\w+)\s+conn=(\w+)")
def gateway_state(t):
    """Tra ve (unrecovered {plant: giay}, last_login {plant: datetime}, bad_auth bool). Khong in/ghi ten session."""
    try:
        sz = os.path.getsize(GLOG)
        with open(GLOG, "rb") as f:
            f.seek(max(0, sz - 700000)); data = f.read().decode("utf-8", "replace")
    except Exception: return None, {}, False
    last = {}; bad = None
    for ln in data.splitlines():
        m = EV.match(ln)
        if not m: continue
        h, mi, s, kind, conn = int(m[1]), int(m[2]), int(m[3]), m[4], m[5]
        et = t.replace(hour=h, minute=mi, second=s, microsecond=0)
        if et > t + dt.timedelta(seconds=90): et -= dt.timedelta(days=1)
        last[conn] = (et, kind)
        if re.search(r"Forced|Fail|Reject|Denied|Invalid|Lock", kind, re.I): bad = et
    unrec = {}; logins = {}
    for c, (et, kind) in last.items():
        if kind == "LoginComplete": logins[c] = et
        elif kind == "ConnectionBroken": unrec[c] = (t - et).total_seconds()
    badrecent = bool(bad and (t - bad).total_seconds() < 1800 and not all(last.get(p, (None, ""))[1] == "LoginComplete" and last[p][0] > bad for p in PLANTS if p in last))
    return unrec, logins, badrecent

def flow_age(t, prefix):
    """Tuoi (giay) cua file FlowDb moi nhat trong cac thu muc <prefix>* (tu dong theo hop dong active)."""
    best = None
    for d in glob.glob(os.path.join(FLOW, prefix + "*")):
        for f in glob.glob(os.path.join(d, "*.jsonl")):
            try: m = os.path.getmtime(f)
            except Exception: continue
            if best is None or m > best: best = m
    return None if best is None else time.time() - best

def main():
    if os.path.exists(STOP): return
    t = now(); st = jload(ST, {}) or {}
    for k in ("api_launch", "con_restart", "absent", "mbo_hist", "last_state"): st.setdefault(k, {} if k in ("con_restart", "absent", "last_state") else [])
    mkt = market_open(t); mkt_stable = mkt and market_open(t - dt.timedelta(minutes=10))
    res = {"t": fmt(t), "market_open": mkt, "problems": [], "actions": []}
    pids = api_pids(); res["api_alive"] = bool(pids)
    # ---- API process
    if not pids:
        res["problems"].append("api_down")
        unrec, logins, bad = None, {}, False
        _, _, bad = gateway_state(t)
        rs = [x for x in st["api_launch"] if (t - pt(x)).total_seconds() < 3600]; st["api_launch"] = rs
        why = None
        if bad: why = "auth/forced-logout gan day -> khong tu mo (tranh khoa tai khoan / dap phien khac)"
        elif len(rs) >= API_MAX_H: why = "qua %d lan/gio" % API_MAX_H
        elif rs and (t - pt(rs[-1])).total_seconds() < API_GAP_MIN * 60: why = "cho %d phut sau lan mo truoc" % API_GAP_MIN
        elif not os.path.exists(EXE): why = "khong thay exe"
        if why: res["actions"].append("hold api_launch: " + why)
        else:
            res["actions"].append("launch API exe (explorer) - cho AUTO CONNECT dang nhap")
            if not DRY:
                subprocess.Popen(["explorer.exe", EXE], creationflags=NOWIN); st["api_launch"].append(fmt(t))
    else:
        res["api_pids"] = pids
        unrec, logins, bad = gateway_state(t)
        res["sockets"] = established(set(pids)); res["port9001"] = port_9001()
        if unrec:
            long_ = {c: int(s) for c, s in unrec.items() if s > BREAK_GRACE}
            res["broken_plants"] = {c: int(s) for c, s in unrec.items()}
            if long_:
                res["problems"].append("connection_broken_no_login " + ",".join("%s:%ds" % kv for kv in long_.items()))
                res["actions"].append("log only: API tu reconnect (khong restart API dang song); neu keo dai can user kiem tra UI")
        if bad: res["problems"].append("auth_or_forced_logout_recent"); res["actions"].append("log only: khong relogin")
        if mkt_stable and res["sockets"] < 5: res["problems"].append("sockets<5 (%d)" % res["sockets"])
        if not res["port9001"]: res["problems"].append("port9001_down")
    # ---- data freshness
    gw_ok = bool(pids) and res.get("port9001") and not [p for p in res["problems"] if p.startswith("connection_broken")]
    if pids and mkt_stable:
        ages = {"GC": flow_age(t, "COMEX.GC"), "ES": flow_age(t, "CME.ES")}
        res["flow_age_s"] = {k: (None if v is None else int(v)) for k, v in ages.items()}
        for k, v in ages.items():
            if v is None or v > STALE_SEC: res["problems"].append("flow_%s_stale" % k)
    # ---- consumers
    pl = py_cmdlines() if pids or True else []
    mst = jload(MBO_ST, {}) or {}
    if mkt_stable and pids:
        mts = pt(mst.get("ts")); mage = (t - mts).total_seconds() if mts else 9999
        res["mbo_status_age_s"] = int(min(mage, 9999)); res["mbo_state"] = mst.get("state"); res["mbo_md"] = mst.get("md")
        tot = sum(int(v) for k, v in (mst.get("stats") or {}).items() if k.endswith("_mbo") and isinstance(v, (int, float)))
        h = [x for x in st["mbo_hist"] if (t - pt(x[0])).total_seconds() < 1800]; h.append([fmt(t), tot]); st["mbo_hist"] = h
        old = [x for x in h if (t - pt(x[0])).total_seconds() >= MBO_STALL_SEC]
        if mage > 150 or mst.get("state") != "recording" or mst.get("md") is False: res["problems"].append("mbo_rec_not_recording")
        elif old and tot <= old[-1][1] and not [p for p in res["problems"] if p.startswith("flow_")]:
            res["problems"].append("mbo_count_not_growing")
    for name, (sub, task) in CONS.items():
        alive = any(sub.lower() in (cl or "").lower() for _, cl in pl)
        if alive: st["absent"].pop(name, None); continue
        res["problems"].append("%s_absent" % name)
        if not (mkt_stable and gw_ok):
            res["actions"].append("hold %s (market/gateway chua on dinh)" % name); continue
        a0 = pt(st["absent"].get(name))
        if a0 is None: st["absent"][name] = fmt(t); res["actions"].append("hold %s (cho lan quet sau)" % name); continue
        rs = [x for x in st["con_restart"].get(name, []) if (t - pt(x)).total_seconds() < 3600]; st["con_restart"][name] = rs
        if len(rs) >= CON_MAX_H: res["actions"].append("hold %s qua %d lan/gio" % (name, CON_MAX_H)); continue
        res["actions"].append("start task %s" % task)
        if not DRY:
            run(["schtasks", "/Run", "/TN", task]); rs.append(fmt(t)); st["con_restart"][name] = rs; st["absent"][name] = fmt(t)
    # mbo_rec wedged (alive, nhung khong ghi / khong tang) -> khoi dong lai rieng recorder (khong dung toi API)
    wedged = [p for p in res["problems"] if p in ("mbo_rec_not_recording", "mbo_count_not_growing")]
    if wedged and "mbo_rec_absent" not in res["problems"] and mkt_stable and gw_ok:
        pid = None
        try: pid = int(open(r"C:\GrokWork\mbo_vps\mbo_rec.pid").read().strip())
        except Exception: pass
        cl = dict((int(a), b) for a, b in pl if a.isdigit()).get(pid or -1, "")
        rs = [x for x in st["con_restart"].get("mbo_rec_wedged", []) if (t - pt(x)).total_seconds() < 3600]
        stuck_since = pt(st.get("mbo_wedged_since"))
        if not stuck_since: st["mbo_wedged_since"] = fmt(t); stuck_since = t
        if (t - stuck_since).total_seconds() < 300: res["actions"].append("hold mbo_rec_wedged cho 5 phut")
        elif len(rs) >= 2 or "mbo_rec.py" not in cl: res["actions"].append("hold mbo_rec_wedged (limit/khong xac nhan pid)")
        else:
            res["actions"].append("restart mbo_rec only (pid %d) via VPS-MboRec" % pid)
            if not DRY:
                run(["taskkill", "/PID", str(pid), "/F"]); time.sleep(3); run(["schtasks", "/Run", "/TN", "VPS-MboRec"])
                rs.append(fmt(t)); st["con_restart"]["mbo_rec_wedged"] = rs; st["mbo_wedged_since"] = None; st["mbo_hist"] = []
    elif not wedged: st["mbo_wedged_since"] = None
    # ---- ghi
    res["ok"] = not res["problems"]
    sig = "OK" if res["ok"] else "|".join(sorted(res["problems"]))
    if sig != st["last_state"].get("sig") or res["actions"]:
        log(("OK healthy sockets=%s flow=%s mbo_age=%s" % (res.get("sockets"), res.get("flow_age_s"), res.get("mbo_status_age_s")) if res["ok"]
             else "PROBLEMS %s | ACTIONS %s" % (res["problems"], res["actions"])))
    elif t.minute < 2 and t.hour % 6 == 0:
        log("heartbeat ok=%s" % res["ok"])
    st["last_state"] = {"sig": sig, "t": fmt(t)}
    if not DRY: jsave(ST, st); jsave(STATUS, res)
    else: print(json.dumps(res, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    try: main()
    except Exception: log("err " + traceback.format_exc().replace("\n", " | ")[-500:])