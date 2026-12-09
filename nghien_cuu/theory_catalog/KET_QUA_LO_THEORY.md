# Kết quả lô test 11 hiệu ứng có lý thuyết (NV-001 / VPS-007)

Trạng thái: **XONG** (C3 MT5 chạy một phần rồi dừng theo yêu cầu của Anh để tiết kiệm thời gian và tài nguyên máy)
Người chạy: máy nhà (DESKTOP-05PNLGF), 09/12/2026 (giờ UTC+7). Luật đăng ký trước, commit trước khi chạy: [`DANG_KY_TRUOC_LO_THEORY.md`](DANG_KY_TRUOC_LO_THEORY.md) (commit 88cada34). Sau commit đó không đổi luật, tham số hay ngưỡng.

## Tóm tắt

- **2/11 hiệu ứng đạt cổng Python C1–C2**: E01 Gotobi (USDJPY) và E22 mùa vụ tháng của vàng, đều ở bản (a) chỉ theo lịch.
- **Không bản (b) nào được giữ**: không có điều kiện giá nào hơn bản (a) ở cả hai giai đoạn mà vẫn hơn placebo.
- 3 giả thuyết của Anh (E20, E24, E05) **đều không đạt**. E20 lỗ ở cả hai giai đoạn. E05 lỗ giai đoạn cũ (2008–2017) và bản lọc DXY không hơn placebo.
- E04 (chữ V USD) có mẫu hình thật trước phí (hơn placebo, p = 0,001) nhưng **lỗ nặng sau phí**, đúng như bài gốc cảnh báo.
- E01 trượt C3 trên MT5: lỗ từ 2023 (M1: −2.432 USD/1 lot, PF 0,88; tick thật 2025–2026: PF 0,92). E22 chỉ có 7 lệnh tick thật (PF 3,17), chưa đủ làm bằng chứng.
- **Kết luận: không hiệu ứng nào lên demo.**

## Bảng xếp hạng (bản được chọn của mỗi hiệu ứng)

Lãi %, DD % là cộng dồn bp/lệnh trên danh nghĩa 1× (không lãi kép), đã trừ spread và swap kiểu Exness. p hiệu ứng = min(1, 2 × min(p_a, p_b)); FDR Benjamini–Hochberg trên cả 28 giả thuyết của catalog (17 hiệu ứng không test lấy p = 1).

