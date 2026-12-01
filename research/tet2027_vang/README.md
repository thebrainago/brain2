# Vàng Tết 2027 – DCA + nhồi lệnh cho tài khoản cent thật (chỉ phân tích)

Cập nhật 01/12/2026 ~10:00 (giờ VN). Không đặt/sửa/đóng lệnh. Số tài khoản và server đã bỏ khỏi snapshot.

## Dữ liệu
- `data/gc_daily.csv`, `gvz_daily.csv`: Yahoo GC=F và ^GVZ ngày đến 30/11/2026.
- `data/xauusdc_d1.csv`, `xauusdc_h4.csv`: nến Exness XAUUSDc (đọc chỉ-đọc từ MT5 trên VPS).
- `results/account_snapshot.json`: số dư 2.086 USC, vốn thực 1.913,5, 4 lệnh MUA 0,01 (3656,08 / 3656,52 / 3659,19 / 3605,10), 1:2000, SO 0%, swap mua −0,4457 USC/0,01/đêm.

## Script
- `src/seasonal.py`, `src/cond.py`: mùa vụ 01/12 (và 15/12) → ngày trước Tết, 2005–2026.
- `src/engine2.py`: mô phỏng rổ (DCA mức cố định, nhồi theo ngân sách rủi ro, dừng kéo theo rổ, cháy khi vốn thực ≤ 0).
- `src/run_bt2.py`: 6 phương án × 4 lăng kính (22 năm thật, 22 năm × GVZ 30,3, bootstrap 5.000 đường có/không xu hướng).
- `src/sens.py`, `src/v1_grid.py`, `src/export_page.py`: độ nhạy (nạp thêm, dừng kéo theo), số cho Page.
Chạy: `cd research/tet2027_vang && PYTHONPATH=src python3 src/run_bt2.py`.

## Kết quả chính
- Mùa vụ 01/12→Tết: 15/22 năm tăng, TB +3,64%, sụt xấu nhất −12,71% (2012); p=0,026 so với 0 nhưng p≈0,40 so với 44 phiên bất kỳ.
- Giá cháy 4 lệnh hiện tại: 3.123 (−13,3%). x2 cần 4.083, x3 cần 4.563.
- Xác suất cháy giữ nguyên (V0): 0% (22 năm thật), 13,6% (× biến động nay), 18,7% (MC có mùa vụ), 32,6% (MC trung tính).
- Lưới cố định kiểu cũ (V4): cháy 31,8% / 54,5% / 59,4% / 71,5%; x2 18,2% / 31,8% / 28,1% / 16,3%.
- Đề xuất V1: giữ 4 lệnh, không DCA thêm nếu không nạp; nhồi bằng lãi sau đóng cửa > 3.705 và khi dừng kéo theo 2 ATR (~220) đã trên giá vốn; đóng hết 05/02/2027.
Chi tiết: `results/variant_summary.csv`, `variant_by_year.csv`, `sensitivity.csv`, `v1_grid.csv`.
