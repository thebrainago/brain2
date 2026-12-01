# -*- coding: utf-8 -*-
"""Pre-session bias + plan for US500 / NAS100. Dry-run by default (config dry_run=true).
Does not write to the gold tg_outbox. Logs would-be Telegram text to alerts_es_nq_dryrun.jsonl.
  python idx_zone_snapshot.py --session asia|eu|us [--sym ES|NQ|ALL] [--force] [--dry]
"""
import os, sys, json, argparse, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import idx_msgfmt as M

SESS = {"asia": ("PHIÊN Á", 6, 30), "eu": ("PHIÊN ÂU", 14, 0), "us": ("PHIÊN MỸ", 19, 30)}

def _macro_line(asset="SPX"):
    """Informational macro/vol line for US500 only. Empty if MACRO_OFF or missing. Never touches scores/plan."""
    try:
        _p = r"C:\GrokWork\macro_filter"
        if _p not in sys.path:
            sys.path.insert(0, _p)
        import macro_line as _ML
        return _ML.line(asset) or ""
    except Exception:
        return ""

def load_cfg():
    g = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
    g["basis_log"] = g.get("basis_log")
    return g

def load_sym(code):
    return json.load(open(os.path.join(HERE, "config_%s.json" % code), encoding="utf-8"))

def log(g, m):
    p = g.get("log") or os.path.join(HERE, "idx_alerts.log")
    try:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "a", encoding="utf-8") as f:
            f.write("%s snap %s\n" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), m))
    except Exception:
        pass

def write_dry(g, rec):
    p = g["dryrun_log"]
    os.makedirs(os.path.dirname(p), exist_ok=True)
    rec = dict(rec); rec.setdefault("ts", dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    rec["sent"] = False; rec["dry_run"] = True
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

def load_eng(g, cfg):
    """Prefer a live gateway quote under idx_alerts/feed over a stale Sierra engine_state."""
    feed_p = os.path.join(HERE, "feed", "%s_quote.json" % cfg["code"])
    q = M.jload(feed_p, None)
    if q and q.get("last_price") is not None:
        lt = M.pt(q.get("last_tick_local"))
        if lt is not None and (dt.datetime.now() - lt).total_seconds() <= float(g.get("tick_max_age_s", 600)):
            return q
    eng = M.jload(cfg["engine_state"], None)
    if eng:
        lt = M.pt(eng.get("last_tick_local"))
        if lt is not None and (dt.datetime.now() - lt).total_seconds() <= float(g.get("tick_max_age_s", 600)):
            return eng
    return q or eng

def run_one(g, cfg, sess, now, dry, force):
    title, hh, mm = SESS[sess]
    eng = load_eng(g, cfg)
    if not eng or not eng.get("last_price"):
        bias_t, plan_t, snap, plan = M.with_sym(cfg, "🧭 BIAS TRƯỚC %s · %s\nKHÔNG CÓ: chưa có tick sống từ gateway / Sierra" % (title, now.strftime("%H:%M"))), None, None, None
    else:
        bias_t, plan_t, snap, plan = M.render_session(cfg, g, sess, title, now, eng)
    # LOG-ONLY info line on US500 pre-session text only (not NQ, not plan.json fields)
    if cfg.get("code") == "ES":
        ml = _macro_line("SPX")
        if ml:
            if bias_t:
                bias_t = bias_t + "\n" + ml
            if plan_t:
                plan_t = plan_t + "\n" + ml
    pth = M.paths(cfg)
    if plan and (not dry):
        M.jsave(pth["plan"], plan)
        log(g, "plan saved %s %s zones=%d breaks=%d" % (cfg["cfd"], plan["ts"], len(plan["zones"]), len(plan["breaks"])))
    elif plan and dry:
        # still write plan in dry-run so the watchdog can exercise VÀO VÙNG/PHÁ MỨC against a file,
        # but only under idx_alerts/watch (never gold). Always allowed: these are new files.
        M.jsave(pth["plan"], plan)
        log(g, "dry plan saved %s %s" % (cfg["cfd"], plan["ts"]))
    for kind, text in (("bias", bias_t), ("plan", plan_t)):
        if not text: continue
        write_dry(g, dict(kind="session_"+kind, session=sess, cfd=cfg["cfd"], symbol=cfg["code"],
                          text=text, would_send=not dry and not g.get("dry_run", True)))
        if not dry and not g.get("dry_run", True):   # VPS 01/12: gui that tin truoc phien US500
            try:
                import idx_send
                ok, via = idx_send.send(cfg["cfd"], text, kind="alert")
                log(g, "%s session_%s sent ok=%s %s" % (cfg["cfd"], kind, ok, str(via)[:80]))
            except Exception as e:
                log(g, "%s session_%s send loi %s" % (cfg["cfd"], kind, type(e).__name__))
        print("----- %s %s -----\n%s\n" % (cfg["cfd"], kind, text))
    if snap:
        sp = os.path.join(HERE, "snapshots.jsonl")
        with open(sp, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(snap, ensure_ascii=False) + "\n")
    return bool(plan)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", required=True, choices=list(SESS))
    ap.add_argument("--sym", default="ALL", choices=["ES", "NQ", "ALL"])
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    g = load_cfg()
    dry = True if g.get("dry_run", True) else a.dry
    if a.dry: dry = True
    now = dt.datetime.now()
    title, hh, mm = SESS[a.session]
    try:   # VPS 01/12: gio theo DST
        sys.path.insert(0, r"C:\GrokWork\common"); import sess_times as _ST
        _s = _ST.sched(a.session, now); hh, mm = _s.hour, _s.minute
    except Exception:
        pass
    sched = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if not a.force:
        if now.weekday() >= 5:
            log(g, "%s weekend skip" % a.session); return 0
        if abs((now - sched).total_seconds()) > 45 * 60:
            log(g, "%s off-schedule %s (use --force)" % (a.session, now.strftime("%H:%M"))); return 0
    codes = ["ES", "NQ"] if a.sym == "ALL" else [a.sym]
    for code in codes:
        try:
            run_one(g, load_sym(code), a.session, now, dry, a.force)
        except Exception:
            import traceback
            log(g, "ERR %s %s" % (code, traceback.format_exc()[-400:]))
            print("ERR", code, traceback.format_exc())
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
