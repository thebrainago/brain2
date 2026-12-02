# -*- coding: utf-8 -*-
"""sess_times.py (VPS 01/12/2026) - gio tin truoc phien va nhip bias theo gio VN, tu theo DST London / New York.
  Á   06:30 VN co dinh.
  Âu  07:00 gio London = 1 gio truoc London mo cua: mua dong 14:00 VN, mua he 13:00 VN.
  Mỹ  07:30 gio New York = 2 gio truoc NY mo cua: mua dong 19:30 VN, mua he 18:30 VN.
  Phien soi dong: London 08:00 -> New York 16:00, ngay thuong. Nhip bias 15 phut khi soi dong, 30 phut ngoai gio."""
import datetime as dt
from zoneinfo import ZoneInfo
VN = ZoneInfo("Asia/Ho_Chi_Minh"); NY = ZoneInfo("America/New_York"); LON = ZoneInfo("Europe/London")

def _vn(now):
    if now is None: return dt.datetime.now(VN)
    return now.replace(tzinfo=VN) if now.tzinfo is None else now.astimezone(VN)

def sched(sess, now=None):
    """-> datetime gio VN (naive) cua tin truoc phien hom nay."""
    n = _vn(now); d = n.date()
    if sess == "asia": t = dt.datetime(d.year, d.month, d.day, 6, 30, tzinfo=VN)
    elif sess == "eu": t = dt.datetime(d.year, d.month, d.day, 7, 0, tzinfo=LON).astimezone(VN)
    else: t = dt.datetime(d.year, d.month, d.day, 7, 30, tzinfo=NY).astimezone(VN)
    return t.replace(tzinfo=None)

def active(now=None):
    n = _vn(now); lo = n.astimezone(LON); ny = n.astimezone(NY)
    if ny.weekday() >= 5: return False
    return (lo.hour, lo.minute) >= (8, 0) and (ny.hour, ny.minute) < (16, 0) and lo.date() == ny.date()

def bias_interval(now=None):
    return 900 if active(now) else 1800

if __name__ == "__main__":
    for s in ("asia", "eu", "us"): print(s, sched(s).strftime("%H:%M"))
    print("soi dong", active(), "nhip bias", bias_interval(), "s")
