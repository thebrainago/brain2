# Việc 3 cuối tuần: tối ưu tổ hợp 12 hệ và EA thứ 13

Ngày làm: 05/12/2026. Phân tích chạy trên box, còn compile và Strategy Tester EA13 chạy trên máy nhà. Không đụng VPS, không đụng tài khoản real.

## A. Tổ hợp 12 hệ (sách Cân bằng 29/11)

**Dữ liệu:** 2.847 lệnh deals MT5 tick thật của XM, từ 01/06 đến 25/11/2026 (cache `portfolio_layer`). Equity tính thả nổi từng phút M1, DD lấy theo equity xấu nhất trong nến.

**Đơn vị:** USD trên demo 10.000 USD ở lot demo đang chạy (×1,5 lot sách). Con số này tương đương USC trên tài khoản cent 10.000 USC khi chạy cùng hệ số lot ×1,5. Chia mẫu thành IS (06–08) và OOS (09–11).

Nền 12 hệ: lãi 32.923, DD 1.903 (19,0%). IS: lãi 16.971, DD 1.105. OOS: lãi 15.963, DD 1.903.
Đợt DD lớn nhất là 08/09 18:20 → 10/09 13:59. Những hệ góp nhiều vào đợt này: u2 −474, xs6 −382, up2 −280, xs2 −264, u12 −225.

### Từng hệ
| Hệ | Lệnh | Lãi | DD | Lãi/DD | PF | Lãi OOS | DD OOS |
|---|---|---|---|---|---|---|---|
| g2 | 400 | 2.396 | 664 | 3,61 | 7,47 | 1.162 | 446 |
| x1 | 461 | 3.159 | 1.548 | 2,04 | 3,81 | 1.380 | 1.548 |
| xs2 | 115 | 3.305 | 763 | 4,33 | 1,82 | 1.332 | 763 |
| xs4 | 270 | 2.596 | 699 | 3,71 | 1,31 | 1.397 | 386 |
| xs6 | 95 | 2.701 | 696 | 3,88 | 1,98 | 1.102 | 664 |
| xs7 | 89 | 2.350 | 642 | 3,66 | 1,60 | 768 | 642 |
| xs10 | 120 | 4.056 | 889 | 4,56 | 1,92 | 2.394 | 285 |
| u13 | 327 | 3.119 | 515 | 6,06 | 2,78 | 1.500 | 515 |
| u12 | 205 | 2.172 | 490 | 4,43 | 3,60 | 1.139 | 490 |
| u2 | 276 | 1.724 | 1.312 | **1,31** | 1,89 | 1.027 | 1.271 |
| up1 | 282 | 2.993 | 774 | 3,87 | 2,92 | 1.421 | 461 |
| up2 | 207 | 2.351 | 649 | 3,62 | 2,70 | 1.342 | 649 |

**Tương quan lãi/lỗ theo ngày:** hầu hết các cặp nằm trong khoảng −0,19 đến 0,28. Riêng cặp **u12–up2 là 0,67**, vì hai hệ cùng dùng tín hiệu `rnd_break_50`, nên gần như là một hệ chạy hai lần.

### Bỏ từng hệ (cả giai đoạn)
Bỏ u2 cho kết quả tốt nhất: lãi/DD 19,32, DD 1.615. Xếp sau là bỏ up2 (18,89; DD 1.618), bỏ u12 (18,36), bỏ xs6 (18,12). Nếu bỏ xs10, x1 hoặc up1, lãi/DD xấu đi, xuống dưới 16.

### Các phương án thử (lãi / DD; lãi/DD; IS; OOS)
| Bộ | Lãi | DD | Lãi/DD | Lãi/DD IS | Lãi OOS | DD OOS | Lãi/DD OOS |
|---|---|---|---|---|---|---|---|
| 12 hệ nền | 32.923 | 1.903 | 17,30 | 15,36 | 15.963 | 1.903 | 8,39 |
| **u2 ×0,5** | 32.061 | 1.664 | 19,27 | 15,19 | 15.449 | 1.664 | 9,28 |
| bỏ u2 | 31.199 | 1.615 | 19,32 | 15,03 | 14.936 | 1.615 | 9,25 |
| u2 ×0,5, up2 ×0,5 | 30.885 | 1.584 | 19,50 | 15,14 | 14.779 | 1.584 | 9,33 |
| bỏ u2, x1 ×0,5 | 29.620 | 1.437 | 20,61 | 13,90 | 14.246 | 1.437 | 9,91 |
| Trọng số tối ưu trên IS (0/0,5/1/1,5) | 34.504 | **2.459** | 14,03 | 24,19 | 16.148 | 2.459 | 6,57 |

