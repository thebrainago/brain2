# zonewatch.py — cảnh báo Telegram khi giá chạm vùng báo cáo "1".
# 18/11/2026. Chỉ để xem chart, KHÔNG phải tín hiệu vào lệnh, KHÔNG đặt lệnh.
# Không đụng engine alert, tg_sender, FXAURUM, credentials/license.
# Không ghi/in Telegram token.
import os, sys, json, time, struct, traceback, datetime as dt, msvcrt, urllib.request, re, ctypes

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = r"C:\GrokWork"
ZONES = os.path.join(BASE, "zones.json")
ENG_STATE = os.path.join(BASE, "engine_state.json")
ENG_CFG = os.path.join(BASE, "engine", "engine_config.json")
TGCFG = r"C:\Users\Administrator\GrokWork\tg_config.json"
LOG = os.path.join(HERE, "zonewatch.log")
STATE = os.path.join(HERE, "zonewatch_state.json")
STATUS = os.path.join(HERE, "zonewatch_status.json")
LOCKP = os.path.join(HERE, "zonewatch.lock")
PIDP = os.path.join(HERE, "zonewatch.pid")

POLL = 5
ENGINE_FRESH = 60
STALE_SEC = 120
LEAVE_PTS = 3.0
REARM_SEC = 15 * 60
MAX_ALERTS_DAY = 3
LOG_MAX = 1_000_000
VER = "zw1"

REC = struct.Struct("<qffffIIII")
EPOCH = dt.datetime(1899, 12, 30)
LOCAL_OFF = dt.timedelta(hours=7)
BELOW_NORMAL = 0x00004000

# ---------------- io ----------------
def redact(s):
    s = str(s)
    s = re.sub(r"\d{8,10}:[A-Za-z0-9_-]{30,}", "***", s)
    return s

def log(msg):
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > LOG_MAX:
            bak = LOG + ".1"
            try:
                if os.path.exists(bak):
                    os.remove(bak)
            except Exception:
                pass
            os.replace(LOG, bak)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {redact(msg)}\n")
    except Exception:
        pass

def jload(p, default=None):
    try:
        with open(p, encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return default

def jsave(p, obj):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)

def now_local():
    return dt.datetime.now()

