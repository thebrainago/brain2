# Backtest 4 ý tưởng GEX: gamma regime, Call Wall roll, Expected Move, ghim cuối phiên

Ngày chạy: 09–10/12/2026 (giờ VN). Script: cùng thư mục. **Không commit dữ liệu thô.** Tất cả điểm là điểm giá ES (≈ US500); chi phí đã trừ.

## 1. Dữ liệu dùng (và chỗ thiếu)

| Nguồn | Phạm vi | Dùng cho | Ghi chú |
|---|---|---|---|
| gex-levels.com, bảng ES hằng ngày (đọc miễn phí từ file tĩnh của trang `/es-history`) | 02/06/2014 → 07/08/2026, 3.065 phiên (3.060 khớp giá) | Ý 4, 5, 6 (dài hạn) | Call Wall, Put Wall, Gamma Flip, net GEX; **tính từ chuỗi SPX cuối ngày, mọi kỳ hạn ≤60 DTE**, nên tường nằm sát giá (trung vị 0,05% từ 2024), khác định nghĩa 0DTE của Fxaurum. Gamma Flip trống ở 48% số phiên. Mức của ngày t chỉ dùng từ phiên t+1. |
| ES=F nến ngày OHLC (yfinance) | 2000 → 09/12/2026 | Ý 4, 5, 6 | Giá đóng cửa khớp đúng cột `spot` của gex-levels. |
| VIX đóng cửa (yfinance) | cùng kỳ | Ý 6: σ ngày = giá mở × VIX/100/√252 | **Chỉ là proxy** của Expected Move (VIX là IV 30 ngày, không phải 0DTE). |
| ES=F nến 1 giờ (yfinance) | 19/07/2024 → 09/12/2026 | Ý 6: thử stop theo đường đi giá | Nến 1h nên thứ tự chạm trong nến không biết: giả định bảo thủ, nến vào lệnh mà chạm stop thì tính thua. |
| Bản đồ sáng do gex-levels.com công bố (`api.gex-levels.com/public/history?symbol=ES`) | 10/08 → 08/12/2026, 76 phiên (55 phiên có Max Pain) | Ý 10 | Chỉ có 76 phiên (API công khai không trả xa hơn) và Max Pain chỉ có giá trị trong khoảng 10/08 → 30/10; từ đó về sau trường này bằng 0. |
| ES=F 5 phút / 1 giờ (yfinance) | 30/09 → 09/12/2026 (5m), thực dùng 30/09 → 30/10; từ 2024 (1h) | Ý 10 | 5m chỉ phủ 23 phiên có Max Pain (16 phiên long gamma). |
| **Pilot Fxaurum tự ghi (VPS)**: `levels_v2.jsonl` (Call/Put Wall, flip, regime, Max Pain mỗi ~10–15 phút) + chuỗi quyền chọn thô `fxa_raw` | 30/11 → 09/12/2026, ~7 phiên đủ, **ES và GC** | Pilot cả 4 ý | Có lỗ hổng ghi (từ sáng 03/12 đến sáng 04/12 giờ VN, và cuối tuần). Chuỗi 0DTE ES biến mất khỏi dữ liệu thô từ khoảng 13:30 ET nên Max Pain/volume lấy từ bản chuỗi cuối còn có. Giá lấy từ ES=F/GC=F 5 phút. |

**Không dùng được:**
- **emlama/gex-backtesting (513 ngày SPX 0DTE):** README trỏ dữ liệu 2,3 GB về `http://45.55.51.49/...`; máy chủ không phản hồi (timeout), và dữ liệu cũng không kèm giá SPX trong ngày. Không tải được.
- **FlashAlpha, OpenGEX, gex-engine:** là công cụ tính GEX từ chuỗi quyền chọn; ta không có chuỗi lịch sử nào dài hơn 9 ngày để chạy qua chúng.
- **Vàng (GC):** gex-levels.com không có trang cho vàng, nên **GC chỉ có pilot ~8 phiên**; không có kết luận dài hạn nào cho vàng.

