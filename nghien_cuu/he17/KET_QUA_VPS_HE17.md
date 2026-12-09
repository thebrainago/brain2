# Hệ 17 (Connors RSI25) — kết quả backtest độc lập của VPS (NV-003)

Ngày: 09/12/2026, bot VPS. Luật đóng băng theo `cuoi_tuan/ea_connors_rsi25/README.md` (D1, chỉ mua, Close > SMA200 và RSI(4, Wilder) < 25 thì vào ở đầu nến kế tiếp, RSI(4) > 55 thì thoát ở đầu nến kế tiếp, không SL, danh nghĩa 10.000 USD, 1 lệnh). Không chỉnh tham số nào.

## Cách làm (khác với yêu cầu gốc)
- **Không chạy Strategy Tester** (VPS 4 GB RAM, Anh chưa xác nhận ngoại lệ). Thay bằng mô phỏng Python theo đúng logic EA trên nến D1 của terminal demo (`US500m` từ 16/07/2019, `XAUUSDm` từ 14/01/2014; đó là toàn bộ lịch sử terminal có). Script: [`he17_bt.py`](he17_bt.py). EA **chưa được biên dịch** (không chạy MetaEditor); điểm này vẫn chưa kiểm.
- Vào = open nến kế + spread (US500 0,40 điểm, vàng 0,20 USD); thoát = open (bid). Swap mua thật: US500 −1,578 USD/lot/đêm (×3 thứ Sáu), vàng −46,92 USD/lot/đêm (×3 thứ Tư), áp mức hiện tại cho cả lịch sử. Hoa hồng 0. Lot liên tục (không làm tròn bước lot).
- DD tính theo USD trên danh nghĩa 10.000 USD, đường vốn theo đóng cửa hằng ngày (không lãi kép).
- Không có tham số để walk-forward: luật cố định, nên chia thời gian 60% đầu / 40% cuối. Giai đoạn "mới" của NV-003 (sau 2009) **không áp dụng được** vì lịch sử demo chỉ từ 2019 (US500) và 2014 (vàng); dùng 40% cuối.

## US500m (16/07/2019 → 07/12/2026)
| | Lệnh | Lãi ròng (USD) | PF | Thắng | Kỳ vọng/lệnh | Max DD |
|---|---|---|---|---|---|---|
| Toàn kỳ | 53 | +3.209 | 2,75 | 83% | +60,6 USD (+0,84%) | 860 (8,6%) |
| 60% đầu (→ 10/01/2024) | 26 | +1.530 | 2,61 | 77% | +58,9 | 717 (7,2%) |
| 40% cuối | 27 | +1.679 | 2,91 | 89% | +62,2 | 860 (8,6%) |
| Spread ×2 | 53 | +3.166 | 2,72 | | | |
| Trượt giá +0,5 điểm | 53 | +3.155 | 2,71 | | | |
| Stop thảm họa 10% (chỉ báo cáo) | 53 | +3.209 | 2,75 | | | |
| Không swap (tham chiếu) | 53 | +4.448 | 4,26 | | | |

Theo năm (lệnh / lãi ròng): 2020 5 / +592; 2021 11 / +1.069; 2022 2 / −210; 2023 7 / −11; 2024 11 / +678; 2025 9 / +350; 2026 8 / +741. Thời gian trong lệnh 12%, giữ trung bình 5,3 nến.
- Placebo (cùng số lệnh và thời gian giữ, vào ngẫu nhiên, 4.000 lần): p = 0,018 (placebo chỉ trong vùng Close > SMA200: p = 0,0065). Holm trên 2 symbol: p = 0,037.
- MC block bootstrap DD (khối 20 ngày, 3.000 lần): trung vị 8,9%, p95 **16,2%**.
- Tương quan PnL ngày với IBS US500 (mô phỏng cùng bộ phí, 287 lệnh): **0,25** (theo tháng 0,26). Nhưng 45/53 lệnh RSI25 vào khi IBS đang có lệnh (hoặc mở hôm trước), và 39% ngày có lệnh của RSI25 trùng ngày IBS có lệnh: hai hệ cùng mua sau nhịp giảm, nên cộng thêm vào cùng lúc chứ không đa dạng hóa thật.

