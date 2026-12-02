# tg_route.py — shared Telegram router for XAU / US500 / NAS100 / BTCUSD / system.
# 24/11/2026. 0 Grok tokens at runtime. Never logs or prints the bot token or any key.
# send(symbol, text, kind=...) looks up C:\\GrokWork\\common\\tg_routes.json; falls back
# to the current chat in C:\\Users\\Administrator\\GrokWork\\tg_config.json when a route is unset.
# 24/11/2026: text goes through alert_fmt.render() (compact format + bias icon, blocks missing prices,
# bias-change debounce) before sending; alert_fmt.commit() after a successful send. Fail-open. No orders.
# 24/11/2026: if C:\\GrokWork\\common\\MUTE_NAS100 exists, NAS100/NQ/US100 is logged to tg_muted.jsonl and not sent.
# Delete the flag file to unmute immediately. US500/XAU/BTCUSD/system are unchanged.
from __future__ import annotations

import json
import os
import re
import sys
import time
import traceback
import urllib.error
import urllib.request
import datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = r"C:\GrokWork"
TGCFG = r"C:\Users\Administrator\GrokWork\tg_config.json"
ROUTES_PATH = os.path.join(HERE, "tg_routes.json")
STATUS_PATH = os.path.join(HERE, "tg_route_status.json")
DETECT_STATE = os.path.join(HERE, "tg_detect_state.json")
SEND_LOG = os.path.join(HERE, "tg_sends.jsonl")
MUTE_FLAG = os.path.join(HERE, "MUTE_NAS100")
MUTE_LOG = os.path.join(HERE, "tg_muted.jsonl")
MUTE_SYMS = {"NAS100"}
LOG_PATH = os.path.join(HERE, "tg_route.log")
LOG_MAX = 1_000_000

ASSET_ROUTES = ("XAU", "US500", "NAS100", "BTCUSD", "system")

# Canonical symbol + loose aliases used by senders.
ALIASES = {
    "XAU": "XAU", "XAUUSD": "XAU", "GC": "XAU", "GOLD": "XAU", "XAUUSDM": "XAU",
    "US500": "US500", "ES": "US500", "SP500": "US500", "SPX": "US500", "US500M": "US500",
    "NAS100": "NAS100", "NQ": "NAS100", "NASDAQ": "NAS100", "US100": "NAS100", "NAS100M": "NAS100",
    "BTCUSD": "BTCUSD", "BTC": "BTCUSD", "XBT": "BTCUSD", "BITCOIN": "BTCUSD",
    "SYSTEM": "system", "HEALTH": "system", "WATCHDOG": "system",
}

# Channel / topic titles, longest prefix first.
TITLE_PREFIXES = (
    ("the brain-nas100", "NAS100"),
    ("the brain-sp500", "US500"),
    ("the brain-system", "system"),
    ("the brain-btc", "BTCUSD"),
    ("the brain-xau", "XAU"),
)

TOPIC_NAMES = {
    "XAU": "the brain-xau",
    "US500": "the brain-sp500",
    "NAS100": "the brain-nas100",
    "BTCUSD": "the brain-btc",
}

TOKEN_RE = re.compile(r"\d{6,12}:[A-Za-z0-9_-]{20,}")
MIN_INTERVAL_SEC = 1.05  # Telegram soft per-chat limit; matches "don't burst"
MAX_RETRIES = 3
HTTP_TIMEOUT = 15

_last_send_at = {}  # chat_id -> monotonic

try:
    sys.path.insert(0, HERE)
    import alert_fmt as _AF  # 24/11/2026 compact format + guards
except Exception:
    _AF = None


def redact(s):
    s = str(s)
    s = TOKEN_RE.sub("***", s)
    s = re.sub(r"(?i)(bot_token|BOT_TOKEN|api_key|password)\s*[:=]\s*\S+", r"\1=<REDACTED>", s)
    # strip token if it appeared in a URL path
    s = re.sub(r"https?://api\.telegram\.org/bot[^/\s]+", "https://api.telegram.org/bot***", s)
    return s


def now_local():
    return dt.datetime.now()


def log(msg):
    try:
        if os.path.exists(LOG_PATH) and os.path.getsize(LOG_PATH) > LOG_MAX:
            bak = LOG_PATH + ".1"
            try:
                if os.path.exists(bak):
                    os.remove(bak)
            except Exception:
                pass
            os.replace(LOG_PATH, bak)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (now_local().strftime("%Y-%m-%d %H:%M:%S"), redact(msg)))
    except Exception:
        pass


