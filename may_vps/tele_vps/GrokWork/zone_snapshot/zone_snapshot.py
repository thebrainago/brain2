# -*- coding: utf-8 -*-
"""TRUOC PHIEN v4: tin BIAS rieng (2 dong) + tin KE HOACH (<=5 dong: star, vao som/DCA, pha/duoi, nguon) + ghi watch\\plan.json cho watchdog bao VAO VUNG/PHA MUC. 20/11/2026.
Chi doc du lieu local, khong uoc luong. Ghi 1 file vao C:\\GrokWork\\tg_outbox\\ -> tg_sender.ps1 (GC chinh) day len Telegram.
  python zone_snapshot.py --session asia|eu|us [--dry [--write-plan]] [--force]   (--dry: chi in, khong gui, khong ghi plan tru khi --write-plan)"""
import os, sys, json, argparse, datetime as dt
sys.path.insert(0, r"C:\GrokWork\zonewatch")
import msgfmt as M

BASE = r"C:\GrokWork\zone_snapshot"; OUTBOX = r"C:\GrokWork\tg_outbox"
SESS = {"asia": ("PHIÊN Á", 6, 30), "eu": ("PHIÊN ÂU", 14, 0), "us": ("PHIÊN MỸ", 19, 30)}

def _macro_line(asset="XAU"):
    """Informational macro/vol line. Empty if MACRO_OFF or missing. Never touches scores/plan."""
    try:
        _p = r"C:\GrokWork\macro_filter"
        if _p not in sys.path:
            sys.path.insert(0, _p)
        import macro_line as _ML
        return _ML.line(asset) or ""
    except Exception:
        return ""

def log(m):
    os.makedirs(BASE, exist_ok=True)
    with open(os.path.join(BASE, "zone_snapshot.log"), "a", encoding="utf-8") as f: f.write("%s %s\n" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), m))

