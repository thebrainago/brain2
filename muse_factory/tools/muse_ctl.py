#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sổ tài khoản Muse + hàng đợi job (chạy trên BOX, không commit sổ).
Sổ: $MUSE_HOME/accounts.csv (mặc định /home/box/muse_factory/accounts.csv) — chứa email, KHÔNG chứa mật khẩu.

  muse_ctl.py list                      liệt kê tài khoản (email che bớt)
  muse_ctl.py add muse02 email@x --bought 15/12/2026   thêm tài khoản (cột profile mặc định = alias)
  muse_ctl.py set muse01 status=active usage_pct=34 weekly_reset=2026-12-20 ...
  muse_ctl.py next [--max-usage 80]     chọn tài khoản rảnh tiếp theo (ít dùng nhất, còn bảo hành)
  muse_ctl.py assign muse01 J0001       gán job (job -> doing)
  muse_ctl.py release muse01 [--usage 12]   trả tài khoản (job do pull_muse cập nhật done)
  muse_ctl.py jobs                      liệt kê job trong brain2/muse_factory/jobs
  muse_ctl.py brief J0001 [--alias muse01] [--mode launcher|inline]   tạo bản dán sẵn (có token) vào $MUSE_HOME/launchers/ (chmod 600)
  muse_ctl.py build-briefs              dựng brief_san/<JOB>.md (công khai, KHÔNG bí mật) từ jobs + quy tắc chung