def parse_local(s):
    if not s:
        return None
    s = str(s).strip().replace("T", " ")
    if s.endswith("Z"):
        s = s[:-1]
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            t = dt.datetime.strptime(s[:len(fmt) + 2].strip() if False else s, fmt)
            if fmt == "%Y-%m-%d":
                t = t.replace(hour=23, minute=59, second=0)
            return t
        except ValueError:
            continue
    # try trim fractional seconds
    if "." in s:
        try:
            return dt.datetime.strptime(s.split(".")[0], "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return None
    return None

def us_to_local(us):
    return EPOCH + dt.timedelta(microseconds=int(us)) + LOCAL_OFF

def px(x):
    if x is None:
        return "—"
    try:
        v = float(x)
    except (TypeError, ValueError):
        return "—"
    if abs(v - round(v)) < 1e-9:
        return "%d" % int(round(v)) if abs(v) >= 100 else "%.1f" % v
    return ("%.1f" % v) if abs(v * 10 - round(v * 10)) < 1e-9 else "%.2f" % v

def set_below_normal():
    try:
        ctypes.windll.kernel32.SetPriorityClass(
            ctypes.windll.kernel32.GetCurrentProcess(), BELOW_NORMAL
        )
    except Exception:
        pass

# ---------------- telegram / basis ----------------
def tg_cfg():
    o = jload(TGCFG, {}) or {}
    return str(o.get("bot_token", "")), str(o.get("chat_id", ""))

def send(text):
    try:
        if r"C:\GrokWork\common" not in sys.path:
            sys.path.insert(0, r"C:\GrokWork\common")
        import tg_route
        return tg_route.send("XAU", text, kind="alert")
    except Exception as e:
        log("tg_route.send failed, using direct fallback: " + redact(e)[:200])
    tok, chat = tg_cfg()
    if not tok or not chat:
        return False, "missing config"
    body = json.dumps(
        {"chat_id": chat, "text": text, "disable_web_page_preview": True}
    ).encode("utf-8")
    try:
        req = urllib.request.Request(
            "https://api.telegram.org/bot" + tok + "/sendMessage",
            data=body,
            headers={"Content-Type": "application/json; charset=utf-8"},
        )
        with urllib.request.urlopen(req, timeout=15) as r:
            res = json.loads(r.read().decode("utf-8"))
        return bool(res.get("ok")), res.get("result", {}).get("message_id")
    except Exception as e:
        m = str(e).replace(tok, "***")
        return False, redact(m)

_basis_cache = (2.0, "mặc định", 0.0)

def basis():
    """XSD-8 28/11: basis GC-CFD = gia GC engine - XM MT5 GOLD.i# cung thoi diem, quote <=60s.
    Khong co -> (None, "KHÔNG CÓ"), khong uoc luong. OTL cfd-ohlcv bi cam theo handoff brain2."""
    global _basis_cache
    now = time.time()
    val, src, ts = _basis_cache
    if now - ts < 15 and val is not None and src not in ("mặc định", "KHÔNG CÓ"):
        return val, src
    try:
        import sys as _sx; _sx.path.insert(0, r"C:\GrokWork\roll"); import xm_basis as _xm
        v, s = _xm.gold()
        if v is not None:
            _basis_cache = (v, s, now)
            return v, s
    except Exception as e:
        log("XM basis failed: " + redact(e)[:120])
    _basis_cache = (None, "KHÔNG CÓ", now)
    return None, "KHÔNG CÓ"

# ---------------- price ----------------
def engine_quote():
    st = jload(ENG_STATE, {}) or {}
    today = st.get("today") or {}
    ctx = {"vwap": today.get("vwap"), "cvd": today.get("cvd"), "session": st.get("session")}
    pxv = st.get("last_price")
    try:
        pxv = float(pxv) if pxv is not None else None
    except (TypeError, ValueError):
        pxv = None
    tick = parse_local(st.get("last_tick_local"))
    upd = parse_local(st.get("updated_local"))
    now = now_local()
    age = None
    if tick:
        age = (now - tick).total_seconds()
    elif st.get("data_age_sec") is not None and upd:
        try:
            age = float(st["data_age_sec"]) + (now - upd).total_seconds()
        except (TypeError, ValueError):
            age = None
    if age is not None and -5 <= age < 0:
        age = 0.0
    fresh60 = pxv is not None and age is not None and 0 <= age <= ENGINE_FRESH
    return pxv, age, fresh60, ctx, st.get("last_tick_local")

def scid_quote():
    cfg = jload(ENG_CFG, {}) or {}
    path = cfg.get("scid") or r"C:\GrokWork\feeds\GCG7.COMEX.scid"
    try:
        div = float(cfg.get("price_divisor") or 10.0)
    except (TypeError, ValueError):
        div = 10.0
    if not os.path.exists(path):
        return None, None, None
    try:
        size = os.path.getsize(path)
        n = (size - 56) // 40
        if n <= 0:
            return None, None, None
        k = min(n, 32)
        with open(path, "rb") as f:
            f.seek(56 + (n - k) * 40)
            buf = f.read(k * 40)
        last = None
        for r in REC.iter_unpack(buf[: len(buf) // 40 * 40]):
            us, o, h, l, c, nt, v, bv, av = r
            if c > 0 and v > 0:
                last = (us, float(c) / div)
        if not last:
            return None, None, None
        us, price = last
        tick = us_to_local(us)
        age = (now_local() - tick).total_seconds()
        if age is not None and -5 <= age < 0:
            age = 0.0
        return price, age, tick.strftime("%Y-%m-%d %H:%M:%S")
    except Exception as e:
        log("scid read failed: " + redact(e)[:160])
        return None, None, None

def get_price():
    pxv, age, fresh60, ctx, tick_s = engine_quote()
    src = "engine_state"
    if not fresh60:
        spx, sage, stick = scid_quote()
        if spx is not None and (age is None or sage is None or sage < age or age < 0):
            pxv, age, tick_s, src = spx, sage, stick, "scid"
    return {"price": pxv, "age": age, "src": src, "tick_local": tick_s, "ctx": ctx}

# ---------------- zones ----------------
def norm_side(s):
    if not s:
        return None
    u = str(s).strip().upper()
    table = {
        "BÁN": "BÁN", "BAN": "BÁN", "SELL": "BÁN", "SHORT": "BÁN",
        "MUA": "MUA", "BUY": "MUA", "LONG": "MUA",
        "BREAK": "BREAK", "PHÁ": "BREAK", "PHA": "BREAK",
    }
    return table.get(u, str(s).strip())

def load_zones(raw):
    if not raw:
        return []
    items = raw.get("zones") if isinstance(raw, dict) else raw
    if not isinstance(items, list):
        return []
    out = []
    now = now_local()
    for z in items:
        if not isinstance(z, dict):
            continue
        zid = str(z.get("id") or "").strip()
        side = norm_side(z.get("side"))
        if not zid or not side:
            log("skip zone missing id/side: " + str(z)[:120])
            continue
        created = parse_local(z.get("created"))
        expires = parse_local(z.get("expires"))
        if expires is None:
            base = created or now
            expires = base.replace(hour=23, minute=59, second=0, microsecond=0)
        lo = z.get("lo")
        hi = z.get("hi")
        level = z.get("level")
        try:
            lo = float(lo) if lo is not None else None
            hi = float(hi) if hi is not None else None
            level = float(level) if level is not None else None
        except (TypeError, ValueError):
            log("skip zone bad prices: " + zid)
            continue
        if side == "BREAK":
            if level is None:
                if lo is not None and hi is not None and abs(lo - hi) < 1e-9:
                    level = lo
                elif lo is not None:
                    level = lo
                elif hi is not None:
                    level = hi
            if level is None:
                log("skip BREAK without level: " + zid)
                continue
            bdir = str(z.get("break_dir") or "below").strip().lower()
            if bdir in ("above", "up", "over", "trên", "tren"):
                bdir = "above"
            else:
                bdir = "below"
        else:
            bdir = None
            if lo is None or hi is None:
                log("skip range zone without lo/hi: " + zid)
                continue
            if lo > hi:
                lo, hi = hi, lo
        def fnum(k):
            v = z.get(k)
            try:
                return float(v) if v is not None and v != "" else None
            except (TypeError, ValueError):
                return None
        out.append({
            "id": zid,
            "side": side,
            "lo": lo,
            "hi": hi,
            "level": level,
            "break_dir": bdir,
            "sl": fnum("sl"),
            "tp1": fnum("tp1"),
            "tp2": fnum("tp2"),
            "note": (z.get("note") or "").strip(),
            "created": created,
            "expires": expires,
            "sig": (side, lo, hi, level, bdir),
        })
    return out

def active_zones(zones, now):
    a = []
    for z in zones:
        if z["expires"] is not None and now > z["expires"]:
            continue
        a.append(z)
    return a

def is_inside(z, price):
    if z["side"] == "BREAK":
        if z["break_dir"] == "above":
            return price > z["level"]
        return price < z["level"]
    return z["lo"] <= price <= z["hi"]

def dist_outside(z, price):
    if is_inside(z, price):
        return 0.0
    if z["side"] == "BREAK":
        if z["break_dir"] == "above":
            return z["level"] - price
        return price - z["level"]
    if price < z["lo"]:
        return z["lo"] - price
    return price - z["hi"]

def range_txt(z):
    if z["side"] == "BREAK":
        huong = "dưới" if z["break_dir"] == "below" else "trên"
        return f"{huong} {px(z['level'])}"
    return f"{px(z['lo'])}–{px(z['hi'])}"

def side_label(z):
    if z["side"] == "BÁN":
        return "🟥", "BÁN"
    if z["side"] == "MUA":
        return "🟩", "MUA"
    return "⚡", "PHÁ"

def build_msg_orig(z, price, ctx, b, bsrc, when):
    emo, lab = side_label(z)
    cfd = (price - b) if (b is not None and bsrc not in ("mặc định", "KHÔNG CÓ")) else None   # XSD-8
    L = [
        "📍 CHẠM VÙNG | chỉ để xem chart, không phải lệnh",
        f"{emo} {lab}  {range_txt(z)}",
        (f"GC {px(price)} | CFD ≈ {px(cfd)}" if cfd is not None else f"GC {px(price)} | CFD KHÔNG CÓ"),
    ]
    sltp = []
    if z["sl"] is not None:
        sltp.append(f"SL {px(z['sl'])}")
    tps = [px(t) for t in (z["tp1"], z["tp2"]) if t is not None]
    if tps:
        sltp.append("TP " + " / ".join(tps))
    if sltp:
        L.append(" | ".join(sltp))
    if z["note"]:
        L.append(z["note"])
    ctx_bits = []
    if ctx.get("vwap") is not None:
        try:
            ctx_bits.append("VWAP " + px(float(ctx["vwap"])))
        except (TypeError, ValueError):
            pass
    if ctx.get("cvd") is not None:
        try:
            cvd = float(ctx["cvd"])
            ctx_bits.append("CVD %+d" % int(round(cvd)) if cvd != int(cvd) else "CVD %+d" % int(cvd))
        except (TypeError, ValueError):
            pass
    if ctx_bits:
        L.append(" | ".join(ctx_bits))
    L.append(f"{when:%H:%M:%S} UTC+7")
    return "\n".join(L)

def build_msg(z, price, ctx, b, bsrc, when):
    # 20/11/2026: mau tin co nguon + do manh + nhan nguoc xu huong (loi -> mau cu)
    try:
        import msgfmt
        t = msgfmt.zone_msg(z, price, ctx, b, bsrc, when)
        if t and len(t) > 20:
            return t
    except Exception as e:
        log("msgfmt.zone_msg failed: " + redact(e)[:150])
    return build_msg_orig(z, price, ctx, b, bsrc, when)

def zone_state_key(z):
    return z["id"]

def reset_zst(day):
    return {
        "in_zone": False,
        "armed": True,
        "last_alert": None,
        "left_at": None,
        "alerts_today": 0,
        "day": day,
        "sig": None,
        "seen": False,
    }

# ---------------- cycle ----------------
def cycle(st, zones_holder):
    now = now_local()
    day = now.strftime("%Y-%m-%d")
    # reload zones.json on change
    try:
        mtime = os.path.getmtime(ZONES) if os.path.exists(ZONES) else None
    except OSError:
        mtime = None
    if mtime != zones_holder.get("mtime"):
        raw = jload(ZONES, None)
        if raw is None and os.path.exists(ZONES):
            log("zones.json unreadable (keep previous)")
        else:
            zones_holder["zones"] = load_zones(raw or {})
            zones_holder["mtime"] = mtime
            n = len(zones_holder["zones"])
            log(f"loaded zones.json mtime={mtime} n={n}")

    zones = active_zones(zones_holder.get("zones") or [], now)
    q = get_price()
    price, age, src, ctx = q["price"], q["age"], q["src"], q["ctx"] or {}
    stale = price is None or age is None or age > STALE_SEC or age < -30
    status = {
        "updated_local": now.strftime("%Y-%m-%d %H:%M:%S"),
        "price": price,
        "src": src,
        "age_sec": None if age is None else round(age, 1),
        "tick_local": q.get("tick_local"),
        "n_zones": len(zones),
        "stale": stale,
        "last_alert": st.get("last_alert_id"),
        "version": VER,
    }
    if stale:
        status["skip"] = "stale" if price is not None else "no_price"
        jsave(STATUS, status)
        # log at most once a minute
        last = st.get("last_stale_log") or 0
        if time.time() - last >= 60:
            log(f"stale/no price src={src} price={price} age={age}")
            st["last_stale_log"] = time.time()
        return

    zs = st.setdefault("zones", {})
    alerts = []
    for z in zones:
        zid = zone_state_key(z)
        zs.setdefault(zid, reset_zst(day))
        s = zs[zid]
        if s.get("day") != day:
            s["alerts_today"] = 0
            s["day"] = day
        if s.get("sig") != list(z["sig"]) and s.get("sig") is not None:
            # levels changed for this id → treat as new zone
            s = zs[zid] = reset_zst(day)
        s["sig"] = list(z["sig"])

        inside = is_inside(z, price)
        first = not s.get("seen")
        s["seen"] = True
        if inside:
            if first:
                # already in zone at first observation: do not fire
                s["in_zone"] = True
                s["armed"] = False
                s["left_at"] = None
                log(f"{zid} already inside at start, no alert, disarm")
            elif (not s.get("in_zone")) and s.get("armed") and s.get("alerts_today", 0) < MAX_ALERTS_DAY:
                msg = build_msg(z, price, ctx, *basis(), now)
                ok, info = send(msg)
                s["in_zone"] = True
                s["armed"] = False
                s["left_at"] = None
                s["last_alert"] = now.strftime("%Y-%m-%d %H:%M:%S")
                s["alerts_today"] = int(s.get("alerts_today") or 0) + 1
                st["last_alert_id"] = zid
                st["last_alert_time"] = s["last_alert"]
                tag = "SENT" if ok else "FAIL"
                log(f"{tag} {zid} {z['side']} {range_txt(z)} px={px(price)} src={src} info={info} n_today={s['alerts_today']}")
                alerts.append((zid, ok))
            else:
                s["in_zone"] = True
                s["left_at"] = None
        else:
            s["in_zone"] = False
            dist = dist_outside(z, price)
            if dist >= LEAVE_PTS:
                if not s.get("left_at"):
                    s["left_at"] = now.strftime("%Y-%m-%d %H:%M:%S")
                can_rearm = False
                if s.get("last_alert") is None:
                    can_rearm = True
                else:
                    left = parse_local(s.get("left_at"))
                    if left and (now - left).total_seconds() >= REARM_SEC:
                        can_rearm = True
                if can_rearm and not s.get("armed"):
                    s["armed"] = True
                    log(f"{zid} re-armed dist={dist:.1f}")
            else:
                s["left_at"] = None

    # drop state for ids no longer present (keep today counts if re-added same day? drop is fine)
    live_ids = {zone_state_key(z) for z in zones}
    for k in list(zs):
        if k not in live_ids:
            # keep until day rolls in case file is mid-edit; expire after 2 days
            pass

    status["last_alert"] = st.get("last_alert_id")
    status["alerts_this_cycle"] = [a[0] for a in alerts]
    jsave(STATUS, status)
    jsave(STATE, st)

def nearest_info(zones, price):
    if price is None or not zones:
        return None
    best = None
    for z in zones:
        if is_inside(z, price):
            d = 0.0
        else:
            d = dist_outside(z, price)
        row = (d, z)
        if best is None or d < best[0]:
            best = row
    return best

def test_message():
    return "📍 CHẠM VÙNG | TEST – cảnh báo chạm vùng đã bật"

def main():
    set_below_normal()
    if "--test" in sys.argv:
        ok, info = send(test_message())
        print("TEST_OK=%s %s" % (ok, info if ok else redact(info)))
        log("TEST message ok=%s info=%s" % (ok, info if ok else redact(info)))
        return 0 if ok else 1
    if "--once" in sys.argv or "--print-status" in sys.argv:
        # utility path without lock for --print-status
        pass

    if "--print-status" in sys.argv:
        q = get_price()
        raw = jload(ZONES, {}) or {}
        zones = active_zones(load_zones(raw), now_local())
        print("price", q["price"], "age", q["age"], "src", q["src"], "n_zones", len(zones))
        nxt = nearest_info(zones, q["price"])
        if nxt:
            print("nearest", nxt[1]["id"], nxt[1]["side"], range_txt(nxt[1]), "dist", round(nxt[0], 2), "inside", is_inside(nxt[1], q["price"]))
        return 0

    lockf = open(LOCKP, "w")
    try:
        msvcrt.locking(lockf.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        log("another instance running; exit")
        return 0
    with open(PIDP, "w") as f:
        f.write(str(os.getpid()))
    log(f"zonewatch {VER} started pid={os.getpid()}")
    st = jload(STATE, {}) or {}
    zones_holder = {"mtime": None, "zones": []}
    once = "--once" in sys.argv
    while True:
        t0 = time.time()
        try:
            cycle(st, zones_holder)
        except Exception:
            log(traceback.format_exc())
        if once:
            break
        time.sleep(max(1, POLL - (time.time() - t0)))

if __name__ == "__main__":
    try:
        sys.exit(main() or 0)
    except Exception:
        log(traceback.format_exc())
        raise
