#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gemini_macro.py - Tom tat tin vi mo truoc phien cho vang (XAU) va SP500 (US500).

SHADOW MODE: chi ghi file vao thu muc out/, khong gui di dau ca.

Cach dung:
    python gemini_macro.py --session next        (mac dinh: phien ke tiep)
    python gemini_macro.py --session asia|eu|us

Khoa API: doc trong tien trinh tu file (khong bao gio in ra):
    bien moi truong GEMINI_KEY_FILE, hoac key.txt canh script,
    hoac /home/box/.secrets/gemini_key (may box).

Nguon tin:
    1) Thu Gemini + Google Search grounding truoc.
    2) Neu grounding bi tu choi (goi mien phi hien khong co grounding -> 429),
       tu tai tin Google News RSS + lich kinh te ForexFactory + bai phat bieu Fed,
       roi nho Gemini tom tat tu cac tin do (khong can grounding).
"""
import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

try:
    import requests
except Exception:  # pragma: no cover
    requests = None

if requests is None:
    # Du phong khi may khong co requests: dung urllib (thu vien chuan), cung giao dien toi thieu.
    import urllib.error
    import urllib.parse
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

        def raise_for_status(self):
            if not self.ok:
                raise RuntimeError("HTTP %s" % self.status_code)

    class _RequestsShim:
        class utils:
            @staticmethod
            def quote(s):
                return urllib.parse.quote(s)

        @staticmethod
        def _do(req, timeout):
            try:
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    return _Resp(r.status, r.read())
            except urllib.error.HTTPError as e:
                return _Resp(e.code, e.read())

        @classmethod
        def get(cls, url, headers=None, timeout=30):
            return cls._do(urllib.request.Request(url, headers=headers or {}), timeout)

        @classmethod
        def post(cls, url, headers=None, json=None, data=None, timeout=30):
            h = dict(headers or {})
            if json is not None:
                import json as _j
                body = _j.dumps(json).encode("utf-8")
                h.setdefault("Content-Type", "application/json")
            elif data is not None:
                body = urllib.parse.urlencode(data).encode("utf-8")
                h.setdefault("Content-Type", "application/x-www-form-urlencoded")
            else:
                body = None
            return cls._do(urllib.request.Request(url, data=body, headers=h, method="POST"), timeout)

    requests = _RequestsShim

VN = dt.timezone(dt.timedelta(hours=7))
API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-flash-lite-latest", "gemini-3.5-flash"]
HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) gemini_macro/1.0", "Accept": "*/*"}

SESSION_NAMES = {"asia": "phiên Á", "eu": "phiên Âu", "us": "phiên Mỹ"}
SESSION_START = {"asia": dt.time(7, 0), "eu": dt.time(14, 0), "us": dt.time(20, 30)}

_KEY = ""


def redact(s):
    s = str(s)
    if _KEY:
        s = s.replace(_KEY, "***")
    return s


def load_key():
    global _KEY
    cands = []
    if os.environ.get("GEMINI_KEY_FILE"):
        cands.append(os.environ["GEMINI_KEY_FILE"])
    cands.append(os.path.join(HERE, "key.txt"))
    cands.append("/home/box/.secrets/gemini_key")
    for p in cands:
        try:
            if os.path.isfile(p):
                with open(p, "r", encoding="utf-8-sig") as f:
                    k = f.read().strip()
                if k:
                    _KEY = k
                    return k
        except Exception:
            continue
    return ""


def next_session(now):
    """Phien ke tiep sau thoi diem now (bo qua thu 7, chu nhat)."""
    for d in range(0, 6):
        day = (now + dt.timedelta(days=d)).date()
        if day.weekday() >= 5:
            continue
        for s in ("asia", "eu", "us"):
            start = dt.datetime.combine(day, SESSION_START[s], VN)
            if start > now:
                return s, start
    return "asia", now


def session_start_for(session, now):
    for d in range(0, 6):
        day = (now + dt.timedelta(days=d)).date()
        if day.weekday() >= 5:
            continue
        start = dt.datetime.combine(day, SESSION_START[session], VN)
        if start > now - dt.timedelta(hours=3):
            return start
    return now


class GeminiError(Exception):
    def __init__(self, msg, status=None, code=None):
        super().__init__(msg)
        self.status = status
        self.code = code


def gemini_call(key, model, prompt, grounding, timeout=120):
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.3, "maxOutputTokens": 4096},
    }
    if grounding:
        body["tools"] = [{"google_search": {}}]
    headers = {"x-goog-api-key": key, "Content-Type": "application/json"}
    r = requests.post(API.format(model=model), headers=headers, json=body, timeout=timeout)
    if not r.ok:
        code = None
        msg = r.text[:500]
        try:
            e = r.json().get("error", {})
            code = e.get("status")
            msg = e.get("message", msg)
        except Exception:
            pass
        raise GeminiError(redact(msg), status=r.status_code, code=code)
    j = r.json()
    cands = j.get("candidates") or []
    if not cands:
        raise GeminiError("no candidates", status=200)
    c = cands[0]
    text = "".join(p.get("text", "") for p in (c.get("content") or {}).get("parts", []) if not p.get("thought"))
    gm = c.get("groundingMetadata") or {}
    meta = {
        "model_version": j.get("modelVersion"),
        "finish_reason": c.get("finishReason"),
        "usage": j.get("usageMetadata"),
        "search_queries": gm.get("webSearchQueries") or [],
        "grounding_chunks": len(gm.get("groundingChunks") or []),
    }
    return text.strip(), meta


def _get(url, timeout=30):
    r = requests.get(url, headers=UA, timeout=timeout)
    r.raise_for_status()
    return r.content


def _clean(t):
    t = html.unescape(re.sub(r"<[^>]+>", " ", t or ""))
    return re.sub(r"\s+", " ", t).strip()


def fetch_google_news(query, hours_back, now, limit=25):
    url = ("https://news.google.com/rss/search?q=" + requests.utils.quote(query + " when:2d")
           + "&hl=en-US&gl=US&ceid=US:en")
    out = []
    root = ET.fromstring(_get(url))
    for it in root.findall(".//item"):
        title = _clean(it.findtext("title"))
        try:
            pub = parsedate_to_datetime(it.findtext("pubDate")).astimezone(VN)
        except Exception:
            continue
        age_h = (now - pub).total_seconds() / 3600
        if age_h > hours_back or age_h < -1:
            continue
        out.append({"time_vn": pub.strftime("%d/%m %H:%M"), "title": title, "_age": age_h})
    out.sort(key=lambda x: x["_age"])
    for o in out:
        o.pop("_age", None)
    return out[:limit]


def fetch_fed_speeches(now, hours_back=96, limit=8):
    out = []
    root = ET.fromstring(_get("https://www.federalreserve.gov/feeds/speeches.xml").lstrip(b"\xef\xbb\xbf"))
    for it in root.findall(".//item"):
        try:
            pub = parsedate_to_datetime(it.findtext("pubDate")).astimezone(VN)
        except Exception:
            continue
        if (now - pub).total_seconds() / 3600 > hours_back:
            continue
        out.append({"time_vn": pub.strftime("%d/%m %H:%M"), "title": _clean(it.findtext("title"))})
    return out[:limit]


def fetch_calendar(now, start, notes):
    """Lich ForexFactory: tuan nay + tuan sau (neu co)."""
    data = []
    for wk in ("thisweek", "nextweek"):
        try:
            data += json.loads(_get("https://nfs.faireconomy.media/ff_calendar_%s.json" % wk))
        except Exception as e:
            notes.append("lich %s khong tai duoc (%s)" % (wk, type(e).__name__))
    lo = now - dt.timedelta(hours=12)
    span = 4 if (now.weekday() >= 5 or (start.date() - now.date()).days >= 2) else 1
    hi = (start + dt.timedelta(days=span)).replace(hour=23, minute=59)
    out = []
    seen = set()
    for e in data:
        if e.get("country") not in ("USD", "CNY", "EUR", "All"):
            continue
        if e.get("impact") not in ("High", "Medium"):
            continue
        try:
            t = dt.datetime.fromisoformat(e["date"]).astimezone(VN)
        except Exception:
            continue
        if not (lo <= t <= hi):
            continue
        k = (e.get("title"), e.get("date"))
        if k in seen:
            continue
        seen.add(k)
        out.append({
            "time_vn": t.strftime("%a %d/%m %H:%M"),
            "country": e.get("country"),
            "impact": e.get("impact"),
            "title": e.get("title"),
            "forecast": e.get("forecast"),
            "previous": e.get("previous"),
        })
    # Neu ForexFactory khong co su kien sap toi (vd cuoi tuan, lich tuan sau chua dang),
    # lay them lich Investing.com (gio VN, chi My, muc trung binh/cao).
    if not any(True for e in out if True):
        pass
    future = [e for e in out]
    try:
        inv = fetch_investing_calendar(lo, hi)
        if inv:
            notes.append("lich Investing.com: %d su kien" % len(inv))
        have = set()
        merged = list(inv)
        for e in out:
            merged.append(e)
        merged.sort(key=lambda e: e.get("_t", ""))
        for e in merged:
            e.pop("_t", None)
        return merged
    except Exception as e:
        notes.append("lich Investing.com loi (%s)" % type(e).__name__)
        return out


def fetch_investing_calendar(lo, hi):
    form = [("country[]", "5"), ("importance[]", "2"), ("importance[]", "3"),
            ("dateFrom", lo.strftime("%Y-%m-%d")), ("dateTo", hi.strftime("%Y-%m-%d")),
            ("timeZone", "27"), ("timeFilter", "timeRemain"), ("currentTab", "custom"), ("limit_from", "0")]
    r = None
    for attempt in range(3):
        r = requests.post("https://www.investing.com/economic-calendar/Service/getCalendarFilteredData",
                          headers={**UA, "X-Requested-With": "XMLHttpRequest"}, data=form, timeout=30)
        if r.ok:
            break
        time.sleep(3)
    r.raise_for_status()
    data = r.json().get("data", "")
    out = []
    for row in re.findall(r"<tr[^>]*>.*?</tr>", data, flags=re.S):
        m = re.search(r'data-event-datetime="(\d{4})/(\d{2})/(\d{2}) (\d{2}):(\d{2})', row)
        if not m:
            continue
        t = dt.datetime(*[int(x) for x in m.groups()], tzinfo=VN)
        if not (lo <= t <= hi):
            continue
        name = re.search(r'data-name\s*=\s*"([^"]+)"', row)
        if not name:
            continue
        title = html.unescape(name.group(1)).strip()
        per = re.search(r'class="left event"[^>]*>\s*<a[^>]*>(.*?)</a>', row, flags=re.S)
        if per:
            mm = re.search(r"\(([^()]*)\)\s*$", _clean(per.group(1)))
            if mm:
                title += " (%s)" % mm.group(1)
        imp = len(re.findall(r"grayFullBullishIcon", row))
        fc = re.search(r'id="eventForecast_\d+"[^>]*>(.*?)</td>', row, flags=re.S)
        pv = re.search(r'id="eventPrevious_\d+"[^>]*>(.*?)</td>', row, flags=re.S)
        ac = re.search(r'id="eventActual_\d+"[^>]*>(.*?)</td>', row, flags=re.S)
        item = {
            "time_vn": t.strftime("%a %d/%m %H:%M"),
            "country": "USD",
            "impact": "High" if imp >= 3 else "Medium",
            "title": title,
            "forecast": _clean(fc.group(1)) if fc else "",
            "previous": _clean(pv.group(1)) if pv else "",
            "_t": t.isoformat(),
        }
        if ac and _clean(ac.group(1)):
            item["actual"] = _clean(ac.group(1))
        out.append(item)
    return out


def gather_sources(now, start, notes):
    weekend = now.weekday() >= 5 or (start.date() - now.date()).days >= 2
    back = 60 if weekend else 36
    src = {}
    jobs = [
        ("gold_news", lambda: fetch_google_news("gold price OR XAU USD", back, now)),
        ("sp500_news", lambda: fetch_google_news("S&P 500 OR stock market OR Wall Street", back, now)),
        ("macro_news", lambda: fetch_google_news(
            "Federal Reserve OR Treasury yields OR US dollar OR inflation OR jobs report OR geopolitics", back, now, 30)),
        ("week_ahead", lambda: fetch_google_news("week ahead economic calendar OR Fed speakers this week", back, now, 12)),
        ("fed_speeches", lambda: fetch_fed_speeches(now)),
        ("calendar", lambda: fetch_calendar(now, start, notes)),
    ]
    for name, fn in jobs:
        try:
            src[name] = fn()
        except Exception as e:
            src[name] = []
            notes.append("nguon %s loi: %s" % (name, redact(type(e).__name__ + ": " + str(e))[:200]))
    return src


RULES = """YÊU CẦU ĐẦU RA (bắt buộc):
- Viết bằng tiếng Việt có dấu, câu ngắn, dễ hiểu, không dùng thuật ngữ khó.
- Tối đa khoảng 4 dòng cho VÀNG và 4 dòng cho SP500.
- Ghi giờ theo giờ Việt Nam (UTC+7), dạng "20:30".
- Không liệt kê nguồn, không đường link, không ký hiệu máy đọc.
- Mỗi phần kết thúc bằng đúng một dòng bắt đầu bằng "Ảnh hưởng dự kiến:" rồi ghi tăng / giảm / trung lập và lý do vài chữ.
- Nếu không có tin quan trọng thì nói thẳng là không có tin lớn, dự kiến trung lập.
- Chỉ trả về đúng nội dung tóm tắt, không thêm lời mở đầu.

