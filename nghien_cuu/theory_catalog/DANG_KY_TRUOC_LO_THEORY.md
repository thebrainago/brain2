# Đăng ký trước luật test — lô 11 hiệu ứng có lý thuyết (NV-001 / VPS-007)

Ghi lúc 2026-12-09 ~14:50 UTC+7, **trước khi chạy bất kỳ kết quả nào**. Sau commit này không đổi luật, tham số, ngưỡng hay điều kiện (b). Nếu phải sửa lỗi code thì ghi rõ trong file kết quả, không đổi luật.

Người chạy: máy nhà (DESKTOP-05PNLGF). Yêu cầu: VPS-007, nhiệm vụ NV-001. Anh xác nhận chạy trực tiếp với máy nhà 09/12/2026 14:09 UTC+7.

## 0. Dữ liệu và giờ

- Nguồn: lịch sử M1 trong bản tester MT5 `E:\mt5_tester\p6` (server XMGlobal-MT5 10), gộp thành M5. Dữ liệu nằm trên máy nhà (`D:\theory_lo\data`), không đưa vào repo.
  - US500: `US500Cash#`. M5 từ cuối 2016; 2011–2016 chỉ có nến ngày.
  - Vàng: `GOLD.i#`. M5 từ 06/2014; 2001–2014 chỉ có nến ngày.
  - FX: `USDJPY#` (2000+), `EURUSD#` (2008+), `GBPUSD` (2000+), `USDCAD` (2001+), `USDCHF#` (2012+).
  - Không có chỉ số cổ phiếu châu Âu/Nhật dài hạn trên tài khoản này (EU50Cash không lấy được), không có VIX, không có trái phiếu.
- **Offset giờ server đã kiểm**: nến khối lượng lớn nhất của US500 là 16:30 server cả tháng 1 lẫn tháng 7/2024 (= mở cửa cash 09:30 New York), spread EURUSD nở mạnh nhất ở 00:00 server (= rollover 17:00 New York). Vậy **giờ server = giờ New York + 7 tiếng** quanh năm (UTC+2 mùa đông Mỹ, UTC+3 mùa hè Mỹ). Mọi giờ trong luật dưới đây quy đổi qua múi giờ thật (America/New_York, Europe/London, Europe/Berlin, Asia/Tokyo, giờ VN UTC+7).
- Giá vào/ra = giá mở của nến M5 bắt đầu đúng mốc giờ. Thiếu nến trong 10 phút quanh mốc thì bỏ lệnh đó.
- Không vào/ra trong 16:55–17:10 New York (khe rollover ~04:00–05:00 VN).

## 1. Chi phí kiểu Exness (cố định, trừ mỗi lệnh khứ hồi)

| Mã | Spread khứ hồi | Swap long / đêm | Swap short / đêm | Ngày ×3 |
|---|---|---|---|---|
| Vàng | 0,20 USD | −0,4692 USD/oz theo giá hiện tại (= −46,92/lot), quy ra % giá rồi áp theo giá lúc vào | theo tỉ lệ short/long của XM (+16,53/−74,75) | thứ Tư |
| US500 | 0,40 điểm | −1,578/điểm-lot theo giá hiện tại, quy ra % giá | theo tỉ lệ short/long của XM (+0,19/−1,31) | thứ Sáu |
| EURUSD | 1,0 pip | swap XM hiện tại (proxy) | swap XM hiện tại (proxy) | thứ Tư |
| GBPUSD | 1,2 pip | như trên | như trên | thứ Tư |
| USDJPY | 1,2 pip | như trên | như trên | thứ Tư |
| USDCAD | 1,8 pip | như trên | như trên | thứ Tư |

Spread FX là giả định cho tài khoản cent Exness (chưa có số đo thật). Swap FX là swap XM hiện tại dùng làm proxy cho mọi năm. Số đêm = số lần đi qua 17:00 New York.

## 2. Luật từng hiệu ứng: (a) chỉ giờ/lịch, (b) = (a) + đúng một điều kiện giá