Kết luận: **không nên tối ưu trọng số theo IS.** IS đẹp gấp đôi nhưng DD OOS tăng từ 1.903 lên 2.459, tức là khớp quá. Chỉ nên làm thay đổi nhỏ, có lý do rõ ràng:
1. **u2 ×0,5.** Hệ này có lãi/DD thấp nhất (1,31) và lỗ nặng nhất trong đợt DD tháng 09. Giảm một nửa làm DD giảm 239 (−12,6%) mà chỉ mất 2,6% lãi, và cải thiện cả OOS.
2. Tùy chọn **up2 ×0,5**, vì up2 trùng tín hiệu với u12 (tương quan 0,67). DD giảm thêm 80, lãi mất thêm 1.176.
3. Giữ nguyên 10 hệ còn lại ở lot hiện tại.
4. Kết hợp với lớp quản lý chung đã đề xuất ngày 02/12 (`backtest_portfolio_layer`): trần vàng 0,25 lot, US500 7 lot, trailing chung theo ATR. Lớp này một mình đã cho DD 1.390. Chưa chạy chung với u2 ×0,5, đây là việc tiếp theo.

### Stress test lot (DD tính trên vốn 10.000)
| Lot | 12 hệ: lãi / DD / %DD | u2 ×0,5: lãi / DD / %DD |
|---|---|---|
| 1× sách | 21.949 / 1.268 / 12,7% | 21.374 / 1.109 / 11,1% |
| 1,5× (demo hiện tại) | 32.923 / 1.903 / 19,0% | 32.061 / 1.664 / 16,6% |
| 2× sách | 43.897 / 2.537 / 25,4% | 42.748 / 2.219 / 22,2% |

Lot tăng tuyến tính nên DD cũng tăng tuyến tính. Ký quỹ đỉnh ở mức 1,5× là 1.276 (đòn bẩy 1:200), tức margin level thấp nhất khoảng 650%, còn xa mức stop-out.
**Lot an toàn cho tài khoản cent:** chạy **1× sách** (bảng `lot_cent` trong `he_systems.py`) cho mỗi 10.000 USC, cộng với u2 ×0,5. DD dự kiến khoảng 11%. Mức 1,5× chỉ nên dùng khi chấp nhận DD khoảng 17–19%. Mức 2× vượt 22%, không khuyến nghị cho sách không SL.
Lưu ý: vốn dưới 10.000 USC thì lot vàng nhỏ (g2 0,02, x1 0,01) sẽ bị làm tròn lên 0,01, tức rủi ro thật cao hơn tỉ lệ.

## B. EA thứ 13: `EA13_TayAnh`

Mã nguồn và đặc tả ở `cuoi_tuan/ea13/` (README.md, EA13_TayAnh.mq5). EA tái hiện cách đánh tay của Anh theo logic của các script VPS `real_trend.py`, `real_dca4.py` và `real_hedge2.py`, nhưng dùng luật cố định thay cho vùng giá Anh chọn tay. Cụ thể: không SL cố định, trần 0,25 lot, nhồi đuổi theo trend H1 (cách 10 giá và 15 phút), nhồi lùi không SL, hedge SELL chỉ khi breakdown, tỉa lệnh lỗ, đóng rổ theo tổng P&L, trailing đỉnh − 14 cho lệnh lãi.

