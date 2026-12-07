# -*- coding: utf-8 -*-
r"""mbo_upload.py - ship closed MBO chunks (C:\GrokWork\mbo_vps\data\ready\*.jsonl.gz) to a PRIVATE muted Telegram storage channel.
02/12/2026 (UTC+7). Token read at runtime from the existing tg_config.json (never logged/printed).
Target chat id ONLY from C:\GrokWork\mbo_vps\upload_cfg.json {"chat_id": "-100..."}; null -> idle (waits, uploads nothing).
Safety: refuses any chat id used by alert routes / fallback, refuses non-channel chats (getChat check).
Per file: sendDocument -> require ok + message_id + document.file_id -> append index.csv -> delete local file.
index.csv is re-uploaded (as mbo_index_<date>.csv) every 24 files and at least every 6h. Retry/backoff, honors 429 retry_after.
Stop: create C:\GrokWork\mbo_vps\STOP_UP.
"""
import json, os, sys, time, uuid, re, csv, ctypes, urllib.request, urllib.error
from datetime import datetime
BASE = r"C:\GrokWork\mbo_vps"; CFG = os.path.join(BASE, "upload_cfg.json")
# Generic: --ready DIR --index FILE --tag NAME lets the same uploader archive other folders later (e.g. home PC old data).
def _arg(n, d):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv and sys.argv.index(n) + 1 < len(sys.argv) else d
READY = _arg("--ready", os.path.join(BASE, "data", "ready")); INDEX = _arg("--index", os.path.join(BASE, "index.csv")); TAG = _arg("--tag", "MBO")
EXTS = tuple(_arg("--ext", ".gz,.parquet,.zip,.7z,.csv").split(","))
LOG = os.path.join(BASE, "%s_upload.log" % TAG.lower()); STOP = os.path.join(BASE, "STOP_UP")
PIDF = os.path.join(BASE, "%s_upload.pid" % _arg("--tag", "MBO").lower()); STATUS = os.path.join(BASE, "%s_upload_status.json" % _arg("--tag", "MBO").lower())
TGCFG = r"C:\Users\Administrator\GrokWork\tg_config.json"; ROUTES = r"C:\GrokWork\common\tg_routes.json"
MAX_BYTES = 49 * 1024 * 1024
TOKEN_RE = re.compile(r"\d{6,12}:[A-Za-z0-9_-]{20,}")

def log(m):
    m = TOKEN_RE.sub("***", str(m))
    try:
        with open(LOG, "a", encoding="utf-8") as f: f.write("%s %s\n" % (datetime.now().isoformat(timespec="seconds"), m))
    except Exception: pass

def jload(p, d=None):
    try:
        with open(p, encoding="utf-8-sig") as f: return json.load(f)
    except Exception: return d

def token():
    return str((jload(TGCFG, {}) or {}).get("bot_token") or "")

def forbidden_ids():
    ids = set(); fb = (jload(TGCFG, {}) or {}).get("chat_id")
    if fb: ids.add(str(fb))
    r = jload(ROUTES, {}) or {}
    for v in (r.get("routes") or {}).values():
        if v and v.get("chat_id"): ids.add(str(v["chat_id"]))
    if (r.get("forum") or {}).get("chat_id"): ids.add(str(r["forum"]["chat_id"]))
    return ids