def render(sess, now, eng, sample=False):
    """-> (bias_text, plan_text|None, snap|None, plan_json|None)"""
    title, hh, mm = SESS[sess]
    lt = M.pt((eng or {}).get("last_tick_local")); price = (eng or {}).get("last_price")
    if price is None or lt is None or (now - lt).total_seconds() > 600:
        bias_t = "🧭 BIAS TRƯỚC %s · %s\nKHÔNG CÓ: giá cũ, tick cuối %s, không lập kế hoạch" % (title, now.strftime("%H:%M"), lt.strftime("%H:%M:%S") if lt else "KHÔNG CÓ")
        ml = _macro_line("XAU")
        if ml:
            bias_t = bias_t + "\n" + ml
        return bias_t, None, None, None
    levels, meta = M.collect_levels(eng, now)
    bb, bsrc = M.basis_real(eng); sh = bb if bb is not None else 0.0
    up, dn = M.cluster(levels, price); P = M.build_plan(price, up, dn)
    tt = eng.get("today") or {}; bars = M.closed_bars_from_engine(eng, now)
    S, L, neg = M.options_state(price, now)
    b = M.compute_bias(price, tt.get("vwap"), tt.get("poc"), bars, now, S, L, neg)
    star = M.pick_star(price, up, dn, b["bias"], M.flow_dir_of(eng, now))
    nb = "" if bb is not None else " · KHÔNG CÓ basis CFD · giá GC"
    bl_ = ("Gốc GC %s · basis %s · %s" % (M.g1(price), M.g1(bb), bsrc)) if bb is not None else ""
    bias_t = "🧭 BIAS TRƯỚC %s · %s · giá %s%s\n%s · tin cậy %s · %s" % (title, now.strftime("%H:%M"), M.g1(price - sh), nb, b["bias"], b["conf"], b["reason"])
    out = ["📊 KẾ HOẠCH %s · %s" % (title, now.strftime("%H:%M"))]
    out.append(M.star_line(star, sh) if star else "⭐ KHÔNG CÓ vùng vào trong tầm scalp")
    el = M.early_line(up, dn, star, sh, b["bias"], price)
    if el: out.append(el)
    bl = M.break_line(P, sh, b["bias"])
    if bl: out.append(bl)
    srcs = ["engine"]
    if meta.get("fxa_t"): srcs.append("fxa")
    for nm, k in (("OTL", "walls_t"), ("WyckFlow", "wf_t")):
        t = meta.get(k)
        if t:
            h = (now - t).total_seconds() / 3600.0
            srcs.append(nm + (" cũ %.0fh" % h if h >= 3 else ""))
    out.append("Nguồn: " + " · ".join(srcs))
    if bl_:
        bias_t = bias_t + "\n" + bl_
    ml = _macro_line("XAU")
    if ml:
        bias_t = bias_t + "\n" + ml
        out.append(ml)
    snap = {"t": now.strftime("%Y-%m-%d %H:%M:%S"), "session": sess, "gc": price, "bias": b["bias"], "conf": b["conf"], "basis": bb,
            "star": ({"side": star["side"], "lo": star["c"]["lo"], "hi": star["c"]["hi"], "conf": star["conf"], "tags": star["c"]["tags"]} if star else None)}
    plan = None
    try: plan = M.plan_json(now, sess, price, b["bias"], b["conf"], star, up, dn, P)
    except Exception: log("plan_json loi: " + __import__("traceback").format_exc()[-300:])
    return M.nopar(bias_t), M.nopar("\n".join(out)), snap, plan

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--session", required=True, choices=list(SESS)); ap.add_argument("--dry", action="store_true"); ap.add_argument("--force", action="store_true"); ap.add_argument("--write-plan", action="store_true")
    a = ap.parse_args(); now = dt.datetime.now(); title, hh, mm = SESS[a.session]
    try:   # VPS 01/12: gio theo DST
        sys.path.insert(0, r"C:\GrokWork\common"); import sess_times as _ST
        _s = _ST.sched(a.session, now); hh, mm = _s.hour, _s.minute
    except Exception:
        pass
    sched = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if not a.dry and not a.force:
        if now.weekday() >= 5: log("%s: cuối tuần, bỏ qua" % a.session); return
        if abs((now - sched).total_seconds()) > 45 * 60: log("%s: lệch giờ lịch >45 phút (%s), bỏ qua" % (a.session, now.strftime("%H:%M"))); return
    eng = M.jload(M.ENGINE_STATE, None)
    if not eng:
        bias_t, plan_t, snap, plan = "🧭 BIAS TRƯỚC %s · %s\nKHÔNG CÓ: engine_state.json không đọc được" % (title, now.strftime("%H:%M")), None, None, None
        ml = _macro_line("XAU")
        if ml:
            bias_t = bias_t + "\n" + ml
    else:
        bias_t, plan_t, snap, plan = render(a.session, now, eng)
    os.makedirs(BASE, exist_ok=True)
    if plan and (not a.dry or a.write_plan): M.jsave(M.PLAN_FILE, plan); log("plan saved %s zones=%d breaks=%d" % (plan["ts"], len(plan["zones"]), len(plan["breaks"])))
    if a.dry:
        txt = bias_t + ("\n\n" + plan_t if plan_t else "")
        open(os.path.join(BASE, "sample_%s_bias.txt" % a.session), "w", encoding="utf-8").write(bias_t)
        if plan_t: open(os.path.join(BASE, "sample_%s_plan.txt" % a.session), "w", encoding="utf-8").write(plan_t)
        print(txt); log("dry render %s" % a.session); return
    os.makedirs(OUTBOX, exist_ok=True)
    for i, (nm, t) in enumerate((("bias", bias_t), ("plan", plan_t)), 1):
        if not t: continue
        fn = os.path.join(OUTBOX, "%s_zone_%s_%d%s.txt" % (now.strftime("%Y%m%d_%H%M"), a.session, i, nm))
        open(fn + ".tmp", "w", encoding="utf-8", newline="\n").write("[NOPREFIX]" + t); os.replace(fn + ".tmp", fn)
        log("queued %s %s (%d chars) -> %s" % (a.session, nm, len(t), fn))
    if snap:
        with open(os.path.join(BASE, "snapshots.jsonl"), "a", encoding="utf-8") as fh: fh.write(json.dumps(snap, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    try: main()
    except Exception:
        import traceback; log("ERR " + traceback.format_exc()[-400:])