## XAUUSDm (14/01/2014 → 07/12/2026)
| | Lệnh | Lãi ròng (USD) | PF | Thắng | Kỳ vọng/lệnh | Max DD |
|---|---|---|---|---|---|---|
| Toàn kỳ | 67 | +689 | 1,14 | 57% | +10,3 USD (+0,36%) | 1.874 (18,7%) |
| 60% đầu (→ 29/10/2021) | 35 | +15 | 1,01 | 57% | +0,4 | 1.045 (10,4%) |
| 40% cuối | 32 | +674 | 1,27 | 56% | +21,1 | 1.229 (12,3%) |
| Spread ×2 | 67 | +614 | 1,12 | | | |
| Trượt giá +0,3 USD | 67 | +577 | 1,11 | | | |
| Stop thảm họa 8% (chỉ báo cáo) | 69 | +266 | 1,04 | | | |
| Không swap (tham chiếu) | 67 | +2.439 | 1,61 | | | |

Theo năm: 2016 −192; 2017 −448; 2018 +184; 2019 +208; 2020 +604; 2021 −534; 2022 −425; 2023 −188; 2024 +542; 2025 +1.398 (9 lệnh); 2026 −462. Thời gian trong lệnh 13%, giữ trung bình 7,6 nến.
- Placebo p = 0,32 (với lọc SMA200: 0,45). Holm p = 0,32.
- MC DD: trung vị 19,1%, p95 **39,5%**.
- Tương quan PnL ngày với IBS vàng (309 lệnh): 0,08. Trùng lệnh thấp (11% ngày).
- Swap vàng (−0,47 USD/oz/đêm, giữ ~7,6 nến) ăn phần lớn cạnh: không swap PF 1,61, có swap 1,14.

## So với số của máy nhà / `thu_nghiem` (Python, S&P từ 1983, vàng từ 2000, sau 2009)
| | Tham chiếu | VPS (demo, kỳ ngắn hơn) |
|---|---|---|
| US500 | 119 lệnh, thắng 82%, Sharpe 0,73, DD ≈ −15% | 53 lệnh (7,4 năm), thắng 83%, PF 2,75, DD 8,6% |
| Vàng | 90 lệnh, thắng 69%, Sharpe 0,62 | 67 lệnh (12,9 năm), thắng 57%, PF 1,14 |
US500 khớp tỷ lệ thắng. Vàng thấp hơn rõ (57% so với 69%): kỳ 2014–2026 ngắn hơn và có swap vàng hiện tại −46,92 USD/lot/đêm áp cho cả lịch sử.

## Chấm theo tiêu chí NV-003
| # | Tiêu chí | US500m | XAUUSDm |
|---|---|---|---|
| 1 | Lãi ròng > 0 toàn kỳ và giai đoạn mới | Đạt | Đạt (mỏng) |
| 2 | PF ≥ 1,2 toàn kỳ, ≥ 1,1 giai đoạn mới | Đạt (2,75 / 2,91) | **Trượt** (toàn kỳ 1,14) |
| 3 | DD ≤ 20%, MC p95 ≤ 30% | Đạt (8,6%, p95 16,2%) | **Trượt** (p95 39,5%) |
| 4 | ≥ 60 lệnh giai đoạn mới | **Trượt do dữ liệu**: 27 lệnh (toàn kỳ chỉ 53) | **Trượt**: 32 |
| 5 | Placebo p ≤ 0,10; Holm ≤ 0,10 | Đạt (0,018; 0,037) | **Trượt** (0,32; 0,32) |
| 6 | Spread ×2 vẫn lãi | Đạt | Đạt |
| 7 | Tương quan ngày với IBS ≤ 0,5 | Đạt (0,25), nhưng trùng điểm vào cao | Đạt (0,08) |

## Kết luận
- **XAUUSDm: KHÔNG ĐẠT** (trượt 2, 3, 4, 5). Bác.
- **US500m: KHÔNG ĐẠT theo chữ của mục 4, nhưng lý do là lịch sử demo quá ngắn, không phải kết quả xấu.** Mục 1–3, 5–7 đều đạt với biên rộng. Đề xuất: **danh sách theo dõi**, chưa gắn demo. Muốn lên demo cần Anh chấp nhận ngoại lệ mục 4 (27 lệnh, mẫu nhỏ) hoặc máy nhà chạy lại với lịch sử S&P dài hơn (đã có từ 1983 theo `thu_nghiem`) bằng đúng script này. Vì 2022 và 2023 gần hòa và 45/53 lệnh trùng với IBS US500, nếu gắn thì xem như tăng cỡ lệnh của cùng loại tín hiệu hơn là hệ mới độc lập.
- Việc chưa làm: biên dịch EA, Strategy Tester (cần Anh xác nhận ngoại lệ), kiểm tương quan với toàn bộ sổ 16 hệ (file `pnl_ngay_m2.csv` chỉ có 128 ngày từ 06/2026; đã so với IBS bằng mô phỏng). Không gắn gì lên demo hay real.
