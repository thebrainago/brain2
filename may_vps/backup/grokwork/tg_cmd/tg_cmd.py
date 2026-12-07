# -*- coding: utf-8 -*-
"""tg_cmd.py (VPS 01/12/2026) - nghe lenh Telegram "1" (getUpdates long-poll) va tra ngay bao cao nhanh, CHI tu du lieu local tren VPS:
gia CFD Exness + basis do tung luc (idx_alerts\\mt5_quotes.json), bias + ke hoach/vung theo cung cach tinh tin truoc phien
(zone_snapshot.render cho XAU, idx_msgfmt.render_session cho US500), bias v2 dang giu (alerts_v2\\state).
- Chi tra loi chat trong danh sach: kenh XAU / US500 trong common\\tg_routes.json va chat trong tg_config.json.
  Kenh brain-xau -> bao cao XAU; kenh brain-sp500 -> US500; chat rieng -> ca hai.
- Bo qua tin cu hon 10 phut (khong tra loi don ton khi vua bat). Khong ghi plan.json, khong dat lenh.
- Khong bao gio ghi/in token. Dung: tao file STOP canh file nay."""
import os, sys, json, time, re, ssl, traceback, urllib.request, urllib.error, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
TGCFG = r"C:\Users\Administrator\GrokWork\tg_config.json"
ROUTES = r"C:\GrokWork\common\tg_routes.json"
QUOTES = r"C:\GrokWork\idx_alerts\mt5_quotes.json"
ENG_XAU = r"C:\GrokWork\engine_state.json"
AV2_STATE = r"C:\GrokWork\alerts_v2\state"
STATE = os.path.join(HERE, "tg_cmd_state.json"); LOG = os.path.join(HERE, "tg_cmd.log"); STOP = os.path.join(HERE, "STOP")
MAX_AGE_S = 600
for p in (r"C:\GrokWork\zone_snapshot", r"C:\GrokWork\zonewatch", r"C:\GrokWork\idx_alerts", r"C:\GrokWork\common", r"C:\GrokWork\roll"):
    if p not in sys.path: sys.path.append(p)

def now(): return dt.datetime.now()
def redact(s): return re.sub(r"\d{8,10}:[A-Za-z0-9_-]{30,}", "***", str(s))
def log(m):
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 500_000: os.replace(LOG, LOG + ".1")
        with open(LOG, "a", encoding="utf-8") as f: f.write("%s %s\n" % (now().strftime("%Y-%m-%d %H:%M:%S"), redact(m)))
    except Exception: pass
def jload(p, d=None):
    try:
        with open(p, encoding="utf-8-sig") as f: return json.load(f)
    except Exception: return d
def jsave(p, o):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(o, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)

def api(tok, method, payload, timeout=40):
    body = json.dumps(payload).encode("utf-8"); last = None
    for i in range(3):
        try:
            req = urllib.request.Request("https://api.telegram.org/bot%s/%s" % (tok, method), data=body,
                                         headers={"Content-Type": "application/json; charset=utf-8"})
            with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try: return json.loads(e.read().decode("utf-8"))
            except Exception: last = e
        except Exception as e:
            last = e; time.sleep(1.5 * (i + 1))
    raise RuntimeError(redact(last))

def session_of(t):
    hm = t.hour * 60 + t.minute
    if 6 * 60 + 30 <= hm < 14 * 60: return "asia"
    if 14 * 60 <= hm < 19 * 60 + 30: return "eu"
    return "us"

def basis_line(asset):
    q = jload(QUOTES, {}) or {}; b = (q.get("basis") or {}).get(asset) or {}; c = (q.get("quotes") or {}).get(asset) or {}
    fn = "GC" if asset == "XAU" else "ES"
    try:
        tb = dt.datetime.strptime(str(b.get("t"))[:19], "%Y-%m-%d %H:%M:%S")
        if b.get("ok") and (now() - tb).total_seconds() <= 60:
            return "Giá CFD %s · %s %s · basis %s · %s" % (c.get("px"), fn, b.get("fut"), b.get("basis"), b.get("src"))
    except Exception: pass
    return "KHÔNG CÓ giá CFD Exness lúc này · không vào lệnh theo báo cáo này"

def bias_v2_line(asset):
    s = jload(os.path.join(AV2_STATE, "sm_%s.json" % asset), {}) or {}
    held = s.get("held"); since = s.get("since")
    word = {"LONG": "TĂNG", "SHORT": "GIẢM", "NEUTRAL": "ĐỨNG NGOÀI"}.get(str(held).upper(), None)
    if not word: return None
    try: since = dt.datetime.fromtimestamp(float(since)).strftime("%H:%M")
    except Exception: since = None
    return "Bias v2 đang giữ: %s%s" % (word, (" từ " + since) if since else "")

def nopar(t): return re.sub(r"\s*\(([^()]*)\)", lambda m: " · " + m.group(1), t)

