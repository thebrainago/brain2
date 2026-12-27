#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ask.py - "Gemini co tri nho" cho du an giao dich cua Anh. SHADOW MODE: chi tra loi + ghi log,
KHONG vao lenh, KHONG gui Telegram.

Cach dung:
    python ask.py "cau hoi" [--file duong_dan]... [--history N] [--tag ten]
    python ask.py --lesson "noi dung bai hoc"        (them vao memory/lessons.md)
    python ask.py --shadow1 [--lines 40]              (doc bao cao gan nhat, ghi eval/shadow_reports.jsonl)

Tri nho:
    memory/system.md     vai tro + luat cua Anh
    memory/knowledge.md  tom tat he thong
    memory/lessons.md    bai hoc/dinh chinh, nap vao MOI lan goi (cach Gemini "hoc")
    memory/history.jsonl nhat ky hoi-dap, chi ghi them

Khoa API: doc trong tien trinh tu C:\\GrokWork\\gemini_macro\\key.txt (hoac GEMINI_KEY_FILE), khong bao gio in ra.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MEM = os.path.join(HERE, "memory")
EVAL = os.path.join(HERE, "eval")
CALL_LOG = os.path.join(HERE, "calls.log")
VN = dt.timezone(dt.timedelta(hours=7))
MODEL = os.environ.get("GEMINI_MEM_MODEL", "gemini-3.5-flash-lite")
API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
KEY_CANDIDATES = [
    os.environ.get("GEMINI_KEY_FILE") or "",
    r"C:\GrokWork\gemini_macro\key.txt",
    "/home/box/.secrets/gemini_key",
]
MIN_GAP_S = 4.5          # gian cach toi thieu giua 2 lan goi (goi mien phi)
_KEY = ""
_last_call = [0.0]

try:
    import requests
except Exception:  # pragma: no cover
    requests = None