| Hạng | ID | Hiệu ứng | Bản chọn | Lệnh | Lợi nhuận % | PF | DD % | bp/lệnh | Cũ: lãi % / PF | Mới: lãi % / PF | Placebo p | FDR q | Cổng | Kết luận |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | E01 | Gotobi (USDJPY) | (a) | 1538 | 37,6 | 1,35 | 9,2 | 2,44 | 31,9 / 1,44 | 5,7 / 1,16 | 5.0e-4 | 0,014 | C2 đạt | **ĐẠT C2** (xem C3) |
| 2 | E22 | Mùa vụ tháng của vàng (1, 8, 9, 11) | (a) | 103 | 143,8 | 1,92 | 37,3 | 139,64 | 130,5 / 3,62 | 13,3 / 1,12 | 0,003 | 0,042 | C2 đạt | **ĐẠT C2** (xem C3) |
| 3 | E04 | Chữ V USD quanh 3 fix (rổ FX) | (a) | 4420 | -261,0 | 0,53 | 262,0 | -5,90 | -161,3 / 0,48 | -99,7 / 0,60 | 1.0e-3 | 0,014 | dừng ở C1 | KHÔNG ĐẠT: lỗ giai đoạn cũ, lỗ giai đoạn mới, PF cũ ≤ 1, PF mới ≤ 1 |
| 4 | E05 | USDJPY sau fix London, lọc DXY (ý Anh) | (a) | 4293 | 12,3 | 1,04 | 21,3 | 0,29 | -2,1 / 0,99 | 14,4 / 1,10 | 0,002 | 0,037 | dừng ở C1 | KHÔNG ĐẠT: lỗ giai đoạn cũ, PF cũ ≤ 1 |
| 5 | E03 | Fix London cuối tháng, dòng hedge (rổ FX) | (a) | 215 | 1,0 | 1,08 | 2,7 | 0,45 | -1,4 / 0,65 | 2,4 / 1,31 | 0,034 | 0,386 | dừng ở C1 | KHÔNG ĐẠT: lỗ giai đoạn cũ, PF cũ ≤ 1, FDR q > 0,10 |
| 6 | E07 | Pre-FOMC drift (US500) | (a) | 83 | 14,6 | 2,21 | 3,2 | 17,53 | 3,9 / 1,78 | 10,7 / 2,50 | 0,096 | 0,896 | dừng ở C1 | KHÔNG ĐẠT: không hơn placebo, FDR q > 0,10 |
| 7 | E08 | Turn-of-the-month (US500) | (a) | 184 | 6,0 | 1,05 | 20,8 | 3,28 | -11,5 / 0,81 | 17,6 / 1,28 | 0,514 | 1,000 | dừng ở C1 | KHÔNG ĐẠT: lỗ giai đoạn cũ, PF cũ ≤ 1, không hơn placebo, FDR q > 0,10 |
| 8 | E10 | Close→open qua đêm (US500) | (a) | 2470 | -15,8 | 0,97 | 39,1 | -0,64 | -2,1 / 0,99 | -13,7 / 0,96 | 0,785 | 1,000 | dừng ở C1 | KHÔNG ĐẠT: lỗ giai đoạn cũ, lỗ giai đoạn mới, PF cũ ≤ 1, PF mới ≤ 1, không hơn placebo, FDR q > 0,10 |
| 9 | E20 | Vàng: đánh ngược nến 12:00→12:30 VN (ý Anh) | (a) | 3188 | -50,7 | 0,84 | 54,2 | -1,59 | -31,9 / 0,77 | -18,8 / 0,89 | 0,693 | 1,000 | dừng ở C1 | KHÔNG ĐẠT: lỗ giai đoạn cũ, lỗ giai đoạn mới, PF cũ ≤ 1, PF mới ≤ 1, không hơn placebo, FDR q > 0,10 |
| 10 | E24 | USDCAD tháng 7–8 (ý Anh) | (a) | 52 | -3,6 | 0,93 | 32,0 | -6,90 | -9,7 / 0,73 | 6,1 / 1,35 | 0,442 | 1,000 | dừng ở C1 | KHÔNG ĐẠT: lỗ giai đoạn cũ, PF cũ ≤ 1, không hơn placebo, FDR q > 0,10 |
| 11 | E13 | Tái cân bằng cuối tháng/quý (US500, short) | (a) | 182 | -22,9 | 0,70 | 25,7 | -12,57 | -8,8 / 0,74 | -14,0 / 0,66 | 0,791 | 1,000 | dừng ở C1 | KHÔNG ĐẠT: lỗ giai đoạn cũ, lỗ giai đoạn mới, PF cũ ≤ 1, PF mới ≤ 1, không hơn placebo, FDR q > 0,10 |

## Kết quả từng bản (a) và (b)