**Compile:** MetaEditor trên máy nhà, 0 lỗi, 0 cảnh báo.
**Strategy Tester trên máy nhà:** terminal XM portable, GOLD.i#, M5, chế độ M1 OHLC, 01/06–25/11/2026, vốn 10.000, lot 0,01 (tương đương 10.000 USC trên tài khoản cent).
- Lãi ròng **−295,95**, PF 0,96, 601 lệnh, thắng 71,55%.
- DD balance tối đa 1.933,50 (17,14%), DD equity tối đa 1.977,62 (17,49%).
- Lệnh lỗ lớn nhất −276,71, lệnh lãi lớn nhất 93,50.

**Mô phỏng trên box** (M5, cùng giai đoạn; giá vàng đi từ 4.540 xuống 3.654, giảm 20%):
- Chỉ BUY, không cắt rổ: lãi từ −1.110 đến −4.311, DD 2.741–7.386. Rổ nhồi lùi không SL bị kẹt trong xu hướng giảm.
- Thêm tỉa lỗ và hedge breakdown: lãi −1.110, DD 2.772 (tốt nhất trong nhóm không cắt).
- Thêm cắt rổ −5% balance và rổ SELL theo trend giảm: lãi +152, DD 1.530. Đây là cấu hình mặc định của EA.

**Kết luận EA13:** bản v1 chưa có lợi thế (PF 0,96). Cách đánh tay của Anh có lãi tuần này (+40%) nhờ Anh chọn đúng hướng và đúng vùng giá. Phần đó luật cố định chưa thay được. Riêng khung quản lý (trần lot, trailing, tỉa lỗ, cắt rổ) thì giúp DD giảm từ 7.386 xuống khoảng 1.530–1.978. **Chưa đưa lên demo hay real.**

## C. EA13 v2 (hướng theo HedgeEMA H1 + lọc EMA200)

Theo `02_BANG_SETUP.md`, tín hiệu vàng qua MT5 tick là VANG_HedgeEMA H1 (V5: +13.051,52 trên 10.000, PF 1,13). v2 lấy hướng từ đó (nến H1 đóng trên/dưới EMA55), giữ nguyên rổ, trailing, trần lot của v1. Lọc EMA200 (D1 hoặc H1) chỉ cho nhồi cùng hướng. Hedge ngược hướng chỉ khi breakdown. Mã: `ea13/EA13_v2.mq5`.

**Cách test:** terminal XM portable `E:\mt5_tester\p4`, GOLD.i#, vốn 10.000, lot 0,01, đòn bẩy 1:200, input mặc định trừ mục ghi khác. Giá vàng: 3.477 (01/09/2025) → 5.279 (02/2026, đỉnh) → 3.589 (11/2026). Chu kỳ tăng là 01/09/2025–27/02/2026. Chu kỳ giảm là 01/03–25/11/2026, trong đó 01/06–25/11/2026 là đoạn 4.540 → 3.654.

**Model 1 (M1 OHLC), PF / số lệnh / thắng / DD equity (% vốn):**
| Bản | Tăng 09/2025–02/2026 | Giảm 03–11/2026 | Giảm 06–11/2026 | Toàn kỳ 09/2025–11/2026 |
|---|---|---|---|---|
| v1 | +2.929,70 / 1,36 / 707 / 77,5% / 14,2% | +306,91 / 1,02 / 1.145 / 72,9% / 17,1% | −295,95 / 0,96 / 601 / 71,6% / 17,5% | +1.637,43 / 1,07 / 1.794 / 74,5% / 19,8% |
| v2 lọc H1 EMA200 | +2.340,91 / 1,24 / 653 / 79,5% / 17,3% | +2.553,38 / 1,19 / 1.021 / 79,8% / 29,3% | +1.067,84 / 1,15 / 560 / 79,5% / 18,1% | +6.399,74 / 1,30 / 1.609 / 79,9% / 17,3% |
| **v2 lọc D1 EMA200** | +4.303,23 / **1,73** / 541 / 80,8% / 13,7% | −238,64 / 0,98 / 727 / 78,0% / 22,6% | +1.570,95 / **1,25** / 518 / 79,9% / 12,1% | +5.142,47 / 1,31 / 1.259 / 79,2% / 14,4% |
| v2 không lọc | +4.510,98 / 1,54 / 683 / 80,5% / 13,2% | +2.120,26 / 1,15 / 1.044 / 79,6% / 29,0% | +793,38 / 1,10 / 561 / 78,8% / 20,4% | +8.907,94 / 1,47 / 1.586 / 80,2% / 9,2% |

