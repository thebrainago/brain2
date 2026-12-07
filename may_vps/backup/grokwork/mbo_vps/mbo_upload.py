# -*- coding: utf-8 -*-
r"""mbo_upload.py - ship closed MBO chunks (C:\GrokWork\mbo_vps\data\ready\*.jsonl.gz) to a PRIVATE muted Telegram storage channel.
02/12/2026 (UTC+7). Token read at runtime from the existing tg_config.json (never logged/printed).
Target chat id ONLY from C:\GrokWork\mbo_vps\upload_cfg.json {"chat_id": "-100..."}; null -> idle (waits, uploads nothing).
Safety: refuses any chat id used by alert routes / fallback, refuses non-channel chats (getChat check).
Per file: if >19 MB, split into <=19 MB parts (_p1, _p2, ...) by re-chunking lines for jsonl/csv (or raw bytes otherwise); sendDocument each part; index.csv lists every part; then move the uploaded file to C:\GrokWork\mbo_vps\sent\ (not delete). sent\ is pruned after 7 days, or 3 days if C: has <15 GB free.
index.csv is re-uploaded (as mbo_index_<date>.csv) every 24 files and at least every 6h. Retry/backoff, honors 429 retry_after.
Stop: create C:\GrokWork\mbo_vps\STOP_UP.
"""
import json, os, sys, time, uuid, re, csv, ctypes, io, gzip, shutil, urllib.request, urllib.error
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
SENT = os.path.join(BASE, "sent")
PART_MAX = 19 * 1024 * 1024
DISK_LOW = 15 * 1024 * 1024 * 1024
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

def c_free_bytes():
    free, total, totalfree = ctypes.c_ulonglong(), ctypes.c_ulonglong(), ctypes.c_ulonglong()
    ok = ctypes.windll.kernel32.GetDiskFreeSpaceExW("C:\\", ctypes.byref(free), ctypes.byref(total), ctypes.byref(totalfree))
    return int(free.value) if ok else 0

def prune_sent():
    os.makedirs(SENT, exist_ok=True)
    days = 3 if c_free_bytes() < DISK_LOW else 7
    cutoff = time.time() - days * 86400
    for name in os.listdir(SENT):
        p = os.path.join(SENT, name)
        try:
            if os.path.isfile(p) and os.path.getmtime(p) < cutoff:
                os.remove(p); log("prune sent %s keep_days=%d" % (name, days))
        except Exception as e:
            log("prune fail %s: %s" % (name, e))

def move_to_sent(path):
    os.makedirs(SENT, exist_ok=True)
    dest = os.path.join(SENT, os.path.basename(path))
    if os.path.exists(dest):
        stem, ext = _stem_ext(os.path.basename(path))
        dest = os.path.join(SENT, "%s_%s%s" % (stem, datetime.now().strftime("%H%M%S"), ext))
    shutil.move(path, dest)
    return dest

def _stem_ext(name):
    for ext in (".jsonl.gz", ".csv.gz"):
        if name.lower().endswith(ext):
            return name[:-len(ext)], ext
    root, ext = os.path.splitext(name)
    return root, ext

def _part_name(name, i):
    stem, ext = _stem_ext(name)
    return "%s_p%d%s" % (stem, i, ext)

def _is_part(name):
    stem, _ = _stem_ext(name)
    return re.search(r"_p\d+$", stem) is not None

def _line_oriented(name):
    n = name.lower()
    return n.endswith(".jsonl.gz") or n.endswith(".jsonl") or n.endswith(".csv.gz") or n.endswith(".csv")

def _gzip_member(data):
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=6) as g:
        g.write(data)
    return buf.getvalue()

def _clear_parts(dirpath, name):
    stem, ext = _stem_ext(name)
    pre = stem + "_p"
    for fn in os.listdir(dirpath):
        if not fn.startswith(pre):
            continue
        rest = fn[len(pre):]
        num, found, _ = rest.partition(".")
        if num.isdigit() and (("." + rest.split(".", 1)[-1]) == ext or fn.endswith(ext)):
            try: os.remove(os.path.join(dirpath, fn))
            except Exception: pass

