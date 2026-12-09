# -*- coding: utf-8 -*-
"""tpsl_cfg.py (VPS 07/12/2026): doc C:\\GrokWork\\common\\tpsl_rules.json (TP/SL theo loai tin, khop lenh theo gia CFD, R).
Moi loi / file thieu / enabled=false -> tra ve mac dinh CU (khong doi gi). Khong doc token, khong gui tin."""
import os, json, time

PATH = os.environ.get("TPSL_RULES", r"C:\GrokWork\common\tpsl_rules.json")
_C = {"t": 0.0, "v": None}
OFF = {"enabled": False, "rules": {}, "flip_levels": True, "fill": {"enabled": False}, "r": {}, "close_msg_all_filled": False}


def cfg():
    if time.time() - _C["t"] > 30 or _C["v"] is None:
        try:
            with open(PATH, encoding="utf-8-sig") as f:
                v = json.load(f)
            _C["v"] = v if v.get("enabled") else dict(OFF)
        except Exception:
            _C["v"] = dict(OFF)
        _C["t"] = time.time()
    return _C["v"]


def rule(name):
    c = cfg()
    if not c.get("enabled"):
        return None
    r = (c.get("rules") or {}).get(name)
    try:
        if r and float(r.get("sl_mult")) > 0 and float(r.get("tp_R")) > 0:
            return r
    except Exception:
        pass
    return None


def adjust(name, side, lo, hi, sl):
    """side long/short|buy/sell. -> (sl_moi, tp_moi) hoac None neu khong ap dung. SL = mid -/+ sl_mult*risk goc, TP = mid +/- tp_R*risk moi."""
    r = rule(name)
    if r is None or sl is None or lo is None:
        return None
    hi = lo if hi is None else hi
    m = (float(lo) + float(hi)) / 2.0
    long_ = str(side).lower() in ("long", "buy", "mua")
    risk = (m - float(sl)) if long_ else (float(sl) - m)
    if risk <= 0:
        return None
    nr = risk * float(r["sl_mult"])
    sg = 1.0 if long_ else -1.0
    return round(m - sg * nr, 2), round(m + sg * nr * float(r["tp_R"]), 2)


def flip_levels():
    c = cfg()
    return True if not c.get("enabled") else bool(c.get("flip_levels", True))


def fill_on():
    return bool((cfg().get("fill") or {}).get("enabled"))


def fill_tol(sym):
    return float(((cfg().get("fill") or {}).get("tol") or {}).get(sym, 0.3))


def m5_confirm():
    return bool((cfg().get("fill") or {}).get("m5_confirm", True))


def min_risk(sym):
    try:
        return float(((cfg().get("r") or {}).get("min_risk") or {}).get(sym, 0.0))
    except Exception:
        return 0.0


def r_cap():
    try:
        return float((cfg().get("r") or {}).get("cap") or 0) or None
    except Exception:
        return None


def close_all():
    return bool(cfg().get("close_msg_all_filled"))


def m1_mode():
    """08/12/2026: xac nhan M1 (+delta GC) thay/them M5 tai vung. 'off' | 'shadow' (chi ghi log, khong doi lenh) | 'live'. Mac dinh off."""
    c = cfg()
    if not c.get("enabled"):
        return "off"
    v = str((c.get("m1") or {}).get("mode", "off")).lower()
    return v if v in ("shadow", "live") else "off"


def m1_opt(key, default=None):
    try:
        return (cfg().get("m1") or {}).get(key, default)
    except Exception:
        return default
