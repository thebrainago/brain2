# 10. Sổ 12 hệ r5L: tập con, quản lý lệnh, quản lý vốn (05/12/2026 tối, giờ Việt Nam)

Mô phỏng `pl_sim_dd.py` (= `portfolio_layer/pl_sim_fix.py` + dừng lỗ ngày). Deals tick thật MT5 của 12 hệ (nhánh `grok/scenarios-v3`), 01/06–25/11/2026, vốn tham chiếu 10.000 USD, lot sim = 1/2 lot demo. Giá M1 để tính thả nổi: **tick Exness công khai** (ticks.ex2archive.com, `XAUUSDm`/`US500m`) thay cho HistData/Dukascopy, hiệu chỉnh basis như cũ. Dựng lại cache khớp: nền 32.923 (giống hệt), lớp cũ 31.725 / DD 1.564 (số cũ 31.781 / 1.549), lớp mới 32.787 / 1.401 / PF 2,34.

Chống overfit: chọn trên IS (06–08), báo OOS (09–11); thêm walk-forward theo tháng (chọn trên các tháng trước, test tháng sau, 08–11). ND = lãi/DD.

## Mốc: lớp đang chạy (trần 0,20/6, trailing 1,5/1, đều lot, đủ 12 hệ)
net 32.787, DD 1.401, PF 2,34, ND 23,4 | IS ND 17,9 | OOS 15.474 / DD 1.401 / ND 11,0.

## 1. Tập con / ghép nhóm (4.095 tập con, trong lớp mới)
| Nhóm | Net | DD | PF | OOS net / DD |
|---|---|---|---|---|
| Chỉ vàng (7) | 20.320 | 1.687 | 1,93 | 9.324 / 1.687 |
| Chỉ US500 (5) | 12.467 | 1.149 | 5,51 | 6.150 / 1.149 |
| Cả 12 | 32.787 | 1.401 | 2,34 | 15.474 / 1.401 |
- Tập tốt nhất theo IS với k = 2, 3, 4, 6, 8, 10, 11 hệ: OOS ND chỉ 2,3–9,7, đều thua cả 12 (11,0). **0/50** tập đứng đầu IS thắng cả 12 ở OOS.
- Walk-forward theo tháng (chọn tập con tốt nhất các tháng trước): 08–11 lãi 15.017 so với cả 12: 19.891.
- Tương quan lãi ngày giữa các hệ ≈ 0 (TB −0,00; vàng–vàng −0,02; US–US 0,06; vàng–US −0,01). 4 cụm theo tương quan IS: {x1, xs7}, {xs2, xs6, xs10, u13, u2, up1}, {u12, up2}, {g2, xs4}. Không có cụm trùng lặp để cắt.
- **Kết luận: giữ đủ 12 hệ.** Tách vàng/US500 riêng hay chọn tập con đều kém hơn và overfit.

## 2. Quản lý lệnh (11.100 cấu hình: trần vàng 0/0,15–0,30, trần US500 0/5–8, rổ theo symbol / cả sổ, trailing arm/giveback 6 kiểu, cắt rổ −150/−300 USD, giữ tối đa 2/5 ngày, dừng ngày −3%, trần tương quan max_same 3)
- Top IS là chính cấu hình đang chạy (0,20/6, arm 1,5, giveback 0,5–1). Biến thể arm 2–3/giveback 1: DD 1.266, OOS ND 11,7–11,9 nhưng IS ND thấp hơn một chút (17,6–17,7), lãi −700.
- Trung vị OOS ND: dừng ngày 3% 5,1 (không có 5,1); giữ tối đa 2 ngày 4,8 (5,3); cắt rổ −300 4,3 (5,4); trần tương quan 5,1 (5,1); đóng chung cả sổ: tốt nhất IS chỉ 6,8 OOS.
- Dừng lỗ ngày −3% làm thật trong sim (đóng ở giá xấu nhất phút M1, không vào lại trong ngày): lớp mới 27.151 / DD 1.452 (mất 5,6k, DD không giảm); −2%: 22.159 / 1.979; −4%/−5%: chỉ 2–3 lần kích hoạt, lãi −1,9k đến −2,5k. **Không dùng.**
- Walk-forward theo tháng: 16.788 so với nền 19.891.
- **Kết luận: giữ nguyên lớp 0,20/6 + trailing 1,5/1.**

