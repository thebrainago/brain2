# 18 — Backtest toàn sổ ở m = 2: số hệ chạy song song, lot, hệ số, TP/SL

06/12/2026, khoảng 00:20–01:20 giờ Việt Nam (UTC+7). Máy nhà DESKTOP-05PNLGF chạy 4 MT5 Strategy Tester song song (bản sao `E:\mt5_tester\q1..q4` của p4). Mô phỏng Python chạy trên box. Không đụng VPS, terminal demo hay `E:\brain2_grok`. Không gắn EA nào.

**Trạng thái: CHƯA CHỐT.** Anh là người chốt. Hệ DOW và mọi thay đổi tham số ở đây chỉ là đề xuất.

Mã nguồn: `cuoi_tuan/backtest_toan_so/code/`. Số liệu: `cuoi_tuan/backtest_toan_so/ket_qua/*.csv`.

## Kết luận (đọc trước)

1. **Sổ demo có 15 hệ (15 EA, cùng một terminal):** 12 hệ r5L, IBS R6b US500 (magic 20261220), IBS vàng i25-h3-MA50 (20261222) và V19 (20261219). EA13 đã bỏ. Nếu Anh duyệt DOW US500 thứ Hai (20261230) thì thành 16 hệ.
2. **Mở cùng lúc:**
   - Tối đa **11 hệ** có lệnh cùng lúc (22:30 ngày 08/09/2026, UTC+7). Thêm DOW thì vẫn là 11.
   - Theo lưới 15 phút: 0–5 hệ mở trong 81% thời gian, ≥ 8 hệ chỉ 0,8%.
   - Số lệnh: tín hiệu thô tối đa 26 lệnh. Sau trần lớp chung, r5L còn tối đa **11 lệnh**. Cộng thêm tối đa 3 lệnh ngoài lớp (IBS US500, IBS vàng, V19), hoặc 4 nếu có DOW.
3. **Kết quả sổ 15 hệ ở m = 2** (01/06–25/11/2026, chi phí Exness thật, demo khoảng 11.283 USD):
   - Lãi **+66.869 USD**. DD theo ngày 1.586, DD trong phiên ước khoảng 2.185.
   - Monte Carlo 12 tháng, DD xấu 1%: **4.040 USD (≈ 36% vốn)** nếu giữ đủ lợi thế. Nếu chỉ còn ½ lợi thế: 8.102 USD (≈ 72%), khớp với ước tính ~71% của VPS.
   - Thêm DOW: lãi +67.077, DD xấu 1% không đổi (4.040), tương quan với sổ −0,08.
4. **Tham số:** đã chạy 72 biến thể Model 4 (một tham số mỗi lần, ±25% hoặc ±1 tầng/±½–2× thời gian giữ) cho cả 12 hệ, rồi đưa từng biến thể qua lớp chung m = 2.
   - Chỉ 1 biến thể vừa tốt hơn ở cả hai nửa dữ liệu, vừa không tăng DD, vừa qua Holm: **u12 TP 8 → 10**. Mức lợi chỉ +592 USD (+0,9% sổ).
   - Các hệ cùng họ (up1, up2, u2, u13) tăng TP thì DD riêng tăng 40–200%.
   - **Đề xuất giữ nguyên toàn bộ TP/SL/bước/tầng/giữ.** u12 TP 10 chỉ đưa vào danh sách theo dõi.
5. **Trần lớp chung:** 0,40/12 tốt hơn 0,50/14: lãi hơn 1.786, DD gần bằng. Bỏ trần thì DD tăng 35% mà lãi chỉ thêm 1,8%. **Giữ 0,40/12, và đưa x1/u13 về cùng trần này** (đã nhờ VPS ở MN-003).
6. **Lot:**
   - Demo giữ m = 2 như Anh đã chốt (bảng 5.1).
   - Cent 100/200/500 USD xem bảng 5.2. Chế độ Trung bình (k = 1) cho DD xấu 1% khoảng 21%, hoặc khoảng 42% nếu chỉ còn ½ lợi thế.
   - Chế độ Rủi ro (k = 2) lên 41% / 84%, **không nên dùng cho real**.

## 1. Dữ liệu, chi phí, cách chạy