**Model 4 (tick thật), toàn kỳ 01/09/2025–25/11/2026:**
| Bản | Lãi | PF | Lệnh | Thắng | DD equity |
|---|---|---|---|---|---|
| v1 | +1.665,77 | 1,07 | 1.784 | 73,8% | 2.675,82 (19,2%) |
| v2 lọc H1 | +2.955,73 | 1,12 | 1.659 | 79,2% | 4.428,02 (30,9%) |
| **v2 lọc D1** | **+4.543,24** | **1,27** | 1.267 | 78,4% | **2.530,19 (17,4%)** |
| v2 không lọc | +4.940,97 | 1,22 | 1.627 | 79,2% | 2.722,73 (23,5%) |

**Kết luận v2:**
- v2 hơn v1 ở cả hai chế độ test. Trên tick thật: lãi gấp 2,7 lần (4.543 so với 1.666), PF 1,27 so với 1,07, DD thấp hơn (17,4% so với 19,2%). Riêng đoạn 06–11/2026, v1 lỗ −295,95, còn v2 D1 lãi +1.570,95 (PF 1,25, DD 12,1%).
- **Bản nên giữ: v2 lọc D1 EMA200** (đã đặt làm mặc định). Bộ lọc H1 làm xấu DD khi test tick (30,9%), nên không dùng. Không lọc có lãi cao hơn một chút trên tick nhưng DD 23,5% và đoạn giảm 03–11/2026 có DD 29%.
- Điểm yếu: đoạn giảm 03–11/2026 bản D1 vẫn hòa vốn (−238,64, PF 0,98, DD 22,6%). Đoạn này giá đi ngang rộng sau đỉnh 5.279, hướng EMA55 bị cắt nhiều.
- Số Model 1 lệch tick thật vừa phải (v2 không lọc: +8.908 so với +4.941). Theo bài học V5/V9, chỉ tin số tick.
- Mới chạy 1 symbol (vàng XM), 1 bộ tham số, 15 tháng, chưa có walk-forward. Mới đo trên vốn 10.000 với lot 0,01, chưa đổi sang cent. Chưa đưa lên demo, real hay VPS.

## D. Kiểm tra độ bền EA13 v2 (D1 EMA200), 06/12/2026

Test trên `E:\mt5_tester\p4`, XM GOLD.i#, vốn 10.000, 0,01 lot. Không chỉnh tham số theo 2026.

**1. Lân cận tham số** (Model 1, 01/09/2025–25/11/2026, mỗi lần đổi 1 tham số rồi thử vài cặp; bản gốc +5.142,47 / PF 1,31 / DD 14,4%):
| Bản | Lãi | PF | DD equity |
|---|---|---|---|
| EMA55 → 40 | +4.325 | 1,25 | 15,9% |
| EMA55 → 70 | +5.319 | 1,32 | 15,1% |
| EMA200 D1 → 150 | +5.541 | 1,37 | 15,5% |
| EMA200 D1 → 250 | +2.571 | 1,14 | **27,9%** |
| Bước nhồi 10 → 7 | +4.233 | 1,22 | 19,7% |
| Bước nhồi 10 → 13 | +2.415 | 1,14 | **25,9%** |
| Trailing 14 → 10 | +3.489 | 1,20 | 18,2% |
| Trailing 14 → 18 | +4.662 | 1,26 | 17,0% |
| EMA 40 + 150 | +4.495 | 1,29 | 17,1% |
| EMA 70 + 250 | +2.681 | 1,15 | **28,0%** |
| Bước 7 + trail 10 | +3.454 | 1,18 | 20,8% |
| Bước 13 + trail 18 | +2.606 | 1,14 | **26,1%** |

Kết quả: 13/13 bản có PF ≥ 1,14 (không bản nào dưới 1,1). DD dưới 25% ở 9/13 bản. Bốn bản DD trên 25% đều là khi bước nhồi tăng lên 13 hoặc EMA200 tăng lên 250. Không có đỉnh đơn lẻ: lãi 2.415–5.541 quanh mức 5.142. Hướng xấu là bước nhồi **rộng hơn** và EMA200 **chậm hơn**. Hướng nhanh hơn (EMA200 = 150, EMA55 = 70, trailing 18) cho kết quả bằng hoặc tốt hơn bản gốc. Giữ mặc định 55 / 200 / 10 / 14, nếu đổi thì chỉ theo hướng nhanh hơn.