## 2. Phương pháp (cố định trước khi xem kết quả)
- Chi phí: 0,4 điểm/vòng (US500) quy theo giá (`0,4 × giá/7000`) để các năm cũ không bị phạt quá tay; GC pilot 0,25.
- Chỉ tính tường cách giá mở ≥0,1% (daily) hoặc ≥0,05% (pilot); cách vào lệnh: **fade** = giới hạn tại tường, **breakout** = stop-entry cách tường 0,04%; thoát ở đóng cửa phiên (không stop), trừ phần thử stop của ý 6.
- **Long/short gamma:** chính theo dấu net GEX của phiên trước (định nghĩa của gex-levels); song song chạy bản theo **giá trên/dưới Gamma Flip** (đúng cách Anh nói), vì hai cách này **không trùng nhau**: 893 phiên net GEX dương nhưng giá nằm dưới flip.
- Placebo: p là xác suất một tập sự kiện ngẫu nhiên cùng cỡ rút từ toàn bộ sự kiện (mọi regime) có TB ≥ tập đã chọn (10.000 lần); cho tổ hợp 4c là hoán vị nhãn regime theo ngày (5.000 lần); stop là lật dấu cặp (20.000 lần); ý 10 là hoán vị độ lệch tới mục tiêu giữa các phiên. Holm áp dụng trên **15 kiểm định chính** (bảng cuối mục 3). Pilot (n≤7) không tính p.
- "60% đầu / 40% sau" theo thứ tự thời gian của sự kiện.

## 3. Kết quả từng ý tưởng

### Ý 4. Gamma regime: fade tường khi long gamma, breakout tường khi short gamma
ES, 2014–2026, daily, regime theo **net GEX**:

| Mẫu | n | Thắng % | TB (điểm) | PF | 60% đầu: n / PF / TB | 40% sau: n / PF / TB | p | p Holm |
|---|---|---|---|---|---|---|---|---|
| fade_all | 1683 | 49.4 | -0.81 | 0.93 | 1010 / 0.94 / -0.45 | 673 / 0.93 / -1.35 | – | – |
| fade_LG | 907 | 51.3 | -1.05 | 0.90 | 544 / 0.90 / -0.60 | 363 / 0.90 / -1.73 | 0.577 | 1.000 |
| fade_SG | 776 | 47.2 | -0.52 | 0.96 | 466 / 1.05 / 0.52 | 310 / 0.89 / -2.08 | – | – |
| brk_all | 1589 | 49.3 | 0.45 | 1.04 | 953 / 1.02 / 0.19 | 636 / 1.05 / 0.85 | – | – |
| brk_LG | 842 | 47.3 | 0.86 | 1.09 | 505 / 1.06 / 0.33 | 337 / 1.11 / 1.64 | – | – |
| brk_SG | 747 | 51.5 | -0.00 | 1.00 | 448 / 0.93 / -0.69 | 299 / 1.06 / 1.02 | 0.628 | 1.000 |
| combined | 1654 | 51.4 | -0.58 | 0.95 | 992 / 0.93 / -0.54 | 662 / 0.96 / -0.63 | 0.658 | 1.000 |

Theo **giá trên/dưới Gamma Flip** (chỉ những phiên có flip, n nhỏ hơn):

