# -*- coding: utf-8 -*-
"""bias_sm.py - alerts_v2 bias hysteresis state machine (pure python, no I/O except load/save helpers).
Input: one raw bias sample per call (LONG / SHORT / NEUTRAL|None), epoch seconds.
Output: event dict when the PUBLISHED bias changes, else None.
States: None (chua co) | LONG | SHORT | NEUTRAL (dung ngoai).
Rules (all thresholds in CFG):
  1. A flip LONG<->SHORT needs the new raw direction continuously for hold_s (a short NEUTRAL gap up to grace_s is tolerated;
     going back to the held direction resets the timer).
  2. After a published flip nothing flips for cool_s.
  3. If flips_in_window >= max_flips (per win_s) the next flip is NOT published: state -> NEUTRAL (dung ngoai).
  4. Leaving NEUTRAL needs one direction stable for neutral_exit_s (longer than hold_s).
  5. Optional: raw NEUTRAL (conflict) for n_exit_s -> NEUTRAL.
  6. Optional band: price must sit >= band_k * atr beyond vwap on the new side at confirmation.
"""
import json, os

CFG = dict(hold_s=1800, grace_s=240, cool_s=3600, win_s=14400, max_flips=2, neutral_exit_s=3600,
           n_exit_s=None, band_k=0.0, day_cap=6, chop_n=None, chop_win_s=3600)

def new_state():
    return dict(held=None, since=None, cand=None, cand_start=None, cand_ok=None, flips=[], last_flip=None,
                last_dir=None, n_start=None, last_raw=None, rev=[], day=None, day_flips=0, neutral_reason=None, neutral_since=None, ver=2)

def _norm(raw):
    r = str(raw or "").upper().replace("Ậ", "A")
    if r in ("LONG", "L", "1", "BUY"): return "LONG"
    if r in ("SHORT", "S", "-1", "SELL"): return "SHORT"
    return "NEUTRAL"

def step(st, t, raw, price=None, vwap=None, atr=None, cfg=None, day=None):
    """Mutates st. Returns event dict or None. t: epoch seconds."""
    c = dict(CFG); c.update(cfg or {})
    D = _norm(raw)
    if day is not None and st.get("day") != day:
        st["day"] = day; st["day_flips"] = 0
    held = st["held"]
    # --- raw reversal tracker (chop detector)
    if D in ("LONG", "SHORT"):
        if st.get("last_raw") and st["last_raw"] != D:
            st["rev"] = [x for x in st.get("rev", []) if t - x < 86400] + [t]
        st["last_raw"] = D
    # --- track raw-neutral duration (optional n_exit)
    if D == "NEUTRAL":
        if st["n_start"] is None: st["n_start"] = t
    else:
        st["n_start"] = None
    if held is None:
        # bootstrap: first direction sustained hold_s -> silent init
        if D in ("LONG", "SHORT"):
            if st["cand"] != D: st["cand"], st["cand_start"], st["cand_ok"] = D, t, t
            st["cand_ok"] = t
            if t - st["cand_start"] >= c["hold_s"]:
                st.update(held=D, since=t, last_dir=D, cand=None, cand_start=None, cand_ok=None)
                return dict(type="INIT", new=D, t=t)
        elif st["cand"] and t - st["cand_ok"] > c["grace_s"]:
            st["cand"] = st["cand_start"] = st["cand_ok"] = None
        return None
    # --- candidate tracking
    if D in ("LONG", "SHORT") and (held == "NEUTRAL" or D != held):
        if st["cand"] != D:
            st["cand"], st["cand_start"], st["cand_ok"] = D, t, t
        else:
            st["cand_ok"] = t
    elif D == held:
        st["cand"] = st["cand_start"] = st["cand_ok"] = None
    else:  # NEUTRAL raw sample
        if st["cand"] and t - st["cand_ok"] > c["grace_s"]:
            st["cand"] = st["cand_start"] = st["cand_ok"] = None
    # --- optional: long raw-conflict -> NEUTRAL
    if held in ("LONG", "SHORT") and c.get("n_exit_s") and st["n_start"] is not None and t - st["n_start"] >= c["n_exit_s"]:
        st.update(held="NEUTRAL", since=t, neutral_reason="mau thuan keo dai", neutral_since=t, cand=None, cand_start=None, cand_ok=None)
        return dict(type="NEUTRAL", old=held, reason="mau thuan keo dai", t=t)
    # --- chop: raw direction reversed >= chop_n times within chop_win_s -> NEUTRAL (dung ngoai)
    if held in ("LONG", "SHORT") and c.get("chop_n"):
        nrev = len([x for x in st.get("rev", []) if t - x <= c["chop_win_s"]])
        if nrev >= c["chop_n"]:
            why = "nhieu: raw dao %d lan/%dp" % (nrev, c["chop_win_s"] // 60)
            st.update(held="NEUTRAL", since=t, neutral_reason=why, neutral_since=t, cand=None, cand_start=None, cand_ok=None)
            return dict(type="NEUTRAL", old=held, reason=why, t=t)
    cand = st["cand"]
    if not cand:
        return None
    need = c["neutral_exit_s"] if held == "NEUTRAL" else c["hold_s"]
    if t - st["cand_start"] < need:
        return None
    if c.get("band_k") and price is not None and vwap is not None and atr:
        side = 1 if cand == "LONG" else -1
        if (price - vwap) * side < c["band_k"] * atr:
            return None
    if held == "NEUTRAL":
        # resume. counts as a flip only if direction differs from the last directional bias
        flip = (st["last_dir"] is not None and cand != st["last_dir"])
        old = held
        st.update(held=cand, since=t, cand=None, cand_start=None, cand_ok=None, neutral_reason=None)
        if flip:
            st["flips"].append(t); st["last_flip"] = t; st["day_flips"] += 1
        st["last_dir"] = cand
        return dict(type="RESUME", old=old, new=cand, t=t, flip=flip)
    # directional flip candidate
    if st["last_flip"] is not None and t - st["last_flip"] < c["cool_s"]:
        return None
    st["flips"] = [x for x in st["flips"] if t - x < c["win_s"]]
    if len(st["flips"]) >= c["max_flips"] or st["day_flips"] >= c["day_cap"]:
        old = held
        why = "lat %d lan trong %dh" % (len(st["flips"]), c["win_s"] // 3600) if len(st["flips"]) >= c["max_flips"] else "dat tran %d lan/ngay" % c["day_cap"]
        st.update(held="NEUTRAL", since=t, neutral_reason=why, neutral_since=t, cand=None, cand_start=None, cand_ok=None)
        return dict(type="NEUTRAL", old=old, reason=why, t=t)
    old = held
    st.update(held=cand, since=t, last_flip=t, cand=None, cand_start=None, cand_ok=None, last_dir=cand)
    st["flips"].append(t); st["day_flips"] += 1
    return dict(type="FLIP", old=old, new=cand, t=t)

def load(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            s = json.load(f)
        base = new_state(); base.update(s); return base
    except Exception:
        return new_state()

def save(path, st):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False)
    import time
    for i in range(6):
        try:
            os.replace(tmp, path); return
        except PermissionError:
            time.sleep(0.05 * (i + 1))
    os.replace(tmp, path)