**2. Theo quý (tick thật, Model 4, tham số gốc):**
| Quý | Lãi | PF | Lệnh | Thắng | DD equity |
|---|---|---|---|---|---|
| Q3/2025 (chỉ ~tháng 9, 102 lệnh) | +810,33 | 2,24 | 102 | 79,4% | 256,51 (2,5%) |
| Q4/2025 | +840,74 | 1,27 | 226 | 77,9% | 1.520,48 (13,8%) |
| Q1/2026 | +1.832,31 | 1,40 | 341 | 82,4% | 1.562,03 (12,2%) |
| Q2/2026 | **−711,29** | **0,85** | 270 | 75,2% | 1.988,18 (19,2%) |
| Q3/2026 | **−983,53** | **0,75** | 209 | 71,8% | 1.399,21 (13,6%) |
| Q4/2026 (đến 25/11) | +1.358,60 | 2,11 | 168 | 85,1% | 622,30 (5,8%) |

4/6 quý lãi, 2/6 quý lỗ (Q2 và Q3/2026, tổng −1.694,82). DD xấu nhất một quý là 19,2%. Hai quý lỗ là giai đoạn giá đi ngang rộng và đảo chiều sau đỉnh 5.279, đúng điểm yếu đã nêu ở mục C. Tổng lãi các quý (+3.146) thấp hơn lần chạy liền 15 tháng (+4.543) vì mỗi quý bắt đầu lại từ rổ trống và không có lãi gộp qua quý.

**3. Độ nhạy broker/dữ liệu.** Trên máy nhà **không có dữ liệu Exness** (không có terminal hay lịch sử Exness; terminal Exness chỉ ở VPS, không dùng để test). Tôi thử thay bằng một nguồn khác của XM là `GOLD24-7.i#`, nhưng nguồn này chỉ có lịch sử từ 01/07/2026 nên bộ lọc D1 EMA200 không có đủ dữ liệu. Vì vậy so sánh bản không lọc, 01/07–25/11/2026, Model 1:
- GOLD.i#: +194,47, PF 1,03, 430 lệnh, DD 26,0%.
- GOLD24-7.i#: **−1.775,26**, PF 0,78, 456 lệnh, DD 20,6%.

Cùng EA, cùng giai đoạn, nguồn giá khác cho kết quả chênh 1.970 USD. Đây chưa phải Exness, và nguồn 24/7 có giao dịch ngoài giờ nên không so sánh trực tiếp được. Nhưng nó cho thấy v2 nhạy với phiên giao dịch, khoảng trống giá và swap. **Chưa kết luận được cho Exness.** Cần test trên dữ liệu Exness thật trước khi dùng trên real.

**Kết luận robust:** v2 D1 không phải đỉnh đơn lẻ về tham số (13/13 bản PF ≥ 1,14), nhưng (a) 2/6 quý lỗ trong khi giá đi ngang, (b) nhạy với nguồn dữ liệu. Nên chạy demo nhỏ trước (xem `03_TIEN_DO.md`), chưa đưa lên real.

## Việc tiếp theo (cho acc sau)
1. Chạy u2 ×0,5 cùng lớp trần lot và trailing chung (`brain2_pl/backtest_portfolio_layer/pl_run.py`), xem DD còn dưới 1.390 không.
2. EA13 v2: lân cận tham số đã xong (mục D). Còn lại: trần lot 0,15–0,35 và cắt rổ −3%/−5%/−8%; kiểm tra trên dữ liệu Exness thật.
3. Đoạn đi ngang 03–11/2026 vẫn hòa vốn: thử thêm bộ lọc ADX hoặc khoảng cách giá–EMA55 tối thiểu.
4. GB-14 (nạp lại 12 EA với lot mới) chỉ làm khi demo hết lệnh và Anh đồng ý.