def api(method, fields=None, file=None, timeout=120):
    tok = token()
    if not tok: raise RuntimeError("missing token")
    url = "https://api.telegram.org/bot" + tok + "/" + method
    if file:
        b = uuid.uuid4().hex; parts = []
        for k, v in (fields or {}).items():
            parts.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (b, k, v)).encode())
        name, path = file
        with open(path, "rb") as f: data = f.read()
        parts.append(("--%s\r\nContent-Disposition: form-data; name=\"document\"; filename=\"%s\"\r\nContent-Type: application/octet-stream\r\n\r\n" % (b, name)).encode())
        body = b"".join(parts) + data + ("\r\n--%s--\r\n" % b).encode()
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "multipart/form-data; boundary=" + b})
    else:
        req = urllib.request.Request(url, data=json.dumps(fields or {}).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try: return json.loads(e.read().decode())
        except Exception: return {"ok": False, "error_code": e.code, "description": "http %s" % e.code}

def check_chat(cid):
    if str(cid) in forbidden_ids(): return False, "chat id is an alert route/fallback - refused"
    r = api("getChat", {"chat_id": cid}, timeout=30)
    if not r.get("ok"): return False, "getChat failed: %s" % r.get("description")
    t = (r.get("result") or {}).get("type")
    if t != "channel": return False, "chat type %s is not channel" % t
    if (r.get("result") or {}).get("username"): return False, "channel is public (has username) - refused"
    return True, (r.get("result") or {}).get("title")

def send_file(cid, path, name, caption):
    back = 5
    for attempt in range(8):
        if os.path.exists(STOP): return None
        try: r = api("sendDocument", {"chat_id": cid, "caption": caption, "disable_notification": "true"}, file=(name, path), timeout=300)
        except Exception as e: r = {"ok": False, "description": repr(e)}
        res = r.get("result") or {}; doc = res.get("document") or {}
        if r.get("ok") and res.get("message_id") and doc.get("file_id"):
            return res["message_id"], doc["file_id"], doc.get("file_size")
        ra = ((r.get("parameters") or {}).get("retry_after"))
        wait = int(ra) + 1 if ra else back
        log("send fail %s try=%d: %s -> wait %ds" % (name, attempt + 1, r.get("description"), wait))
        time.sleep(wait); back = min(back * 2, 600)
    return None

def index_add(row):
    new = not os.path.exists(INDEX)
    with open(INDEX, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["uploaded_local_utc7", "file", "bytes", "size_mb", "message_id", "file_id", "chat_id"])
        w.writerow(row)

def _below_normal():
    import ctypes
    k = ctypes.windll.kernel32
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    try: k.SetPriorityClass(k.GetCurrentProcess(), 0x00004000)
    except Exception: pass

def main():
    _below_normal()
    with open(PIDF, "w") as f: f.write(str(os.getpid()))
    log("start pid=%d" % os.getpid())
    checked = None; since_idx = 0; last_idx = time.time(); state = "start"
    while not os.path.exists(STOP):
        cid = (jload(CFG, {}) or {}).get("chat_id")
        pend = sorted(f for f in os.listdir(READY) if f.endswith(EXTS)) if os.path.isdir(READY) else []
        if not cid:
            state = "waiting_chat_id"
        elif checked != cid:
            ok, info = check_chat(cid); log("check_chat %s -> %s %s" % (cid, ok, info))
            if ok: checked = cid; state = "ok"
            else: state = "chat_refused: %s" % info; time.sleep(600); continue
        try:
            with open(STATUS, "w", encoding="utf-8") as f:
                json.dump(dict(ts=datetime.now().isoformat(timespec="seconds"), state=state, pending=len(pend), pid=os.getpid()), f)
        except Exception: pass
        if state != "ok": time.sleep(300); continue
        for name in pend:
            if os.path.exists(STOP): break
            p = os.path.join(READY, name); sz = os.path.getsize(p)
            if sz > MAX_BYTES: log("TOO BIG skip %s %d" % (name, sz)); continue
            res = send_file(cid, p, name, "%s | %.2f MB | %s B" % (name, sz / 1e6, sz))
            if not res: log("give up for now %s" % name); break
            mid, fid, fsz = res
            index_add([datetime.now().isoformat(timespec="seconds"), name, sz, "%.2f" % (sz / 1e6), mid, fid, cid])
            if fsz and int(fsz) != sz: log("size mismatch %s local=%d tg=%s - keep local" % (name, sz, fsz)); continue
            os.remove(p); since_idx += 1; log("ok %s msg=%s %.1fMB deleted" % (name, mid, sz / 1e6))
            time.sleep(3)
        if os.path.exists(INDEX) and (since_idx >= 24 or (since_idx and time.time() - last_idx > 6 * 3600)):
            iname = "%s_INDEX_%s.csv" % (TAG, datetime.now().strftime("%Y-%m-%d_%Hh%M")); isz = os.path.getsize(INDEX)
            r = send_file(cid, INDEX, iname, "%s | %.2f MB | %s B" % (iname, isz / 1e6, isz))
            if r: log("index uploaded msg=%s" % r[0]); since_idx = 0; last_idx = time.time()
        time.sleep(60)
    log("STOP")

if __name__ == "__main__":
    main()