def split_line_gz(src, dest_dir, name):
    """Stream-split a (possibly gzip) jsonl/csv into gzip parts each <= PART_MAX. Low memory."""
    _clear_parts(dest_dir, name)
    paths = []
    state = [None, None, 0, 0, dest_dir, name, paths]  # path, fh, sz, i, dest_dir, name, paths
    raw = bytearray()
    RAW_BATCH = 1024 * 1024
    opener = gzip.open if name.lower().endswith(".gz") else open

    def flush_batch(blob):
        if not blob:
            return
        member = _gzip_member(blob)
        if len(member) > PART_MAX:
            # rare: shrink the batch on a newline
            cut = blob.rfind(b"\n", 0, max(1, len(blob) // 2))
            if cut < 0:
                raise RuntimeError("single line too large to pack under 19MB: %s" % name)
            flush_batch(blob[:cut + 1])
            flush_batch(blob[cut + 1:])
            return
        path, fh, sz, i = state[0], state[1], state[2], state[3]
        if fh is not None and sz and sz + len(member) > PART_MAX:
            fh.close()
            fh, sz = None, 0
        if fh is None:
            i += 1
            path = os.path.join(dest_dir, _part_name(name, i))
            fh = open(path, "wb")
            paths.append(path)
        fh.write(member)
        sz += len(member)
        state[0], state[1], state[2], state[3] = path, fh, sz, i

    with opener(src, "rb") as inf:
        while True:
            chunk = inf.read(256 * 1024)
            if not chunk:
                break
            raw.extend(chunk)
            while len(raw) >= RAW_BATCH:
                cut = raw.rfind(b"\n", 0, RAW_BATCH)
                if cut < 0:
                    if len(raw) > 8 * 1024 * 1024:
                        raise RuntimeError("line too long in %s" % name)
                    break
                flush_batch(bytes(raw[:cut + 1]))
                del raw[:cut + 1]
        if raw:
            if not raw.endswith(b"\n"):
                raw.extend(b"\n")
            flush_batch(bytes(raw))
    if state[1] is not None:
        state[1].close()
    for p in paths:
        if os.path.getsize(p) > PART_MAX:
            raise RuntimeError("part still >19MB: %s" % p)
    if not paths:
        raise RuntimeError("split produced no parts: %s" % name)
    return paths

def split_binary(src, dest_dir, name):
    _clear_parts(dest_dir, name)
    paths = []
    i = 1
    with open(src, "rb") as f:
        while True:
            chunk = f.read(PART_MAX)
            if not chunk:
                break
            p = os.path.join(dest_dir, _part_name(name, i))
            with open(p, "wb") as out:
                out.write(chunk)
            paths.append(p)
            i += 1
    return paths

def prepare_uploads(path, name):
    """Return list of (path, upload_name, caption_extra). Original large file is removed after a successful split."""
    sz = os.path.getsize(path)
    if sz <= PART_MAX:
        return [(path, name, "")]
    log("split %s %d bytes" % (name, sz))
    if _line_oriented(name):
        parts = split_line_gz(path, os.path.dirname(path), name)
    else:
        parts = split_binary(path, os.path.dirname(path), name)
    n = len(parts)
    os.remove(path)
    out = []
    for i, p in enumerate(parts, 1):
        uname = os.path.basename(p)
        extra = " | part %d/%d of %s" % (i, n, name)
        out.append((p, uname, extra))
        if os.path.getsize(p) > PART_MAX:
            raise RuntimeError("part %s >19MB" % uname)
    log("split %s -> %d parts" % (name, n))
    return out

def main():
    _below_normal()
    sys.path.insert(0, BASE)
    from single_instance import claim
    claim(PIDF, "mbo_upload.py", r"Local\Grok-VPS-MboUpload-" + TAG, log)
    with open(PIDF, "w") as f: f.write(str(os.getpid()))
    os.makedirs(SENT, exist_ok=True)
    log("start pid=%d" % os.getpid())
    checked = None; since_idx = 0; last_idx = time.time(); state = "start"
    while not os.path.exists(STOP):
        cid = (jload(CFG, {}) or {}).get("chat_id")
        pend = []
        if os.path.isdir(READY):
            pend = sorted(f for f in os.listdir(READY) if f.endswith(EXTS) and not f.startswith("."))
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
        try:
            prune_sent()
        except Exception as e:
            log("prune error: %s" % e)
        for name in pend:
            if os.path.exists(STOP): break
            p = os.path.join(READY, name)
            if not os.path.isfile(p):
                continue
            try:
                jobs = prepare_uploads(p, name)
            except Exception as e:
                log("split fail %s: %s" % (name, e)); continue
            abort = False
            for path, uname, extra in jobs:
                if os.path.exists(STOP):
                    abort = True; break
                sz = os.path.getsize(path)
                cap = "%s | %.2f MB | %s B%s" % (uname, sz / 1e6, sz, extra)
                res = send_file(cid, path, uname, cap)
                if not res:
                    log("give up for now %s" % uname); abort = True; break
                mid, fid, fsz = res
                index_add([datetime.now().isoformat(timespec="seconds"), uname, sz, "%.2f" % (sz / 1e6), mid, fid, cid])
                if fsz and int(fsz) != sz:
                    log("size mismatch %s local=%d tg=%s - keep local" % (uname, sz, fsz)); abort = True; break
                dest = move_to_sent(path)
                since_idx += 1
                log("ok %s msg=%s %.1fMB moved %s" % (uname, mid, sz / 1e6, os.path.basename(dest)))
                time.sleep(3)
            if abort:
                break
        if os.path.exists(INDEX) and (since_idx >= 24 or (since_idx and time.time() - last_idx > 6 * 3600)):
            iname = "%s_INDEX_%s.csv" % (TAG, datetime.now().strftime("%Y-%m-%d_%Hh%M")); isz = os.path.getsize(INDEX)
            r = send_file(cid, INDEX, iname, "%s | %.2f MB | %s B" % (iname, isz / 1e6, isz))
            if r: log("index uploaded msg=%s" % r[0]); since_idx = 0; last_idx = time.time()
        time.sleep(60)
    log("STOP")

if __name__ == "__main__":
    main()