def report(asset):
    """08:46 lenh anh: tra loi '1' NGAN - chi vung gia CFD + viec lam (common\\short_msg.plan_text). Khong ghi plan.json."""
    import short_msg as SM
    t = now(); sess = session_of(t); plan = None
    try:   # 04/12 CHE DO DU PHONG: flow GC/ES mat >10 phut -> tra loi bang nen MT5 (common\fallback_mode.py, tat bang file common\FALLBACK_OFF)
        import fallback_mode as FB
        fb = FB.text(asset)
        if fb:
            SM.log_full(asset, "cmd1_fallback", "fallback", fb); log("report %s: che do du phong" % asset)
            return fb
    except Exception:
        log("fallback %s loi %s" % (asset, traceback.format_exc()[-300:]))
    try:
        if asset == "XAU":
            import zone_snapshot as Z, msgfmt as MZ
            eng = MZ.jload(MZ.ENGINE_STATE, None)
            if eng: plan = Z.render(sess, t, eng)[3]
        else:
            import idx_zone_snapshot as IZ, idx_msgfmt as MI
            g = IZ.load_cfg(); cfg = IZ.load_sym("ES"); eng = IZ.load_eng(g, cfg)
            title = {"asia": "PHIÊN Á", "eu": "PHIÊN ÂU", "us": "PHIÊN MỸ"}[sess]
            if eng: plan = MI.render_session(cfg, g, sess, title, t, eng)[3]
    except Exception:
        log("report %s loi %s" % (asset, traceback.format_exc()[-400:]))
    if not plan:
        return "📊 %s · %s\nKHÔNG CÓ dữ liệu giá mới\n👉 Đứng ngoài, chưa vào lệnh" % (SM.NAME[asset], t.strftime("%H:%M"))
    txt = SM.plan_text(asset, plan, now=t)
    SM.log_full(asset, "cmd1", json.dumps(plan, ensure_ascii=False), txt)
    return txt

def allowed_chats():
    c = jload(TGCFG, {}) or {}; r = (jload(ROUTES, {}) or {}).get("routes") or {}
    m = {}
    for a in ("XAU", "US500"):
        cid = str((r.get(a) or {}).get("chat_id") or "")
        if cid: m[cid] = [a]
    if c.get("chat_id"): m.setdefault(str(c["chat_id"]), ["XAU", "US500"])
    return str(c.get("bot_token") or ""), m

def main():
    tok, chats = allowed_chats()
    if not tok: log("thieu token -> thoat"); return
    st = jload(STATE, {}) or {}; off = int(st.get("offset") or 0)
    log("start pid=%s chats=%d" % (os.getpid(), len(chats)))
    try:
        wh = api(tok, "getWebhookInfo", {}, 20)
        if (wh.get("result") or {}).get("url"): log("bot dang co webhook -> khong dung getUpdates, thoat"); return
    except Exception as e: log("getWebhookInfo loi " + str(e)[:120])
    fails = 0
    while not os.path.exists(STOP):
        try:
            r = api(tok, "getUpdates", {"offset": off, "timeout": 25, "allowed_updates": ["message", "channel_post"]}, 40)
        except Exception as e:
            fails += 1; log("getUpdates loi %s" % str(e)[:160]); time.sleep(min(60, 5 * fails)); continue
        if not r.get("ok"):
            log("getUpdates khong ok: %s %s" % (r.get("error_code"), str(r.get("description"))[:120]))
            time.sleep(60 if r.get("error_code") == 409 else 15); continue
        fails = 0
        for u in r.get("result") or []:
            off = max(off, int(u["update_id"]) + 1)
            m = u.get("message") or u.get("channel_post") or {}
            txt = (m.get("text") or "").strip(); cid = str((m.get("chat") or {}).get("id") or "")
            if txt not in ("1", "/1"): continue
            age = time.time() - float(m.get("date") or 0)
            if cid not in chats: log("lenh 1 tu chat khong trong danh sach -> bo qua"); continue
            if age > MAX_AGE_S: log("lenh 1 cu %.0fs -> bo qua" % age); continue
            for a in chats[cid]:
                text = report(a)
                res = api(tok, "sendMessage", {"chat_id": cid, "text": text, "disable_web_page_preview": True,
                                               "reply_to_message_id": m.get("message_id"), "allow_sending_without_reply": True}, 30)
                log("lenh 1 chat %s -> bao cao %s ok=%s mid=%s len=%d" % (cid[-4:], a, res.get("ok"), (res.get("result") or {}).get("message_id"), len(text)))
        jsave(STATE, {"offset": off, "ts": now().strftime("%Y-%m-%d %H:%M:%S")})
    log("STOP")

if __name__ == "__main__":
    import msvcrt
    lf = open(os.path.join(HERE, "tg_cmd.lock"), "a+")
    try: msvcrt.locking(lf.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError: sys.exit(0)
    try:
        if "--dry" in sys.argv:
            for a in ("XAU", "US500"): print(report(a)); print("=" * 20)
        else: main()
    except Exception:
        log("ERR " + traceback.format_exc()[-500:])
