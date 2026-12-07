# -*- coding: utf-8 -*-
import os, sys, io
sys.stdout.reconfigure(encoding="utf-8")
os.environ["FALLBACK_STATE_DIR"] = r"C:\GrokWork\fallback_dev"
for p in (r"C:\GrokWork\common", r"C:\GrokWork\tg_cmd", r"C:\GrokWork\daily_report", r"C:\GrokWork\zone_snapshot", r"C:\GrokWork\zonewatch", r"C:\GrokWork\idx_alerts", r"C:\GrokWork\roll"):
    sys.path.insert(0, p)
import short_msg as SM
SM.FULL_LOG = r"C:\GrokWork\fallback_dev\tg_full_test.jsonl"
import fallback_mode as FB
print("== tg_cmd.report")
import tg_cmd
for a in ("XAU", "US500"): print(tg_cmd.report(a)); print("-")
print("== alert_fmt.render v2_daily (qua clean)")
import alert_fmt as AF
t = FB.text("XAU", label="báo cáo sáng")
r = AF.render("XAU", t, kind="v2_daily"); print(r["action"]); print(r["text"])
print("== alert_fmt.render ke hoach phien (cu, KHONG co gia)")
old = "🧭 BIAS TRƯỚC PHIÊN Á · 13:30\nKHÔNG CÓ: giá cũ, tick cuối 20:02:07, không lập kế hoạch"
r = AF.render("US500", old, kind="alert"); print(r["action"], r.get("family"), r.get("reason")); print(r.get("text"))
r = AF.render("US500", old, kind="alert"); print("lan 2:", r["action"], r.get("reason"))
print("== daily_report.build_message")
import daily_report as DR
for a in ("XAU", "US500"):
    txt = DR.build_message(a)[0]; print(txt); print("-")