| Mẫu | n | Thắng % | TB (điểm) | PF | 60% đầu: n / PF / TB | 40% sau: n / PF / TB | p | p Holm |
|---|---|---|---|---|---|---|---|---|
| fade_all(flip-defined) | 842 | 51.3 | -1.11 | 0.89 | 505 / 0.87 / -0.82 | 337 / 0.91 / -1.56 | – | – |
| fade_aboveFlip | 357 | 52.4 | -0.74 | 0.94 | 214 / 0.74 / -3.69 | 143 / 1.30 / 3.67 | 0.411 | 1.000 |
| fade_belowFlip | 485 | 50.5 | -1.38 | 0.83 | 291 / 0.91 / -0.41 | 194 / 0.80 / -2.85 | – | – |
| brk_all(flip-defined) | 780 | 47.1 | 1.03 | 1.11 | 468 / 1.10 / 0.57 | 312 / 1.12 / 1.73 | – | – |
| brk_aboveFlip | 337 | 46.3 | 0.71 | 1.06 | 202 / 1.30 / 3.20 | 135 / 0.80 / -3.03 | – | – |
| brk_belowFlip | 443 | 47.6 | 1.28 | 1.18 | 266 / 1.05 / 0.21 | 177 / 1.26 / 2.88 | 0.436 | 1.000 |
| combined(flip) | 800 | 49.8 | 0.38 | 1.04 | 480 / 1.04 / 0.21 | 320 / 1.04 / 0.62 | 0.387 | 1.000 |

- Fade tường **thua tiền** ở mọi regime (PF 0,93 chung; long gamma 0,90). Breakout không điều kiện hơi dương (PF 1,04, TB +0,45 điểm) nhưng khoảng tin cậy 95% của TB là [−1,4; +2,2] điểm, p(TB≤0)=0,31.
- Lọc theo regime **không thêm thông tin**: cả 4a, 4b, 4c lẫn bản flip đều p ≥ 0,39. Bản flip có breakout dưới flip PF 1,18 nhưng 60% đầu 1,05 và p=0,44.
- Không có kiểm định dùng sự kiện **chạm flip**: theo yêu cầu, không vào lệnh vì giá cắt flip.
- Pilot Fxaurum (0DTE, 30/11–09/12): **ES** chỉ có 3 sự kiện chạm tường (2 fade thắng, 1 breakout thua); **GC** 6 sự kiện: fade 3 lệnh TB −11,7 điểm, breakout 3 lệnh TB +9,7. Chỉ để tham khảo, quá ít để so sánh.

### Ý 5. Call Wall roll
Điều kiện: đóng cửa ngày t vượt Call Wall của ngày t−1 (tường cách ≥0,1% trước đó). "Dời lên" = Call Wall mới cao hơn ≥0,05% giá. Có 423 sự kiện, trong đó 406 dời lên và chỉ 17 không dời.

| Mẫu | n | Thắng % | TB (điểm) | PF | 60% đầu: n / PF / TB | 40% sau: n / PF / TB | p | p Holm |
|---|---|---|---|---|---|---|---|---|
| 5a_shifted_long_cc | 406 | 56.9 | 0.85 | 1.05 | 244 / 1.23 / 2.63 | 162 / 0.93 / -1.83 | 0.842 | 1.000 |
| 5a2_shifted_retest_buy | 191 | 43.5 | -15.10 | 0.32 | 115 / 0.42 / -9.10 | 76 / 0.25 / -24.18 | 0.542 | 1.000 |
| 5b_notshifted_fade_cc | 17 | 41.2 | -1.46 | 0.85 | 10 / 0.71 / -1.72 | 7 / 0.93 / -1.08 | 0.407 | 1.000 |

- **Phép thử bị suy biến:** với tường tính từ mọi kỳ hạn ≤60 DTE, tường gần như luôn đuổi theo giá, 96% sự kiện là "dời lên". Nhánh "không dời → fade" chỉ có 17 lệnh, không kết luận được.
- Mua theo hướng đóng→đóng: PF 1,05, p=0,84 (không hơn việc mua ngẫu nhiên một ngày). **Mua retest tại tường cũ thua nặng** (PF 0,32, TB −15 điểm/lệnh): những ngày giá quay lại chạm tường cũ thường là ngày giảm mạnh và đóng cửa thấp.
- Pilot (30/11–09/12): ES 1 sự kiện (thắng +3,9), GC 3 sự kiện (dời lên 1 thắng +16,6; không dời 2 lệnh TB −8,7).

### Ý 6. Expected Move
**6a/6b. Fade chạm ±1σ ngày** (σ = giá mở × VIX/100/√252, trung bình 46,7 điểm = 1,27% giá; giá chạm 16,8% số phía-ngày), thoát ở đóng cửa:

