# 11. IBS R6b walk-forward theo năm + xác nhận Model 4 trên dữ liệu Exness (05/12/2026 tối, giờ Việt Nam)

## A. Lưới IBS (60 bộ, XM `US500Cash#` D1, 01/2016–11/2026, Model 4, 10.000 USD danh nghĩa)
Biến: thoát (0 = đỉnh hôm trước, 1 = nến tăng đầu tiên) × giữ 1/2/3/5/10 ngày × MA200 tắt/bật × IBS < 0,15/0,20/0,25. Deals → lãi từng năm (`ibs_wf.py`, `ibs_wf_summary.csv`). Lưu ý: lịch sử XM 2016–2026 chỉ ~12% tick thật.
- **Baseline R6b** (thoát tăng, giữ 5 ngày, IBS 0,20, MA200 tắt; đang chạy demo): lãi 6.692, PF 1,44, DD 2.105, 361 lệnh, lãi 9/11 năm. Theo năm 2016–2026: 20, 4, −1.340, 826, 2.804, 1.016, 799, 664, −13, 951, 960.
- **MA200 bật không giúp**: trung vị lãi 967 so với 3.991 khi tắt; PF 1,10 so với 1,24. Năm 2020 trung vị −428 (bật) so với +1.708 (tắt).
- Thoát "tăng" hơn thoát "đỉnh" (trung vị 2.143 so với 1.458, PF 1,18 so với 1,10). Giữ 2–5 ngày tốt nhất. IBS 0,25 nhỉnh hơn 0,15.
- Tốt nhất theo lãi/DD: thoát tăng, giữ 3 ngày, IBS 0,20: 6.424 / PF 1,42 / DD 1.367 (baseline DD 2.105). Lãi ít hơn 4%, DD thấp hơn 35%, nhưng chỉ là điểm đơn lẻ.
- **Walk-forward theo năm** (chọn bộ tốt nhất trên các năm trước, test năm sau, 2019–2026): tổng OOS 4.467 so với baseline cố định 8.009. Tức việc chọn lại tham số hằng năm làm kém đi, **giữ baseline R6b**, không thêm MA200.

## B. Nạp tick Exness vào MT5 (đã chạy được)
- Nguồn: tick công khai ticks.ex2archive.com (UTC, bid/ask) `US500m`, `XAUUSDm`, 08/2025–11/2026. Không cần tài khoản demo Exness.
- `E:\exness_ticks\*.bin` (từ `exness_ticks.py`) + `<SYM>_rates.bin` (M1 2024-01 → 2025-07 từ `dl_box.py`, để có đủ EMA200/ATR khởi động) → `ImportExness.mq5` chạy trong terminal XM đã đăng nhập `mt5_ex` (cần đăng nhập: terminal chưa đăng nhập không chạy OnStart). Tạo custom symbol `US500m_EX`, `XAUUSDm_EX`, margin CFDLEVERAGE.
- Giả định phải ghi rõ: giờ tick UTC coi như giờ server; swap US500 −1,31 / −1,0 USD/lot/ngày (như XM), vàng −30 / +10 USD/lot/ngày (**phỏng đoán, chưa lấy từ Exness**); spread lấy từ tick thật Exness.

## C. Xác nhận Model 4 (100% real ticks) trên dữ liệu Exness, 01/09/2025–25/11/2026, 10.000 USD
| Hệ | Exness | XM (cùng kỳ) |
|---|---|---|
| EA13 v2 vàng (sf_base) | +5.717 / PF 1,44 / DD 15,4% / 1.064 lệnh | +4.543 / PF 1,27 / DD 17,4% |
| V19 Donchian55 (1% + D1 EMA200) | +2.799 / PF 1,26 / DD 11,6% / 152 lệnh | +6.026 / PF 1,48 / DD 11,3% |
| IBS R6b (thoát tăng, 5 ngày) | +1.187 / PF 1,93 / DD 7,1% / 46 lệnh | (chưa chạy riêng kỳ này) |
| IBS thoát tăng, 3 ngày | +1.260 / PF 2,04 / DD 4,8% / 46 lệnh | |
| EA13_US500L base | −609 / PF 0,93 / DD 19,6% | −1.095 / PF 0,88 |
| EA13_US500L C4_win | −246 / PF 0,96 | +147 / PF 1,03 |
- EA13 v2 giữ được trên Exness; V19 yếu hơn rõ (tập lệnh khác vì giờ/phân bổ nến khác, 1 kỳ 15 tháng); IBS dương. EA13_US500L vẫn không có lợi thế.
- Sổ 12 hệ r5L không chạy lại được trên Exness bằng Model 4 vì cần cả bộ EA r5L + he_run; kết quả sổ vẫn dựa trên deals XM + giá M1 Exness (xem `10_SO12HE_LAB.md`).
- Chạy lại: `D:\cuoi_tuan\mt5_ex\xr\rx.ps1 -Src <ini XM> -Name <tên> -Sym US500m_EX|XAUUSDm_EX` (`rx.ps1` trong thư mục này).
