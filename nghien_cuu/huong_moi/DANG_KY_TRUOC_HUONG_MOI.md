# Đăng ký trước: hướng mới 12/2026 (máy nhà, 09/12/2026, giờ UTC+7)

Yêu cầu của Anh (09/12 16:12): tìm mảng còn chưa khai thác để thêm lãi/chiến lược. Anh không kỳ vọng nhiều, nên chỉ test rẻ (Python M5), tối đa 3 giả thuyết. File này commit **trước** khi chạy; sau commit không đổi luật, tham số, ngưỡng.

## Dữ liệu và chi phí
- M5 XM đã có ở máy nhà (`D:\theory_lo\data`): US500Cash (M5 từ giữa 2016), GOLD.i (M5 từ 2014). Giờ server quy về New York như lô theory (`eng_base.py`).
- Giá vào/ra = giá mở nến M5 tại mốc giờ (sai lệch ≤ 10 phút thì bỏ ngày).
- Chi phí Exness: spread US500 0,40 điểm, vàng 0,20 USD mỗi lệnh; swap mua US500 −1,578/lot/đêm (T6 ×3) cho lệnh qua đêm.
- Chia giai đoạn: cũ < 01/07/2021 ≤ mới.

## H1 — Intraday momentum US500 (Gao, Han, Li, Zhou 2018, JFE)
- (a) r1 = giá 10:00 NY / giá 16:00 NY phiên trước − 1. Vào 15:30 NY theo dấu r1, thoát 16:00 NY. Mọi ngày giao dịch có dữ liệu.
- (b) (a) + chỉ vào khi dấu của r(15:00→15:30) trùng dấu r1.
- Placebo: cùng luật dấu nhưng giao dịch một cửa sổ 30 phút ngẫu nhiên cùng ngày, bắt đầu 10:30…15:00 (10 cửa sổ), 2.000 lần rút.

## H2 — Intraday momentum vàng (phiên COMEX, tương tự H1)
- (a) r1 = giá 09:00 NY / giá 13:30 NY phiên trước − 1. Vào 13:00 NY theo dấu r1, thoát 13:30 NY.
- (b) (a) + dấu r(12:30→13:00) trùng dấu r1.
- Placebo: cửa sổ 30 phút ngẫu nhiên cùng ngày, bắt đầu 09:30…12:30 (7 cửa sổ).

## H3 — Trước ngày lễ sàn Mỹ, US500 (Lakonishok–Smidt 1988, Ariel 1990)
- (a) Mua 15:55 NY ngày giao dịch cuối trước một ngày lễ NYSE nghỉ cả ngày (Tết dương, MLK, Presidents, Good Friday, Memorial, Juneteenth từ 2022, 4/7, Labor, Thanksgiving, Giáng sinh, theo luật nghỉ bù), bán 15:55 NY ngày giao dịch kế tiếp. Có swap qua đêm.
- (b) (a) + chỉ vào khi giá đóng 15:55 ngày vào thấp hơn giá 15:55 năm ngày giao dịch trước.
- Placebo: cùng số lệnh mua giữ 1 ngày (15:55→15:55) vào ngày thường ngẫu nhiên.

## Cổng (áp cho cả 6 phép thử)
- G1: lãi > 0 và PF > 1,10 ở **cả** giai đoạn cũ và mới.
- G2: placebo p < 0,05 (một phía).
- G3: Holm trên 6 phép thử, α = 0,05.
- G4: chỉ khi qua G1–G3 mới chạy MT5 Model 4 ngắn (tick Exness 08/2025–11/2026) rồi mới tính tương quan với sổ 16 hệ.

## Không test lại (đã loại trước đây)
Giờ trong ngày H1 (file 15), ORB London vàng (V15/V16), qua đêm US500 (file 15, E10), gap fill, TOM, FOMC, Donchian/TSMOM/MA/Bollinger/RSI2 trên mã mới, cặp vàng/bạc, lead-lag liên thị trường, ML, VIX/COT, lọc chế độ cho IBS, lớp quản lý chung/trần/trailing/chia lot/vol-target (file 09, 10, 14), 11 hiệu ứng lô theory.


## Bổ sung sau lần chạy đầu (09/12/2026, commit trước khi chạy H3c)
- Lần chạy đầu cho thấy luật H3 (a)/(b) ở trên đặt **sai thời điểm** so với bài gốc: nó giữ lệnh qua ngày lễ và ăn lợi nhuận **ngày sau lễ**, chứ không phải ngày trước lễ. H3 (a)/(b) vẫn báo cáo đúng như đăng ký (không sửa).
- Thêm đúng một phép thử **H3c** đúng định nghĩa bài gốc: mua 15:55 NY ngày giao dịch liền trước ngày trước lễ, bán 15:55 NY ngày trước lễ (giữ 1 đêm, có swap). Placebo: cùng số lệnh giữ 1 ngày vào ngày thường ngẫu nhiên. Cổng như cũ, Holm tính lại trên **7** phép thử. Không có bản (b) cho H3c.
