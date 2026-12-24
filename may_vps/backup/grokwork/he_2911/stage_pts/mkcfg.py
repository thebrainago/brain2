import json, sys
src, dst, mode = sys.argv[1], sys.argv[2], sys.argv[3]
c = json.load(open(src, encoding="utf-8"))
tp = c["trail_pertrade"]
tp["mode"] = mode
tp["systems"] = {
 "2026112901": {"name": "g2",  "mode": "points", "arm_pts": 5,  "dist_pts": 1},
 "2026112902": {"name": "x1",  "mode": "points", "arm_pts": 5,  "dist_pts": 1},
 "2026112908": {"name": "u13", "mode": "usd",    "arm_usd": 80, "giveback_usd": 10},
 "2026112909": {"name": "u12", "mode": "points", "arm_pts": 25, "dist_pts": 2},
 "2026112910": {"name": "u2",  "mode": "points", "arm_pts": 30, "dist_pts": 2},
 "2026112911": {"name": "up1", "mode": "points", "arm_pts": 30, "dist_pts": 2},
 "2026112912": {"name": "up2", "mode": "points", "arm_pts": 30, "dist_pts": 2},
}
tp["magics"] = [int(k) for k in tp["systems"]]
tp["sl_buf_pts"] = 2
tp["ghi_chu"] = "11/12/2026 21:51 Anh duyet bo REC theo DIEM/USD (brain2 cuoi_tuan/23): systems{magic:{mode points|usd|atr,...}}; xs2/4/6/7/10,V19,IBS,DOW KHONG quan ly; mode off|shadow|live; he_trail.py. Tat nhanh: trail_pertrade.mode=off. Bo cu ATR 1/0.2: he_config.json.bak_20261211_2200"
json.dump(c, open(dst, "w", encoding="utf-8"), indent=4, ensure_ascii=False)
print("ok", mode)