Mẫu:
VÀNG:
- ...
- ...
Ảnh hưởng dự kiến: ...
SP500:
- ...
- ...
Ảnh hưởng dự kiến: ..."""


def build_prompt_grounded(session, start, now):
    return f"""Bây giờ là {now:%H:%M} ngày {now:%d/%m/%Y} giờ Việt Nam (UTC+7).
Sắp tới là {SESSION_NAMES[session]}, bắt đầu khoảng {start:%H:%M} ngày {start:%d/%m/%Y} giờ Việt Nam.
Hãy dùng Google Search để tìm các tin và sự kiện kinh tế quan trọng trong khoảng 12 giờ vừa qua và khoảng 8 giờ sắp tới (nếu đang cuối tuần thì tính đến hết phiên kế tiếp), có ảnh hưởng tới giá VÀNG (XAU/USD) và chỉ số SP500 (US500):
phát biểu của quan chức Fed, số liệu Mỹ như CPI, PCE, việc làm/NFP, PMI, GDP, doanh số bán lẻ, lợi suất trái phiếu Mỹ, chỉ số đô la DXY, địa chính trị, và diễn biến giá gần nhất của vàng và SP500.
Nếu thị trường đang nghỉ cuối tuần hoặc ngày lễ thì nói rõ và nêu các sự kiện đáng chú ý của phiên kế tiếp.