| ID | Bản | Luật | Lệnh | Lãi % | PF | DD % | bp/lệnh | Cũ: lệnh / lãi % / PF / bp | Mới: lệnh / lãi % / PF / bp | Mốc chia | Placebo p | Placebo bp | bp/lệnh bỏ ngày cờ (số ngày cờ) | Dữ liệu |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E03 | a | ban USD ro 4 cap 15:00->16:00 London ngay lam viec cuoi thang | 215 | 1,0 | 1,08 | 2,7 | 0,45 | 74 / -1,4 / 0,65 / -1,88 | 141 / 2,4 / 1,31 / 1,67 | 2015-01-01 | 0,034 | -1,00 | 0,78 (25) | 2008-01-31 → 2026-11-30 |
| E03 | b | (a) + US500 tang tu dau thang (b chi tu 2011-08 (US500 D1)) | 123 | 0,5 | 1,08 | 1,8 | 0,45 | 29 / -1,0 / 0,34 / -3,44 | 94 / 1,5 / 1,31 / 1,64 | 2015-01-01 | 0,095 | -0,82 | 0,79 (18) | 2011-10-31 → 2026-10-30 |
| E01 | a | long USDJPY 01:00->07:55 VN ngay Gotobi (T3-T6) (chua tinh ngay le Nhat) | 1538 | 37,6 | 1,35 | 9,2 | 2,44 | 996 / 31,9 / 1,44 / 3,20 | 542 / 5,7 / 1,16 / 1,05 | 2018-01-01 | 5.0e-4 | -0,17 | 2,43 (221) | 2000-01-05 → 2026-11-25 |
| E01 | b | (a) + ER(H1,24) < 0.30 | 1090 | 23,0 | 1,30 | 5,5 | 2,11 | 715 / 23,5 / 1,46 / 3,29 | 375 / -0,5 / 0,98 / -0,13 | 2018-01-01 | 5.0e-4 | -0,61 | 2,15 (157) | 2000-01-14 → 2026-11-25 |
| E04 | a | chu V USD quanh 3 fix, ro 4 cap | 4420 | -261,0 | 0,53 | 262,0 | -5,90 | 2243 / -161,3 / 0,48 / -7,19 | 2177 / -99,7 / 0,60 / -4,58 | 2018-01-01 | 1.0e-3 | -6,64 | -5,88 (594) | 2008-01-09 → 2026-11-30 |
| E04 | b | (a) + bien dong thuc 20 ngay US500 > trung vi 252 | 1642 | -75,9 | 0,61 | 76,3 | -4,62 | 554 / -21,1 / 0,66 / -3,80 | 1088 / -54,8 / 0,58 / -5,04 | 2018-01-01 | 5.0e-4 | -6,47 | -4,30 (233) | 2012-10-24 → 2026-11-30 |
| E05 | a | long USDJPY 16:00 London -> 16:55 NY | 4293 | 12,3 | 1,04 | 21,3 | 0,29 | 2052 / -2,1 / 0,99 / -0,10 | 2241 / 14,4 / 1,10 / 0,64 | 2018-01-01 | 0,002 | -0,97 | 0,41 (489) | 2008-01-03 → 2026-11-30 |
| E05 | b | (a) + ro USD (khong JPY) tang tu 00:00 London den fix (b tu 2012 (USDCHF)) | 1828 | 11,2 | 1,09 | 6,8 | 0,61 | 686 / 1,5 / 1,03 / 0,21 | 1142 / 9,7 / 1,14 / 0,85 | 2018-01-01 | 0,982 | 1,63 | 0,87 (220) | 2012-01-02 → 2026-11-30 |
| E07 | a | long US500 14:00 NY ngay truoc FOMC -> 13:55 NY ngay cong bo | 83 | 14,6 | 2,21 | 3,2 | 17,53 | 40 / 3,9 / 1,78 / 9,66 | 43 / 10,7 / 2,50 / 24,86 | 2021-07-01 | 0,096 | 2,59 | 17,22 (17) | 2016-06-15 → 2026-10-28 |
| E07 | b | (a) + bien dong thuc 20 ngay > trung vi 252 | 36 | 7,4 | 2,18 | 2,1 | 20,44 | 16 / 3,0 / 3,34 / 18,99 | 20 / 4,3 / 1,88 / 21,60 | 2021-07-01 | 0,199 | 2,41 | 26,85 (8) | 2016-09-21 → 2026-06-17 |
| E20 | a | danh nguoc cu chay 12:00->12:30 VN, vao 12:30 dong 14:30 | 3188 | -50,7 | 0,84 | 54,2 | -1,59 | 1537 / -31,9 / 0,77 / -2,08 | 1651 / -18,8 / 0,89 / -1,14 | 2020-07-01 | 0,693 | -1,33 | -1,46 (422) | 2014-06-13 → 2026-11-30 |
| E20 | b | (a) chi khi cu chay nguoc xu huong sang 08:00->12:00 (y Anh) | 1612 | -10,4 | 0,93 | 18,4 | -0,65 | 772 / -7,1 / 0,89 / -0,92 | 840 / -3,3 / 0,96 / -0,39 | 2020-07-01 | 0,329 | -0,96 | -0,40 (208) | 2014-06-16 → 2026-11-25 |
| E10 | a | long US500 15:55 NY -> 09:30 NY hom sau | 2470 | -15,8 | 0,97 | 39,1 | -0,64 | 1135 / -2,1 / 0,99 / -0,18 | 1335 / -13,7 / 0,96 / -1,03 | 2021-07-01 | 0,785 | 0,36 | 0,22 (329) | 2016-10-27 → 2026-11-24 |
| E10 | b | (a) + phien cash cung ngay giam | 1131 | -31,9 | 0,89 | 45,9 | -2,82 | 505 / -15,7 / 0,88 / -3,12 | 626 / -16,1 / 0,90 / -2,58 | 2021-07-01 | 1,000 | 15,34 | -1,91 (162) | 2016-10-27 → 2026-11-23 |
| E13 | a | short US500 close->close ngay giao dich cuoi thang | 182 | -22,9 | 0,70 | 25,7 | -12,57 | 87 / -8,8 / 0,74 / -10,15 | 95 / -14,0 / 0,66 / -14,77 | 2019-01-01 | 0,791 | -5,97 | -11,81 (24) | 2011-10-31 → 2026-11-30 |
| E13 | b | (a) + loi nhuan tu dau ky > 0 | 130 | -17,0 | 0,63 | 22,3 | -13,11 | 64 / -9,6 / 0,57 / -14,99 | 66 / -7,5 / 0,69 / -11,29 | 2019-01-01 | 0,909 | -4,64 | -14,89 (17) | 2011-10-31 → 2026-09-30 |
| E08 | a | long US500 close ngay ap chot -> close ngay +3 | 184 | 6,0 | 1,05 | 20,8 | 3,28 | 89 / -11,5 / 0,81 / -12,96 | 95 / 17,6 / 1,28 / 18,49 | 2019-01-01 | 0,514 | 3,58 | 6,85 (97) | 2011-08-30 → 2026-11-27 |
| E08 | b | (a) + gia > SMA200 | 147 | -8,9 | 0,90 | 29,7 | -6,04 | 72 / -21,7 / 0,53 / -30,18 | 75 / 12,9 / 1,31 / 17,14 | 2019-01-01 | 0,716 | 0,94 | -5,21 (75) | 2012-05-30 → 2026-10-29 |
| E22 | a | long vang ca thang 1,8,9,11 | 103 | 143,8 | 1,92 | 37,3 | 139,64 | 47 / 130,5 / 3,62 / 277,74 | 56 / 13,3 / 1,12 / 23,74 | 2013-01-01 | 0,003 | 14,87 | 139,64 (0) | 2001-08-31 → 2026-11-30 |
| E22 | b | (a) + gia > SMA200 luc vao | 69 | 99,8 | 1,92 | 36,1 | 144,62 | 37 / 85,9 / 2,81 / 232,11 | 32 / 13,9 / 1,23 / 43,46 | 2013-01-01 | 0,014 | 28,18 | 144,62 (0) | 2002-08-30 → 2026-01-30 |
| E24 | a | short USDCAD thang 7, long 1/8->25/9 (L1=22 L2=40) | 52 | -3,6 | 0,93 | 32,0 | -6,90 | 26 / -9,7 / 0,73 / -37,29 | 26 / 6,1 / 1,35 / 23,48 | 2014-01-01 | 0,442 | -12,99 | -6,90 (0) | 2001-06-29 → 2026-07-31 |
| E24 | b | (a) + cung phia SMA50 voi chieu lenh | 26 | -16,2 | 0,50 | 22,3 | -62,35 | 13 / -18,6 / 0,18 / -143,41 | 13 / 2,4 / 1,26 / 18,71 | 2014-01-01 | 0,833 | -13,79 | -62,35 (0) | 2001-06-29 → 2025-07-31 |

