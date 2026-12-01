# XAU Scalp Engine v1 - reads Sierra Chart intraday file (GCZ6.COMEX.scid, read-only),
# computes order-flow levels/signals, writes C:\GrokWork\engine_state.json every N seconds.
# Read-only on Sierra data. Never places orders. No network.
import os, sys, json, time, struct, csv, math, traceback, datetime as dt
from collections import deque
from zoneinfo import ZoneInfo

VERSION = "1.4.1"
BASE = r"C:\GrokWork"
ENG = os.path.join(BASE, "engine")
CFG_PATH = os.path.join(ENG, "engine_config.json")
DEFAULT_CFG = {
    "scid": r"C:\GrokWork\feeds\GCG7.COMEX.scid",
    "symbol": "GCZ6.COMEX",
    "price_divisor": 10.0,      # scid stores price*10
    "tick": 0.1,
    "bar_minutes": 5,
    "days_back": 6,
    "interval_sec": 5,
    "imb_ratio": 3.0,           # diagonal imbalance 300%
    "imb_min_vol": 10,          # dominant side min volume per level
    "stack_levels": 3,
    "big_trade_min": 20,        # contracts in one aggressive order (same ms, same side)
    "abs_vol_mult": 1.8,        # absorption: bar vol >= mult * avg(20)
    "abs_delta_frac": 0.15,
    "level_ticks": 15,          # 1.5$ proximity to a level
    "wall_ticks": 30,           # 3.0$ proximity to an OTL wall
    "sig_window_min": 15,
    "ib_london": ["14:00", "15:00"],   # UTC+7
    "ib_ny": ["20:30", "21:30"],       # UTC+7
    "london_start": "14:00",
    "ny_start": "20:30",
    "walls_file": r"C:\GrokWork\walls.txt",
    "state_file": r"C:\GrokWork\engine_state.json",
    "signals_csv": r"C:\GrokWork\engine_signals.csv",
    "levels_file": r"C:\GrokWork\engine_levels.txt",
    "alerts_csv": r"C:\GrokWork\engine_alerts.csv",
    "alert_min_score": 4,
    "alert_zone_ticks": 30,     # zone bucket 3$
    "alert_cooldown_min": 20,
    # v1.1 additions
    "ib_london_tz": ["Europe/London", "08:00", "09:00"],      # DST-aware London IB (local exchange time)
    "ib_ny_tz": ["America/New_York", "09:30", "10:30"],       # DST-aware NY IB (9:30 ET)
    "alert_window": ["14:00", "20:00"],                        # UTC+7; alerts outside are logged with in_window=0
    "sl_buffer_pts": 1.0, "sl_min_pts": 3.0, "sl_max_pts": 10.0, "tp_r": 2.0,
    "c_enabled": True, "c_ib_break_min": 60,
    "tick_data_from": "2026-11-16 13:35:48",                  # UTC+7; before this the scid holds 1-second records
    "walls_history_dir": r"C:\GrokWork\walls_history",
    "cfd_basis_default": 2.0,
    # v1.2 post-alert trade monitor
    "mon_enabled": True, "trades_file": r"C:\GrokWork\engine_trades.json",
    "trade_events_csv": r"C:\GrokWork\engine_trade_events.csv",
    "mon_time_stop_min": 30, "mon_max_min": 180, "mon_rate_min": 5, "mon_delta_frac": 0.15,
    "mon_backfill_hours": 3, "mon_push_max_age_sec": 600, "mon_cut_as_warning": True,
    # v1.3 add-on (Dồn lệnh): same-direction alert near an open tracked trade is pushed only with new evidence
    "add_enabled": True, "add_zone_ticks": 60, "add_max_per_parent": 2, "add_gap_min": 2,
}
LOCAL_OFF = dt.timedelta(hours=7)
EPOCH = dt.datetime(1899, 12, 30)
CHI = ZoneInfo("America/Chicago")
REC = struct.Struct("<qffffIIII")

def log(msg):
    try:
        p = os.path.join(ENG, "engine.log")
        if os.path.exists(p) and os.path.getsize(p) > 2_000_000:
            os.replace(p, p + ".1")
        with open(p, "a", encoding="utf-8") as f:
            f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n")
    except Exception:
        pass

def load_cfg():
    cfg = dict(DEFAULT_CFG)
    if os.path.exists(CFG_PATH):
        try:
            with open(CFG_PATH, encoding="utf-8") as f:
                cfg.update(json.load(f))
        except Exception as e:
            log(f"cfg error {e}")
    else:
        with open(CFG_PATH, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_CFG, f, indent=2)
    return cfg

def us_to_utc(us):
    return EPOCH + dt.timedelta(microseconds=int(us))

def us_to_local(us):
    return us_to_utc(us) + LOCAL_OFF

def fmt_local(us):
    return us_to_local(us).strftime("%Y-%m-%d %H:%M:%S")

def hm(s):
    h, m = s.split(":"); return int(h) * 60 + int(m)

_tdcache = {}
def trading_day(us):
    """CME trading day: starts 17:00 America/Chicago."""
    hk = us // 3_600_000_000
    v = _tdcache.get(hk)
    if v is None:
        c = us_to_utc(hk * 3_600_000_000).replace(tzinfo=dt.timezone.utc).astimezone(CHI)
        d = c.date() + dt.timedelta(days=1) if c.hour >= 17 else c.date()
        if d.weekday() == 5: d += dt.timedelta(days=2)
        elif d.weekday() == 6: d += dt.timedelta(days=1)
        v = d.isoformat(); _tdcache[hk] = v
    return v

def value_area(vp, pct=0.70):
    """vp: dict tick -> total volume. returns poc, vah, val (ticks)."""
    if not vp: return None, None, None
    total = sum(vp.values())
    poc = max(vp.items(), key=lambda kv: (kv[1], -kv[0]))[0]
    lo = hi = poc; acc = vp[poc]
    keys = sorted(vp); kmin, kmax = keys[0], keys[-1]
    while acc < total * pct and (lo > kmin or hi < kmax):
        up = vp.get(hi + 1, 0) + vp.get(hi + 2, 0) if hi < kmax else -1
        dn = vp.get(lo - 1, 0) + vp.get(lo - 2, 0) if lo > kmin else -1
        if up >= dn:
            acc += vp.get(hi + 1, 0) + vp.get(hi + 2, 0); hi = min(hi + 2, kmax)
        else:
            acc += vp.get(lo - 1, 0) + vp.get(lo - 2, 0); lo = max(lo - 2, kmin)
    return poc, hi, lo

class Day:
    def __init__(self, td):
        self.td = td; self.vp = {}; self.vol = 0; self.pv = 0.0; self.pv2 = 0.0
        self.hi = None; self.lo = None; self.open = None; self.close = None
        self.cvd = 0; self.first_us = None; self.last_us = None
        self.ib = {"london": [None, None], "ny": [None, None]}
        self.cvd_at_hi = None; self.cvd_at_lo = None; self.nbars = 0
        self.ib_break = set()

class Bar:
    def __init__(self, t0, day):
        self.t0 = t0; self.o = self.h = self.l = self.c = None
        self.vol = 0; self.bv = 0; self.av = 0; self.fp = {}
        self.day_hi0 = day.hi; self.day_lo0 = day.lo; self.td = day.td; self.cvd_end = 0
        self.lt = None

