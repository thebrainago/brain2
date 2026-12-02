# -*- coding: utf-8 -*-
"""av2_sysentry.py - PREVIEW ONLY. Dinh dang tin "diem vao he thong" (scalp xs1-xs10 co SL/TP) cho Telegram.
KHONG gui Telegram, KHONG ghi book, KHONG co duong gui. Chi ghi <PREV>\\sysentry_preview.log/.jsonl (PREV = C:\\GrokWork\\alerts_v2\\preview, doi bang env SE_PREVIEW_DIR khi replay).
Nhan cung chieu / nguoc bias chi de gan nhan, khong chan lenh. Bat that (gui) can user dong y: khong lam o day.
v2: them ts / use_bias (id va gio xac dinh khi replay), build_outcome (TP/SL/TIME), build_missed (bo lo khi may tat), mo ta + do manh xs1-xs10.
"""
import os, sys, json, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import av2

PREV_DIR = os.environ.get("SE_PREVIEW_DIR") or av2.PREV
TXT = os.path.join(PREV_DIR, "sysentry_preview.log")
JSL = os.path.join(PREV_DIR, "sysentry_preview.jsonl")

SRC = {
    "xs1": "xs1 vàng chạy trước ES, lệnh lớn đi ngược",
    "xs2": "xs2 cá mập NY + giá hồi EMA",
    "xs3": "xs3 dòng lệnh nhỏ 30 phút quá đà, đánh ngược",
    "xs4": "xs4 mất cân bằng sổ lệnh 15 phút, đánh ngược",
    "xs5": "xs5 giá lệch basis ES, đánh hồi về",
    "xs6": "xs6 lệnh lớn 60 phút cùng chiều",
    "xs7": "xs7 phá đỉnh đáy ngày thất bại",
    "xs8": "xs8 phá đỉnh đáy ngày và tuần có dòng lệnh",
    "xs9": "xs9 lệnh lớn 60 phút đồng pha",
    "xs10": "xs10 quét thanh khoản quá đà + lệnh lớn",
}
# xs6 xs7 xs8: PF thap hon trong backtest -> Yeu; con lai TB. Khong he nao 'Manh' (khong co 3 nhom nguon)
STRENGTH = {"xs1": "TB", "xs2": "TB", "xs3": "TB", "xs4": "TB", "xs5": "TB", "xs6": "Yếu", "xs7": "Yếu", "xs8": "Yếu", "xs9": "TB", "xs10": "TB"}
HOLD = {"xs1": 90, "xs2": 90, "xs3": 90, "xs4": 90, "xs5": 90, "xs6": 90, "xs7": 30, "xs8": 90, "xs9": 90, "xs10": 30}


def _fmt(v):
    return av2.g(v)


def _local(ts):
    """ts: pandas Timestamp UTC hoac None -> datetime gio VN (UTC+7) khong tz"""
    if ts is None: return av2.now()
    import pandas as pd
    t = pd.Timestamp(ts)
    if t.tzinfo is None: t = t.tz_localize("UTC")
    return (t.tz_convert("UTC") + pd.Timedelta(hours=7)).tz_localize(None).to_pydatetime()


def tid_of(system, ts=None):
    n = _local(ts)
    return "%s-%s-%s" % (str(system).upper(), n.strftime("%d%m"), n.strftime("%H%M"))


def _ctx(sym, side, use_bias):
    if use_bias:
        return av2.ctx_flags(sym, side)
    return False, False, None