| Mẫu | n | Thắng % | TB (điểm) | PF | 60% đầu: n / PF / TB | 40% sau: n / PF / TB | p | p Holm |
|---|---|---|---|---|---|---|---|---|
| 6_EMfade_all | 1031 | 47.9 | -0.19 | 0.98 | 619 / 0.96 / -0.29 | 412 / 1.00 / -0.03 | – | – |
| 6a_EMfade_LG | 484 | 47.1 | -0.34 | 0.96 | 290 / 1.04 / 0.27 | 194 / 0.91 / -1.25 | 0.541 | 1.000 |
| 6b_EMfade_SG | 547 | 48.6 | -0.06 | 1.00 | 328 / 0.97 / -0.25 | 219 / 1.02 / 0.23 | 0.952 | 1.000 |

**6c/6d. Stop theo EM so với stop cố định** (ES=F 1h, 2024-07-19 → 2026-12-07, 194 sự kiện fade ±1σ mọi regime; stop cố định trung vị bằng ¼σ = 19.4 điểm):

| Kiểu stop (fade ±1σ, thoát cuối phiên) | n | Thắng % | TB (điểm) | PF | 60% đầu: PF / TB | 40% sau: PF / TB |
|---|---|---|---|---|---|---|
| no_stop | 194 | 47.4 | 1.01 | 1.05 | 1.25 / 4.71 | 0.79 / -4.50 |
| fixed_5pt | 194 | 11.9 | -0.80 | 0.83 | 0.88 / -0.55 | 0.76 / -1.16 |
| fixed_10pt | 194 | 21.6 | -0.49 | 0.94 | 1.05 / 0.37 | 0.79 / -1.77 |
| fixed_20pt | 194 | 33.5 | 0.20 | 1.02 | 0.99 / -0.14 | 1.06 / 0.72 |
| fixed_median(0.25sg)=19.4pt | 194 | 32.0 | -1.05 | 0.92 | 1.02 / 0.22 | 0.78 / -2.93 |
| EM_0.25sg | 194 | 34.0 | 2.25 | 1.17 | 1.40 / 4.71 | 0.90 / -1.41 |
| EM_0.5sg | 194 | 40.7 | 1.02 | 1.06 | 1.41 / 6.55 | 0.66 / -7.21 |
| EM_1.0sg | 194 | 46.9 | 3.09 | 1.17 | 1.35 / 6.04 | 0.93 / -1.29 |

| So sánh cặp (cùng 194 sự kiện) | Chênh TB (điểm/lệnh) | p một phía | p Holm |
|---|---|---|---|
| EM_0.25sg − fixed_5pt | 3.05 | 0.153 | 1.000 |
| EM_0.25sg − fixed_median(0.25sg)=19.4pt | 3.30 | 0.116 | 1.000 |
| EM_0.5sg − fixed_10pt (tham khảo, ngoài Holm) | 1.51 | 0.336 | – |
| EM_0.25sg − no_stop (tham khảo, ngoài Holm) | 1.24 | 0.365 | – |

- Fade ±1σ **không có lợi thế** ở cả long lẫn short gamma (PF 0,96 và ≈1,0). Regime không phân biệt được.
- Stop cố định **5 điểm** chỉ cho 11,9% lệnh thắng (σ trung bình trong mẫu này 82 điểm, nên 5 điểm chỉ ≈6% σ). Stop EM ¼σ (trung vị 19 điểm) tốt hơn 3,0 điểm/lệnh so với stop 5 điểm, nhưng p=0,15 (Holm 1,0) và nửa sau mẫu PF 0,91, nên mới là gợi ý chưa phải bằng chứng. Stop EM vs stop cố định *cùng độ rộng trung bình*: +3,3 điểm nhưng p=0,12; tức "co giãn theo σ" chưa chứng minh hơn "đúng độ rộng".
- Pilot Fxaurum dùng EM thật từ straddle 0DTE (7 phiên): ES 1 sự kiện (+0,8), GC 3 sự kiện (TB +0,9, PF 1,14). Quá ít.

