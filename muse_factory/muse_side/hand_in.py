#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PHÍA MUSE: đóng gói kết quả + MANIFEST.json rồi đẩy lên repo công khai "muse" tại runs/<alias>/<job_id>/.

Ví dụ (preflight):
  python3 muse_factory/muse_side/hand_in.py --job J0001 --type backtest --out /work/out --status running --notes preflight
Ví dụ (xong):
  python3 muse_factory/muse_side/hand_in.py --job J0001 --type backtest --out /work/out --status done \
      --started 2026-12-15T01:00:00Z --input "brain2@<commit>|git https://github.com/thebrainago/brain2"
Biến môi trường: ALIAS, MUSE_REPO (chủ/muse), MUSE_TOKEN (không bao giờ ghi vào file), tuỳ chọn MUSE_REPO_URL (để thử), MUSE_DENY (các chuỗi cấm, cách nhau bằng dấu |).
Chỉ ghi vào runs/<ALIAS>/<job_id>/ — không đụng thư mục của tài khoản khác."""
import argparse
import base64
import datetime
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
import muse_rules as R  # noqa: E402


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def git(args, cwd, token=None, check=True, alias="muse00"):
    cmd = ["git", "-c", f"user.name={alias}", "-c", f"user.email={alias}@muse.invalid"]
    if token:
        b64 = base64.b64encode(f"x-access-token:{token}".encode()).decode()
        cmd += ["-c", f"http.extraheader=AUTHORIZATION: basic {b64}"]
    r = subprocess.run(cmd + args, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        # không in lệnh (có thể chứa token) — chỉ in stderr đã lọc
        raise RuntimeError("git " + " ".join(args[:2]) + " lỗi: " + (r.stderr or r.stdout).replace(token or "@@", "***")[-400:])
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--type", required=True, choices=sorted(R.RULES))
    ap.add_argument("--out", required=True, help="thư mục kết quả (chỉ chứa thứ được phép công khai)")
    ap.add_argument("--status", default="done", choices=sorted(R.STATUSES))
    ap.add_argument("--alias", default=os.environ.get("ALIAS", ""))
    ap.add_argument("--started", default="")
    ap.add_argument("--notes", default="")
    ap.add_argument("--input", action="append", default=[], help="ten|nguon|sha256(tuỳ chọn)")
    ap.add_argument("--deny", action="append", default=[])
    ap.add_argument("--dry", action="store_true", help="chỉ kiểm + tạo MANIFEST, không đẩy")
    a = ap.parse_args()

    alias = a.alias
    if not R.ALIAS_RE.match(alias) or not R.JOB_RE.match(a.job):
        sys.exit("alias/job sai dạng (muse01, J0001)")
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    deny = list(a.deny) + [x for x in os.environ.get("MUSE_DENY", "").split("|") if x]
    errs = R.scan_files(out, a.type, deny)
    if errs:
        print("KHÔNG ĐẨY — sửa các lỗi sau rồi chạy lại:")
        for e in errs:
            print(" -", e)
        sys.exit(2)
    inputs = []
    for s in a.input:
        parts = (s.split("|") + ["", "", ""])[:3]
        inputs.append({"name": parts[0], "source": parts[1], "sha256": parts[2]})
    started = a.started or now()
    man = R.build_manifest(out, a.job, alias, a.type, a.status, started, now(), inputs, a.notes,
                           extra={"python": sys.version.split()[0], "host": os.uname().nodename})
    (out / R.MANIFEST_NAME).write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    m2, e2 = R.check_folder(out, alias, a.job, deny)
    if e2:
        sys.exit("MANIFEST tự kiểm lỗi: " + "; ".join(e2))
    print(f"MANIFEST ok: {len(man['outputs'])} file, status={a.status}")
    if a.dry:
        return

    token = os.environ.get("MUSE_TOKEN", "")
    repo = os.environ.get("MUSE_REPO", "")
    url = os.environ.get("MUSE_REPO_URL") or (f"https://github.com/{repo}.git" if repo else "")
    if not url or (not token and not os.environ.get("MUSE_REPO_URL")):
        sys.exit("thiếu MUSE_REPO / MUSE_TOKEN")
    work = Path(os.environ.get("MUSE_WORK", str(Path.home() / "muse_repo")))
    if not (work / ".git").is_dir():
        if work.exists():
            shutil.rmtree(work)
        git(["clone", url, str(work)], cwd=str(work.parent), token=token, alias=alias)
    else:
        git(["fetch", "origin"], cwd=work, token=token, alias=alias, check=False)
        has = git(["rev-parse", "--verify", "origin/main"], cwd=work, check=False, alias=alias).returncode == 0
        if has:
            git(["checkout", "-B", "main", "origin/main"], cwd=work, alias=alias)

    dest = work / "runs" / alias / a.job
    for attempt in range(6):
        if dest.exists():
            shutil.rmtree(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(out, dest)
        git(["add", "-A", "runs/" + alias + "/" + a.job], cwd=work, alias=alias)
        st = git(["status", "--porcelain"], cwd=work, alias=alias).stdout.strip()
        if st:
            git(["commit", "-q", "-m", f"{alias} {a.job} {a.status}"], cwd=work, alias=alias)
        r = git(["push", "origin", "HEAD:main"], cwd=work, token=token, check=False, alias=alias)
        if r.returncode == 0:
            head = git(["rev-parse", "--short", "HEAD"], cwd=work, alias=alias).stdout.strip()
            print(f"HAND-IN OK commit={head} path=runs/{alias}/{a.job}/ status={a.status}")
            return
        print(f"push lần {attempt + 1} lỗi, thử pull --rebase…")
        git(["pull", "--rebase", "origin", "main"], cwd=work, token=token, check=False, alias=alias)
        time.sleep(3 + attempt * 3)
    sys.exit("push thất bại sau 6 lần")


if __name__ == "__main__":
    main()
