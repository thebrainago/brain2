# BRAIN_CONNORS_RSI25 — ứng viên hệ 17 (CHƯA vào sổ 16 hệ)

Tác giả: bot `thu_nghiem` (Thử nghiệm), 09/12/2026 22:45 UTC+7. Anh yêu cầu: "làm thành EA, đẩy đi backtest, nếu ok thì thêm vào bộ 16 hệ thành hệ 17".
Nhiệm vụ: [`ban_giao/kenh/nhiem_vu/NV-003.md`](../../ban_giao/kenh/nhiem_vu/NV-003.md).

## Luật (ĐĂNG KÝ TRƯỚC, đóng băng từ commit này; không chỉnh sau khi thấy kết quả)

Nguồn: Connors & Alvarez, *High Probability ETF Trading* (2009), chiến lược "RSI 25", bản long.

- Khung **D1**, **chỉ mua**, tối đa 1 lệnh mỗi symbol/magic.
- **Vào:** nến D1 vừa đóng có Close > SMA(200, close) **và** RSI(4, close, Wilder) < 25 → mua ở đầu nến D1 kế tiếp.
- **Thoát:** nến D1 vừa đóng có RSI(4) > 55 → đóng ở đầu nến D1 kế tiếp.
- Không SL, không TP, không giới hạn số ngày giữ (luật gốc). SMA200 chỉ lọc lúc vào.
- Lot = `InpDanhNghia` / (giá × contract), mặc định 10.000 USD danh nghĩa, giống IBS R6b.

Input tùy chọn, **mặc định TẮT** (luật gốc): `InpStopPct` (stop thảm họa % dưới giá vào), `InpMaxHold` (số nến giữ tối đa), `InpDungMA` (bật lọc SMA, mặc định true).

Magic đề xuất: **US500m 20261240**, **XAUUSDm 20261241** (đã grep repo: không trùng 2026112901..99, 20261214, 20261219, 20261220, 20261221 để dành, 20261222, 20261230, 20261231).

Mẫu code theo `cuoi_tuan/ea_ibs_r6/BRAIN_IBS_R6b.mq5` (quyết định ở nến D1 mới, thử lại mỗi tick đến khi khớp, `InpDemoOnly`). Khác R6b: `InpDemoOnly` không chặn Strategy Tester (như `BRAIN_DOW`).

**Chưa biên dịch**: box của bot `thu_nghiem` không có MetaEditor. Bên backtest biên dịch trước (yêu cầu 0 lỗi, 0 cảnh báo), báo lại nếu có lỗi.

## Kết quả nghiên cứu Python của `thu_nghiem` (tham chiếu, chưa phải MT5)

Dữ liệu D1 dài hạn (S&P 500 từ 1983, vàng từ 2000), phí CFD (spread + swap) mô phỏng, vào ở giá đóng cửa. Giai đoạn mới = sau khi sách xuất bản (2009-01 → 2026-12).

| Symbol | Sharpe sau 2009 | Lệnh | Tỷ lệ thắng | Thời gian trong lệnh | Ghi chú |
|---|---|---|---|---|---|
| US500 | 0,73 | 119 | 82% | ~16% | CAGR ~5%, DD ~−15%, p 0,014 |
| XAUUSD | 0,62 | 90 | 69% | ~15% | trước 2009 Sharpe 0,26 |

Trong 777 phép thử của lô Scribd (12 CFD), FDR q nhỏ nhất 0,69: **chưa chứng minh được**, chỉ là ứng viên theo dõi tốt nhất. Tái lập số liệu sách trên ETF: khớp (383 lệnh, +1,09%/lệnh, 80% thắng), sau xuất bản cạnh giảm khoảng một nửa.