| Phần | Nguồn | Chi phí |
|---|---|---|
| 12 hệ r5L | Deals MT5 Model 4, tick thật XM (GOLD.i#, US500Cash#), 01/06–27/11/2026. Lớp chung mô phỏng trên M1 (`pl_sim_dd`), trần 0,40/12 và trailing 1,5/1 ATR ở m = 2 | Swap mua Exness thật −46,92 USD/lot/đêm (vàng, thứ Tư ×3) và −1,578 USD/lot/đêm (US500, thứ Sáu ×3), bán 0. Swap thay swap XM có trong deals: **−811 USD** trên 6 tháng ở m = 2. Spread **giữ mức XM** (0,25 / 0,6), đắt hơn Exness (0,20 / 0,40), nên số liệu thận trọng; dòng "spread Exness" bên dưới cho thấy phần cộng lại |
| IBS US500 | Deals Exness e1_h5_m0_i2, quy về **1,0 lot cố định** (InpLotCoDinh demo) | Swap −1,578/lot/đêm, thứ Sáu ×3 |
| IBS vàng | Chuỗi equity Exness, danh nghĩa 10.000 (= InpDanhNghia demo) | Swap −46,11 (gần mức −46,92 hiện tại) |
| V19 | Deals Exness v19g (rủi ro 1%, max 0,10) | Swap mua −46,92, thứ Tư ×3 |
| DOW (tùy chọn) | Lệnh sim M1 Exness (file 17), InpDanhNghia 5642 | Swap −1,578, thứ Sáu ×3 |

- Kịch bản căng: +0,30 USD (vàng) / +0,5 điểm (US500) mỗi lệnh vào. Hoa hồng 0.
- **Hạn chế:** sổ r5L chỉ có 6 tháng (128 ngày giao dịch). IS = 06–08, OOS = 09–11/2026.
- Tái lập Model 4 trên 4 tester (lot gốc), so với deals cũ:

| Hệ | Deals cũ | Chạy lại |
|---|---|---|
| u12 | 5.051 | 5.041 |
| u13 | 5.604 | 5.592 |
| x1 | 6.318 | 6.434 |
| g2 | 2.396 | 2.531 |
| xs2 | 34.889 | 37.204 (SL theo % số dư nên lệch nhiều hơn) |

## 2. Có chính xác bao nhiêu hệ chạy song song

| Chỉ số (06–11/2026) | Không DOW (15 hệ) | Có DOW (16 hệ) |
|---|---|---|
| Số hệ có lệnh cùng lúc, tối đa | **11** (22:30 08/09/2026 UTC+7: g2, x1, xs2, xs4, u13, u12, u2, up1, up2, IBS US500, IBS vàng) | **11** |
| Số lệnh mở cùng lúc, tín hiệu thô | 26 (02:00 21/11/2026 UTC+7) | 26 |
| Số lệnh r5L sau lớp chung (sim m = 2) | **11** | 11 (+1 DOW) |
| Lot r5L đang mở sau lớp chung, tối đa | vàng **0,40**, US500 **12,00** (p99: 0,34 / 11,96) | |
| Số phút chạm trần | vàng 852, US500 107. Lớp chung bỏ 318 lệnh vào, đóng sớm 40 rổ | |
| Ký quỹ đỉnh r5L (sim) | 1.353 USD | |
| Lot US500 cộng dồn xấu nhất | 12 (r5L) + 1,0 (IBS) = 13,0 lot | 13,76 lot (+0,76 DOW) |

Phân bố số hệ có lệnh (lưới 15 phút, 15 hệ):

| Số hệ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | ≥ 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| % thời gian | 6,1 | 12,3 | 16,3 | 19,5 | 16,8 | 16,4 | 9,1 | 2,7 | 0,7 | 0,1 |

Tỷ lệ thời gian có lệnh của từng hệ:

| Hệ | % thời gian |
|---|---|
| u2 | 72% |
| up1 | 61% |
| u13 | 49% |
| u12 | 34% |
| up2 | 33% |
| IBS US500 | 29% |
| IBS vàng | 15% |
| DOW | 15% |
| V19 | 14% |
| x1 | 10% |
| g2 | 7% |
| xs2 / xs4 / xs6 / xs7 / xs10 | 1,7 / 4,3 / 1,6 / 0,7 / 1,1% |

## 3. Danh mục ở m = 2: lãi, DD, Monte Carlo, tương quan

### 3.1. Từng thành phần (USD, demo)

| Thành phần | Lãi 6 tháng | DD theo ngày | IS (06–08) | OOS (09–11) |
|---|---|---|---|---|
| 12 r5L (lớp chung 0,40/12) | 64.764 | 2.033 (trong phiên 2.801) | 34.254 | 30.510 |
| IBS US500 (1,0 lot) | −18 | 421 | +345 | −363 |
| IBS vàng (10.000) | +864 | 271 | +840 | +24 |
| V19 | +1.259 | 966 | +383 | +876 |
| DOW (5642, tùy chọn) | +208 | 130 | −15 | +223 |

IBS US500 lỗ nhẹ trong cửa sổ 6 tháng, nhưng lịch sử 2016–2026 dương (file 11/14), nên vẫn giữ.

### 3.2. Các biến thể lớp chung r5L (m = 2)

| Cấu hình | Lãi (swap Exness) | DD vốn chủ | PF | IS / OOS | Lệnh mở tối đa |
|---|---|---|---|---|---|
| **Trần 0,40/12 (hiện tại)** | **64.763** | **2.801** | 2,34 | 34.626 / 30.948 | 11 |
| Trần 0,50/14 | 62.977 | 2.779 | 2,18 | 32.717 / 31.071 | 12 |
| Không trần | 65.930 | 3.785 | 2,05 | 34.841 / 31.901 | 25 |
| Trượt +0,30 / +0,5 | 58.688 | 2.844 | 2,17 | 31.454 / 28.045 | 11 |
| Spread Exness (0,20 / 0,40) | 66.091 | 2.793 | 2,37 | 35.303 / 31.599 | 11 |

### 3.3. Cả sổ: Monte Carlo 12 tháng

Phương pháp: bootstrap khối 5 ngày, 20.000 đường, nhân hệ số trong phiên 1,38.

| Bộ | Lãi 6 tháng | DD ngày | DD trong phiên (ước) | MC DD 95% | MC DD 99% | % của 11.283 | MC DD 99% còn ½ lợi thế | Hết lợi thế |
|---|---|---|---|---|---|---|---|---|
| **15 hệ (không DOW)** | **66.869** | 1.586 | 2.185 | 3.523 | **4.040** | **35,8%** | 8.102 (71,8%) | 47.967 (cháy) |
| 16 hệ (+DOW) | 67.077 | 1.586 | 2.185 | 3.462 | 4.040 | 35,8% | 7.980 (70,7%) | 47.411 |
| 14 hệ (r5L + 2 IBS) | 65.610 | 2.033 | 2.801 | 3.888 | 4.656 | 41,3% | 8.064 | 45.341 |
| Chỉ 12 r5L | 64.764 | 2.033 | 2.801 | 3.972 | 4.803 | 42,6% | 7.965 | 46.192 |

"Hết lợi thế" nghĩa là kỳ vọng bằng 0 với cùng độ biến động. Ở m = 2, độ lệch PnL ngày khoảng 5% vốn, nên nếu hết lợi thế thì tài khoản cháy. Đây là lý do m = 2 **chỉ dùng cho demo**.

### 3.4. Tương quan PnL ngày

| | r5L | IBS US500 | IBS vàng | V19 | DOW |
|---|---|---|---|---|---|
| r5L | 1 | −0,01 | 0,00 | −0,02 | −0,08 |
| IBS US500 | | 1 | 0,01 | 0,04 | −0,23 |
| IBS vàng | | | 1 | 0,09 | −0,03 |
| V19 | | | | 1 | 0,02 |

Trong 12 hệ r5L: tương quan trung bình 0,10. Cặp cao nhất là u12–up2 0,65, rồi u2–up1 0,38 và up1–up2 0,37.

## 4. Tham số từng hệ (TP/SL/bước/tầng/giữ)

**Lưới:** 12 hệ × (gốc + 6 biến thể) = 84 lần chạy MT5 Model 4, tick thật XM, 01/06–27/11/2026, đủ input.

| Loại hệ | Biến thể |
|---|---|
| Giỏ (g2, x1, u13, u12, u2, up1, up2) | bước ×0,75 / ×1,25; TP ×0,75 / ×1,25; số tầng −1 / +1 |
| Scalp (xs2–xs10) | TP ×0,75 / ×1,25; SL (CatLoPct) ×0,75 / ×1,25; giữ tối đa ×0,5 / ×2 |

**Cách đánh giá:**
- Từng biến thể đứng riêng: lãi IS/OOS ở lot demo m = 2, swap Exness, DD vốn chủ từ báo cáo MT5.
- Kiểm định chênh lệch PnL ngày so với bản gốc: bootstrap khối, Holm trên 72 biến thể.
- **Đưa từng biến thể vào lớp chung m = 2** (thay vị thế của hệ đó trong sim sổ), so với chính bản gốc chạy lại.

**Kết quả** (`lop_chung_bien_the.csv`, `luoi_tham_so.csv`, `holm_bien_the.csv`):
- Qua lớp chung, 62/72 biến thể đổi lãi sổ dưới 2%: trailing 1,5/1 và trần đã quyết định phần lớn kết quả.
- Chỉ 6/72 biến thể tốt hơn ở cả IS lẫn OOS mà không tăng DD sổ. Chỉ **1** trong số đó qua Holm:

| Biến thể | Lãi sổ +/− | IS | OOS | DD sổ | Holm | Ghi chú |
|---|---|---|---|---|---|---|
| **u12 TP 8 → 10** | +592 (+0,9%) | +236 | +356 | −10 | qua | Cùng họ: up1 TP×1,25 làm DD riêng ×3; up2 +70%; u13 +57%; u2 +40% |
| xs2 giữ 90 → 180 phút | +1.178 | +589 | +590 | 0 | không (p 0,16) | xs7, xs10, xs4 giữ ×2 đều tệ hơn |
| xs10 TP 18 → 22,5 | +686 | +328 | +359 | 0 | không | xs4, xs6, xs7 TP×1,25 tệ hơn |
| x1 tầng 4 → 5 | +485 | +14 | +472 | −4 | không | thêm rủi ro đuôi |
| g2 bước 4 → 3 | +383 | +113 | +272 | 0 | không | g2 bước 5 cũng +1.333 (chủ yếu OOS): không đơn điệu |
| g2 tầng 3 → 4 | +304 | +231 | +75 | 0 | không | |

**Hướng nguy hiểm, không được đổi:**
- g2 còn 2 tầng: OOS riêng −8.952, DD riêng ×6,7.
- up2 bước 75: OOS riêng −5.319.
- x1 bước 6 hoặc 3 tầng: OOS −2.000 đến −2.400.
- xs7 giữ 15 phút: sổ −3.215.
- Giảm TP ở mọi hệ đều làm lãi giảm.

**Kết luận mục 4:**
- Dữ liệu 6 tháng, 72 phép thử. Mọi cải thiện đều dưới 2% sổ và không nhất quán giữa các hệ cùng họ, nên **giữ nguyên tham số**.
- u12 TP 10 là ứng viên duy nhất đáng theo dõi. Chỉ đổi khi có thêm dữ liệu forward (demo) xác nhận.
- Lot từng hệ: giữ **đều lot** theo bảng sim. File 10/14 đã thử 9 cách chia lot và co rút walk-forward, đều lot vẫn tốt nhất.

## 5. Bảng lot đề xuất

### 5.1. Demo (~11.283 USD) — giữ m = 2 như Anh đã chốt (MN-003)

| Hệ | Lot demo | Hệ | Lot demo |
|---|---|---|---|
| g2 | 0,06 | u13 | 3,34 |
| x1 | 0,04 | u12 | 2,58 |
| xs2 | 0,18 | u2 | 2,10 |
| xs4 | 0,16 | up1 | 2,82 |
| xs6 | 0,16 | up2 | 3,22 |
| xs7 | 0,24 | Trần lớp chung | 0,40 vàng / 12 US500, trailing 1,5/1 (cả x1/u13) |
| xs10 | 0,24 | | |

- **Ngoài lớp chung:** IBS US500 InpLotCoDinh 1,0; IBS vàng InpDanhNghia 10000; V19 InpRiskPct 1,0, InpMaxLot 0,10. Không đổi.
- **DOW (chỉ khi Anh duyệt):** InpDanhNghia 5642 (~0,76 lot), magic 20261230.
- DD xấu 1% của m = 2 trên demo: khoảng 36% (đủ lợi thế), khoảng 72% (½ lợi thế).
- Nếu muốn DD xấu 1% ≤ 30% ngay cả khi đủ lợi thế: m ≈ 1,5. Đây là ước lượng tuyến tính, chưa chạy riêng.

### 5.2. Cent (lot cent; trần lớp chung = 0,20·k·vốn/100 vàng, 6·k·vốn/100 US500)

| Vốn | Chế độ (k) | g2 / x1 | xs2 / xs4 / xs6 / xs7 / xs10 | u13 / u12 / u2 / up1 / up2 | Trần vàng / US500 | IBS InpDanhNghia | V19 RiskPct | Lãi 6 tháng (backtest) | MC DD 99% | ½ lợi thế |
|---|---|---|---|---|---|---|---|---|---|---|
| 100 | An toàn (0,5) | 0,01 / 0,01 | 0,04 / 0,04 / 0,04 / 0,06 / 0,06 | 0,83 / 0,64 / 0,52 / 0,70 / 0,80 | 0,10 / 3 | 50 | 0,25 | 161 | 10,5% | 20,2% |
| 100 | Trung bình (1) | 0,03 / 0,02 | 0,09 / 0,08 / 0,08 / 0,12 / 0,12 | 1,67 / 1,29 / 1,05 / 1,41 / 1,61 | 0,20 / 6 | 100 | 0,5 | 339 | 20,6% | 41,5% |
| 100 | Rủi ro (2) | 0,06 / 0,04 | 0,18 / 0,16 / 0,16 / 0,24 / 0,24 | 3,34 / 2,58 / 2,10 / 2,82 / 3,22 | 0,40 / 12 | 200 | 1,0 | 678 | 41,2% | 83,7% |
| 200 | An toàn (0,5) | 0,03 / 0,02 | 0,09 / 0,08 / 0,08 / 0,12 / 0,12 | 1,67 / 1,29 / 1,05 / 1,41 / 1,61 | 0,20 / 6 | 100 | 0,25 | 339 | 10,3% | 20,9% |
| 200 | Trung bình (1) | 0,06 / 0,04 | 0,18 / 0,16 / 0,16 / 0,24 / 0,24 | 3,34 / 2,58 / 2,10 / 2,82 / 3,22 | 0,40 / 12 | 200 | 0,5 | 678 | 20,6% | 42,3% |
| 200 | Rủi ro (2) | 0,12 / 0,08 | 0,36 / 0,32 / 0,32 / 0,48 / 0,48 | 6,68 / 5,16 / 4,20 / 5,64 / 6,44 | 0,80 / 24 | 400 | 1,0 | 1.355 | 41,3% | 83,6% |
| 500 | An toàn (0,5) | 0,07 / 0,05 | 0,22 / 0,20 / 0,20 / 0,30 / 0,30 | 4,17 / 3,22 / 2,62 / 3,52 / 4,02 | 0,50 / 15 | 250 | 0,25 | 842 | 10,4% | 21,1% |
| 500 | Trung bình (1) | 0,15 / 0,10 | 0,45 / 0,40 / 0,40 / 0,60 / 0,60 | 8,35 / 6,45 / 5,25 / 7,05 / 8,05 | 1,0 / 30 | 500 | 0,5 | 1.694 | 20,6% | 42,0% |
| 500 | Rủi ro (2) | 0,30 / 0,20 | 0,90 / 0,80 / 0,80 / 1,20 / 1,20 | 16,70 / 12,90 / 10,50 / 14,10 / 16,10 | 2,0 / 60 | 1000 | 1,0 | 3.388 | 41,3% | 84,0% |

- Lot làm tròn xuống bước 0,01. Không mức nào chạm min (vàng 0,01, US500c 0,14).
- IBS InpDanhNghia tính bằng USD (không phải USC).
- Tỷ lệ V19 RiskPct = 0,5·k là quy ước của bảng này (k = 2 bằng demo hiện tại).
- Đề xuất cho real: **An toàn hoặc Trung bình**. Rủi ro có 15% khả năng DD > 30% ngay cả khi còn ½ lợi thế (file 14).

## 6. Việc nhờ VPS kiểm tra (MN-004)

1. Đối chiếu số hệ và magic đang chạy trên demo với mục 2: đúng 15 EA, EA13 (20261214) đã gỡ.
2. Xác nhận he_layer áp trần 0,40/12 cho cả x1 và u13. Theo sim, 0,50/14 kém hơn.
3. Từ lịch sử demo, đếm số hệ, số lệnh và tổng lot US500 mở cùng lúc tối đa, rồi so với mục 2 (11 hệ; 11 lệnh r5L; 13,0 lot US500).
4. Không đổi tham số nào. u12 TP 10 và DOW chỉ là đề xuất, chờ Anh.
