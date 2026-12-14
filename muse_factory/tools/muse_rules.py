#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Luật dùng chung cho nhà máy Muse: kiểm thư mục kết quả + MANIFEST.json.
Dùng ở hai phía: muse_side/hand_in.py (Muse tự kiểm trước khi đẩy) và tools/pull_muse.py (box kiểm lại — phía này mới là quyết định).
Chỉ dùng thư viện chuẩn của Python 3."""
import hashlib
import json
import re
from pathlib import Path

SCHEMA = "muse-manifest/1"
ALIAS_RE = re.compile(r"^muse\d{2,3}$")
JOB_RE = re.compile(r"^J\d{4}$")
STATUSES = {"running", "done", "partial", "failed"}
MB = 1024 * 1024
RULES = {
    # backtest: bảng số + báo cáo + biểu đồ nhỏ
    "backtest": dict(ext={".md", ".csv", ".json", ".txt", ".png", ".log", ".patch"}, max_file=5 * MB, max_total=25 * MB, max_quote_words=None),
    # book: chỉ ghi chú có cấu trúc do Muse tự viết; cấm file sách/ảnh trang; giới hạn trích nguyên văn
    "book": dict(ext={".md", ".json", ".txt", ".csv"}, max_file=200 * 1024, max_total=2 * MB, max_quote_words=250),
    "generic": dict(ext={".md", ".csv", ".json", ".txt", ".png", ".log", ".patch", ".py"}, max_file=5 * MB, max_total=25 * MB, max_quote_words=None),
}
SECRET_RE = re.compile(
    r"(github_pat_[A-Za-z0-9_]{20,}|ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|ghs_[A-Za-z0-9]{20,}"
    r"|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[abp]-[A-Za-z0-9-]{10,})"
)
MANIFEST_NAME = "MANIFEST.json"
REQUIRED = ["schema", "job_id", "alias", "job_type", "status", "started_at", "finished_at", "inputs", "outputs"]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def list_files(root: Path):
    out = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and ".git" not in p.relative_to(root).parts and p.name != MANIFEST_NAME:
            out.append(p.relative_to(root).as_posix())
    return out


def scan_files(root: Path, job_type: str, deny=()):
    """Trả về danh sách lỗi (rỗng = sạch)."""
    errs = []
    rule = RULES.get(job_type)
    if rule is None:
        return [f"job_type không hợp lệ: {job_type}"]
    total = 0
    for rel in list_files(root):
        p = root / rel
        size = p.stat().st_size
        total += size
        if p.suffix.lower() not in rule["ext"]:
            errs.append(f"đuôi file không cho phép với job_type={job_type}: {rel}")
            continue
        if size > rule["max_file"]:
            errs.append(f"file quá lớn ({size} B > {rule['max_file']}): {rel}")
            continue
        if p.suffix.lower() in {".md", ".csv", ".json", ".txt", ".log", ".patch", ".py"}:
            txt = p.read_text(encoding="utf-8", errors="replace")
            if SECRET_RE.search(txt):
                errs.append(f"nghi có token/khóa bí mật trong: {rel}")
            for d in deny:
                if d and d in txt:
                    errs.append(f"chứa chuỗi bị cấm (mật khẩu/đăng nhập) trong: {rel}")
            mq = rule["max_quote_words"]
            if mq and p.suffix.lower() == ".md":
                qw = sum(len(l.split()) for l in txt.splitlines() if l.lstrip().startswith(">"))
                if qw > mq:
                    errs.append(f"trích nguyên văn quá nhiều ({qw} từ trong dòng '>' > {mq}): {rel}")
    if total > rule["max_total"]:
        errs.append(f"tổng dung lượng quá lớn ({total} B > {rule['max_total']})")
    return errs


def build_manifest(root: Path, job_id, alias, job_type, status, started_at, finished_at, inputs, notes="", extra=None):
    outputs = []
    for rel in list_files(root):
        p = root / rel
        outputs.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha256_file(p)})
    man = {
        "schema": SCHEMA, "job_id": job_id, "alias": alias, "job_type": job_type, "status": status,
        "started_at": started_at, "finished_at": finished_at, "inputs": inputs, "outputs": outputs, "notes": notes,
    }
    if extra:
        man.update(extra)
    return man


def check_folder(folder: Path, alias: str, job_id: str, deny=()):
    """Kiểm một thư mục runs/<alias>/<job_id>/. Trả về (manifest|None, errors)."""
    errs = []
    mp = folder / MANIFEST_NAME
    if not mp.is_file():
        return None, ["thiếu MANIFEST.json"]
    try:
        man = json.loads(mp.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        return None, [f"MANIFEST.json không đọc được: {e}"]
    for k in REQUIRED:
        if k not in man:
            errs.append(f"manifest thiếu trường: {k}")
    if errs:
        return man, errs
    if man["schema"] != SCHEMA:
        errs.append(f"schema lạ: {man['schema']}")
    if man["alias"] != alias:
        errs.append(f"manifest.alias={man['alias']} khác thư mục {alias}")
    if man["job_id"] != job_id:
        errs.append(f"manifest.job_id={man['job_id']} khác thư mục {job_id}")
    if not ALIAS_RE.match(alias):
        errs.append(f"alias sai dạng: {alias}")
    if not JOB_RE.match(job_id):
        errs.append(f"job_id sai dạng: {job_id}")
    if man["status"] not in STATUSES:
        errs.append(f"status lạ: {man['status']}")
    if man["job_type"] not in RULES:
        errs.append(f"job_type lạ: {man['job_type']}")
        return man, errs
    listed = {}
    for o in man["outputs"]:
        rel = o.get("path", "")
        if rel.startswith("/") or ".." in Path(rel).parts or rel in listed:
            errs.append(f"đường dẫn output không hợp lệ/trùng: {rel}")
            continue
        listed[rel] = o
        p = folder / rel
        if not p.is_file():
            errs.append(f"output khai trong manifest nhưng không có file: {rel}")
            continue
        if p.stat().st_size != o.get("bytes"):
            errs.append(f"sai kích thước: {rel}")
        if sha256_file(p) != o.get("sha256"):
            errs.append(f"sai sha256: {rel}")
    for rel in list_files(folder):
        if rel not in listed:
            errs.append(f"file thừa không có trong manifest: {rel}")
    if man["status"] in {"done", "partial"} and not man["outputs"]:
        errs.append("status done/partial nhưng outputs rỗng")
    errs += scan_files(folder, man["job_type"], deny)
    return man, errs