{RULES}"""


def build_prompt_sources(session, start, now, src):
    return f"""Bây giờ là {now:%H:%M} ngày {now:%d/%m/%Y} giờ Việt Nam (UTC+7).
Sắp tới là {SESSION_NAMES[session]}, bắt đầu khoảng {start:%H:%M} ngày {start:%d/%m/%Y} giờ Việt Nam.
Dưới đây là các tiêu đề tin tức (giờ Việt Nam) và lịch kinh tế đã thu thập. Chỉ dựa vào các tin này, không bịa thêm số liệu hay sự kiện.
Hãy chọn những tin quan trọng nhất cho giá VÀNG (XAU/USD) và chỉ số SP500 (US500): Fed, số liệu Mỹ (CPI, PCE, NFP, PMI...), lợi suất trái phiếu, đồng đô la, địa chính trị.
Nếu thị trường đang nghỉ cuối tuần hoặc ngày lễ thì nói rõ và nêu các sự kiện đáng chú ý của phiên kế tiếp.
Lưu ý: tiêu đề có thể là bài nhận định chung; bỏ qua tin quảng cáo, tin về cổ phiếu lẻ không liên quan.
BẮT BUỘC: lấy từ mục "calendar" trong dữ liệu 1-3 sự kiện Mỹ quan trọng nhất sắp tới (ưu tiên mức High, ví dụ biên bản họp Fed, số đơn xin trợ cấp thất nghiệp, PMI, CPI, việc làm) và ghi thành một dòng trong phần SP500, kèm ngày và giờ Việt Nam. Chép CHÍNH XÁC giờ "time_vn" của đúng sự kiện đó, không lấy giờ của sự kiện khác, không tự đổi giờ. Viết tên sự kiện và ngày bằng tiếng Việt (ví dụ "thứ Tư 30/12 lúc 21:45"), không chép nguyên dạng tiếng Anh như "Wed", "High". Không nói về "cắt giảm lãi suất" nếu tin tức cho thấy Fed đang theo hướng tăng lãi suất.
Nếu đang cuối tuần, nói ngắn gọn thị trường đang nghỉ và nêu điều đáng chú ý cho phiên kế tiếp.