if requests is None:
    import urllib.error
    import urllib.request

    class _Resp:
        def __init__(self, status, content):
            self.status_code = status
            self.content = content

        @property
        def ok(self):
            return 200 <= self.status_code < 300

        @property
        def text(self):
            return self.content.decode("utf-8", "replace")

        def json(self):
            return json.loads(self.content.decode("utf-8"))

    class _RequestsShim:
        @staticmethod
        def post(url, headers=None, json=None, data=None, timeout=30):
            body = None
            h = dict(headers or {})
            if json is not None:
                import json as _j
                body = _j.dumps(json).encode("utf-8")
                h.setdefault("Content-Type", "application/json")
            req = urllib.request.Request(url, data=body, headers=h, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    return _Resp(r.status, r.read())
            except urllib.error.HTTPError as e:
                return _Resp(e.code, e.read())

    requests = _RequestsShim


# ---------------------------------------------------------------- secrets
def load_key():
    global _KEY
    for p in KEY_CANDIDATES:
        try:
            if p and os.path.isfile(p):
                with open(p, "r", encoding="utf-8-sig") as f:
                    k = f.read().strip()
                if k:
                    _KEY = k
                    return k
        except Exception:
            continue
    return ""


_SCRUB = [
    # so tai khoan da biet (ghep chuoi de chinh file nay khong chua so)
    (re.compile("263" + "646" + "760"), "[SO_TK]"),
    (re.compile("434" + "592" + "421"), "[SO_TK]"),
    # email
    (re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"), "[EMAIL]"),
    # khoa Google / OpenAI / token bot Telegram
    (re.compile(r"AIza[0-9A-Za-z_\-]{20,}"), "[KEY]"),
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}"), "[KEY]"),
    (re.compile(r"\b\d{8,10}:[A-Za-z0-9_\-]{30,}\b"), "[TOKEN]"),
    (re.compile(r"-100\d{9,13}"), "[CHAT_ID]"),
    # gan nhan: password/mat khau/token/secret/api key = ...
    (re.compile(r"(?i)\b(password|passwd|pwd|mật khẩu|mat khau|token|secret|api[_\- ]?key|key)\b(\s*[:=]\s*|\s+là\s+|\s+la\s+)\S+"), r"\1\2[AN]"),
    # chuoi dai giong khoa (>= 32 ky tu chu+so, co ca chu va so)
    (re.compile(r"\b(?=[A-Za-z0-9_\-]*\d)(?=[A-Za-z0-9_\-]*[A-Za-z])[A-Za-z0-9_\-]{32,}\b"), "[KEY]"),
]


def scrub(s):
    s = "" if s is None else str(s)
    if _KEY:
        s = s.replace(_KEY, "[KEY]")
    for rx, rep in _SCRUB:
        s = rx.sub(rep, s)
    return s


# ---------------------------------------------------------------- memory io
def read_text(path, default=""):
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            return f.read()
    except Exception:
        return default


def now_vn():
    return dt.datetime.now(VN)


def load_history(n):
    rows = []
    p = os.path.join(MEM, "history.jsonl")
    if n <= 0 or not os.path.isfile(p):
        return rows
    with open(p, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception:
                continue
    rows = [r for r in rows if r.get("answer")]
    return rows[-n:]


def append_jsonl(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def add_lesson(text):
    text = scrub(text.strip())
    if not text:
        return False
    p = os.path.join(MEM, "lessons.md")
    with open(p, "a", encoding="utf-8") as f:
        f.write("- [%s] %s\n" % (now_vn().strftime("%Y-%m-%d %H:%M"), text))
    return True


def build_prompt(question, files=None, history_n=6, extra_system=""):
    system = read_text(os.path.join(MEM, "system.md"))
    knowledge = read_text(os.path.join(MEM, "knowledge.md"))
    lessons = read_text(os.path.join(MEM, "lessons.md"))
    parts = [
        "# VAI TRÒ VÀ LUẬT\n" + system.strip(),
        "# KIẾN THỨC HỆ THỐNG\n" + knowledge.strip(),
        "# BÀI HỌC / ĐÍNH CHÍNH (ưu tiên cao nhất)\n" + (lessons.strip() or "(chưa có)"),
    ]
    hist = load_history(history_n)
    if hist:
        h = []
        for r in hist:
            h.append("Anh: " + str(r.get("question", "")).strip())
            h.append("Em: " + str(r.get("answer", "")).strip())
        parts.append("# HỘI THOẠI GẦN ĐÂY (để hiểu ngữ cảnh)\n" + "\n".join(h))
    for fp in files or []:
        txt = read_text(fp, None)
        if txt is None:
            parts.append("# FILE ĐÍNH KÈM %s: (không đọc được)" % os.path.basename(fp))
            continue
        if len(txt) > 60000:
            txt = txt[-60000:]
        parts.append("# FILE ĐÍNH KÈM: %s\n%s" % (os.path.basename(fp), txt.strip()))
    if extra_system:
        parts.append("# YÊU CẦU RIÊNG\n" + extra_system.strip())
    parts.append("# CÂU HỎI CỦA ANH\n" + question.strip())
    parts.append("Trả lời ngắn gọn bằng tiếng Việt có dấu, đúng theo kiến thức và bài học ở trên.")
    return scrub("\n\n".join(parts))


# ---------------------------------------------------------------- gemini
class GeminiError(Exception):
    def __init__(self, msg, status=None):
        super().__init__(msg)
        self.status = status


def _log_call(status, note=""):
    try:
        with open(CALL_LOG, "a", encoding="utf-8") as f:
            f.write("%s\t%s\t%s\t%s\n" % (now_vn().isoformat(timespec="seconds"), MODEL, status, note))
    except Exception:
        pass


def gemini_call(prompt, timeout=120, max_tokens=2048, temperature=0.2):
    key = load_key()
    if not key:
        raise GeminiError("khong tim thay file khoa API")
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
    }
    headers = {"x-goog-api-key": key, "Content-Type": "application/json"}
    waits = [20, 40, 60]
    attempt = 0
    while True:
        gap = time.time() - _last_call[0]
        if gap < MIN_GAP_S:
            time.sleep(MIN_GAP_S - gap)
        _last_call[0] = time.time()
        try:
            r = requests.post(API.format(model=MODEL), headers=headers, json=body, timeout=timeout)
        except Exception as e:
            _log_call("net_error", type(e).__name__)
            if attempt < len(waits):
                time.sleep(waits[attempt]); attempt += 1; continue
            raise GeminiError("loi mang: %s" % type(e).__name__)
        if r.ok:
            j = r.json()
            cands = j.get("candidates") or []
            if not cands:
                _log_call("no_candidates")
                raise GeminiError("khong co cau tra loi")
            c = cands[0]
            text = "".join(p.get("text", "") for p in (c.get("content") or {}).get("parts", []) if not p.get("thought"))
            usage = j.get("usageMetadata") or {}
            _log_call("ok", "in=%s out=%s" % (usage.get("promptTokenCount"), usage.get("candidatesTokenCount")))
            return scrub(text.strip()), usage
        msg = r.text[:300]
        try:
            msg = r.json().get("error", {}).get("message", msg)
        except Exception:
            pass
        _log_call("http_%s" % r.status_code)
        if r.status_code in (429, 500, 503) and attempt < len(waits):
            time.sleep(waits[attempt]); attempt += 1; continue
        raise GeminiError(scrub(msg), status=r.status_code)


def ask(question, files=None, history_n=6, tag="chat", save=True, extra_system=""):
    prompt = build_prompt(question, files, history_n, extra_system)
    t0 = time.time()
    answer, usage = gemini_call(prompt)
    if save:
        append_jsonl(os.path.join(MEM, "history.jsonl"), {
            "ts": now_vn().isoformat(timespec="seconds"),
            "tag": tag,
            "question": scrub(question),
            "files": [os.path.basename(f) for f in (files or [])],
            "answer": answer,
            "model": MODEL,
            "prompt_chars": len(prompt),
            "tokens_in": usage.get("promptTokenCount"),
            "tokens_out": usage.get("candidatesTokenCount"),
            "secs": round(time.time() - t0, 1),
        })
    return answer


# ---------------------------------------------------------------- shadow "1"
TG_FULL = r"C:\GrokWork\common\tg_full.jsonl"


def shadow1(lines=40):
    rows = []
    with open(TG_FULL, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(line)
    tail = []
    for line in rows[-lines:]:
        try:
            j = json.loads(line)
            tail.append("[%s] %s/%s: %s" % (j.get("ts"), j.get("sym"), j.get("family"), (j.get("short") or j.get("full") or "").strip()))
        except Exception:
            tail.append(line[:500])
    quotes = ""
    for qp in (r"C:\GrokWork\idx_alerts\mt5_quotes.json", r"C:\GrokWork\common\mt5_quotes.json"):
        if os.path.isfile(qp):
            quotes = read_text(qp)[:3000]
            break
    q = ("Dưới đây là các tin/báo cáo gần nhất của hệ thống (mới nhất ở cuối). Hãy viết BÁO CÁO '1' ngắn cho vàng và SP500: "
         "mỗi mã 2-3 dòng gồm vùng giá CFD và hành động cụ thể. Với vàng, nếu dữ liệu có tường quyền chọn, GEX/basis, order flow thì phải dùng; "
         "nếu không có thì ghi rõ thiếu. Nếu dữ liệu đã cũ, nói rõ thời điểm của dữ liệu.\n\n" + "\n".join(tail)
         + (("\n\nGiá CFD/basis hiện tại (mt5_quotes.json):\n" + quotes) if quotes else ""))
    ans = ask(q, history_n=0, tag="shadow1", save=False,
              extra_system="Đây là báo cáo bóng để so sánh sau, không gửi đi đâu.")
    last_ts = None
    try:
        last_ts = json.loads(rows[-1]).get("ts")
    except Exception:
        pass
    rec = {"ts": now_vn().isoformat(timespec="seconds"), "source_last_ts": last_ts, "lines_used": len(tail),
           "report": ans, "model": MODEL, "shadow_mode": True}
    append_jsonl(os.path.join(EVAL, "shadow_reports.jsonl"), rec)
    return ans


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Gemini co tri nho (shadow)")
    ap.add_argument("question", nargs="?", default="")
    ap.add_argument("--file", action="append", default=[])
    ap.add_argument("--history", type=int, default=6)
    ap.add_argument("--tag", default="chat")
    ap.add_argument("--no-save", action="store_true")
    ap.add_argument("--lesson", default=None)
    ap.add_argument("--shadow1", action="store_true")
    ap.add_argument("--lines", type=int, default=40)
    ap.add_argument("--show-prompt", action="store_true", help="in prompt da loc bi mat, khong goi API")
    a = ap.parse_args()
    if a.lesson is not None:
        print("Da them bai hoc." if add_lesson(a.lesson) else "Bai hoc rong, khong them.")
        return 0
    if a.shadow1:
        try:
            print(shadow1(a.lines))
            return 0
        except GeminiError as e:
            print("LOI Gemini: %s" % e); return 2
    if not a.question:
        ap.print_help(); return 1
    if a.show_prompt:
        print(build_prompt(a.question, a.file, a.history)); return 0
    try:
        print(ask(a.question, a.file, a.history, a.tag, save=not a.no_save))
        return 0
    except GeminiError as e:
        print("LOI Gemini: %s" % e); return 2


if __name__ == "__main__":
    sys.exit(main())