## 3. Quản lý vốn (trọng số tính trên IS, chuẩn hoá tổng = 12)
| Cách | Net | DD | PF | ND | IS ND | OOS ND |
|---|---|---|---|---|---|---|
| Đều lot (nền) | 32.787 | 1.401 | 2,34 | 23,4 | 17,9 | 11,0 |
| Nghịch biến động 1/std | 31.253 | 2.734 | 2,32 | 11,4 | 19,5 | 5,2 |
| Risk parity 1/DD | 27.909 | 2.161 | 2,23 | 12,9 | 20,1 | 5,9 |
| Theo net/DD | 28.041 | 2.743 | 2,20 | 10,2 | 19,1 | 4,4 |
| Căn net/DD | 30.192 | 1.540 | 2,28 | 19,6 | 19,6 | 9,0 |
| Top-5 ×1,25 | 32.423 | 1.494 | 2,31 | 21,7 | 18,9 | 10,0 |
| Top-5 ×1,25 chuẩn hoá | 31.815 | 1.353 | 2,33 | 23,5 | 18,7 | 10,9 |
| Top-5 ×1,25 + trần 0,25/7 | 35.484 | 1.667 | 2,23 | 21,3 | 17,9 | 9,9 |
| US500 ×1,25 | 34.024 | 1.427 | 2,38 | 23,8 | 16,5 | 11,2 |
- Lãi kép theo tháng (hậu xử lý theo ngày, DD theo equity cuối ngày, nền 32.787 / DD ngày 996): trần ×1,25: 39.228 / 1.245; ×1,5: 45.669 / 1.494; ×2: 56.803 / 1.992; không trần: 122.012 / 6.419. ND không tăng (31,5 → 19,0 so với 32,9): chỉ là phóng lot.
- Nhắm biến động (20 ngày, mục tiêu theo IS): ND 21,8–24,1, không hơn nền rõ rệt.
- **Kết luận: giữ đều lot.** Các cách chia lot theo hiệu suất/biến động thắng ở IS nhưng gãy ở OOS. Muốn thêm lãi thì tăng lot đều (hoặc lãi kép có trần) chấp nhận DD tăng tỉ lệ.

## 4. Ghép EA13 v2 + Donchian55 (V19) vào sổ (lot tương đương demo)
| Cách | Net | DD | PF | OOS net / DD |
|---|---|---|---|---|
| Sổ 12 hệ | 32.787 | 1.401 | 2,34 | 15.474 / 1.401 |
| + EA13 + V19 ngoài lớp (như demo hiện tại) | 34.151 | 1.566 | 2,17 | 16.569 / 1.566 |
| + EA13 + V19 trong lớp (chịu trần 0,20) | 31.722 | 1.392 | 2,16 | 14.528 / 1.392 |
| + V19 ngoài lớp | 33.233 | 1.401 | 2,26 | 15.771 / 1.401 |
| + EA13 ngoài lớp | 33.705 | 1.566 | 2,23 | 16.272 / 1.566 |
| + EA13 + V19 trong lớp + dừng ngày 3% | 28.117 | 1.581 | 1,98 | 14.528 / 1.392 |
- V19 ngoài lớp: lãi +446, DD không đổi. EA13 ngoài lớp: lãi +918 nhưng DD +165. Đưa vào trong trần thì mất lãi (chiếm chỗ của hệ tốt hơn). Cách chạy demo hiện tại (cả hai ngoài lớp) là hợp lý; nếu cần DD thấp thì bỏ EA13 trước.
- Hạn chế: deals EA13 nhiều lệnh một rổ, ghép theo FIFO (tổng lãi đúng, thả nổi trong rổ xấp xỉ).

## Chạy lại
Box: `PL_DIR=<thư mục có backtest_portfolio_layer + backtest_gop_2911> PL_CACHE=pl_cache.npz python so12he_lab/build_cache.py` (cần M1 Exness từ `ea13_us500L/dl_box.py`), rồi `book_lab.py`, `book_mm.py`, `daystop_run.py`, `ghep_ea13_v19.py <thư mục deals>`. Cache, deals, M1 không commit.