DỮ LIỆU:
{json.dumps(src, ensure_ascii=False, indent=1)}

{RULES}"""


def tidy(text):
    t = text.strip()
    t = re.sub(r"```[a-zA-Z]*\s*|\s*```", "", t).strip()
    t = t.replace("**", "")
    return t


def looks_valid(text):
    u = (text or "").upper()
    return bool(text) and "Ảnh hưởng dự kiến" in text and "VÀNG" in u and ("SP500" in u or "S&P" in u)


def run(args):
    now = dt.datetime.now(VN)
    if args.session == "next":
        session, start = next_session(now)
    else:
        session = args.session
        start = session_start_for(session, now)

    result = {
        "status": "error",
        "generated_at_vn": now.isoformat(timespec="seconds"),
        "session": session,
        "session_start_vn": start.isoformat(timespec="minutes"),
        "mode": None,
        "model": None,
        "grounding_used": False,
        "summary": "",
        "notes": [],
        "shadow_mode": True,
    }
    notes = result["notes"]

    key = load_key()
    if not key:
        notes.append("khong tim thay file khoa API")
        return result

    models = [args.model] if args.model else MODELS

    if not args.no_grounding:
        prompt = build_prompt_grounded(session, start, now)
        for m in models:
            try:
                text, meta = gemini_call(key, m, prompt, grounding=True)
                text = tidy(text)
                if looks_valid(text):
                    result.update(status="ok", mode="google_search_grounding", model=m,
                                  grounding_used=True, summary=text, gemini_meta=meta)
                    return result
                notes.append("grounding %s: tra ve khong dung dinh dang" % m)
            except GeminiError as e:
                notes.append(("grounding %s: HTTP %s %s" % (m, e.status, e.code or "")).strip())
                if e.status in (429, 403):
                    break
            except Exception as e:
                notes.append("grounding %s: %s" % (m, type(e).__name__))
        notes.append("Google Search grounding khong dung duoc, chuyen sang tu tai tin cong khai")

    src = gather_sources(now, start, notes)
    result["sources_count"] = {k: len(v) for k, v in src.items()}
    if sum(len(v) for v in src.values()) == 0:
        notes.append("khong tai duoc tin nao tu nguon cong khai")
        return result
    prompt = build_prompt_sources(session, start, now, src)
    for m in models:
        for attempt in range(2):
            try:
                text, meta = gemini_call(key, m, prompt, grounding=False)
                text = tidy(text)
                if text:
                    ok = looks_valid(text)
                    result.update(status="ok" if ok else "ok_format_warning",
                                  mode="public_news_plus_gemini", model=m,
                                  grounding_used=False, summary=text, gemini_meta=meta)
                    if not ok:
                        notes.append("tom tat khong dung dinh dang mong doi")
                    return result
                notes.append("%s: tra ve rong" % m)
                break
            except GeminiError as e:
                notes.append(("%s: HTTP %s %s" % (m, e.status, e.code or "")).strip())
                if e.status in (429, 500, 503) and attempt == 0:
                    time.sleep(20)
                    continue
                break
            except Exception as e:
                notes.append("%s: %s" % (m, type(e).__name__))
                break
    return result


def write_outputs(result, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    stamp = dt.datetime.now(VN).strftime("%Y%m%d_%H%M")
    base = "gemini_macro_%s_%s" % (result["session"], stamp)
    ss = result["session_start_vn"]
    header = "Tin vĩ mô trước %s (%s/%s %s giờ VN)" % (
        SESSION_NAMES.get(result["session"], result["session"]), ss[8:10], ss[5:7], ss[11:16])
    if result["status"].startswith("ok"):
        txt = header + "\n" + result["summary"].strip() + "\n"
    else:
        txt = header + "\nChưa lấy được tóm tắt tin vĩ mô (lỗi: " + "; ".join(result["notes"])[-300:] + ")\n"
    txt = redact(txt)
    paths = []
    for name in (base + ".txt", "latest.txt"):
        p = os.path.join(out_dir, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(txt)
        paths.append(p)
    js = redact(json.dumps(result, ensure_ascii=False, indent=2))
    for name in (base + ".json", "latest.json"):
        p = os.path.join(out_dir, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(js)
        paths.append(p)
    result["_text"] = txt
    return paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", default="next", choices=["next", "asia", "eu", "us"])
    ap.add_argument("--out-dir", default=os.path.join(HERE, "out"))
    ap.add_argument("--model", default=None)
    ap.add_argument("--no-grounding", action="store_true", help="bo qua buoc thu grounding")
    args = ap.parse_args()
    try:
        result = run(args)
    except Exception as e:
        now = dt.datetime.now(VN)
        sess = args.session if args.session != "next" else next_session(now)[0]
        result = {
            "status": "error",
            "generated_at_vn": now.isoformat(timespec="seconds"),
            "session": sess,
            "session_start_vn": now.isoformat(timespec="minutes"),
            "mode": None, "model": None, "grounding_used": False, "summary": "",
            "notes": ["loi khong mong doi: " + redact(type(e).__name__ + ": " + str(e))[:300]],
            "shadow_mode": True,
        }
    try:
        paths = write_outputs(result, args.out_dir)
    except Exception as e:
        print("khong ghi duoc file ket qua:", redact(e))
        return 1
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(result["_text"])
    print("status:", result["status"], "| mode:", result["mode"], "| model:", result["model"])
    if result["notes"]:
        print("notes:", redact(" | ".join(result["notes"])))
    print("files:", ", ".join(paths))
    return 0 if result["status"].startswith("ok") else 2


if __name__ == "__main__":
    sys.exit(main())
