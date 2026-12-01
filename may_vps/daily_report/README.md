# Báo cáo ngày Hệ 29/11 — VPS

Gửi mỗi sáng **07:30 UTC+7** (giờ máy VPS: SE Asia Standard Time, trùng Asia/Saigon) lên hai kênh Telegram:

- `the brain-xau` — vùng/mức vàng, tóm tắt đêm vàng, trạng thái demo phần XAU
- `the brain-sp500` — vùng/mức US500, tóm tắt đêm chỉ số, trạng thái demo phần US500

Tin dùng giá CFD Exness đo lại basis lúc chạy (futures − mid CFD), ghi cả **mức gốc** và **độ lệch đã dùng**. Phong cách tin hiệu có sẵn: tiếng Việt đủ dấu, MUA/BÁN, không ngoặc đơn. Gửi qua `C:\GrokWork\common\tg_route.py` (cùng `tg_config.json` / `tg_routes.json`), `kind=v2_daily` để không bị `alert_fmt` sửa hay chặn.

## File trên VPS

Cài vào `C:\GrokWork\daily_report\` (không ghi đè script cảnh báo `alerts_v2`, `zonewatch`, `watch`, `idx_alerts`).

| File | Việc |
|---|---|
| `daily_report.py` | Quy trình ngắn: kiểm tra RAM → đọc dữ liệu → ghi file tin → gửi |
| `daily_watch.py` | Mỗi 5 phút: tạo/bật lại task nếu mất/tắt; nếu ca 07:30 hôm nay lỗi hoặc bỏ lỡ thì chạy bù |
| `install_tasks.ps1` | Đăng ký `HE-DailyReport` (07:30 hằng ngày) và `HE-DailyReport-Watch` (5 phút + lúc đăng nhập) |

Trạng thái: `state\last_run.json`. Bản tin khô/thử: `out\`. Không commit log, trạng thái, hay token.

## Chạy tay

```
python daily_report.py --dry          # chỉ ghi file, không gửi
python daily_report.py --test         # gửi một tin đánh dấu TIN THỬ tới mỗi kênh
python daily_report.py                # gửi bản tin ngày
```

Không khởi động thêm tiến trình nếu RAM trống dưới 350 MB hoặc commit trên 93%. Không đụng máy nhà, không tắt Fxaurum / Rithmic / Edge / Grok Bot / terminal MT5, không chạy Strategy Tester. Chỉ đọc file engine, Fxaurum, Common\Files\he2911 và journal terminal demo.

## Nguồn dữ liệu (chỉ đọc)

- Mức/vùng: `engine_state.json`, `engine_levels.txt`, `walls.txt` / `walls_history`, `fxa_levels.json`
- Basis sống: `idx_alerts\mt5_quotes.json` do `cfd_quotes.py` / `he_run.py` ghi từ demo Exness 434592421
- Đêm qua (từ 16:00 UTC+7 hôm trước): `engine_signals.csv` (lệnh lớn, quét), lịch sử tường
- Demo: `he_2911\state\status.json`, `he_lots.json`, `Common\Files\he2911\log_*.csv`, journal `Logs\YYYYMMDD.log` của terminal `C:\Program Files\MetaTrader 5`

## Gỡ

`Unregister-ScheduledTask -TaskName HE-DailyReport,HE-DailyReport-Watch -Confirm:$false`


## 01/12 09:00 — tin ngắn
Tin ra kênh giờ chỉ gồm vùng giá CFD và một dòng 👉, dựng bằng `C:\GrokWork\common\short_msg.py` (`plan_text`). Kế hoạch vùng được tính lại lúc chạy, giống tin trước phiên, và không ghi plan.json. Bản đầy đủ cũ (mốc, lệnh lớn, quét, tường, demo) chỉ ghi vào `out/*_full_*.txt`.