"""
import argparse
import csv
import datetime
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FACT = HERE.parent
HOME = Path(os.environ.get("MUSE_HOME", "/home/box/muse_factory"))
ROSTER = HOME / "accounts.csv"
COLS = ["alias", "email", "status", "bought_date", "warranty_end", "weekly_reset", "usage_pct", "usage_checked", "extra_tokens_note", "profile", "current_job", "notes"]
CFG = json.loads((HOME / "config.json").read_text(encoding="utf-8")) if (HOME / "config.json").exists() else {}
FREE = {"active"}


def load():
    if not ROSTER.exists():
        return []
    with open(ROSTER, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def save(rows):
    HOME.mkdir(parents=True, exist_ok=True)
    with open(ROSTER, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLS})
    os.chmod(ROSTER, 0o600)


def mask(e):
    if "@" not in e:
        return e
    u, d = e.split("@", 1)
    return u[:3] + "***@" + d


def pdate(s):
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d/%m/%Y %H:%M"):
        try:
            return datetime.datetime.strptime(s.strip(), fmt).date()
        except Exception:  # noqa: BLE001
            pass
    return None


def find(rows, alias):
    for r in rows:
        if r["alias"] == alias:
            return r
    sys.exit(f"không có alias {alias}")


def cmd_list(a):
    rows = load()
    print(f"{'alias':8} {'email':26} {'status':9} {'dùng%':6} {'reset':11} {'BH đến':11} {'profile':9} job")
    for r in rows:
        print(f"{r['alias']:8} {mask(r['email']):26} {r['status']:9} {r['usage_pct']:6} {r['weekly_reset']:11} {r['warranty_end']:11} {r['profile']:9} {r['current_job']}")
    print(f"({len(rows)} tài khoản; sổ: {ROSTER})")


def cmd_add(a):
    rows = load()
    if any(r["alias"] == a.alias for r in rows):
        sys.exit("alias đã có")
    b = pdate(a.bought) if a.bought else datetime.date.today()
    rows.append(dict(alias=a.alias, email=a.email, status="active", bought_date=b.isoformat(),
                     warranty_end=(b + datetime.timedelta(days=7)).isoformat(), weekly_reset="", usage_pct="0",
                     usage_checked="", extra_tokens_note="1B token thêm (chưa rõ có tính sau hạn mức tuần không)", profile=a.alias, current_job="", notes=""))
    save(rows)
    print("đã thêm", a.alias)


def cmd_set(a):
    rows = load()
    r = find(rows, a.alias)
    for kv in a.kv:
        k, v = kv.split("=", 1)
        if k not in COLS or k in {"alias"}:
            sys.exit(f"cột không hợp lệ: {k}")
        r[k] = v
        if k == "usage_pct":
            r["usage_checked"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    save(rows)
    print("ok")


def cmd_next(a):
    today = datetime.date.today()
    best = None
    for r in load():
        if r["status"] not in FREE or r["current_job"]:
            continue
        we = pdate(r["warranty_end"]) if r["warranty_end"] else None
        if we and we < today:
            continue
        u = float(r["usage_pct"] or 0)
        if u >= a.max_usage:
            continue
        if best is None or u < float(best["usage_pct"] or 0):
            best = r
    if not best:
        print("KHÔNG có tài khoản rảnh — cần Anh mua thêm (xem ANH_LAM.md)")
        sys.exit(1)
    print(f"{best['alias']} (dùng {best['usage_pct']}%, profile={best['profile']})")


def jobfiles():
    d = FACT / "jobs"
    return sorted(d.glob("J[0-9][0-9][0-9][0-9]_*.md"))


def jobinfo(p):
    t = p.read_text(encoding="utf-8")
    g = lambda k: (re.search(rf"^- {k}: *(.*)$", t, re.M) or [None, ""])[1].strip()  # noqa: E731
    return dict(id=p.name[:5], loai=g("loai"), status=g("status"), tai_khoan=g("tai_khoan"), uoc=g("uoc_tinh_usage"), title=t.splitlines()[0].lstrip("# "))


def setjob(job, **kw):
    for p in jobfiles():
        if p.name.startswith(job):
            t = p.read_text(encoding="utf-8")
            for k, v in kw.items():
                t = re.sub(rf"^- {k}: .*$", f"- {k}: {v}", t, flags=re.M)
            p.write_text(t, encoding="utf-8")
            return
    sys.exit("không thấy job " + job)


def cmd_assign(a):
    rows = load()
    r = find(rows, a.alias)
    if r["current_job"]:
        sys.exit(f"{a.alias} đang có job {r['current_job']}")
    r["current_job"] = a.job
    save(rows)
    setjob(a.job, status="doing", tai_khoan=a.alias)
    print("đã gán", a.job, "->", a.alias)


def cmd_release(a):
    rows = load()
    r = find(rows, a.alias)
    r["current_job"] = ""
    if a.usage is not None:
        r["usage_pct"] = str(a.usage)
        r["usage_checked"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    save(rows)
    print("đã trả", a.alias)


def cmd_jobs(a):
    for p in jobfiles():
        j = jobinfo(p)
        print(f"{j['id']} [{j['status']:7}] {j['loai']:9} {j['tai_khoan'] or '-':8} ~{j['uoc']:6} {j['title']}")


def sub(t, m):
    for k, v in m.items():
        t = t.replace("{{" + k + "}}", v)
    return t


def read_secret(path):
    p = Path(path)
    return p.read_text(encoding="utf-8").strip() if p.exists() else ""


def job_body(job):
    for p in jobfiles():
        if p.name.startswith(job):
            return p.read_text(encoding="utf-8"), jobinfo(p)
    sys.exit("không thấy job " + job)


def build_public_brief(job):
    body, info = job_body(job)
    rules = (FACT / "brief" / "QUY_TAC_CHUNG.md").read_text(encoding="utf-8")
    hand = (FACT / "brief" / "PHAN_NOP.md").read_text(encoding="utf-8")
    m = {"JOB_ID": job, "JOB_TYPE": info["loai"]}
    return sub(rules, m) + "\n\n---\n\n# ĐỀ BÀI\n\n" + body + "\n\n---\n\n" + sub(hand, m) + "\n"


def cmd_build(a):
    d = FACT / "brief_san"
    d.mkdir(exist_ok=True)
    for p in jobfiles():
        job = p.name[:5]
        (d / f"{job}.md").write_text(build_public_brief(job), encoding="utf-8")
        print("brief_san/%s.md" % job)


def cmd_brief(a):
    rows = load()
    alias = a.alias
    if not alias:
        sys.exit("cần --alias")
    find(rows, alias)
    body, info = job_body(a.job)
    repo = CFG.get("muse_repo", "OWNER/muse")
    token = read_secret(HOME / "secrets" / "muse_token") or "{{MUSE_TOKEN}}"
    m = {"ALIAS": alias, "JOB_ID": a.job, "MUSE_REPO": repo, "MUSE_TOKEN": token, "JOB_TYPE": info["loai"]}
    scribd = ""
    if "scribd" in body.lower():
        sp = Path(os.environ.get("SCRIBD_FILE", str(HOME / "scribd.txt")))
        scribd = "Đăng nhập Scribd (dùng một lần, không ghi ra file nào, không đưa vào kết quả):\n" + sp.read_text(encoding="utf-8").strip() if sp.exists() else "{{SCRIBD_LOGIN}}"
    m["SCRIBD_LOGIN"] = scribd
    deny = []
    if scribd and "{{" not in scribd:
        deny = [t for t in re.split(r"[\s:;,|]+", sp.read_text(encoding="utf-8")) if len(t) >= 6 and not t.isalpha() and "scribd" not in t.lower() and "http" not in t.lower()]
    m["MUSE_DENY"] = "|".join(deny).replace("'", "")
    if a.mode == "launcher":
        txt = sub((FACT / "brief" / "LAUNCHER.md").read_text(encoding="utf-8"), m)
    else:
        txt = sub(build_public_brief(a.job), m)
        txt = f"export ALIAS={alias} JOB_ID={a.job} MUSE_REPO={repo} MUSE_TOKEN={token}\n\n" + txt + ("\n\n" + scribd if scribd else "")
    outd = HOME / "launchers"
    outd.mkdir(parents=True, exist_ok=True)
    out = outd / f"{alias}_{a.job}_{a.mode}.txt"
    out.write_text(txt, encoding="utf-8")
    os.chmod(out, 0o600)
    miss = [k for k in ("MUSE_TOKEN", "SCRIBD_LOGIN") if "{{" + k + "}}" in txt]
    print(f"đã ghi {out} ({len(txt)} ký tự, chmod 600)" + (f" — CÒN THIẾU: {', '.join(miss)}" if miss else ""))


def main():
    ap = argparse.ArgumentParser()
    s = ap.add_subparsers(dest="c", required=True)
    s.add_parser("list").set_defaults(f=cmd_list)
    p = s.add_parser("add"); p.add_argument("alias"); p.add_argument("email"); p.add_argument("--bought", default=""); p.set_defaults(f=cmd_add)
    p = s.add_parser("set"); p.add_argument("alias"); p.add_argument("kv", nargs="+"); p.set_defaults(f=cmd_set)
    p = s.add_parser("next"); p.add_argument("--max-usage", type=float, default=80); p.set_defaults(f=cmd_next)
    p = s.add_parser("assign"); p.add_argument("alias"); p.add_argument("job"); p.set_defaults(f=cmd_assign)
    p = s.add_parser("release"); p.add_argument("alias"); p.add_argument("--usage", type=float); p.set_defaults(f=cmd_release)
    s.add_parser("jobs").set_defaults(f=cmd_jobs)
    p = s.add_parser("brief"); p.add_argument("job"); p.add_argument("--alias", default=""); p.add_argument("--mode", default="launcher", choices=["launcher", "inline"]); p.set_defaults(f=cmd_brief)
    s.add_parser("build-briefs").set_defaults(f=cmd_build)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
