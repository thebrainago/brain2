# -*- coding: utf-8 -*-
r"""flow_daily_zip.py - daily off-VPS backup of the order-flow archive (09/12/2026, UTC+7).
Zips each finished day dir C:\GrokWork\data\flow_archive\<YYYYMMDD>\ into FLOW_ARCHIVE_<YYYYMMDD>_v<N>.zip volumes (<=17 MB each, independent valid zips)
and drops them in C:\GrokWork\mbo_vps\data\ready\ - the EXISTING mbo_upload.py (task VPS-MboUpload) ships them to the private Telegram channel
brain-mbo-store (sendDocument, index.csv, moved to mbo_vps\sent, pruned after 3-7 days). This script never touches the token or chat id.
Then polls mbo_upload.log up to 25 min for 'ok <volume>' lines and logs UPLOAD_OK / UPLOAD_PENDING / FAIL to flow_daily.log + flow_daily_state.json.
Retries: any day still unverified is re-checked on the next run (days are never zipped twice; delete state entry to force).
Usage: pythonw flow_daily_zip.py            (daily task VPS-FlowDailyZip 00:30)
       flow_daily_zip.py --history          (one-off: _flowdb_history + extract csv -> FLOW_HISTORY_*.zip volumes)
Reassemble: unzip each volume into one folder (entries are <YYYYMMDD>/<ROOT>_<kind>.jsonl[.gz]).
"""
import os, sys, json, re, time, zipfile, ctypes
from datetime import datetime
BASE = r"C:\GrokWork\flow_archive"; DATA = r"C:\GrokWork\data\flow_archive"; READY = r"C:\GrokWork\mbo_vps\data\ready"
UPLOG = r"C:\GrokWork\mbo_vps\mbo_upload.log"; UPSTAT = r"C:\GrokWork\mbo_vps\mbo_upload_status.json"
STATE = os.path.join(BASE, "flow_daily_state.json"); LOG = os.path.join(BASE, "flow_daily.log"); TMP = os.path.join(BASE, "tmp")
VOL_MAX = 17 * 1024 * 1024
os.makedirs(TMP, exist_ok=True)
def log(m):
    line = "%s %s" % (datetime.now().isoformat(timespec="seconds"), m)
    try:
        with open(LOG, "a", encoding="utf-8") as f: f.write(line + "\n")
    except Exception: pass
def jload(p, d):
    try:
        with open(p, encoding="utf-8") as f: return json.load(f)
    except Exception: return d
def jsave(p, o):
    with open(p + ".tmp", "w", encoding="utf-8") as f: json.dump(o, f, indent=1)
    os.replace(p + ".tmp", p)
def free_gb():
    a = ctypes.c_ulonglong(); ctypes.windll.kernel32.GetDiskFreeSpaceExW("C:\\", ctypes.byref(a), None, None); return a.value / 1e9
def below_normal():
    k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    try: k.SetPriorityClass(k.GetCurrentProcess(), 0x00004000)
    except Exception: pass
def pack(prefix, entries):
    """entries: [(arcname, path)] -> volumes <=VOL_MAX, returns list of final names (queued in READY)"""
    vols = []; cur = []; cursz = 0
    for arc, p in entries:
        sz = os.path.getsize(p)
        if cur and cursz + sz > VOL_MAX: vols.append(cur); cur = []; cursz = 0
        cur.append((arc, p)); cursz += sz
    if cur: vols.append(cur)
    names = []
    for i, v in enumerate(vols, 1):
        name = "%s_v%d.zip" % (prefix, i); tmp = os.path.join(TMP, name)
        with zipfile.ZipFile(tmp, "w") as z:
            for arc, p in v:
                z.write(p, arc, compress_type=zipfile.ZIP_STORED if p.endswith((".gz", ".zip")) else zipfile.ZIP_DEFLATED, compresslevel=None if p.endswith((".gz", ".zip")) else 6)
        if zipfile.ZipFile(tmp).testzip() is not None: raise RuntimeError("zip test failed " + name)
        os.replace(tmp, os.path.join(READY, name)); names.append(name)
        log("queued %s %.1fMB (%d files)" % (name, os.path.getsize(os.path.join(READY, name)) / 1e6, len(v)))
    return names