class Engine:
    def __init__(self, cfg):
        self.cfg = cfg
        self._ibw_cache = {}
        self.tick_from_us = int((dt.datetime.fromisoformat(cfg["tick_data_from"]) - LOCAL_OFF - EPOCH).total_seconds() * 1e6)
        self.div = cfg["price_divisor"]; self.tick = cfg["tick"]
        self.scale = 1.0 / (self.div * self.tick)  # raw -> ticks
        self.reset()
        self.walls = []; self.walls_mtime = None; self.walls_header = ""
        self.csv_keys = set(); self.load_csv_keys()
        self.load_trades()

    def reset(self):
        self.pos = None; self.days = {}; self.bar = None
        self.bar_vols = deque(maxlen=20); self.bars = deque(maxlen=12)
        self.signals = deque(maxlen=400)
        self.bt_key = None; self.bt_side = None; self.bt_vol = 0; self.bt_pv = 0.0; self.bt_us = 0
        self.last_us = None; self.last_tick = None; self.last_setup = {}
        self.unfinished = []  # [kind, tick, td, us]
        self.alerts = deque(maxlen=20); self.alert_last = {}
        self.pending_csv = []
        self.ib_break_us = {"long": 0, "short": 0}; self.c_last = {}; self.last_conf = {"long": 0, "short": 0}
        self._fin_bar = None; self.gc1m = {}; self.mhl = {}

    def ib_win(self, name, us):
        """IB window (start_min, end_min) in UTC+7 minutes for the local date of us, DST-aware."""
        loc = us_to_local(us); key = (name, loc.year, loc.month, loc.day)
        c = self._ibw_cache.get(key)
        if c is None:
            tzname, a, z = self.cfg["ib_" + name + "_tz"]; tz = ZoneInfo(tzname)
            def conv(s_):
                h, m = map(int, s_.split(":"))
                t = dt.datetime(loc.year, loc.month, loc.day, h, m, tzinfo=tz).astimezone(dt.timezone(LOCAL_OFF))
                return t.hour * 60 + t.minute
            c = self._ibw_cache[key] = (conv(a), conv(z))
            if len(self._ibw_cache) > 200: self._ibw_cache = {key: c}
        return c

    def ib_win_str(self, name):
        a, z = self.ib_win(name, self.last_us)
        return [f"{a // 60:02d}:{a % 60:02d}", f"{z // 60:02d}:{z % 60:02d}"]

    def p(self, t):  # ticks -> price
        return round(t * self.tick, 2) if t is not None else None

    # ---------- csv ----------
    def load_csv_keys(self):
        f = self.cfg["signals_csv"]
        if os.path.exists(f):
            with open(f, newline="", encoding="utf-8") as fh:
                for r in csv.DictReader(fh):
                    self.csv_keys.add((r.get("time_local"), r.get("type"), r.get("price")))

    def flush_csv(self):
        if not self.pending_csv: return
        f = self.cfg["signals_csv"]; new = not os.path.exists(f)
        try:
            with open(f, "a", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                if new: w.writerow(["time_local", "trading_day", "type", "direction", "price", "strength", "detail"])
                for s in self.pending_csv:
                    w.writerow([s["time"], s["td"], s["type"], s["dir"], f'{s["price"]:.1f}', s["strength"], s["detail"]])
            self.pending_csv = []
        except PermissionError:
            pass

    def add_signal(self, us, typ, direction, tick_price, strength, detail, td):
        s = {"time": fmt_local(us), "us": us, "td": td, "type": typ, "dir": direction,
             "price": round(tick_price * self.tick, 2), "strength": strength, "detail": detail}
        self.signals.append(s)
        key = (s["time"], typ, f'{s["price"]:.1f}')
        if key not in self.csv_keys:
            self.csv_keys.add(key); self.pending_csv.append(s)
        if typ not in ("SETUP_LONG", "SETUP_SHORT", "IB_BREAK_UP", "IB_BREAK_DOWN"):
            self.check_setup(s)
        if typ.startswith("IB_BREAK"):
            self.ib_break_us[direction] = us
        if self.open_tr and direction in ("long", "short") and typ.startswith(("STACKED_IMB", "BIG_TRADE")):
            try:
                self.mon_signal(s)
            except Exception:
                log(traceback.format_exc())
        if typ.startswith("STACKED_IMB") and self.cfg.get("c_enabled", True):
            try:
                self.check_c(s)
            except Exception:
                log(traceback.format_exc())

    # ---------- data ----------
    def read_new(self):
        path = self.cfg["scid"]
        size = os.path.getsize(path); n = (size - 56) // 40
        with open(path, "rb") as f:
            if self.pos is None or n < self.pos:
                self.reset()
                self.pos = self.find_start(f, n)
                log(f"start at record {self.pos} of {n}")
            if n <= self.pos: return 0
            cnt = 0
            while self.pos < n:
                k = min(n - self.pos, 200_000)
                f.seek(56 + self.pos * 40); buf = f.read(k * 40)
                k = len(buf) // 40
                for r in REC.iter_unpack(buf[:k * 40]):
                    self.on_rec(r)
                self.pos += k; cnt += k
                if k == 0: break
            return cnt

    def find_start(self, f, n):
        now_us = int((dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) - EPOCH).total_seconds() * 1e6)
        target = now_us - int((self.cfg["days_back"] + 1) * 86400e6)
        lo, hi = 0, n - 1
        while lo < hi:
            mid = (lo + hi) // 2
            f.seek(56 + mid * 40); t = struct.unpack("<q", f.read(8))[0]
            if t < target: lo = mid + 1
            else: hi = mid
        return lo

    def on_rec(self, r):
        us, o, h, l, c, nt, v, bv, av = r
        if c <= 0 or v == 0: return
        t = int(round(c * self.scale))
        td = trading_day(us)
        day = self.days.get(td)
        if day is None:
            day = self.days[td] = Day(td)
            keep = sorted(self.days)[-(self.cfg["days_back"] + 1):]
            for k in list(self.days):
                if k not in keep: del self.days[k]
            self.bar_vols.clear()
        # big trades (group same ms + side)
        side = "B" if av > 0 and bv == 0 else ("S" if bv > 0 and av == 0 else None)
        if us < self.tick_from_us: side = None  # 1-second aggregated history: never infer large trades
        key = us // 1000
        if key != self.bt_key or side != self.bt_side:
            self.flush_bt()
            self.bt_key = key; self.bt_side = side; self.bt_vol = 0; self.bt_pv = 0.0; self.bt_us = us; self.bt_td = td
        self.bt_vol += v; self.bt_pv += v * t
        # bar
        bus = int(self.cfg["bar_minutes"] * 60e6)
        b0 = us - us % bus
        if self.bar is None or b0 != self.bar.t0 or self.bar.td != td:
            if self.bar is not None: self.finish_bar(self.bar)
            self.bar = Bar(b0, day)
        b = self.bar
        if b.o is None: b.o = t; b.h = t; b.l = t
        b.h = max(b.h, t); b.l = min(b.l, t); b.c = t; b.lt = us
        b.vol += v; b.bv += bv; b.av += av
        cell = b.fp.get(t)
        if cell is None: cell = b.fp[t] = [0, 0]
        cell[0] += bv; cell[1] += av
        self.gc1m[us // 60_000_000] = t
        mk = us // 60_000_000; x = self.mhl.get(mk)
        if x is None:
            self.mhl[mk] = [t, t]
            if len(self.mhl) > 90:
                for k in sorted(self.mhl)[:-60]: del self.mhl[k]
        else:
            if t > x[0]: x[0] = t
            if t < x[1]: x[1] = t
        # day
        day.vp[t] = day.vp.get(t, 0) + v
        day.vol += v; day.pv += v * t; day.pv2 += v * t * t
        if day.open is None: day.open = t; day.first_us = us
        day.close = t; day.last_us = us
        day.hi = t if day.hi is None else max(day.hi, t)
        day.lo = t if day.lo is None else min(day.lo, t)
        day.cvd += av - bv
        loc = us_to_local(us); mins = loc.hour * 60 + loc.minute
        for name in ("london", "ny"):
            a, z = self.ib_win(name, us)
            if a <= mins < z:
                ib = day.ib[name]
                ib[0] = t if ib[0] is None else max(ib[0], t)
                ib[1] = t if ib[1] is None else min(ib[1], t)
        # unfinished auctions revisited
        if self.unfinished:
            self.unfinished = [u for u in self.unfinished if not ((u[0] == "H" and t > u[1]) or (u[0] == "L" and t < u[1]))]
        if self.open_tr: self.mon_tick(us, t)
        self.last_us = us; self.last_tick = t

    def flush_bt(self):
        if self.bt_side and self.bt_vol >= self.cfg["big_trade_min"]:
            px = self.bt_pv / self.bt_vol
            self.add_signal(self.bt_us, "BIG_TRADE_" + ("BUY" if self.bt_side == "B" else "SELL"),
                            "long" if self.bt_side == "B" else "short", round(px),
                            "strong" if self.bt_vol >= 2 * self.cfg["big_trade_min"] else "medium",
                            f"{self.bt_vol} lots aggressive {'buy' if self.bt_side == 'B' else 'sell'}", self.bt_td)
        self.bt_side = None; self.bt_vol = 0

    def finish_bar(self, b):
        cfg = self.cfg; day = self.days.get(b.td); self._fin_bar = b
        if day is None or b.o is None: return
        delta = b.av - b.bv; b.cvd_end = day.cvd; day.nbars += 1
        us = b.lt
        avgv = (sum(self.bar_vols) / len(self.bar_vols)) if self.bar_vols else None
        # stacked imbalance
        R, MV, NS = cfg["imb_ratio"], cfg["imb_min_vol"], cfg["stack_levels"]
        buy_run = []; sell_run = []; buys = []; sells = []
        for p in range(b.l, b.h + 1):
            a = b.fp.get(p, [0, 0])[1]; bd = b.fp.get(p - 1, [0, 0])[0]
            if a >= MV and a >= R * bd: buy_run.append(p)
            else:
                if len(buy_run) >= NS: buys.append(buy_run)
                buy_run = []
            bdp = b.fp.get(p, [0, 0])[0]; aup = b.fp.get(p + 1, [0, 0])[1]
            if bdp >= MV and bdp >= R * aup: sell_run.append(p)
            else:
                if len(sell_run) >= NS: sells.append(sell_run)
                sell_run = []
        if len(buy_run) >= NS: buys.append(buy_run)
        if len(sell_run) >= NS: sells.append(sell_run)
        for run in buys:
            self.add_signal(us, "STACKED_IMB_BUY", "long", run[0], "strong" if len(run) >= NS + 2 else "medium",
                            f"{len(run)} levels {self.p(run[0])}-{self.p(run[-1])}", b.td)
        for run in sells:
            self.add_signal(us, "STACKED_IMB_SELL", "short", run[-1], "strong" if len(run) >= NS + 2 else "medium",
                            f"{len(run)} levels {self.p(run[0])}-{self.p(run[-1])}", b.td)
        enough = day.nbars > 3
        # new session high/low: divergence + unfinished auction
        if enough and b.day_hi0 is not None and b.h > b.day_hi0 and b.h >= day.hi:
            cvd_div = day.cvd_at_hi is not None and b.cvd_end < day.cvd_at_hi
            if delta < 0 or cvd_div:
                self.add_signal(us, "DELTA_DIV_BEAR", "short", b.h, "strong" if (delta < 0 and cvd_div) else "medium",
                                f"new session high, bar delta {delta}, cvd {b.cvd_end} vs {day.cvd_at_hi}", b.td)
            hc = b.fp.get(b.h, [0, 0])
            if hc[0] > 0 and hc[1] > 0:
                self.add_signal(us, "UNFINISHED_HIGH", "magnet_up", b.h, "weak", f"bid {hc[0]} x ask {hc[1]} at session high", b.td)
                self.unfinished.append(["H", b.h, b.td, us])
        if b.day_hi0 is None or b.h >= day.hi: day.cvd_at_hi = b.cvd_end
        if enough and b.day_lo0 is not None and b.l < b.day_lo0 and b.l <= day.lo:
            cvd_div = day.cvd_at_lo is not None and b.cvd_end > day.cvd_at_lo
            if delta > 0 or cvd_div:
                self.add_signal(us, "DELTA_DIV_BULL", "long", b.l, "strong" if (delta > 0 and cvd_div) else "medium",
                                f"new session low, bar delta {delta}, cvd {b.cvd_end} vs {day.cvd_at_lo}", b.td)
            lc = b.fp.get(b.l, [0, 0])
            if lc[0] > 0 and lc[1] > 0:
                self.add_signal(us, "UNFINISHED_LOW", "magnet_down", b.l, "weak", f"bid {lc[0]} x ask {lc[1]} at session low", b.td)
                self.unfinished.append(["L", b.l, b.td, us])
        if b.day_lo0 is None or b.l <= day.lo: day.cvd_at_lo = b.cvd_end
        # absorption: heavy volume, aggressive side pushed, close rejected
        rng = b.h - b.l
        if avgv and b.vol >= cfg["abs_vol_mult"] * avgv and rng >= 3:
            pos = (b.c - b.l) / rng
            if delta >= cfg["abs_delta_frac"] * b.vol and pos <= 0.4:
                self.add_signal(us, "ABSORPTION_SELL", "short", b.h, "medium",
                                f"vol {b.vol} ({b.vol/avgv:.1f}x avg), delta +{delta} but close low in bar", b.td)
            elif -delta >= cfg["abs_delta_frac"] * b.vol and pos >= 0.6:
                self.add_signal(us, "ABSORPTION_BUY", "long", b.l, "medium",
                                f"vol {b.vol} ({b.vol/avgv:.1f}x avg), delta {delta} but close high in bar", b.td)
        # IB breakout (bar close beyond completed IB)
        loc = us_to_local(b.t0); mins = loc.hour * 60 + loc.minute
        for name in ("london", "ny"):
            a, z = self.ib_win(name, b.t0); ib = day.ib[name]
            if ib[0] is None or not (z <= mins < z + 240): continue
            if b.c > ib[0] and (name, "up") not in day.ib_break:
                day.ib_break.add((name, "up"))
                self.add_signal(us, "IB_BREAK_UP", "long", b.c, "medium", f"{name} IB high {self.p(ib[0])} broken, delta {delta}", b.td)
            if b.c < ib[1] and (name, "dn") not in day.ib_break:
                day.ib_break.add((name, "dn"))
                self.add_signal(us, "IB_BREAK_DOWN", "short", b.c, "medium", f"{name} IB low {self.p(ib[1])} broken, delta {delta}", b.td)
        if self.open_tr: self.mon_bar(b, delta)
        self.bar_vols.append(b.vol)
        self.bars.append({"t": fmt_local(b.t0), "o": self.p(b.o), "h": self.p(b.h), "l": self.p(b.l), "c": self.p(b.c),
                          "vol": b.vol, "delta": delta, "cvd": b.cvd_end})

    # ---------- levels ----------
    def load_walls(self):
        f = self.cfg["walls_file"]
        try:
            m = os.path.getmtime(f)
        except OSError:
            self.walls = []; return
        if m == self.walls_mtime: return
        try:
            hd = self.cfg.get("walls_history_dir")
            if hd:
                os.makedirs(hd, exist_ok=True)
                snap = os.path.join(hd, "walls_" + dt.datetime.fromtimestamp(m).strftime("%Y%m%d_%H%M") + ".txt")
                if not os.path.exists(snap):
                    import shutil; shutil.copy2(f, snap)
        except Exception as e:
            log(f"walls snapshot error {e}")
        walls = []; hdr = ""
        with open(f, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line: continue
                if line.startswith("#"):
                    hdr = hdr or line.lstrip("# "); continue
                parts = [x.strip() for x in line.split(",")]
                try:
                    walls.append({"type": parts[0].upper(), "price": float(parts[1]),
                                  "strength": parts[2] if len(parts) > 2 else "", "label": ",".join(parts[3:])})
                except Exception:
                    pass
        self.walls = walls; self.walls_mtime = m; self.walls_header = hdr

    def day_stats(self, day):
        poc, vah, val = value_area(day.vp)
        vw = sd = None
        if day.vol:
            vw = day.pv / day.vol
            sd = math.sqrt(max(day.pv2 / day.vol - vw * vw, 0))
        return {"poc": poc, "vah": vah, "val": val, "vwap": vw, "sd": sd}

    def key_levels(self):
        ck = (self.bar.t0 if self.bar else None, self.walls_mtime, len(self.days))
        if getattr(self, "_lv_key", None) == ck: return self._lv_val
        self._lv_val = self._key_levels(); self._lv_key = ck
        return self._lv_val

    def _key_levels(self):
        lv = []
        tds = sorted(self.days)
        if not tds: return lv, {}
        today = self.days[tds[-1]]; st = self.day_stats(today); out = {"today": st}
        def add(name, tick, w=1):
            if tick is not None: lv.append({"name": name, "tick": tick, "price": self.p(tick), "w": w})
        add("POC", st["poc"]); add("VAH", st["vah"]); add("VAL", st["val"])
        if st["vwap"] is not None:
            add("VWAP", round(st["vwap"]))
            for k in (1, 2):
                add(f"VWAP+{k}SD", round(st["vwap"] + k * st["sd"])); add(f"VWAP-{k}SD", round(st["vwap"] - k * st["sd"]))
        add("SESSION_HIGH", today.hi); add("SESSION_LOW", today.lo)
        for name in ("london", "ny"):
            ib = today.ib[name]; z = self.ib_win(name, self.last_us)[1]
            loc = us_to_local(self.last_us); mins = loc.hour * 60 + loc.minute
            if ib[0] is not None and (mins >= z or mins < 6 * 60):
                add(f"IB_{name.upper()}_H", ib[0]); add(f"IB_{name.upper()}_L", ib[1])
        if len(tds) >= 2:
            pd_ = self.days[tds[-2]]; ps = self.day_stats(pd_); out["prior"] = (pd_, ps)
            add("PD_POC", ps["poc"], 2); add("PD_VAH", ps["vah"]); add("PD_VAL", ps["val"])
            add("PD_HIGH", pd_.hi); add("PD_LOW", pd_.lo)
        naked = []
        for i, td in enumerate(tds[:-1]):
            poc = value_area(self.days[td].vp)[0]
            if poc is None: continue
            if not any(poc in self.days[t2].vp for t2 in tds[i + 1:]):
                naked.append((td, poc)); add(f"nPOC_{td}", poc, 2)
        out["naked"] = naked
        for w in self.walls:
            t = round(w["price"] / self.tick)
            add(f"OTL_{w['type']}", t, 2 if w["strength"].lower() == "strong" else 1)
        return lv, out

    def check_setup(self, s):
        """Reversal/confirmation signal printed at a key level => SETUP."""
        if s["dir"] not in ("long", "short"): return
        if s["type"].startswith("BIG_TRADE") and s["strength"] != "strong": return
        lv, _ = self.key_levels() if self.days else ([], {})
        tick_px = round(s["price"] / self.tick); lt = self.cfg["level_ticks"]
        near = [l for l in lv if abs(l["tick"] - tick_px) <= lt and not l["name"].startswith("SESSION_")]
        if not near: return
        last = self.last_setup.get(s["dir"])
        if last and s["us"] - last < 10 * 60e6: return
        self.last_setup[s["dir"]] = s["us"]
        names = ",".join(sorted({l["name"] for l in near}))
        typ = "SETUP_LONG" if s["dir"] == "long" else "SETUP_SHORT"
        self.add_signal(s["us"], typ, s["dir"], tick_px, "strong" if sum(l["w"] for l in near) >= 3 else "medium",
                        f"{s['type']} at {names}", s["td"])

    # ---------- output ----------
    def state(self):
        cfg = self.cfg; now = dt.datetime.now()
        tds = sorted(self.days)
        if not tds or self.last_us is None:
            return {"updated_local": now.strftime("%Y-%m-%d %H:%M:%S"), "status": "NO_DATA"}
        lv, ex = self._key_levels(); today = self.days[tds[-1]]; st = ex["today"]
        P = self.last_tick; loc = us_to_local(self.last_us); mins = loc.hour * 60 + loc.minute
        age = (now - loc).total_seconds()
        nys = self.ib_win("ny", self.last_us)[0] - 60; lds = self.ib_win("london", self.last_us)[0]
        sess = "NY" if (mins >= nys or mins < 6 * 60) else ("LONDON" if mins >= lds else "ASIA")
        above = sorted([l for l in lv if l["tick"] > P], key=lambda l: l["tick"])[:6]
        below = sorted([l for l in lv if l["tick"] <= P], key=lambda l: -l["tick"])[:6]
        fmtl = lambda l: {"name": l["name"], "price": l["price"], "dist": round((l["tick"] - P) * self.tick, 2)}
        # confluence
        lt = cfg["level_ticks"]; win = cfg["sig_window_min"] * 60e6
        near = [l for l in lv if abs(l["tick"] - P) <= lt and not l["name"].startswith("SESSION_")]
        wall_near = [w for w in self.walls if abs(round(w["price"] / self.tick) - P) <= cfg["wall_ticks"]]
        loc_pts = min(2, sum(l["w"] for l in near))
        recent = [s for s in self.signals if self.last_us - s["us"] <= win]
        res = {}
        for d in ("long", "short"):
            types = {s["type"] for s in recent if s["dir"] == d and abs(round(s["price"] / self.tick) - P) <= 2 * lt
                     and not s["type"].startswith("SETUP")}
            setup = any(s["type"] == ("SETUP_" + d.upper()) for s in recent)
            sc = min(5, loc_pts + min(3, len(types)) if loc_pts else 0)
            res[d] = {"score": sc, "signals": sorted(types), "setup_recent": setup}
        best = max(("long", "short"), key=lambda d: res[d]["score"])
        self.last_conf = {d: res[d]["score"] for d in res}
        bs = res[best]["score"]
        if loc_pts == 0: stt = "WAIT_NO_LEVEL"
        elif bs >= 4 and res[best]["setup_recent"]: stt = "CONFIRMED_" + best.upper()
        elif bs >= 3: stt = "WATCH_" + best.upper()
        else: stt = "AT_LEVEL_NO_CONFIRMATION"
        if res["long"]["score"] == res["short"]["score"] and bs >= 3: stt = "CONFLICT"
        alert = None
        if stt.startswith(("CONFIRMED_", "WATCH_")) and bs >= cfg["alert_min_score"] and age < 120:
            zk = (best, P // cfg["alert_zone_ticks"])
            anc = min([l["tick"] for l in near] + [P]) if best == "long" else max([l["tick"] for l in near] + [P])
            par = self.find_parent(best, P, self.last_us)
            if par is not None:
                alert = self.try_add(par, "E_SCORE4", best, P, anc, bs, stt, [l["name"] for l in near], res[best]["signals"], self.last_us)
                if alert: self.alert_last[zk] = self.last_us
            else:
                lastu = max([self.alert_last.get((best, zk[1] + i)) or 0 for i in (-1, 0, 1)]) or None
                if lastu is None or self.last_us - lastu >= cfg["alert_cooldown_min"] * 60e6:
                    self.alert_last[zk] = self.last_us
                    alert = self.emit_alert("E_SCORE4", best, P, anc, bs, stt, [l["name"] for l in near], res[best]["signals"], self.last_us)
        prior = None
        if "prior" in ex:
            pd_, ps = ex["prior"]
            prior = {"trading_day": pd_.td, "poc": self.p(ps["poc"]), "vah": self.p(ps["vah"]), "val": self.p(ps["val"]),
                     "high": self.p(pd_.hi), "low": self.p(pd_.lo), "close": self.p(pd_.close)}
        vw, sd = st["vwap"], st["sd"]
        r2 = lambda x: round(x * self.tick, 2) if x is not None else None
        return {
            "updated_local": now.strftime("%Y-%m-%d %H:%M:%S"), "tz": "UTC+7", "engine": VERSION,
            "alert_window": cfg["alert_window"], "gc_1m_close": self.gc1m_out(),
            "status": "LIVE" if age < 120 else "STALE_DATA", "symbol": cfg["symbol"], "price_units": "GC futures",
            "last_tick_local": fmt_local(self.last_us), "data_age_sec": round(age, 1),
            "last_price": self.p(P), "session": sess, "trading_day": today.td,
            "today": {"open": self.p(today.open), "high": self.p(today.hi), "low": self.p(today.lo), "volume": today.vol,
                      "cvd": today.cvd, "poc": self.p(st["poc"]), "vah": self.p(st["vah"]), "val": self.p(st["val"]),
                      "vwap": r2(vw), "vwap_sd": r2(sd),
                      "vwap_bands": {k: r2(vw + m * sd) for k, m in (("+1", 1), ("-1", -1), ("+2", 2), ("-2", -2))} if vw else None},
            "prior_day": prior,
            "naked_pocs": [{"trading_day": td, "price": self.p(t)} for td, t in ex.get("naked", [])],
            "ib": {n: {"window": self.ib_win_str(n), "high": self.p(today.ib[n][0]), "low": self.p(today.ib[n][1])} for n in ("london", "ny")},
            "unfinished_auctions": [{"side": u[0], "price": self.p(u[1]), "trading_day": u[2]} for u in self.unfinished[-8:]],
            "walls": {"source": self.walls_header, "near": [dict(w, dist=round(w["price"] - self.p(P), 2)) for w in wall_near],
                      "all": self.walls},
            "levels_above": [fmtl(l) for l in above], "levels_below": [fmtl(l) for l in below],
            "levels_at_price": [l["name"] for l in near],
            "last_bars_5m": list(self.bars)[-6:],
            "signals": [{k: s[k] for k in ("time", "type", "dir", "price", "strength", "detail")} for s in list(self.signals)[-20:]],
            "alerts": list(self.alerts)[-10:],
            "trades_open": [{k: tr[k] for k in ("id", "alert_type", "dir", "entry_local")} | {
                "entry": self.p(tr["entry_t"]), "sl": self.p(tr["sl_t"]), "tp": self.p(tr["tp_t"]),
                "pnl_pts": round(tr["sg"] * (P - tr["entry_t"]) * self.tick, 1),
                "pnl_R": round(tr["sg"] * (P - tr["entry_t"]) / max(tr["risk_t"], 1), 2),
                "mfe_pts": round(tr["mfe_t"] * self.tick, 1), "mae_pts": round(tr["mae_t"] * self.tick, 1), "parent": tr.get("parent")} for tr in self.open_tr],
            "last_alert_id": self.alerts[-1]["id"] if self.alerts else None,
            "confluence": {"state": stt, "long": res["long"], "short": res["short"], "location_points": loc_pts,
                           "rule": "score = level points (max 2) + distinct same-direction signals near price in last "
                                   f"{cfg['sig_window_min']}m (max 3); CONFIRMED needs score>=4 and a SETUP signal"},
        }

    def gc1m_out(self):
        ks = sorted(self.gc1m)
        for k in ks[:-30]: del self.gc1m[k]
        return {us_to_local(k * 60_000_000).strftime("%Y-%m-%d %H:%M"): self.p(self.gc1m[k]) for k in ks[-30:]}

    def check_c(self, s):
        """Set C: stacked imbalance in the direction of a recent IB break (price beyond IB) or of a bar crossing a prior-day level."""
        us = s["us"]; d = s["dir"]; day = self.days.get(s["td"]); b = self._fin_bar
        if day is None or self.last_tick is None: return
        if (dt.datetime.now() - us_to_local(us)).total_seconds() > 180: return  # live only, never during history load
        P = self.last_tick; why = None; ref = None
        if us - self.ib_break_us.get(d, 0) <= self.cfg["c_ib_break_min"] * 60e6:
            for nm in ("london", "ny"):
                ib = day.ib[nm]
                if ib[0] is not None and ((d == "long" and P > ib[0]) or (d == "short" and P < ib[1])):
                    why = f"IB_{nm.upper()}_{'H' if d == 'long' else 'L'}"; ref = ib[0] if d == "long" else ib[1]
        if why is None and b is not None and b.o is not None:
            for l in self.key_levels()[0]:
                if l["name"] in ("PD_HIGH", "PD_VAH", "PD_POC", "PD_VAL", "PD_LOW"):
                    if (d == "long" and b.l < l["tick"] <= b.c) or (d == "short" and b.h > l["tick"] >= b.c): why = l["name"]; ref = l["tick"]
        if why is None: return
        par = self.find_parent(d, P, us)
        if par is not None:
            if self.try_add(par, "C_BREAKOUT", d, P, round(s["price"] / self.tick), self.last_conf.get(d, 0), "C_BREAKOUT", [why],
                            [s["type"] + " " + s["detail"]], us, ref_tick=ref):
                self.c_last[(d, P // self.cfg["alert_zone_ticks"])] = us
            return
        zk = (d, P // self.cfg["alert_zone_ticks"]); lu = max([self.c_last.get((d, zk[1] + i)) or 0 for i in (-1, 0, 1)]) or None
        if lu is not None and us - lu < self.cfg["alert_cooldown_min"] * 60e6: return
        self.c_last[zk] = us
        self.emit_alert("C_BREAKOUT", d, P, round(s["price"] / self.tick), self.last_conf.get(d, 0), "C_BREAKOUT", [why],
                        [s["type"] + " " + s["detail"]], us, ref_tick=ref)

    def emit_alert(self, atype, d, P, struct_tick, score, state, levels, signals, us, ref_tick=None, parent=None, add_status="", add_reason=""):
        cfg = self.cfg; tk = self.tick; sg = 1 if d == "long" else -1
        buf = round(cfg["sl_buffer_pts"] / tk); mn = round(cfg["sl_min_pts"] / tk); mx = round(cfg["sl_max_pts"] / tk)
        risk = sg * (P - (struct_tick - sg * buf))
        risk = min(max(risk, mn), mx)
        # v1.4: structural SL beyond the N-minute swing extreme (+buffer), per alert type (sl_swing_min), cap sl_swing_max_pts
        swm = (cfg.get("sl_swing_min") or {}).get(atype)
        if swm:
            m0 = us // 60_000_000; xs = [self.mhl[k] for k in range(m0 - int(swm), m0 + 1) if k in self.mhl]
            if xs:
                ext = min(x[1] for x in xs) if sg == 1 else max(x[0] for x in xs)
                risk = min(max(sg * (P - ext) + buf, mn), round(cfg.get("sl_swing_max_pts", cfg["sl_max_pts"]) / tk))
        sl = P - sg * risk; tp = P + sg * round(cfg["tp_r"] * risk)
        loc = us_to_local(us); m = loc.hour * 60 + loc.minute; wa, wz = cfg["alert_window"]
        inw = 1 if hm(wa) <= m < hm(wz) else 0
        # 20/11/2026 push24h: score>=4 + direction matching a wall break -> pushed 24h (see push24h_gate.py; fail-closed)
        wb = False
        if add_status != "DUP" and cfg.get("push24h_enabled", True) and (score or 0) >= 4:
            try:
                import push24h_gate as _pg
                _m5c = self.bars[-1]["c"] if self.bars else None
                _ok, _why = _pg.decide_live(d, score, self.p(P), _m5c, loc, self.walls, self.walls_header, self.walls_mtime)
                log(f"push24h {atype} {d} {self.p(P)} score {score} in_window={inw} -> {'MATCH' if _ok else 'no'}: {_why}")
                if _ok:
                    wb = True; inw = 1; add_reason = (add_reason + "; " if add_reason else "") + _why
            except Exception:
                log("push24h gate error (fail-closed): " + traceback.format_exc())
        # v1.4 gates: logged-only (in_window=0) with the reason in add_reason; never pushed or tracked
        if inw == 1 and add_status != "DUP":
            gate = []
            if atype == "E_SCORE4" and not wb and (score or 0) < cfg.get("e_push_min_score", 0):
                gate.append(f"E điểm {score} < {cfg.get('e_push_min_score')}: chỉ ghi log")
            if cfg.get("vwap_filter") and self.days:
                dd = self.days[sorted(self.days)[-1]]
                if dd.vol and sg * (P - dd.pv / dd.vol) <= 0: gate.append("ngược VWAP ngày: chỉ ghi log")
            if gate:
                inw = 0; add_reason = (add_reason + "; " if add_reason else "") + "; ".join(gate)
        a = {"id": f"{loc:%Y%m%d%H%M%S}_{d}_{atype}", "time": fmt_local(us), "dir": d, "price": self.p(P), "score": score,
             "state": state, "levels": list(levels), "signals": list(signals), "alert_type": atype, "in_window": inw,
             "sl": self.p(sl), "tp": self.p(tp), "risk_pts": round(risk * tk, 2),
             "parent_id": parent or "", "add_status": add_status, "add_reason": add_reason}
        if add_status == "DUP":  # log only: audit row in alerts csv, never pushed, never tracked
            a["id"] += "_DUP"; self.write_alert(a, last=False); return None
        self.alerts.append(a); self.write_alert(a)
        if inw == 1 and cfg.get("mon_enabled", True):
            try:
                self.track_new(a["id"], atype, d, P, sl, tp, ref_tick if ref_tick is not None else struct_tick, us, a["time"], "|".join(levels),
                               signals=list(signals), score=score, parent=parent)
            except Exception:
                log(traceback.format_exc())
        return a

    # ---------- v1.3 add-on alerts (Dồn lệnh) ----------
    @staticmethod
    def _stypes(sigs):
        if isinstance(sigs, str): sigs = sigs.split("|")
        return {str(x).split()[0] for x in sigs if str(x).strip()}

    def find_parent(self, d, P, us):
        """Root of the most recent OPEN same-direction tracked trade whose zone (add_zone_ticks) or cooldown window covers this alert."""
        if not self.cfg.get("add_enabled", True) or not self.cfg.get("mon_enabled", True): return None
        best = None
        for tr in self.open_tr:
            if tr["dir"] != d: continue
            if abs(P - tr["entry_t"]) <= self.cfg["add_zone_ticks"] or 0 <= us - tr["entry_us"] < self.cfg["alert_cooldown_min"] * 60e6:
                if best is None or tr["entry_us"] > best["entry_us"]: best = tr
        if best is None: return None
        return self.trades.get(best.get("parent") or "", best)

    def chain(self, root):
        trs = [root] + [self.trades[c] for c in root.get("children", []) if c in self.trades]
        types = set(); sc = 0; has_c = False
        for t in trs:
            types |= self._stypes(t.get("signals", [])); sc = max(sc, int(t.get("score") or 0))
            has_c = has_c or t.get("alert_type") == "C_BREAKOUT"
        return trs, types, sc, has_c

    def try_add(self, root, atype, d, P, struct_tick, score, state, levels, signals, us, ref_tick=None):
        trs, types, sc, has_c = self.chain(root)
        new = sorted(self._stypes(signals) - types)
        why = []
        if atype == "C_BREAKOUT" and not has_c: why.append("breakout bộ C (" + ",".join(levels) + ")")
        if new: why.append("tín hiệu mới: " + ", ".join(new))
        if int(score or 0) > sc: why.append(f"điểm tăng {sc}→{score}")
        nk = len(root.get("children", [])); last = max(t["entry_us"] for t in trs)
        block = None
        if not why: block = "không có bằng chứng mới"
        elif nk >= self.cfg["add_max_per_parent"]: block = f"đã đủ {nk} lệnh dồn"
        elif us - last < self.cfg["add_gap_min"] * 60e6: block = "quá gần lệnh trước"
        if block:
            key = f"{atype}|{score}|{','.join(sorted(self._stypes(signals)))}|{block}"
            dk = root.setdefault("dup_keys", [])
            if key not in dk:
                dk.append(key); self._trades_dirty = True
                log(f"add-on vs {root['id']}: {atype} {d} {self.p(P)} score {score} -> log only ({block})")
                if block == "không có bằng chứng mới":
                    self.emit_alert(atype, d, P, struct_tick, score, state, levels, signals, us, ref_tick,
                                    parent=root["id"], add_status="DUP", add_reason=block)
            return None
        log(f"add-on vs {root['id']}: {atype} {d} {self.p(P)} score {score} -> PUSH ({'; '.join(why)})")
        return self.emit_alert(atype, d, P, struct_tick, score, state, levels, signals, us, ref_tick,
                               parent=root["id"], add_status="ADD", add_reason="; ".join(why))

    # ---------- post-alert trade monitor (v1.2) ----------
    TEV_HDR = ["event_id", "time_local", "trade_id", "alert_type", "direction", "entry", "sl", "tp", "event", "final",
               "price", "pnl_pts", "pnl_R", "mfe_pts", "mae_pts", "reason", "push"]
    PRIO = ["BE", "CUT", "WARN", "TIME", "HOLD"]

    def load_trades(self):
        self.trades = {}; self.open_tr = []; self._trades_dirty = False
        f = self.cfg.get("trades_file")
        if not self.cfg.get("mon_enabled", True) or not f: return
        try:
            if os.path.exists(f):
                with open(f, encoding="utf-8") as fh: d = json.load(fh)
                for tr in d.get("trades", []): self.trades[tr["id"]] = tr
        except Exception as e:
            log(f"trades load {e}")
        try:  # backfill pushed alerts of the last hours that are not tracked yet
            af = self.cfg["alerts_csv"]; now = dt.datetime.now(); tk = self.tick
            if os.path.exists(af):
                with open(af, newline="", encoding="utf-8") as fh:
                    for r in csv.DictReader(fh):
                        if r.get("in_window") != "1" or r["alert_id"] in self.trades or r.get("add_status") == "DUP": continue
                        t = dt.datetime.fromisoformat(r["time_local"])
                        if (now - t).total_seconds() > self.cfg["mon_backfill_hours"] * 3600: continue
                        us = int((t - LOCAL_OFF - EPOCH).total_seconds() * 1e6)
                        self.track_new(r["alert_id"], r.get("alert_type", ""), r["direction"], round(float(r["price"]) / tk),
                                       round(float(r["sl"]) / tk), round(float(r["tp"]) / tk), None, us, r["time_local"], r.get("levels", ""),
                                       signals=r.get("signals", ""), score=int(float(r.get("score") or 0)), parent=r.get("parent_id") or None)
                        log(f"monitor backfill {r['alert_id']}")
        except Exception:
            log(traceback.format_exc())
        self.open_tr = [tr for tr in self.trades.values() if tr["status"] == "OPEN"]

    def track_new(self, tid, atype, d, P, sl, tp, ref, us, tlocal, levels, signals=None, score=0, parent=None):
        if tid in self.trades: return
        if isinstance(signals, str): signals = [x for x in signals.split("|") if x]
        sg = 1 if d == "long" else -1
        if ref is None: ref = sl + sg * round(self.cfg["sl_buffer_pts"] / self.tick)
        tr = {"id": tid, "alert_type": atype, "dir": d, "sg": sg, "entry_t": P, "sl_t": sl, "tp_t": tp, "risk_t": abs(P - sl),
              "ref_t": ref, "entry_us": us, "entry_local": tlocal, "levels": levels, "status": "OPEN", "last_us": us, "last_t": P,
              "mfe_t": 0, "mae_t": 0, "keys": [], "big_against": [], "last_nf_us": 0, "pending": [], "events": [],
              "result": None, "closed_local": None,
              "signals": list(signals or []), "score": score, "parent": parent, "children": [], "dup_keys": []}
        if parent and parent in self.trades and tid not in self.trades[parent].setdefault("children", []):
            self.trades[parent]["children"].append(tid)
        self.trades[tid] = tr; self.open_tr.append(tr); self._trades_dirty = True

    def mon_tick(self, us, t):
        cfg = self.cfg
        for tr in list(self.open_tr):
            if us <= tr["last_us"]: continue
            tr["last_us"] = us; tr["last_t"] = t; sg = tr["sg"]; pnl = sg * (t - tr["entry_t"])
            if pnl > tr["mfe_t"]: tr["mfe_t"] = pnl
            if -pnl > tr["mae_t"]: tr["mae_t"] = -pnl
            if sg * (t - tr["sl_t"]) <= 0: self.mon_emit(tr, "SL", True, t, us, "Giá chạm SL, lệnh ảo kết thúc"); continue
            if sg * (t - tr["tp_t"]) >= 0: self.mon_emit(tr, "TP", True, t, us, "Giá chạm TP 2R, lệnh ảo kết thúc"); continue
            el = (us - tr["entry_us"]) / 60e6
            # v1.4.1: per-type monitor horizon (C_BREAKOUT held to SL/TP 2R up to 240'), per-type TIME advisory (0 = off)
            mx = (cfg.get("mon_max_min_by_type") or {}).get(tr.get("alert_type"), cfg["mon_max_min"])
            if el >= mx:
                self.mon_emit(tr, "END", True, t, us, f"Hết {mx} phút theo dõi, chưa chạm SL/TP"); continue
            if pnl >= tr["risk_t"]: self.mon_cand(tr, "BE", "be", "Đã đạt +1R. Có thể dời SL về hòa vốn, nhưng backtest cho thấy giữ SL gốc có kỳ vọng tốt hơn", us)
            ts = (cfg.get("mon_time_stop_min_by_type") or {}).get(tr.get("alert_type"), cfg["mon_time_stop_min"])
            if ts and el >= ts and tr["mfe_t"] < 0.5 * tr["risk_t"]:
                self.mon_cand(tr, "TIME", "time", f"Sau {ts} phút chưa đạt +0,5R: cân nhắc thoát", us)
            if tr["pending"]: self.mon_flush(tr, us)

    def mon_bar(self, b, delta):
        for tr in list(self.open_tr):
            if b.lt <= tr["entry_us"] or b.lt < tr["last_us"] - 60e6: continue
            sg = tr["sg"]
            if b.vol > 0 and -sg * delta >= self.cfg["mon_delta_frac"] * b.vol:
                self.mon_cand(tr, "CUT", "delta", f"Delta nến M5 ngược chiều ({delta:+d}/{b.vol} hợp đồng), CVD đảo hướng", b.lt)
            if (sg == -1 and b.c > tr["ref_t"]) or (sg == 1 and b.c < tr["ref_t"]):
                self.mon_cand(tr, "CUT", "reclaim", f"Nến M5 đóng quay lại {'trên' if sg == -1 else 'dưới'} mốc {self.p(tr['ref_t'])}", b.lt)

    def mon_signal(self, s):
        sgs = 1 if s["dir"] == "long" else -1; us = s["us"]
        for tr in list(self.open_tr):
            if us <= tr["entry_us"] or us < tr["last_us"] - 60e6: continue
            if s["type"].startswith("STACKED_IMB"):
                if sgs == -tr["sg"]:
                    self.mon_cand(tr, "CUT", "stack", f"Stacked imbalance ngược chiều tại {s['price']} ({s['detail']})", us)
                elif tr["sg"] * ((self.last_tick or tr["entry_t"]) - tr["entry_t"]) >= 0:
                    self.mon_cand(tr, "HOLD", "hold", f"Dòng lệnh xác nhận: stacked imbalance cùng chiều tại {s['price']}", us)
            elif s["type"].startswith("BIG_TRADE") and us >= self.tick_from_us and sgs == -tr["sg"]:
                tr["big_against"] = [u for u in tr["big_against"] if us - u <= 600e6] + [us]
                if s["strength"] == "strong" or len(tr["big_against"]) >= 2:
                    self.mon_cand(tr, "CUT", "big", f"Lệnh lớn ngược chiều: {s['detail']} tại {s['price']}", us)

    def mon_cand(self, tr, kind, key, reason, us):
        if key in tr["keys"]: return
        tr["keys"].append(key)
        if kind == "CUT" and self.cfg.get("mon_cut_as_warning", True): kind = "WARN"
        tr["pending"].append({"kind": kind, "reason": reason, "us": us}); self._trades_dirty = True
        self.mon_flush(tr, us)

    def mon_flush(self, tr, us):
        if not tr["pending"] or us - tr["last_nf_us"] < self.cfg["mon_rate_min"] * 60e6: return
        tr["pending"] = [p for p in tr["pending"] if p["kind"] == "BE" or us - p["us"] <= 600e6]
        if not tr["pending"]: return
        kind = min(tr["pending"], key=lambda p: self.PRIO.index(p["kind"]))["kind"]
        sel = [p for p in tr["pending"] if p["kind"] == kind]
        tr["pending"] = [p for p in tr["pending"] if p["kind"] != kind]
        tr["last_nf_us"] = us
        self.mon_emit(tr, kind, False, tr["last_t"], us, "; ".join(p["reason"] for p in sel))

    def mon_emit(self, tr, kind, final, t, us, reason):
        tk = self.tick; pnl = tr["sg"] * (t - tr["entry_t"])
        age = (dt.datetime.now() - us_to_local(us)).total_seconds()
        push = 1 if age <= self.cfg["mon_push_max_age_sec"] else 0
        eid = f"{tr['id']}_{kind}_{int(us // 1e6)}"
        row = [eid, fmt_local(us), tr["id"], tr["alert_type"], tr["dir"], self.p(tr["entry_t"]), self.p(tr["sl_t"]), self.p(tr["tp_t"]),
               kind, 1 if final else 0, self.p(t), round(pnl * tk, 1), round(pnl / max(tr["risk_t"], 1), 2),
               round(tr["mfe_t"] * tk, 1), round(tr["mae_t"] * tk, 1), reason, push]
        f = self.cfg["trade_events_csv"]; new = not os.path.exists(f)
        try:
            with open(f, "a", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                if new: w.writerow(self.TEV_HDR)
                w.writerow(row)
        except PermissionError:
            log("trade events csv locked")
        tr["events"].append([fmt_local(us), kind, round(pnl * tk, 1)])
        if final:
            tr["status"] = "CLOSED"; tr["result"] = kind; tr["closed_local"] = fmt_local(us); tr["pending"] = []
            if tr in self.open_tr: self.open_tr.remove(tr)
        self._trades_dirty = True
        log(f"monitor {eid} push={push} {reason}")

    def save_trades(self):
        if not getattr(self, "_trades_dirty", False) or not self.cfg.get("trades_file"): return
        keep = sorted(self.trades.values(), key=lambda tr: tr["entry_us"])
        keep = [tr for tr in keep if tr["status"] == "OPEN"] + [tr for tr in keep if tr["status"] != "OPEN"][-40:]
        self.trades = {tr["id"]: tr for tr in keep}
        atomic_write(self.cfg["trades_file"], json.dumps({"updated_local": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                     "tz": "UTC+7", "price_units": "GC futures", "open": len(self.open_tr), "trades": keep}, ensure_ascii=False, indent=1))
        self._trades_dirty = False

    HDR = ["alert_id", "time_local", "direction", "price", "score", "state", "levels", "signals", "sent",
           "alert_type", "in_window", "sl", "tp", "risk_pts", "parent_id", "add_status", "add_reason"]

    def write_alert(self, a, last=True):
        f = self.cfg["alerts_csv"]
        try:
            if os.path.exists(f):
                with open(f, encoding="utf-8") as fh: first = fh.readline()
                if "add_status" not in first:
                    os.replace(f, f[:-4] + f"_v1_{dt.datetime.now():%Y%m%d_%H%M%S}.csv")
        except Exception as e:
            log(f"alerts header check {e}")
        new = not os.path.exists(f)
        try:
            with open(f, "a", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                if new: w.writerow(self.HDR)
                w.writerow([a["id"], a["time"], a["dir"], a["price"], a["score"], a["state"], "|".join(a["levels"]), "|".join(a["signals"]), "",
                            a.get("alert_type", ""), a.get("in_window", ""), a.get("sl", ""), a.get("tp", ""), a.get("risk_pts", ""),
                            a.get("parent_id", ""), a.get("add_status", ""), a.get("add_reason", "")])
        except PermissionError:
            log("alerts csv locked")
        if not last: return
        atomic_write(os.path.join(BASE, "engine_alert_last.txt"),
                     f'{a["id"]}|{a["dir"].upper()}|{a["price"]}|{a["score"]}|{a["state"]}|{",".join(a["levels"])}|{",".join(a["signals"])}\n')

    def write_levels_file(self, lv):
        lines = [f"# XAU engine levels {dt.datetime.now():%Y-%m-%d %H:%M} UTC+7"]
        for l in lv:
            if l["name"].startswith("OTL_"): continue
            lines.append(f"OTHER,{l['price']},medium,{l['name']}")
        atomic_write(self.cfg["levels_file"], "\n".join(lines) + "\n")

def atomic_write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    for _ in range(10):
        try:
            os.replace(tmp, path); return
        except PermissionError:
            time.sleep(0.1)

def main():
    os.makedirs(ENG, exist_ok=True)
    once = "--once" in sys.argv
    import msvcrt
    lockf = open(os.path.join(ENG, "engine.lock"), "w")
    if not once:
        try:
            msvcrt.locking(lockf.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("already running"); return
        with open(os.path.join(ENG, "engine.pid"), "w") as f: f.write(str(os.getpid()))
    cfg = load_cfg(); eng = Engine(cfg); log(f"engine {VERSION} start pid {os.getpid()} once={once}")
    while True:
        try:
            eng.load_walls()
            n = eng.read_new()
            if eng.bar is not None and eng.last_us is not None:
                eng.flush_csv()
                st = eng.state()
                atomic_write(cfg["state_file"], json.dumps(st, ensure_ascii=False, indent=1))
                eng.write_levels_file(eng.key_levels()[0])
                eng.save_trades()
        except Exception:
            log(traceback.format_exc())
        if once: break
        time.sleep(cfg["interval_sec"])

if __name__ == "__main__":
    main()