def build(sym, system, side, entry, sl, tp, hm=None, strength=None, lot_hint=None, ts=None, use_bias=True):
    """-> (text, ok, meta). Khong co side-effect."""
    system = str(system).lower(); sysU = system.upper()
    n = _local(ts)
    hm = hm or n.strftime("%H:%M")
    tid = tid_of(system, ts)
    strength = strength or STRENGTH.get(system, "TB")
    counter, neutral, hb = _ctx(sym, side, use_bias)
    lot = av2.lot_factor(strength, "engine", counter, neutral)
    risk = abs(float(entry) - float(sl))
    rr = abs(float(tp) - float(entry)) / risk if risk else None
    src = SRC.get(system, "hệ %s order-flow" % system)
    ctx = av2.ctx_line(counter, neutral, hb, lot)
    if ctx is None and use_bias:
        ctx = "Bias chưa rõ · chưa đối chiếu cùng hay ngược"
    lines = [
        av2.head_line(sym, "SCALP " + sysU, tid, hm, side),
        "%s · Vào %s · SL %s · TP %s" % (av2.act(side), _fmt(entry), _fmt(sl), _fmt(tp)),
        av2.strength_line(strength, src) + ((" · RR %.1f" % rr) if rr else ""),
        ctx,
        "Tay: vào theo Vào/SL/TP · hết %s phút chưa chạm thì đóng · SL cứng không dời xa · không DCA · lot x%s" % (HOLD.get(system, 90), ("%.2f" % lot).rstrip("0").rstrip(".")),
    ]
    bot = av2.bot_line(tid, "ENTER", sym, side, entry, sl, tp, lot, "SYS:" + sysU, "CFD")
    text = av2.finish(lines, bot)
    ok = av2.validate(text)
    return text, ok, dict(id=tid, lot=lot, counter=counter, neutral=neutral, bias=(hb or {}).get("held"), hm=hm)


def build_outcome(sym, system, side, entry, sl, tp, ev, price, R=None, ts=None, tid=None, late=False):
    """ev: TP | SL | TIME. late=True: nhan 'bao muon vi may tat'."""
    tr = dict(id=tid or tid_of(system), side=side, entry=entry, sl=sl, tp=tp, unit="CFD")
    hm = _local(ts).strftime("%H:%M")
    t = av2.r_followup(sym, tr, ev, hm=hm, price=price, R=R)
    if t and late:
        L = t.split("\n")
        L.insert(2, "Báo muộn vì máy tắt · kết quả theo nến M1 đã đóng")
        t = av2.nopar("\n".join(L))
    return t, (av2.validate(t) if t else False), dict(id=tr["id"], ev=ev)


def build_missed(sym, system, side, ts, why="máy tắt"):
    """Tin ngan: tin hieu bi bo lo (khong dua Vao/SL/TP de tranh vao muon)."""
    n = _local(ts); hm = n.strftime("%H:%M"); tid = tid_of(system, ts)
    lines = [av2.head_line(sym, "SCALP %s · BỎ LỠ" % str(system).upper(), tid, hm, side, "⚪"),
             "%s · tín hiệu lúc %s đã quá hạn vào lệnh · bỏ lỡ khi %s · không vào" % (av2.act(side), hm, why)]
    text = av2.finish(lines, None)
    return text, av2.validate(text), dict(id=tid)


def write(sym, system, kind, text, ok, meta, ts_local=None, extra=None):
    """Ghi preview. KHONG gui."""
    rec = dict(ts=(ts_local or av2.now()).strftime("%Y-%m-%d %H:%M:%S"), sym=sym, type="sysentry", kind=kind, system=system, valid=ok, text=text, sent=False)
    rec.update(meta or {}); rec.update(extra or {})
    os.makedirs(PREV_DIR, exist_ok=True)
    with open(JSL, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    with open(TXT, "a", encoding="utf-8") as f:
        f.write("===== %s | %s | sysentry %s %s | valid=%s | PREVIEW, KHÔNG GỬI\n%s\n" % (rec["ts"], sym, system, kind, ok, text))
    return rec


def preview(sym, system, side, entry, sl, tp, hm=None, strength=None, ts=None, use_bias=True):
    text, ok, meta = build(sym, system, side, entry, sl, tp, hm, strength, ts=ts, use_bias=use_bias)
    write(sym, system, "ENTER", text, ok, meta, _local(ts) if ts is not None else None)
    return text


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        for a in [("XAU", "xs2", "long", 3645.9, 3637.9, 3658.9),
                  ("XAU", "xs1", "short", 3650.1, 3658.1, 3642.1),
                  ("XAU", "xs9", "long", 3640.2, 3630.2, 3658.2)]:
            print(preview(*a)); print("-----")