def uploaded(names):
    ok = {}
    try: lines = open(UPLOG, encoding="utf-8", errors="ignore").read().splitlines()[-4000:]
    except Exception: lines = []
    for n in names:
        stem = n[:-4]
        for ln in lines:
            m = re.search(r"\bok (%s(?:_p\d+)?\.zip) msg=(\d+)" % re.escape(stem), ln)
            if m: ok.setdefault(n, []).append(m.group(2))
    return ok
def verify(state, wait_s):
    t0 = time.time()
    while True:
        pend = {k: v for k, v in state["jobs"].items() if not v.get("uploaded")}
        for key, v in pend.items():
            ok = uploaded(v["names"])
            if len(ok) == len(v["names"]):
                v["uploaded"] = datetime.now().isoformat(timespec="seconds"); v["msgs"] = [m for ms in ok.values() for m in ms]
                log("UPLOAD_OK %s volumes=%d msg_ids=%s" % (key, len(v["names"]), ",".join(v["msgs"])))
        jsave(STATE, state)
        pend = {k: v for k, v in state["jobs"].items() if not v.get("uploaded")}
        if not pend or time.time() - t0 > wait_s: break
        time.sleep(30)
    for key, v in pend.items():
        st = jload(UPSTAT, {}); age = None
        try: age = (datetime.now() - datetime.fromisoformat(st.get("ts"))).total_seconds()
        except Exception: pass
        still = [n for n in v["names"] if os.path.exists(os.path.join(READY, n)) or any(f.startswith(n[:-4]) for f in os.listdir(READY))]
        log("UPLOAD_PENDING %s queued=%s uploader_state=%s uploader_age_s=%s still_in_ready=%d" % (key, v.get("queued"), st.get("state"), None if age is None else int(age), len(still)))
def main():
    below_normal(); os.makedirs(READY, exist_ok=True)
    state = jload(STATE, {"jobs": {}})
    today = datetime.now().strftime("%Y%m%d")
    log("start free=%.1fGB%s" % (free_gb(), " history" if "--history" in sys.argv else ""))
    if "--history" in sys.argv:
        key = "HISTORY"
        if key not in state["jobs"]:
            ents = []
            for root in (os.path.join(DATA, "_flowdb_history"),):
                for dp, dn, fn in os.walk(root):
                    for f in sorted(fn): ents.append((os.path.relpath(os.path.join(dp, f), DATA).replace("\\", "/"), os.path.join(dp, f)))
            names = pack("FLOW_HISTORY_FlowDb_to_20261209", ents)
            state["jobs"][key] = {"names": names, "queued": datetime.now().isoformat(timespec="seconds")}
    else:
        for dn in sorted(os.listdir(DATA)):
            p = os.path.join(DATA, dn)
            if not (dn.isdigit() and len(dn) == 8 and os.path.isdir(p) and dn < today) or dn in state["jobs"]: continue
            files = [(dn + "/" + f, os.path.join(p, f)) for f in sorted(os.listdir(p)) if os.path.getsize(os.path.join(p, f)) > 0]
            if not files: log("skip %s (empty)" % dn); continue
            if free_gb() < 1.0: log("FAIL %s low disk %.2fGB" % (dn, free_gb())); continue
            try:
                names = pack("FLOW_ARCHIVE_" + dn, files)
                state["jobs"][dn] = {"names": names, "queued": datetime.now().isoformat(timespec="seconds")}
            except Exception as e: log("FAIL %s zip error %r" % (dn, e))
    jsave(STATE, state); verify(state, 25 * 60); log("done")
if __name__ == "__main__":
    main()