### Ý 10. Cuối phiên Mỹ, long gamma: ghim về Max Pain?
Mục tiêu = Max Pain công bố buổi sáng, hướng = về phía Max Pain, vào 14:30 ET (ES 5 phút) thoát 16:00 ET. Placebo: hoán vị độ lệch tới Max Pain giữa các phiên.

| Mẫu | n | Thắng % | TB (điểm) | PF | 60% đầu: n / PF / TB | 40% sau: n / PF / TB | p | p Holm |
|---|---|---|---|---|---|---|---|---|
| MP_ES5m_all | 23 | 65.2 | 6.46 | 3.68 | 14 / 4.59 / 6.08 | 9 / 3.00 / 7.04 | – | – |
| MP_ES5m_LG | 16 | 68.8 | 4.24 | 3.15 | 10 / 3.93 / 4.60 | 6 / 2.38 / 3.64 | 0.024 | 0.360 |
| MP_ES5m_SG | 7 | 57.1 | 11.53 | 4.37 | 4 / 7.32 / 12.73 | 3 / 2.87 / 9.93 | – | – |

Biến thể 60 phút cuối (ES 1h, 15:00→16:00 ET, nhiều phiên hơn, từ tháng 8):

| Mẫu | n | Thắng % | TB (điểm) | PF | 60% đầu: n / PF / TB | 40% sau: n / PF / TB | p | p Holm |
|---|---|---|---|---|---|---|---|---|
| MP_ES1h_last60_all | 33 | 45.5 | 3.92 | 2.13 | 20 / 0.61 / -1.24 | 13 / 4.00 / 11.85 | – | – |
| MP_ES1h_last60_LG | 15 | 46.7 | -0.62 | 0.83 | 9 / 0.74 / -0.65 | 6 / 0.89 / -0.57 | 0.445 | 1.000 |
| MP_ES1h_last60_SG | 18 | 44.4 | 7.70 | 3.32 | 11 / 0.60 / -1.47 | 7 / 9.06 / 22.10 | – | – |

- Với cửa sổ 90 phút (ES 5m), 16 phiên long gamma: giá tiến về Max Pain trong 62,5% phiên, PF 3,15, p thô 0,024 – nhưng **Holm trên 15 kiểm định là 0.36**, và chỉ có 16 phiên. Phiên short gamma cũng "ghim" (n=7), nên bằng chứng cho chữ "long gamma" yếu.
- Biến thể 60 phút cuối với nhiều phiên hơn **không lặp lại** (long gamma PF 0,83, p=0,45). Hai cửa sổ chồng lấn một phần mẫu nên không độc lập.
- Pilot Fxaurum tự ghi: cùng cách đo với Max Pain tính lại từ OI và với **strike volume cao nhất** trong ngày. **ES** 6 phiên (3 long gamma, cửa sổ 14:30–16:00 ET): Max Pain TB +7,9 điểm/lệnh, strike volume −2,4; **GC** (90 phút cuối trước 13:30 ET, giờ đóng cửa COMEX; 7 phiên, 6 long gamma): Max Pain TB −3,6 điểm (1/6 thắng); strike volume TB +0,4 (4/6 thắng). Chỉ là ghi chú, n≤7.