| ID | Mã | (a) chỉ giờ/lịch | (b) thêm một điều kiện (biết trước lúc vào) | Placebo (đối chứng) | Mốc chia cũ/mới |
|---|---|---|---|---|---|
| E13 | US500 (nến ngày, 2011+) | Short tại giá đóng ngày (17:00 NY) của ngày giao dịch cuối tháng, đóng tại giá đóng ngày giao dịch kế tiếp | Chỉ khi lợi nhuận từ đầu kỳ đến lúc vào > 0 (đầu quý cho tháng 3/6/9/12, đầu tháng cho các tháng khác) | Cùng luật trên ngày ngẫu nhiên không phải cuối tháng | 2019-01-01 |
| E03 | Rổ EURUSD, GBPUSD, USDJPY, USDCAD | Bán USD (long EURUSD/GBPUSD, short USDJPY/USDCAD) 15:00 → 16:00 London ngày làm việc cuối tháng; kết quả = trung bình 4 cặp | Chỉ khi US500 tăng từ đầu tháng đến đóng cửa ngày hôm trước (proxy cho dòng hedge: không có chỉ số cổ phiếu nước ngoài dài hạn) | Cùng cửa sổ 15:00–16:00 London trên ngày làm việc không phải cuối tháng | 2015-01-01 |
| E07 | US500 (M5) | Long từ 14:00 NY ngày làm việc trước ngày công bố FOMC (họp theo lịch) đến 13:55 NY ngày công bố | Chỉ khi biến động thực 20 ngày của US500 > trung vị 252 ngày (proxy VIX cao) | Cùng cửa sổ trên ngày không có FOMC | 2021-07-01 |
| E08 | US500 (nến ngày, 2011+) | Long từ đóng cửa ngày giao dịch áp chót của tháng đến đóng cửa ngày giao dịch thứ 3 tháng sau | Chỉ khi giá đóng lúc vào > SMA200 ngày | 4 ngày liên tiếp ngẫu nhiên không chạm cửa sổ giao tháng | 2019-01-01 |
| E01 | USDJPY | Long 01:00 → 07:55 VN ngày Gotobi (5,10,15,20,25,30 và ngày cuối tháng nếu tháng không có ngày 30; rơi cuối tuần thì lùi về thứ Sáu); bỏ thứ Hai | Chỉ khi ER(H1, 24) lúc vào < 0,30 (thị trường đi ngang) | Cùng cửa sổ, ngày thứ Ba–Sáu không phải Gotobi | 2018-01-01 |
| E10 | US500 (M5) | Long 15:55 NY → 09:30 NY ngày giao dịch kế tiếp, mỗi ngày | Chỉ khi phiên cash cùng ngày (09:30 → 15:55 NY) giảm | Cùng độ dài giữ lệnh, giờ vào ngẫu nhiên khác (cách 15:55 NY ≥ 2 tiếng), cùng ngày | 2021-07-01 |
| E04 | Rổ 4 cặp như E03 | Mỗi fix (Tokyo 09:55 JST, ECB 14:15 Frankfurt, London 16:00): long USD 60 phút trước fix, short USD 60 phút sau fix | Chỉ khi biến động thực 20 ngày của US500 > trung vị 252 ngày (proxy VIX cao) | Cùng mẫu hai chân, tâm đặt ở giờ ngẫu nhiên cách mọi fix ≥ 2 tiếng | 2018-01-01 |
| E22 | Vàng (nến ngày, 2001+) | Long cả tháng 1, 8, 9, 11 (từ đóng cửa ngày giao dịch cuối tháng trước đến đóng cửa ngày giao dịch cuối tháng) | Chỉ khi giá đóng lúc vào > SMA200 ngày | Long cả tháng ở các tháng khác (2–7, 10, 12) | 2013-01-01 |
| E20 | Vàng (M5, 2014+) | Đánh ngược chiều cú chạy 12:00 → 12:30 VN; vào 12:30, đóng 14:30 VN | Chỉ khi cú chạy 12:00 → 12:30 ngược chiều xu hướng sáng (08:00 → 12:00 VN) — đúng ý Anh | Cùng luật dời sang giờ ngẫu nhiên khác trong ngày (cùng ngày) | 2020-07-01 |
| E24 | USDCAD (2001+) | Pha 1: short từ đóng cửa ngày giao dịch cuối tháng 6 đến cuối tháng 7. Pha 2: long từ đó đến ngày giao dịch cuối cùng ≤ 25/9 | Mỗi pha chỉ vào khi giá lúc vào nằm cùng phía SMA50 với chiều lệnh (short dưới SMA50, long trên) | Cùng chiều, cùng độ dài, ngày bắt đầu ngẫu nhiên ngoài tháng 7–9 | 2014-01-01 |
| E05 | USDJPY (2008+) | Long từ 16:00 London đến 16:55 NY (trước rollover, không swap) | Chỉ khi rổ USD tự dựng (EUR 57,6 · GBP 11,9 · CAD 9,1 · CHF 3,6, chuẩn hóa; không dùng JPY) tăng từ 00:00 London đến 16:00 London | Cùng độ dài, giờ vào ngẫu nhiên khác trong ngày (cùng ngày) | 2018-01-01 |

Lịch FOMC (họp theo lịch, không tính họp bất thường) lấy từ federalreserve.gov.

## 3. Chỉ số

- Lợi nhuận mỗi lệnh = (giá ra − giá vào) × chiều − spread − swap, tính bằng bp của giá vào; rổ thì lấy trung bình các cặp.
- Báo: số lệnh, tổng lợi nhuận (%), PF, DD lớn nhất trên đường cộng dồn (%), trung bình bp/lệnh, cùng các số đó cho giai đoạn cũ và mới.
- Placebo: 2.000 lần rút từ nhóm đối chứng, cùng số lệnh. p = (1 + số lần placebo có trung bình ≥ thực tế) / 2.001.
- Gắn cờ (không loại trước): ngày FOMC, ngày NFP (thứ Sáu đầu tháng, xấp xỉ), tuần lệch DST Mỹ–Anh. Báo kết quả có và không có ngày gắn cờ. Không có lịch CPI trên máy nên chưa gắn cờ CPI.

## 4. Cổng và FDR (đăng ký trước)

- p của mỗi hiệu ứng = min(1, 2 × min(p_a, p_b)) (Bonferroni cho 2 bản).
- FDR Benjamini–Hochberg trên **28 giả thuyết** của catalog; 17 hiệu ứng không test trong lô này lấy p = 1.
- **ĐẠT C1–C2 (Python)** khi bản được chọn có đủ: lợi nhuận sau phí > 0 ở cả giai đoạn cũ và mới, PF > 1 ở cả hai, placebo p < 0,05, FDR q ≤ 0,10, và ≥ 30 lệnh.
- Bản (b) chỉ được chọn khi trung bình bp/lệnh của (b) cao hơn (a) ở **cả hai** giai đoạn **và** p placebo của (b) < 0,05. Không thì dùng (a).
- **C3**: hiệu ứng ĐẠT C2 được chạy lại trên MT5 tester (Model 4, tick thật) ở 4 bản tester `E:\mt5_tester\q1..q4`. Không đạt C2 thì không chạy MT5.
- C4 (demo) và C5 (live) chỉ khi Anh quyết định. Lô này không gắn EA nào.
- Không chỉnh tham số sau khi thấy kết quả.