def jload(path, default=None):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return default


def jsave(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, path)


def canonical_symbol(symbol):
    if symbol is None:
        return "XAU"
    key = str(symbol).strip()
    if not key:
        return "XAU"
    return ALIASES.get(key.upper(), key if key in ASSET_ROUTES else ALIASES.get(key, key))


def is_muted(symbol):
    """NAS100 muted when MUTE_NAS100 exists. Prefer alert_fmt.is_muted; fall back to the flag file."""
    if _AF is not None:
        try:
            return bool(_AF.is_muted(symbol))
        except Exception:
            pass
    try:
        return (canonical_symbol(symbol) in MUTE_SYMS and os.path.exists(MUTE_FLAG)) or os.path.exists(os.path.join(HERE, "MUTE_%s" % canonical_symbol(symbol)))   # XSD-8 28/11
    except Exception:
        return False


def _record_mute_fallback(sym, text, kind, origin):
    rec = {
        "ts": now_local().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "MUTED",
        "sym": sym,
        "action": "mute",
        "reason": "MUTE_NAS100",
        "kind": kind,
        "origin": origin,
        "text": text,
        "text_len": len(text or ""),
    }
    try:
        with open(MUTE_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


def title_to_symbol(title):
    if not title:
        return None
    t = " ".join(str(title).strip().lower().split())
    t = t.replace("–", "-").replace("—", "-")
    for prefix, sym in TITLE_PREFIXES:
        if t == prefix or t.startswith(prefix):
            return sym
    return None


def load_token_and_fallback():
    """Return (token, fallback_chat_id). Token is never logged."""
    o = jload(TGCFG, {}) or {}
    token = str(o.get("bot_token") or "")
    chat = str(o.get("chat_id") or "")
    return token, chat


def empty_route():
    return {
        "chat_id": None,
        "message_thread_id": None,
        "title": None,
        "mode": None,
        "updated": None,
    }


def default_routes_doc():
    return {
        "version": 1,
        "comment": "chat_id null = fall back to current chat in tg_config.json. Never put a bot token here.",
        "routes": {k: empty_route() for k in ASSET_ROUTES},
        "forum": {"chat_id": None, "title": None, "topics_created": False, "updated": None},
        "detect": {
            "enabled": True,
            "getUpdates_ok": None,
            "webhook": False,
            "conflict": False,
            "note": "",
            "updated": None,
        },
    }


def load_routes():
    doc = jload(ROUTES_PATH, None)
    if not isinstance(doc, dict):
        doc = default_routes_doc()
    doc.setdefault("version", 1)
    doc.setdefault("routes", {})
    doc.setdefault("forum", {"chat_id": None, "title": None, "topics_created": False, "updated": None})
    doc.setdefault("detect", {
        "enabled": True, "getUpdates_ok": None, "webhook": False,
        "conflict": False, "note": "", "updated": None,
    })
    for k in ASSET_ROUTES:
        r = doc["routes"].get(k)
        if not isinstance(r, dict):
            doc["routes"][k] = empty_route()
        else:
            for field, val in empty_route().items():
                r.setdefault(field, val)
    return doc


def save_routes(doc):
    jsave(ROUTES_PATH, doc)


def route_is_set(route):
    if not isinstance(route, dict):
        return False
    cid = route.get("chat_id")
    return cid is not None and str(cid).strip() != ""


def lookup(symbol):
    """Return dict: symbol, chat_id, message_thread_id, title, mode, used_fallback, reason."""
    sym = canonical_symbol(symbol)
    _token, fallback = load_token_and_fallback()
    del _token  # never keep a reason to print it
    doc = load_routes()
    route = (doc.get("routes") or {}).get(sym) or {}
    if route_is_set(route):
        tid = route.get("message_thread_id")
        try:
            tid = int(tid) if tid is not None and str(tid).strip() != "" else None
        except (TypeError, ValueError):
            tid = None
        return {
            "symbol": sym,
            "chat_id": str(route.get("chat_id")),
            "message_thread_id": tid,
            "title": route.get("title"),
            "mode": route.get("mode"),
            "used_fallback": False,
            "reason": "route",
        }
    return {
        "symbol": sym,
        "chat_id": fallback or None,
        "message_thread_id": None,
        "title": None,
        "mode": "fallback",
        "used_fallback": True,
        "reason": "no_route" if fallback else "missing_fallback",
    }


def _pace(chat_id):
    if not chat_id:
        return
    now = time.monotonic()
    last = _last_send_at.get(chat_id, 0)
    wait = MIN_INTERVAL_SEC - (now - last)
    if wait > 0:
        time.sleep(wait)
    _last_send_at[chat_id] = time.monotonic()


def _api(method, token, payload=None, timeout=HTTP_TIMEOUT):
    """Call Telegram Bot API. Raises on failure. Never returns the token."""
    if not token:
        raise RuntimeError("missing token")
    url = "https://api.telegram.org/bot" + token + "/" + method
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json; charset=utf-8"} if data is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode("utf-8")
        return json.loads(raw)
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode("utf-8", "replace")
        except Exception:
            pass
        err = urllib.error.HTTPError(redact(e.url) if e.url else "", e.code, e.reason, e.hdrs, None)
        err.body = redact(body)
        err.retry_after = None
        try:
            parsed = json.loads(body) if body else {}
            params = (parsed.get("parameters") or {}) if isinstance(parsed, dict) else {}
            if params.get("retry_after") is not None:
                err.retry_after = float(params["retry_after"])
            err.description = redact(str(parsed.get("description") or ""))
        except Exception:
            err.description = redact(body[:300])
        raise err
    except Exception as e:
        raise RuntimeError(redact(e)) from None


def _send_once(token, chat_id, text, thread_id=None):
    payload = {
        "chat_id": chat_id,
        "text": text,
        "disable_web_page_preview": True,
    }
    if thread_id is not None:
        payload["message_thread_id"] = int(thread_id)
    return _api("sendMessage", token, payload, timeout=HTTP_TIMEOUT)


def _log_send(rec):
    try:
        rec = dict(rec)
        rec["ts"] = now_local().strftime("%Y-%m-%d %H:%M:%S")
        if "error" in rec and rec["error"]:
            rec["error"] = redact(rec["error"])[:300]
        with open(SEND_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


def send(symbol, text, kind="alert", dry_run=False):
    """Send text to the destination for symbol. Returns (ok: bool, info).

    info is message_id on success, or a short redacted error string.
    When the route is not set, uses the current tg_config chat (same as today).
    dry_run=True logs and returns without calling Telegram.
    """
    sym = canonical_symbol(symbol)
    kind = str(kind or "alert")
    text = "" if text is None else str(text)
    dest = lookup(sym)
    rec = {
        "symbol": dest["symbol"],
        "kind": kind,
        "chat_id": dest.get("chat_id"),
        "message_thread_id": dest.get("message_thread_id"),
        "used_fallback": dest.get("used_fallback"),
        "mode": dest.get("mode"),
        "dry_run": bool(dry_run),
        "text_len": len(text),
        "ok": False,
    }
    if not text.strip():
        rec["error"] = "empty text"
        _log_send(rec)
        return False, "empty text"
    fmt_res = None
    if _AF is not None:
        try:
            fmt_res = _AF.render(sym, text, kind)
            rec["fmt"] = fmt_res.get("family")
            if fmt_res.get("action") not in ("send", "mute"):
                _AF.record_block(fmt_res, origin="tg_route:%s" % kind)
                rec["error"] = "%s: %s" % (fmt_res.get("action"), fmt_res.get("reason"))
                _log_send(rec)
                log("%s %s kind=%s fam=%s: %s" % (str(fmt_res.get("action")).upper(), sym, kind, fmt_res.get("family"), fmt_res.get("reason")))
                return False, rec["error"]
            text = fmt_res.get("text") or text
            rec["text_len"] = len(text)
        except Exception as e:
            fmt_res = None
            log("alert_fmt render error (sending original): %s" % redact(type(e).__name__ + ": " + str(e)[:160]))
    # Mute NAS100 before any Telegram call (also covers fail-open / ALERT_FMT_OFF).
    if is_muted(sym):
        if fmt_res is None:
            fmt_res = {"action": "mute", "text": text, "sym": sym, "family": "passthrough",
                       "kind": kind, "reason": "MUTE_NAS100"}
        else:
            text = fmt_res.get("text") or text
            fmt_res["action"] = "mute"
            fmt_res["reason"] = "MUTE_NAS100"
            rec["text_len"] = len(text)
        if _AF is not None:
            try:
                _AF.record_mute(fmt_res, origin="tg_route:%s" % kind)
            except Exception:
                _record_mute_fallback(sym, text, kind, "tg_route:%s" % kind)
            try:
                _AF.commit(fmt_res, None)
            except Exception:
                pass
        else:
            _record_mute_fallback(sym, text, kind, "tg_route:%s" % kind)
        rec["ok"] = False
        rec["muted"] = True
        rec["info"] = "muted"
        rec["error"] = None
        _log_send(rec)
        log("MUTED %s kind=%s (MUTE_NAS100), not sent, len=%d" % (sym, kind, len(text)))
        return False, "muted"
    if not dest.get("chat_id"):
        rec["error"] = "missing chat_id"
        _log_send(rec)
        log("send skip %s kind=%s: missing chat_id" % (sym, kind))
        return False, "missing chat_id"

    if dry_run:
        rec["ok"] = True
        rec["error"] = None
        rec["info"] = "dry_run"
        _log_send(rec)
        log("DRY send %s kind=%s chat=%s thread=%s len=%d" % (
            sym, kind, dest.get("chat_id"), dest.get("message_thread_id"), len(text)))
        return True, "dry_run"

    token, _fb = load_token_and_fallback()
    if not token:
        rec["error"] = "missing config"
        _log_send(rec)
        return False, "missing config"

    last_err = "send failed"
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            _pace(str(dest["chat_id"]))
            res = _send_once(token, dest["chat_id"], text, dest.get("message_thread_id"))
            ok = bool(res.get("ok"))
            mid = None
            if ok:
                mid = (res.get("result") or {}).get("message_id")
            rec["ok"] = ok
            rec["message_id"] = mid
            rec["attempt"] = attempt
            if not ok:
                rec["error"] = redact(str(res)[:200])
                last_err = rec["error"]
            else:
                _log_send(rec)
                log("sent %s kind=%s chat=%s thread=%s mid=%s" % (
                    sym, kind, dest.get("chat_id"), dest.get("message_thread_id"), mid))
                if _AF is not None and fmt_res is not None:
                    try:
                        _AF.commit(fmt_res, mid)
                    except Exception:
                        pass
                return True, mid
        except urllib.error.HTTPError as e:
            last_err = redact(getattr(e, "description", None) or e.reason or str(e))
            rec["error"] = last_err
            rec["attempt"] = attempt
            rec["http"] = e.code
            retry_after = getattr(e, "retry_after", None)
            # 4xx except 429 are not retried
            if e.code == 429 or e.code >= 500:
                delay = retry_after if retry_after is not None else min(8, attempt * 1.5)
                delay = max(0.5, min(30, float(delay)))
                log("send retry %s kind=%s http=%s wait=%.1fs: %s" % (sym, kind, e.code, delay, last_err))
                time.sleep(delay)
                continue
            log("send fail %s kind=%s http=%s: %s" % (sym, kind, e.code, last_err))
            _log_send(rec)
            return False, last_err
        except Exception as e:
            last_err = redact(e)
            rec["error"] = last_err
            rec["attempt"] = attempt
            delay = min(8, attempt * 1.5)
            log("send retry %s kind=%s wait=%.1fs: %s" % (sym, kind, delay, last_err))
            time.sleep(delay)
            continue
    rec["ok"] = False
    rec["error"] = last_err
    _log_send(rec)
    log("send give up %s kind=%s: %s" % (sym, kind, last_err))
    return False, last_err


# ---------------- auto-detect (getUpdates / forum topics) ----------------

def write_status(extra=None):
    doc = load_routes()
    det = doc.get("detect") or {}
    st = {
        "ts": now_local().strftime("%Y-%m-%d %H:%M:%S"),
        "pid": os.getpid(),
        "bot_username": None,
        "getUpdates_ok": det.get("getUpdates_ok"),
        "webhook": det.get("webhook"),
        "conflict": det.get("conflict"),
        "note": det.get("note") or "",
        "routes_set": {k: route_is_set(v) for k, v in (doc.get("routes") or {}).items()},
        "forum": doc.get("forum") or {},
    }
    # username from detect state if known (never token)
    ds = jload(DETECT_STATE, {}) or {}
    if ds.get("bot_username"):
        st["bot_username"] = ds["bot_username"]
    cfg = jload(TGCFG, {}) or {}
    if not st["bot_username"] and cfg.get("bot_username"):
        st["bot_username"] = str(cfg["bot_username"]).lstrip("@")
    if extra:
        st.update(extra)
    try:
        jsave(STATUS_PATH, st)
    except Exception as e:
        log("status write: " + redact(e))
    return st


def _set_detect(doc, **fields):
    det = doc.setdefault("detect", {})
    det.update(fields)
    det["updated"] = now_local().strftime("%Y-%m-%d %H:%M:%S")


def _apply_chat_to_route(doc, symbol, chat_id, title, mode, thread_id=None):
    routes = doc.setdefault("routes", {})
    cur = routes.get(symbol) or empty_route()
    # Do not overwrite a channel route with a weaker guess if same already set equally.
    changed = (
        str(cur.get("chat_id") or "") != str(chat_id)
        or (thread_id is not None and cur.get("message_thread_id") != thread_id)
        or (title and cur.get("title") != title)
    )
    if not changed:
        return False
    routes[symbol] = {
        "chat_id": str(chat_id),
        "message_thread_id": thread_id,
        "title": title,
        "mode": mode,
        "updated": now_local().strftime("%Y-%m-%d %H:%M:%S"),
    }
    log("route set %s mode=%s chat=%s thread=%s title=%s" % (symbol, mode, chat_id, thread_id, title))
    return True


def _clear_route_if_chat(doc, chat_id):
    changed = False
    for sym, r in (doc.get("routes") or {}).items():
        if str((r or {}).get("chat_id") or "") == str(chat_id):
            doc["routes"][sym] = empty_route()
            log("route cleared %s (left chat %s)" % (sym, chat_id))
            changed = True
    forum = doc.get("forum") or {}
    if str(forum.get("chat_id") or "") == str(chat_id):
        doc["forum"] = {"chat_id": None, "title": None, "topics_created": False, "updated": now_local().strftime("%Y-%m-%d %H:%M:%S")}
        changed = True
    return changed


def _chat_mode(chat):
    typ = (chat or {}).get("type") or ""
    if typ == "channel":
        return "channel"
    if typ == "supergroup" and (chat.get("is_forum") or typ == "supergroup"):
        return "forum" if chat.get("is_forum") else "group"
    if typ in ("group", "supergroup"):
        return "group"
    if typ == "private":
        return "private"
    return typ or "unknown"


def _member_can_manage_topics(member):
    if not isinstance(member, dict):
        return False
    if member.get("status") not in ("administrator", "creator"):
        return False
    if member.get("status") == "creator":
        return True
    return bool(member.get("can_manage_topics"))


def _handle_membership(doc, chat, member, left=False):
    changed = False
    if not chat or not chat.get("id"):
        return False
    chat_id = chat["id"]
    title = chat.get("title") or chat.get("username") or ""
    if left or (member or {}).get("status") in ("left", "kicked"):
        return _clear_route_if_chat(doc, chat_id)

    status = (member or {}).get("status")
    if status not in ("administrator", "member", "creator", "restricted"):
        return False

    mode = _chat_mode(chat)
    sym = title_to_symbol(title)
    if sym and mode in ("channel", "group", "forum", "supergroup"):
        # separate channel/group named the brain-*: record without a thread
        # If this is a forum and the title itself is one of the four, still record the chat
        # (topics may also be created below).
        thread = None
        use_mode = "channel" if mode == "channel" else ("forum" if mode == "forum" else "group")
        if use_mode != "forum":
            changed = _apply_chat_to_route(doc, sym, chat_id, title, use_mode, None) or changed

    # Forum group: remember it and create topics when we can manage them.
    is_forum = bool(chat.get("is_forum")) or mode == "forum"
    if is_forum and _member_can_manage_topics(member):
        forum = doc.setdefault("forum", {})
        if not forum.get("chat_id") or str(forum.get("chat_id")) == str(chat_id):
            forum["chat_id"] = str(chat_id)
            forum["title"] = title
            forum["updated"] = now_local().strftime("%Y-%m-%d %H:%M:%S")
            changed = True
    return changed


def ensure_forum_topics(token, doc):
    """Create the four asset topics in the recorded forum chat if we can. No-op if routes already set otherwise."""
    forum = doc.get("forum") or {}
    chat_id = forum.get("chat_id")
    if not chat_id:
        return False, "no forum chat"
    changed = False
    errors = []
    created_any = False
    for sym, name in TOPIC_NAMES.items():
        route = (doc.get("routes") or {}).get(sym) or {}
        if route_is_set(route) and str(route.get("chat_id")) == str(chat_id) and route.get("message_thread_id"):
            continue
        # If a non-forum (channel) route already exists for this symbol, leave it.
        if route_is_set(route) and str(route.get("chat_id")) != str(chat_id):
            continue
        try:
            res = _api("createForumTopic", token, {"chat_id": chat_id, "name": name})
            result = res.get("result") or {}
            # Bot API returns ForumTopic: message_thread_id, name, icon_color
            thread_id = result.get("message_thread_id")
            if thread_id is None and isinstance(result, dict):
                thread_id = (result.get("message") or {}).get("message_thread_id")
            if thread_id is None:
                errors.append("%s: no thread id" % sym)
                continue
            _apply_chat_to_route(doc, sym, chat_id, name, "forum", int(thread_id))
            created_any = True
            changed = True
        except urllib.error.HTTPError as e:
            desc = (getattr(e, "description", None) or str(e)).lower()
            if "already" in desc or "duplicate" in desc:
                errors.append("%s: topic already exists (send any message in that topic once)" % name)
                log("createForumTopic already exists: %s" % name)
            else:
                errors.append("%s: %s" % (name, redact(getattr(e, "description", None) or e)))
                log("createForumTopic fail %s: %s" % (name, redact(getattr(e, "description", None) or e)))
        except Exception as e:
            errors.append("%s: %s" % (name, redact(e)))
            log("createForumTopic err %s: %s" % (name, redact(e)))
    if created_any:
        doc.setdefault("forum", {})["topics_created"] = True
        doc["forum"]["updated"] = now_local().strftime("%Y-%m-%d %H:%M:%S")
    note = "; ".join(errors)
    return changed, note


def _handle_message_like(doc, msg, default_mode="group"):
    """Use a message / channel_post to discover titled chats and forum topics."""
    if not isinstance(msg, dict):
        return False
    chat = msg.get("chat") or {}
    if not chat.get("id"):
        return False
    changed = False
    title = chat.get("title") or ""
    mode = _chat_mode(chat)
    chat_id = chat["id"]

    # Service message: a topic was created
    ftc = msg.get("forum_topic_created") or {}
    if ftc and ftc.get("name"):
        sym = title_to_symbol(ftc.get("name"))
        thread = msg.get("message_thread_id")
        if sym and thread is not None:
            changed = _apply_chat_to_route(doc, sym, chat_id, ftc.get("name"), "forum", int(thread)) or changed
            forum = doc.setdefault("forum", {})
            if not forum.get("chat_id"):
                forum["chat_id"] = str(chat_id)
                forum["title"] = title
                forum["updated"] = now_local().strftime("%Y-%m-%d %H:%M:%S")

    # A post in a titled channel/group
    sym = title_to_symbol(title)
    if sym and mode in ("channel", "group") and not msg.get("is_topic_message"):
        changed = _apply_chat_to_route(doc, sym, chat_id, title, "channel" if mode == "channel" else "group", None) or changed

    # A post inside a topic: if we already know the topic name via reply / we only have thread id
    # we cannot map thread->symbol without a name; skip unless forum_topic_created already handled.
    # If the topic name equals one of ours and we somehow have it on the message, handled above.
    return changed


def process_update(doc, upd, token=None):
    changed = False
    if not isinstance(upd, dict):
        return False
    mcm = upd.get("my_chat_member")
    if mcm:
        chat = mcm.get("chat") or {}
        # fill is_forum via getChat if missing and we have a token (supergroups)
        if token and chat.get("id") and "is_forum" not in chat and chat.get("type") == "supergroup":
            try:
                info = _api("getChat", token, {"chat_id": chat["id"]})
                if info.get("ok") and isinstance(info.get("result"), dict):
                    chat = dict(chat)
                    chat["is_forum"] = bool(info["result"].get("is_forum"))
                    if info["result"].get("title"):
                        chat["title"] = info["result"]["title"]
                    mcm = dict(mcm)
                    mcm["chat"] = chat
            except Exception as e:
                log("getChat: " + redact(e))
        new = mcm.get("new_chat_member") or {}
        old = mcm.get("old_chat_member") or {}
        left = new.get("status") in ("left", "kicked")
        changed = _handle_membership(doc, chat, new, left=left) or changed
        # If we just became topic admin in a forum, try to create topics.
        if token and not left and _member_can_manage_topics(new):
            c2, _note = ensure_forum_topics(token, doc)
            changed = c2 or changed

    for key, mode in (("message", "group"), ("channel_post", "channel"),
                      ("edited_channel_post", "channel"), ("edited_message", "group")):
        if upd.get(key):
            changed = _handle_message_like(doc, upd[key], mode) or changed
    return changed


def probe_transport(token):
    """Read-only-ish check: getMe + getWebhookInfo. Does not call getUpdates (would consume).
    Returns dict with bot_username, webhook (bool), webhook_url_set, ok, error (redacted).
    """
    out = {
        "ok": False,
        "bot_username": None,
        "bot_id": None,
        "webhook": False,
        "conflict": False,
        "error": None,
    }
    try:
        me = _api("getMe", token, timeout=15)
        if not me.get("ok"):
            out["error"] = "getMe not ok"
            return out
        res = me.get("result") or {}
        out["bot_username"] = res.get("username")
        out["bot_id"] = res.get("id")
    except Exception as e:
        out["error"] = "getMe: " + redact(e)
        return out
    try:
        wh = _api("getWebhookInfo", token, timeout=15)
        url = ((wh.get("result") or {}).get("url") or "").strip()
        out["webhook"] = bool(url)
    except Exception as e:
        out["error"] = "getWebhookInfo: " + redact(e)
        return out
    out["ok"] = True
    return out


def detect_once(token=None, long_poll=0):
    """One getUpdates cycle if no webhook / no other consumer. Returns a status dict. No sends."""
    doc = load_routes()
    det = doc.setdefault("detect", {})
    if det.get("enabled") is False:
        return write_status({"note": "detect disabled"})
    if token is None:
        token, _fb = load_token_and_fallback()
    if not token:
        _set_detect(doc, note="missing token", getUpdates_ok=False)
        save_routes(doc)
        return write_status()

    ds = jload(DETECT_STATE, {}) or {}
    # Probe webhook / identity once (or when unknown)
    if ds.get("probed") is not True or not ds.get("bot_username"):
        probe = probe_transport(token)
        ds["probed"] = True
        ds["bot_username"] = probe.get("bot_username") or ds.get("bot_username")
        ds["bot_id"] = probe.get("bot_id") or ds.get("bot_id")
        if probe.get("webhook"):
            _set_detect(doc, webhook=True, conflict=True, getUpdates_ok=False,
                        note="Webhook is set on this bot; getUpdates would conflict. Fill tg_routes.json or remove the webhook.")
            save_routes(doc)
            jsave(DETECT_STATE, ds)
            log("detect: webhook set, getUpdates disabled")
            return write_status()
        if not probe.get("ok"):
            _set_detect(doc, note=probe.get("error") or "probe failed")
            save_routes(doc)
            jsave(DETECT_STATE, ds)
            return write_status()
        jsave(DETECT_STATE, ds)

    if det.get("webhook") or det.get("conflict"):
        return write_status()

    offset = int(ds.get("offset") or 0)
    payload = {
        "offset": offset,
        "timeout": int(long_poll) if long_poll else 0,
        "allowed_updates": ["my_chat_member", "message", "channel_post", "edited_channel_post", "edited_message"],
    }
    try:
        # timeout of the HTTP call must exceed long-poll timeout
        http_to = max(HTTP_TIMEOUT, int(long_poll) + 10) if long_poll else HTTP_TIMEOUT
        res = _api("getUpdates", token, payload, timeout=http_to)
    except urllib.error.HTTPError as e:
        desc = (getattr(e, "description", None) or str(e)).lower()
        if e.code == 409 or "conflict" in desc or "terminated by other" in desc:
            _set_detect(doc, conflict=True, getUpdates_ok=False,
                        note="Another getUpdates consumer is already running. Auto-detect stopped so it will not steal updates. Fill tg_routes.json by hand, or stop the other consumer.")
            save_routes(doc)
            log("detect: getUpdates 409 conflict, disabled")
            return write_status()
        log("detect getUpdates http: " + redact(getattr(e, "description", None) or e))
        return write_status({"note": redact(getattr(e, "description", None) or e)})
    except Exception as e:
        log("detect getUpdates: " + redact(e))
        return write_status({"note": redact(e)})

    if not res.get("ok"):
        return write_status({"note": "getUpdates not ok"})

    updates = res.get("result") or []
    changed = False
    max_id = offset - 1 if offset else 0
    for upd in updates:
        uid = upd.get("update_id")
        if isinstance(uid, int) and uid > max_id:
            max_id = uid
        try:
            changed = process_update(doc, upd, token=token) or changed
        except Exception as e:
            log("process_update: " + redact(e) + " " + traceback.format_exc().splitlines()[-1])
    if updates:
        ds["offset"] = max_id + 1
    _set_detect(doc, getUpdates_ok=True, webhook=False, conflict=False,
                note=det.get("note") if det.get("note") and "conflict" in str(det.get("note")).lower() else "")
    # If a forum is known, opportunistically try to create missing topics
    if doc.get("forum", {}).get("chat_id"):
        c2, note = ensure_forum_topics(token, doc)
        changed = c2 or changed
        if note and "already" in note:
            _set_detect(doc, note=note)
    # Always persist detect flags, even when the batch is empty
    # (otherwise getUpdates_ok never lands in tg_routes.json / status).
    save_routes(doc)
    ds["last_ok"] = now_local().strftime("%Y-%m-%d %H:%M:%S")
    ds["n_updates"] = int(ds.get("n_updates") or 0) + len(updates)
    jsave(DETECT_STATE, ds)
    return write_status({"last_batch": len(updates)})


LOCKP = os.path.join(HERE, "tg_detect.lock")


def detect_loop():
    # Single instance: a second loop would 409-conflict with itself on getUpdates.
    lockf = open(LOCKP, "w")
    try:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(lockf.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(lockf.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        log("detect-loop already running, exit")
        write_status({"note": "detect-loop already running"})
        return
    try:
        with open(os.path.join(HERE, "tg_detect.pid"), "w", encoding="utf-8") as f:
            f.write(str(os.getpid()))
    except Exception:
        pass
    log("detect-loop start pid=%s" % os.getpid())
    write_status({"loop": True})
    while True:
        try:
            doc = load_routes()
            det = doc.get("detect") or {}
            if det.get("enabled") is False:
                write_status({"note": "detect disabled"})
                time.sleep(30)
                continue
            if det.get("webhook") or det.get("conflict"):
                write_status()
                time.sleep(60)
                continue
            detect_once(long_poll=20)
        except Exception as e:
            log("detect-loop: " + redact(e))
            time.sleep(10)
        # if long-poll returned quickly, don't spin
        time.sleep(1)


def _cli_lookup(symbol):
    dest = lookup(symbol)
    # never include token
    print(json.dumps(dest, ensure_ascii=False, indent=1))
    return 0


def _cli_send(symbol, kind, dry_run):
    text = sys.stdin.read()
    ok, info = send(symbol, text, kind=kind, dry_run=dry_run)
    out = {"ok": bool(ok), "info": info if not isinstance(info, str) else redact(info)}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if ok else 1


def _cli_status():
    st = write_status()
    print(json.dumps(st, ensure_ascii=False, indent=1))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "help"):
        print("tg_route.py send|lookup|detect-once|detect-loop|status")
        print("  send --symbol XAU --kind alert [--dry-run]   (text on stdin)")
        print("  lookup --symbol XAU")
        return 0
    cmd = argv[0]
    def opt(name, default=None):
        if name in argv:
            i = argv.index(name)
            if i + 1 < len(argv):
                return argv[i + 1]
        flag = name + "="
        for a in argv:
            if a.startswith(flag):
                return a[len(flag):]
        return default

    if cmd == "lookup":
        return _cli_lookup(opt("--symbol", "XAU"))
    if cmd == "send":
        return _cli_send(opt("--symbol", "XAU"), opt("--kind", "alert"), "--dry-run" in argv or opt("--dry-run") == "1")
    if cmd == "detect-once":
        st = detect_once(long_poll=0)
        print(json.dumps({k: st[k] for k in st if k != "raw"}, ensure_ascii=False, indent=1))
        return 0
    if cmd == "detect-loop":
        detect_loop()
        return 0
    if cmd == "status":
        return _cli_status()
    print("unknown command", cmd)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        log("fatal: " + redact(traceback.format_exc()))
        raise