"Bỏ ngày cờ" = bỏ ngày FOMC, ngày NFP (thứ Sáu đầu tháng, xấp xỉ) và tuần lệch DST Mỹ–Anh. Các hiệu ứng theo tháng (E22, E24) không gắn cờ.

## C3 – MT5 Strategy Tester (XM, bản tester q1..q4)

EA kiểm tra `TheoryLo.mq5` (chỉ chạy trong Strategy Tester) làm đúng luật (a) đã đăng ký trước. Chi phí theo spread và swap XM thật trong tester (không phải Exness). Server XM chỉ có tick thật từ khoảng 08/2025, nên đoạn dài chạy Model 1 (OHLC M1), đoạn 2025–2026 chạy Model 4 (tick thật).

| Hiệu ứng | Chạy | Kỳ | Lot | Lệnh | Lãi (USD) | PF | DD vốn |
|---|---|---|---|---|---|---|---|
| E01 Gotobi | Model 1 | 2010-01 → 2026-11 | 1,0 | 1.034 | +40.788 | 1,65 | 2,9% |
| E01 Gotobi | Model 1 | 2018-01 → 2026-11 | 1,0 | 545 | +6.692 | 1,19 | 3,0% |
| E01 Gotobi | Model 1 | 2023-01 → 2026-11 | 1,0 | 240 | **−2.432** | 0,88 | 3,3% |
| E01 Gotobi | Model 4 (tick thật) | 2025-08 → 2026-11 | 1,0 | 79 | **−413** | 0,92 | 1,8% |
| E22 vàng tháng 1/8/9/11 | Model 4 (tick thật) | 2025-07 → 2026-11 | 0,10 | 7 | +11.591 | 3,17 | 8,9% |
| E22 vàng tháng 1/8/9/11 | Model 1 | 2014-07 → 2026-11 | 0,10 | — | **dừng giữa chừng**, không có kết quả | — | — |

