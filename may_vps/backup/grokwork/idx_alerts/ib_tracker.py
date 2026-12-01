# -*- coding: utf-8 -*-
"""ib_tracker.py - informational ES Initial Balance break line for US500 alerts (29/11/2026).
IB = 9:30-10:30 ET from the watchdog's 5-minute futures bars. After 10:30 ET and before 16:00 ET,
the first 1-minute close above IB high / below IB low is an IB break (Dalton range extension, follow direction).
Research: E:\\GrokWork\\of_tools_eval (ES n=122, +1.54 pts net/30m; downside breaks weaker).
INFORMATIONAL ONLY: never sends anything itself, never changes score/would_send of any alert.
Every event + its 15/30/60-minute outcome is appended to ib_events.jsonl for forward-testing.
"""
import os, json, datetime as dt
from zoneinfo import ZoneInfo
import idx_msgfmt as M
import idx_basis

NY = ZoneInfo("America/New_York")
OFF = dt.timedelta(hours=7)          # box/home local = UTC+7
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "ib_events.jsonl")
DISABLE = os.path.join(HERE, "IB_OFF")   # create this empty file to hide the line instantly

def to_et(t_local):
    return (t_local - OFF).replace(tzinfo=dt.timezone.utc).astimezone(NY)

def _append(rec, path=LOG):
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
    except Exception:
        pass

class IBTracker:
    def __init__(s, cfg, g, state_dir=None, log_path=LOG):
        s.cfg = cfg; s.g = g; s.log_path = log_path
        s.state_p = os.path.join(state_dir or cfg.get("watch_dir") or HERE, "ib_state.json")
        s.st = M.jload(s.state_p, {}) or {}
        s.cur_min = None; s.cur_close = None

    def _save(s):
        try:
            os.makedirs(os.path.dirname(s.state_p), exist_ok=True); M.jsave(s.state_p, s.st)
        except Exception:
            pass

    def _cfd(s, eng):
        try:
            bb, ss = idx_basis.basis_real(s.cfg["cfd"], eng, s.g.get("basis_log"), fut_live=(eng or {}).get("fut_live"))
        except Exception:
            bb, ss = None, None
        sh, real = M.shift_of(bb, ss)
        return sh, real, bb

    def _ib_from_bars(s, core, d):
        hs, ls, n = [], [], 0
        bars = list(core.bars) + ([dict(core.cur)] if core.cur is not None else [])
        for b in bars:
            e = to_et(b["t"])
            if e.date() != d: continue
            m = e.hour * 60 + e.minute
            if 570 <= m < 630:
                hs.append(b["h"]); ls.append(b["l"]); n += 1
        return (max(hs), min(ls), n) if n else (None, None, 0)

    def update(s, now, core, eng=None):
        lt, lp = core.last_t, core.last_p
        if lt is None or lp is None: return None
        e = to_et(lt); d = e.date(); m = e.hour * 60 + e.minute
        if s.st.get("day") != str(d):
            s.st = dict(day=str(d), ib_hi=None, ib_lo=None, nbars=0, events=[], pending=[]); s._save()
        # resolve pending outcomes (forward-test log)
        if s.st.get("pending"):
            keep = []
            for p in s.st["pending"]:
                t0 = M.pt(p["ts_local"]); mins = (lt - t0).total_seconds() / 60 if t0 else 0
                done = p.setdefault("done", [])
                for H in (15, 30, 60):
                    if H not in done and mins >= H:
                        mv = (lp - p["fut"]) * p["dir"]
                        _append(dict(type="outcome", event_id=p["id"], h_min=H, ts_local=lt.strftime("%Y-%m-%d %H:%M:%S"),
                                     fut_now=lp, move_pts_dir=round(mv, 2)), s.log_path)
                        done.append(H)
                if len(done) < 3: keep.append(p)
            s.st["pending"] = keep; s._save()
        if m < 630 or m >= 960:
            return None
        if s.st.get("ib_hi") is None:
            hi, lo, n = s._ib_from_bars(core, d)
            if n < 10:
                if not s.st.get("ib_missing_logged"):
                    _append(dict(type="ib_missing", day=str(d), nbars=n, ts_local=lt.strftime("%Y-%m-%d %H:%M:%S")), s.log_path)
                    s.st["ib_missing_logged"] = True; s._save()
                return None
            s.st.update(ib_hi=hi, ib_lo=lo, nbars=n); s._save()
            _append(dict(type="ib_set", day=str(d), ib_hi=hi, ib_lo=lo, nbars=n, ts_local=lt.strftime("%Y-%m-%d %H:%M:%S")), s.log_path)
        # 1-minute close detection
        key = lt.replace(second=0, microsecond=0)
        ev = None
        if (s.cur_min is not None and key != s.cur_min and s.cur_close is not None
                and dt.timedelta(0) < key - s.cur_min <= dt.timedelta(minutes=3)):   # no evaluation across data gaps
            ce = to_et(s.cur_min); cm = ce.hour * 60 + ce.minute
            if ce.date() == d and 630 <= cm < 960:
                done_dirs = {x["dir"] for x in s.st["events"]}
                c = s.cur_close; dr = 1 if c > s.st["ib_hi"] else (-1 if c < s.st["ib_lo"] else 0)
                if dr and dr not in done_dirs:
                    sh, real, bb = s._cfd(eng)
                    eid = "%s_%s" % (d, "up" if dr == 1 else "down")
                    ev = dict(id=eid, dir=dr, ts_local=(s.cur_min + dt.timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M:%S"),
                              fut=c, ib_hi=s.st["ib_hi"], ib_lo=s.st["ib_lo"], basis=bb, basis_real=real,
                              cfd_px=None if not real else round(c - sh, 2))
                    s.st["events"].append(ev); s.st["pending"].append(dict(id=eid, dir=dr, fut=c, ts_local=ev["ts_local"]))
                    s._save(); _append(dict(type="ib_break", **ev), s.log_path)
        s.cur_min = key; s.cur_close = lp
        return ev

    def line(s, now, eng=None):
        """informational line for US500 alerts after an IB break today, until 16:00 ET. '' otherwise."""
        if os.path.exists(DISABLE) or not s.st.get("events"):
            return ""
        e = to_et(now); m = e.hour * 60 + e.minute
        if str(e.date()) != s.st.get("day") or m >= 960:
            return ""
        sh, real, _ = s._cfd(eng)
        rng = ("%s–%s" % (M.px(s.st["ib_lo"], sh, real), M.px(s.st["ib_hi"], sh, real))) if real else "KHÔNG CÓ giá CFD"
        evs = s.st["events"]
        if len(evs) >= 2:
            return "📐 IB đã bị phá cả 2 phía · IB %s · không nghiêng, tham khảo, không tính điểm" % rng
        x = evs[0]; hm = x["ts_local"][11:16]
        if x["dir"] == 1:
            return "📐 Phá IB lên lúc %s · IB %s · nghiêng MUA · tham khảo, không tính điểm" % (hm, rng)
        return "📐 Phá IB xuống lúc %s · IB %s · nghiêng BÁN, phá xuống yếu hơn · tham khảo, không tính điểm" % (hm, rng)