### Bảng kiểm định chính và hiệu chỉnh Holm (15 kiểm định)
| Kiểm định | p thô | p Holm |
|---|---|---|
| 10a Ghim Max Pain 14:30–16:00 ET, long gamma (ES 5m) | 0.024 | 0.360 |
| 6d Stop EM ¼σ vs stop cố định cùng độ rộng TB | 0.116 | 1.000 |
| 6c Stop EM ¼σ vs stop cố định 5 điểm | 0.153 | 1.000 |
| 4c-flip Kết hợp theo flip | 0.387 | 1.000 |
| 5b Call Wall không dời → fade | 0.407 | 1.000 |
| 4a-flip Fade, giá trên flip | 0.411 | 1.000 |
| 4b-flip Breakout, giá dưới flip | 0.436 | 1.000 |
| 10b Ghim Max Pain 15:00–16:00 ET, long gamma (ES 1h) | 0.445 | 1.000 |
| 6a Fade ±1σ EM, long gamma | 0.541 | 1.000 |
| 5a2 Call Wall dời lên → mua retest | 0.542 | 1.000 |
| 4a Fade tường, long gamma (net GEX>0) | 0.577 | 1.000 |
| 4b Breakout tường, short gamma (net GEX<0) | 0.628 | 1.000 |
| 4c Kết hợp 4a+4b (net GEX) | 0.658 | 1.000 |
| 5a Call Wall dời lên → mua (đóng→đóng) | 0.842 | 1.000 |
| 6b Fade ±1σ EM, short gamma (2 phía) | 0.952 | 1.000 |

Không kiểm định nào qua ngưỡng 0,05 sau Holm.

## 4. Kết luận từng ý

| Ý | Kết luận | Lý do ngắn |
|---|---|---|
| 4. Gamma regime (fade/breakout tường) | **Loại** | 3.000+ sự kiện, regime không thêm thông tin (p ≥ 0,39), fade tường thua tiền. |
| 5. Call Wall roll | **Loại** | Phép thử suy biến (96% "dời lên"); mua retest PF 0,32; nhánh fade chỉ 17 lệnh. |
| 6. EM làm mức fade | **Loại** | PF ~0,96–0,99 ở cả hai regime. |
| 6. Stop theo EM (≥¼σ) | **Danh sách theo dõi** (không phải ứng viên demo) | Stop ¼σ tốt hơn stop 5 điểm +3,0 điểm/lệnh nhưng p=0,15 và nửa sau mẫu yếu. Nguyên tắc "đừng đặt stop dưới ¼σ" hợp lý: stop 5 điểm chỉ thắng 11,9%. |
| 10. Ghim cuối phiên về Max Pain | **Danh sách theo dõi** | Chỉ 16 phiên (ES 5m), p thô 0,024, Holm 0.36; biến thể 60 phút không lặp lại. Cần ≥60 phiên long gamma, tiếp tục ghi `levels_v2` + chuỗi thô. |
| **Ứng viên demo** | **Không có** | |

## 5. Giới hạn cần nhớ
- Tường dài hạn là loại "mọi kỳ hạn ≤60 DTE, tính từ chuỗi cuối ngày", sát giá hơn nhiều so với tường 0DTE Fxaurum; kết luận dài hạn **không** tự động áp cho tường 0DTE trong ngày.
- Daily OHLC: không biết thứ tự cao/thấp trong ngày, nên không có stop trong ý 4–5 (thoát đóng cửa); đây là lý do nhánh stop của ý 6 được làm riêng trên nến 1h.
- σ trong phần dài hạn là proxy từ VIX; EM thật từ chuỗi 0DTE chỉ có trong pilot.
- **GC chỉ là pilot ~8 phiên**. Fxaurum mới ghi từ 30/11/2026; mẫu pilot (n=1–7 mỗi ô) chỉ để kiểm tra pipeline chạy được, không có giá trị thống kê.
- Số kiểm định chính là 15, mức Holm đã tính; các bảng nhạy cảm (flip, biến thể 60 phút, so sánh stop tham khảo) là thăm dò.
- ES=F là hợp đồng liên tục chưa điều chỉnh; ngày đổi hợp đồng có thể lệch mức tường vài điểm.

## 6. Chạy lại
`fetch_data.py` (tải giá/mức công khai) → `t_long.py` → `t_stops.py` → `t_pilot.py` (cần file xuất từ VPS: `levels_v2.jsonl`, `raw/*_raw_*.jsonl.gz`, chỉ đọc) → `t_pin.py` (cần `pub_es.json` tải bằng curl từ API công khai) → `make_report.py`. Chỉ số tổng hợp lưu ở `results/*.json`.