Đọc kết quả:
- **E01**: MT5 khớp với Python. Có lãi tốt trong lịch sử dài, nhưng **lỗ từ 2023 đến nay**, cả trên M1 lẫn tick thật. Hiệu ứng đã chết gần đây, đúng như catalog nhận định. C3 **không đạt**.
- **E22**: tick thật chỉ có 7 lệnh trong một năm vàng tăng mạnh nên không đủ làm bằng chứng. Bản Model 1 dài hạn bị dừng. C3 **chưa kết luận**. Python cho thấy 2013–2022 phần lớn các năm lỗ.
- Hai lần chạy E22 đầu bị lỗi EA (đóng lệnh ngay khi vừa vào, và bỏ lỡ lệnh khi phiên cuối tháng đóng sớm). Đã sửa rồi chạy lại. Kết quả ở bảng là bản đã sửa. Sửa EA chỉ là sửa cách khớp lệnh, không đổi luật đã đăng ký.

## Lưu ý và giới hạn

- **Offset giờ server đã kiểm**: server XM = giờ New York + 7 tiếng (khối lượng đỉnh US500 ở 16:30 server = 09:30 NY cả tháng 1 lẫn 7; spread FX nở ở 00:00 server = 17:00 NY).
- Dữ liệu: US500 M5 chỉ từ cuối 2016 (2011–2016 có nến ngày, dùng cho E13, E08); vàng M5 từ 06/2014 (2001–2014 nến ngày, dùng cho E22); FX M5 từ 2000/2008. Tick thật trên server XM chỉ có từ khoảng 08/2025, nên Model 4 (tick thật) chỉ chạy được đoạn 2025–2026; đoạn dài chạy Model 1 (OHLC M1).
- Không có lịch CPI và lịch nghỉ lễ Nhật/Trung Quốc trên máy: chưa gắn cờ CPI; E01 chưa dời ngày lễ Nhật; E20 chưa bỏ ngày SGE nghỉ.
- Không có chỉ số châu Âu/Nhật dài hạn, VIX, trái phiếu trên tài khoản dữ liệu: E03(b) dùng US500 tăng từ đầu tháng làm proxy; E07(b), E04(b) dùng biến động thực 20 ngày của US500 làm proxy VIX; E13 dùng lợi nhuận từ đầu kỳ của US500 thay cho tín hiệu 60/40.
- Spread FX (EURUSD 1,0, GBPUSD 1,2, USDJPY 1,2, USDCAD 1,8 pip) là giả định cho Exness cent, chưa đo thật. Swap FX dùng swap XM hiện tại cho mọi năm. Swap vàng và US500 dùng số Exness hiện tại quy ra % giá.
- E22 phụ thuộc mạnh vào giai đoạn 2001–2012 và năm 2025: 2013–2022 phần lớn các năm lỗ. E01 sống ở 2000–2022, gần như hết từ 2023 (khớp nhận định catalog "đã suy giảm").

## Kết luận cho VPS

**Không hiệu ứng nào được đưa lên demo (C4).** E01 trượt C3 vì lỗ từ 2023. E22 chỉ đạt vòng Python, C3 chưa kết luận, và lãi chủ yếu đến từ 2001–2012 và 2025. Anh không kỳ vọng nhiều ở lô này và yêu cầu dừng MT5 để tiết kiệm tài nguyên, nên lô đóng ở đây. Lô này không gắn EA nào, không đụng terminal demo hay tài khoản real.

File kèm: [`ket_qua_lo_theory.csv`](ket_qua_lo_theory.csv) (bảng xếp hạng), [`ket_qua_lo_theory_bien_the.csv`](ket_qua_lo_theory_bien_the.csv) (22 bản a/b).
