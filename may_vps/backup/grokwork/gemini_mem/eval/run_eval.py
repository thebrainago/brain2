#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""run_eval.py - chay bo cau kiem tra eval/quiz.jsonl tren Gemini co tri nho, cham tu dong bang tu khoa/su kien.
Khong ghi vao memory/history.jsonl (dung --no-save) de bai kiem tra khong lam nhieu tri nho.
Ket qua tho: eval/answers_<nhan>.jsonl. Cham lai (khong goi API): python run_eval.py --score eval/answers_<nhan>.jsonl
"""
import argparse, datetime as dt, json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import ask  # noqa

VN = dt.timezone(dt.timedelta(hours=7))


def norm(s):
    s = (s or "").lower().replace("\u00a0", " ")
    s = s.replace("**", "").replace("*", "")
    return s


def hit(pattern, text):
    for alt in pattern.split("|"):
        alt = alt.strip()
        if not alt:
            continue
        try:
            if re.search(alt, text):
                return True
        except re.error:
            if alt in text:
                return True
    return False


def grade(item, answer):
    t = norm(answer)
    missing = []
    for p in item.get("all", []):
        if not hit(p, t):
            missing.append(p)
    for key in ("groups", "groups2", "groups3"):
        for g in item.get(key, []):
            if not any(hit(p, t) for p in g):
                missing.append("(" + " / ".join(g) + ")")
    bad = [p for p in item.get("forbid", []) if hit(p, t)]
    ok = not missing and not bad
    return ok, missing, bad


def load_quiz():
    out = []
    with open(os.path.join(HERE, "quiz.jsonl"), encoding="utf-8") as f:
        for line in f:
            if line.strip():
                out.append(json.loads(line))
    return out


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default=dt.datetime.now(VN).strftime("%Y%m%d_%H%M"))
    ap.add_argument("--score", default=None, help="cham lai file answers co san, khong goi API")
    ap.add_argument("--only", default=None, help="danh sach id, vd q01,q05")
    a = ap.parse_args()
    quiz = load_quiz()
    if a.only:
        ids = set(a.only.split(","))
        quiz = [q for q in quiz if q["id"] in ids]
    answers = {}
    if a.score:
        path = a.score
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    j = json.loads(line); answers[j["id"]] = j
    else:
        path = os.path.join(HERE, "answers_%s.jsonl" % a.label)
        with open(path, "w", encoding="utf-8") as f:
            for q in quiz:
                try:
                    ans = ask.ask(q["q"] + "\n(Trả lời ngắn, tối đa 5 dòng.)", history_n=0, save=False)
                    err = None
                except ask.GeminiError as e:
                    ans, err = "", str(e)
                j = {"id": q["id"], "q": q["q"], "answer": ans, "error": err}
                answers[q["id"]] = j
                f.write(json.dumps(j, ensure_ascii=False) + "\n"); f.flush()
    n_ok = 0
    res = []
    for q in quiz:
        ans = answers.get(q["id"], {}).get("answer", "")
        ok, missing, bad = grade(q, ans)
        n_ok += ok
        res.append((q, ans, ok, missing, bad))
        print("%s %s %s" % (q["id"], "DAT" if ok else "TRUOT", "" if ok else "thieu=%s cam=%s" % (missing, bad)))
    print("DIEM %d/%d" % (n_ok, len(quiz)))
    summ = os.path.join(HERE, "score_%s.json" % (a.label if not a.score else os.path.basename(path).replace("answers_", "").replace(".jsonl", "")))
    with open(summ, "w", encoding="utf-8") as f:
        json.dump({"score": n_ok, "total": len(quiz), "answers_file": os.path.basename(path),
                   "items": [{"id": q["id"], "auto_ok": ok, "missing": m, "forbid": b} for q, _, ok, m, b in res]}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
