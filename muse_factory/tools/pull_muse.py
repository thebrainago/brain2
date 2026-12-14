#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PHÍA BOX: kéo repo công khai "muse", kiểm từng job (MANIFEST, sha256, luật file, tác giả commit, alias trong sổ),
chỉ job hợp lệ mới được chép vào brain2/muse_factory/{ket_qua|ghi_chu_sach}/<job>_<alias>/ và commit.
Dùng:  pull_muse.sh [--push] [--accept-partial] [--dry]
Cấu hình: /home/box/muse_factory/config.json  (xem tools/config.mau.json)
Không bao giờ in mật khẩu/token. Job bị từ chối chỉ được ghi vào pull_report.md, KHÔNG chép vào brain2."""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import muse_rules as R  # noqa: E402

HOME = Path(os.environ.get("MUSE_HOME", "/home/box/muse_factory"))
CFG = json.loads((HOME / "config.json").read_text(encoding="utf-8")) if (HOME / "config.json").exists() else {}


def run(cmd, cwd=None, check=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit("lệnh lỗi: " + " ".join(cmd[:3]) + " :: " + (r.stderr or r.stdout)[-300:])
    return r


def deny_list():
    """Chuỗi cấm xuất hiện trong kết quả: deny_strings + từng 'từ' (>=6 ký tự) trong các file bí mật liệt kê ở deny_from_files (không bao giờ in ra)."""
    out = [x for x in CFG.get("deny_strings", []) if x]
    for fp in CFG.get("deny_from_files", []):
        try:
            txt = Path(fp).read_text(encoding="utf-8")
        except OSError:
            continue
        out += [t for t in re.split(r"[\s:;,|]+", txt) if len(t) >= 6 and not t.isalpha() and "scribd" not in t.lower() and "http" not in t.lower()]
    return out


def roster_aliases():
    p = HOME / "accounts.csv"
    if not p.exists():
        return None
    with open(p, encoding="utf-8", newline="") as f:
        return {row["alias"] for row in csv.DictReader(f)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--push", action="store_true", help="push brain2 sau khi commit")
    ap.add_argument("--accept-partial", action="store_true")
    ap.add_argument("--dry", action="store_true", help="chỉ kiểm, không chép/commit")
    ap.add_argument("--force", action="store_true", help="kiểm lại cả job đã nhận trước đó")
    a = ap.parse_args()

    repo = CFG.get("muse_repo", "")
    url = CFG.get("muse_repo_url") or (f"https://github.com/{repo}.git" if repo else "")
    if not url or "OWNER" in url:
        sys.exit("Chưa đặt muse_repo trong " + str(HOME / "config.json") + " (dạng: tai-khoan-github/muse). Xem ANH_LAM.md.")
    b2 = Path(CFG.get("brain2_dir", "/workspace/brain2_muse"))
    clone = HOME / "muse_clone"
    if not (clone / ".git").is_dir():
        if clone.exists():
            shutil.rmtree(clone)
        run(["git", "clone", "-q", url, str(clone)])
    else:
        run(["git", "fetch", "-q", "origin"], cwd=clone)
    if run(["git", "rev-parse", "--verify", "origin/main"], cwd=clone, check=False).returncode != 0:
        print("repo muse chưa có commit nào.")
        return
    run(["git", "checkout", "-q", "-B", "main", "origin/main"], cwd=clone)

    # commit nào do alias X nhưng đụng thư mục alias khác => đánh dấu nhiễm
    tainted = set()
    log = run(["git", "log", "--format=@@%H|%ae", "--name-only", "origin/main"], cwd=clone).stdout
    cur_author = None
    for line in log.splitlines():
        if line.startswith("@@"):
            cur_author = line.split("|", 1)[1].strip()
        elif line.startswith("runs/"):
            parts = line.split("/")
            if len(parts) >= 3 and cur_author != f"{parts[1]}@muse.invalid":
                tainted.add((parts[1], parts[2]))

    state_p = HOME / "pulled.json"
    state = json.loads(state_p.read_text()) if state_p.exists() else {}
    roster = roster_aliases()
    runs = clone / "runs"
    accepted, rejected, skipped, running, failed = [], [], [], [], []
    for adir in sorted(runs.glob("*")) if runs.exists() else []:
        for jdir in sorted(adir.glob("*")):
            if not jdir.is_dir():
                continue
            alias, job = adir.name, jdir.name
            key = f"{alias}/{job}"
            head = run(["git", "log", "-1", "--format=%H", "--", f"runs/{alias}/{job}"], cwd=clone).stdout.strip()
            if not a.force and state.get(key) == head:
                skipped.append(key)
                continue
            deny = deny_list()
            man, errs = R.check_folder(jdir, alias, job, deny)
            if (alias, job) in tainted:
                errs.append("có commit của tài khoản khác (author) đụng vào thư mục này")
            if roster is not None and alias not in roster:
                errs.append("alias không có trong sổ tài khoản accounts.csv")
            jobfiles = sorted((b2 / "muse_factory" / "jobs").glob(f"{job}_*.md"))
            jtype_job = None
            if not jobfiles:
                errs.append("job không có trong brain2/muse_factory/jobs/")
            else:
                m = re.search(r"^- loai: *(\S+)", jobfiles[0].read_text(encoding="utf-8"), re.M)
                jtype_job = m.group(1) if m else None
                if man and jtype_job and man.get("job_type") != jtype_job:
                    errs.append(f"job_type manifest={man.get('job_type')} khác file job={jtype_job}")
            if errs:
                rejected.append((key, errs))
                continue
            st = man["status"]
            if st == "running":
                running.append(key)
                continue
            if st == "failed" or (st == "partial" and not a.accept_partial):
                failed.append((key, st, man.get("notes", "")[:200]))
                state[key] = head
                continue
            sub = "ghi_chu_sach" if man["job_type"] == "book" else "ket_qua"
            dest = b2 / "muse_factory" / sub / f"{job}_{alias}"
            if not a.dry:
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(jdir, dest)
                jf = jobfiles[0]
                t = jf.read_text(encoding="utf-8")
                t = re.sub(r"^- status: .*$", f"- status: {'done' if st == 'done' else 'partial'}", t, flags=re.M)
                if "- ket_qua:" not in t:
                    t = re.sub(r"^(- status: .*)$", r"\1\n- ket_qua: muse_factory/%s/%s_%s/" % (sub, job, alias), t, count=1, flags=re.M)
                jf.write_text(t, encoding="utf-8")
                run(["git", "add", "muse_factory"], cwd=b2)
                run(["git", "-c", "user.name=thebrainago", "-c", "user.email=thebrainago@users.noreply.github.com", "commit", "-q", "-m",
                     f"Muse: nhận kết quả {job} từ {alias} ({st}, {len(man['outputs'])} file, đã kiểm manifest)"], cwd=b2, check=False)
                state[key] = head
            accepted.append(f"{key} -> muse_factory/{sub}/{job}_{alias}/ ({st})")

    if not a.dry:
        state_p.write_text(json.dumps(state, indent=1))
        if a.push and accepted:
            run(["git", "pull", "-q", "--rebase", "origin", "main"], cwd=b2)
            run(["git", "push", "-q", "origin", "HEAD:main"], cwd=b2)
    lines = [f"nhận: {len(accepted)} | từ chối: {len(rejected)} | đang chạy: {len(running)} | failed/partial: {len(failed)} | đã nhận trước: {len(skipped)}"]
    lines += [f"  + {x}" for x in accepted] + [f"  ~ chạy: {x}" for x in running]
    lines += [f"  ! {k}: {s} {n}" for k, s, n in failed]
    for k, e in rejected:
        lines.append(f"  X TỪ CHỐI {k}:")
        lines += [f"      - {x}" for x in e]
    out = "\n".join(lines)
    print(out)
    (HOME / "pull_report.md").write_text("# Báo cáo pull_muse\n\n```\n" + out + "\n```\n", encoding="utf-8")


if __name__ == "__main__":
    main()
