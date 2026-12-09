# 19 — Bỏ x1, g2, IBS vàng: PF còn bao nhiêu, và vốn nhỏ trên cent

09/12/2026 14:29 giờ Việt Nam (UTC+7). Mô phỏng Python trên box từ dữ liệu của file 18 (cache vị thế r5L `pl_cache`, deals IBS/V19/DOW). **Không dùng 4 bản sao MT5 tester q1..q4**, không đụng real, demo, VPS hay E:\brain2_grok.

**Trạng thái: số liệu nghiên cứu, không phải quyết định.** Anh chốt. Mã: `cuoi_tuan/backtest_toan_so/code/rutgon/`. Số liệu: `cuoi_tuan/backtest_toan_so/ket_qua/19_*.csv`.

## Kết luận (đọc trước)

1. **Bỏ x1, g2 và IBS vàng (16 → 13 hệ)**, m = 1,9 trần 0,38/11,4 (cái VPS đang chạy):
   - Lãi 6 tháng **65.920 → 53.948** (−11.972, −18%).
   - **PF theo lệnh 2,12 → 1,91.** **PF theo PnL ngày 6,99 → 5,34.** PF riêng nhóm r5L 2,34 → 2,09 (10 hệ), lãi nhóm r5L 61.526 → 51.196.
   - Ở m = 2,0 trần 0,40/12 cùng chiều: lãi 69.389 → 56.787, PF lệnh 2,12 → 1,91, PF ngày 6,99 → 5,34 (m chỉ đổi lãi và DD theo tỷ lệ, không đổi PF).
   - **DD không giảm theo lãi.** DD ngày chỉ giảm 1.447 → 1.357. Monte Carlo DD xấu 1% khi chỉ còn ½ lợi thế **tăng 76,0% → 101,2%** vốn demo 11.283. Bỏ 3 hệ lấy đi phần lợi thế lớn mà ít rủi ro. Để giữ ½-lợi-thế ≤ 70%, bộ 13 hệ phải hạ m xuống khoảng 1,3 (ước tuyến tính), bộ 16 hệ khoảng 1,75.
   - Từng hệ (m = 1,9): **x1 đóng góp nhiều nhất** (bỏ x1: lãi −6.671, PF ngày 6,07), g2 −3.452 (PF ngày 6,34), IBS vàng ít nhất (−1.643, PF ngày 6,78). Chi tiết bảng 2.
2. **Vốn nhỏ cent.** Lot cent = lot sim × K / 100, K = m × vốn USD. Vốn tối thiểu cho DD ≤ 70% / 50% / 30% (làm tròn bước 0,01, lot min vàng 0,01, US500 0,14):

| Sổ, K | DD ≤ 70% (½ lợi thế) | ≤ 50% | ≤ 30% | m = K/vốn ở 70% | DD ≤ 70% (đủ lợi thế) | ≤ 50% | ≤ 30% |
|---|---|---|---|---|---|---|---|
| 16 hệ, K = 50 (lot min) | 27,5 | 38,4 | 64,1 | 1,82 | 13,6 | 19,0 | 31,7 |
| 13 hệ, K = 40 | 28,3 | 39,6 | 66,1 | 1,41 | 11,0 | 15,3 | 25,6 |
| 13 hệ, K = 30 (V19 ép min 29% lệnh) | 19,5 | 27,3 | 45,5 | 1,54 | 7,2 | 10,1 | 16,9 |
| 13 hệ, K = 25 (V19 ép min 58% lệnh, như VPS) | 19,3 | 27,0 | 45,1 | 1,29 | 7,3 | 10,2 | 17,0 |

   - Cột trái dùng MC "chỉ còn ½ lợi thế" (bảo thủ, cùng cách VPS ghi 71% ở m = 2). Cột phải dùng MC "đủ lợi thế". Con số thật nằm giữa hai cột; VPS-006 (22,6 / 31,7 / 52,8 USD cho 16 hệ) nằm giữa hai cột.
   - **16 hệ cần K ≥ 50** (x1 quyết định, IBS vàng 35–47 tùy giá vàng). Dưới 50, g2 và x1 bị ép lên 0,01 lot, DD ½-lợi-thế tăng gấp 1,6–1,7 lần so với lot lý tưởng ở K = 20–30 (bảng 4).
   - **Bỏ x1, g2, IBS vàng không làm vốn giảm một nửa** trên cơ sở ½ lợi thế (27,5 → 28,3 USD ở K 50 → 40). Vốn thấp hơn chỉ đến từ chỗ hạ K (lot nhỏ hơn, lãi cũng nhỏ hơn): K = 25 cho 13 hệ lãi 6 tháng 68 USD so với 160 USD của 16 hệ ở K = 50.
   - **V19 lot min 0,01 ép lệnh lên.** SL thực của V19 trong deals trung vị **26,7 USD** (VPS giả định 15). Ở K = 50 chỉ 4,5% lệnh bị ép min; ở K = 30 là 29%; ở K = 25 là 58%. K min thực cho 13 hệ ≈ 30–40, không phải 25.
3. **Lệnh tay vàng 0,05 lot (magic 0, ngoài trần)** là rủi ro lớn nhất ở vốn nhỏ. Giả sử giữ liên tục suốt cửa sổ 01/06–25/11/2026, vàng giảm 4.540 → 3.620 (−20%), lệnh tay lỗ **52,4 USD** (DD ngày 59,1 USD), gấp 17 lần DD ngày của cả sổ 16 hệ ở K = 50 (3,48 USD). Cộng vào, vốn tối thiểu DD ≤ 70% (½ lợi thế) của 16 hệ K = 50 tăng **27,5 → 117 USD** (bảng 8). Lệnh tay bằng 50% trần vàng của sổ ở K = 50.

## 1. Cách làm

- **Sổ r5L:** mô phỏng lớp chung M1 như file 18 (`pl_sim_dd`, trần vàng 0,20 × m và US500 6 × m, trailing 1,5/1 ATR). Bỏ hệ nào thì **loại hẳn vị thế của hệ đó** khỏi mô phỏng (đã kiểm: kết quả trùng với đặt lot = 0). Swap Exness thay swap XM (−811 USD ở m = 2, nhân theo từng hệ). Spread giữ mức XM như file 18, nên hơi thận trọng.
- **Bộ 16 hệ:** 12 r5L + IBS US500 + IBS vàng + V19 + DOW. **Bộ 13 hệ:** 10 r5L (bỏ g2, x1) + IBS US500 + V19 + DOW.
- **"Cùng m":** m nhân cả r5L, trần, IBS US500 (lot m), IBS vàng (danh nghĩa 10.000 × m), V19 (rủi ro m %), DOW (5.642 × m). Đây là cách VPS-004 áp m = 1,9. Bảng 4 thêm kịch bản file 18 (r5L m = 2, hệ thêm giữ m = 1; ra đúng 67.077, PF ngày 7,24, DD ngày 1.586, MC 4.040 của file 18, kiểm lại được).
- **PF theo lệnh:** gom lệnh r5L (mô phỏng, swap XM trong deals), IBS US500, V19, DOW. IBS vàng chỉ có chuỗi equity ngày nên tính theo đợt (3 đợt trong cửa sổ, xấp xỉ). **PF theo PnL ngày:** tổng PnL ngày của sổ, cùng cách file 18 (7,24 / 7,13).
- **MC:** bootstrap khối 5 ngày, 20.000 đường, 252 ngày, nhân hệ số trong phiên (DD vốn chủ M1 / DD ngày của nhóm r5L cùng cấu hình), hạt giống 7. Sai khác giữa các lần chạy khoảng ±1–3%. "½ lợi thế" = trừ nửa trung bình ngày.
- **Vốn nhỏ:** mỗi vị thế r5L đổi sang lot cent = lot × K/100, **làm tròn xuống 0,01**, lot min vàng 0,01 và US500 0,14 (ép lên nếu thấp hơn). Trần lớp chung = 0,20 × K/100 và 6 × K/100 lot cent (không làm tròn). Các hệ thêm: IBS US500 lot K/100 (làm tròn, min 0,14); DOW lot = notional 0,5642 × K / giá (làm tròn, min 0,14); IBS vàng notional K (lot oz = K / giá, làm tròn xuống 0,01 oz, xấp xỉ theo giá ngày); V19 lot = rủi ro 1% × K / SL thực của từng lệnh (SL ước từ deals: rủi ro / (lot × 100)), làm tròn xuống 0,01, tối đa 0,10 × K/100.
- Dữ liệu: 128 ngày giao dịch (01/06–25/11/2026), một chế độ thị trường (vàng giảm 20%). Lệnh tay và các kết quả "có tay" phụ thuộc vào đoạn này.

## 2. Sổ 16 hệ so với 13 hệ

| Cấu hình | Số hệ | Lãi 6 tháng | PF theo lệnh | PF theo PnL ngày | DD ngày | DD trong phiên (ước) | Ngày lỗ nhất | MC DD 99%, đủ lợi thế | MC DD 99%, ½ lợi thế |
|---|---|---|---|---|---|---|---|---|---|
| m=2,0 trần 0,40/12 — 16 hệ | 16 | 69.389 | 2,12 | 6,99 | 1.523 | 2.099 | -1.435 | 4.077 (36,1%) | 9.021 (80,0%) |
| m=2,0 trần 0,40/12 — 13 hệ | 13 | 56.787 | 1,91 | 5,34 | 1.428 | 2.149 | -1.348 | 4.546 (40,3%) | 12.022 (106,5%) |
| m=1,9 trần 0,38/11,4 — 16 hệ | 16 | 65.920 | 2,12 | 6,99 | 1.447 | 1.994 | -1.364 | 3.873 (34,3%) | 8.570 (76,0%) |
| m=1,9 trần 0,38/11,4 — 13 hệ | 13 | 53.948 | 1,91 | 5,34 | 1.357 | 2.041 | -1.280 | 4.318 (38,3%) | 11.419 (101,2%) |

Nhóm r5L (lớp chung):

| Nhóm r5L | Lãi (swap Exness) | PF theo lệnh | DD vốn chủ trong phiên | DD ngày | Số lệnh | Lãi IS 06–08 | Lãi OOS 09–11 | Lot vàng max | Lot US500 max |
|---|---|---|---|---|---|---|---|---|---|
| m=2,0 — 12 r5L | 64.764 | 2,34 | 2.801 | 2.033 | 2439 | 34.626 | 30.948 | 0,40 | 12,00 |
| m=2,0 — 10 r5L (bỏ x1, g2) | 53.891 | 2,09 | 2.592 | 1.723 | 1659 | 28.725 | 25.864 | 0,40 | 12,00 |
| m=1,9 — 12 r5L | 61.526 | 2,34 | 2.661 | 1.931 | 2439 | 32.895 | 29.401 | 0,38 | 11,40 |
| m=1,9 — 10 r5L (bỏ x1, g2) | 51.196 | 2,09 | 2.462 | 1.637 | 1659 | 27.289 | 24.570 | 0,38 | 11,40 |

Tách từng hệ ở m = 1,9 (so với 16 hệ):

| m = 1,9 | Số hệ | Lãi 6 tháng | Chênh so 16 hệ | PF lệnh | PF ngày | PF nhóm r5L | MC ½ lợi thế (% 11.283) |
|---|---|---|---|---|---|---|---|
| Đủ 16 hệ | 16 | 65.920 | 0 | 2,12 | 6,99 | 2,34 | 76,0% |
| Bỏ IBS vàng | 15 | 64.277 | -1.643 | 2,10 | 6,78 | 2,34 | 73,7% |
| Bỏ g2 | 15 | 62.468 | -3.452 | 2,06 | 6,34 | 2,25 | 79,1% |
| Bỏ x1 | 15 | 59.249 | -6.671 | 2,00 | 6,07 | 2,17 | 98,2% |
| Bỏ g2 + x1 (14 hệ) | 14 | 55.590 | -10.330 | 1,94 | 5,52 | 2,09 | 103,2% |
| Bỏ g2 + x1 + IBS vàng (13 hệ) | 13 | 53.948 | -11.972 | 1,91 | 5,34 | 2,09 | 101,2% |

Kiểm chéo (lot VPS làm tròn thật, và kịch bản file 18):

| Cấu hình | Số hệ | Lãi 6 tháng | PF theo lệnh | PF theo PnL ngày | DD ngày | DD trong phiên (ước) | Ngày lỗ nhất | MC DD 99%, đủ lợi thế | MC DD 99%, ½ lợi thế |
|---|---|---|---|---|---|---|---|---|---|
| Lot VPS làm tròn (0,05/0,03/…) — 16 hệ | 16 | 63.654 | 2,10 | 6,86 | 1.347 | 1.741 | -1.342 | 3.476 (30,8%) | 7.926 (70,2%) |
| Lot VPS làm tròn — 13 hệ | 13 | 53.312 | 1,91 | 5,31 | 1.326 | 1.997 | -1.277 | 4.280 (37,9%) | 11.293 (100,1%) |
| Kịch bản file 18 (r5L m=2, hệ thêm m=1) — 16 hệ | 16 | 67.077 | 2,22 | 7,24 | 1.586 | 2.185 | -1.280 | 4.040 (35,8%) | 8.060 (71,4%) |
| Kịch bản file 18 — 13 hệ | 13 | 55.339 | 1,99 | 5,85 | 1.321 | 1.988 | -1.192 | 4.178 (37,0%) | 10.882 (96,4%) |

- Lot VPS làm tròn xuống ở bước 0,01 theo từng hệ (g2 0,05, x1 0,03, xs2 0,17, xs4/xs6 0,15, xs7/xs10 0,22, u13 3,17, u12 2,45, u2 1,99, up1 2,67, up2 3,05) làm lãi giảm khoảng 3,4% so với m = 1,9 lý tưởng; PF không đổi đáng kể.

## 3. DD riêng từng nhóm ở K nhỏ (làm tròn 0,01, lot min)

Đơn vị USD. "DD phiên (ước)" = DD ngày × hệ số M1 của nhóm r5L; các hệ thêm tính theo ngày (hệ số 1). MC: 12 tháng, 99%. Cột cuối là MC ½ lợi thế khi dùng lot lý tưởng không làm tròn.

**16 hệ, K = 50** (lot min của mọi hệ):

| Nhóm | Lãi 6 tháng (USD) | DD ngày | DD phiên (ước) | MC DD 99% đủ lợi thế | MC DD 99% ½ lợi thế | (½ lợi thế, lot lý tưởng) |
|---|---|---|---|---|---|---|
| r5L vàng (7 hệ) | 94,48 | 2,53 | 8,43 | 15,71 | 31,11 | 30,59 |
| r5L US500 (5 hệ) | 59,26 | 4,19 | 5,71 | 11,39 | 18,91 | 19,33 |
| r5L tổng (lớp chung) | 153,74 | 5,07 | 7,00 | 11,83 | 18,94 | 19,56 |
| IBS US500 | -0,09 | 2,11 | 2,11 | 4,92 | 4,87 | 4,87 |
| V19 | 1,88 | 3,57 | 3,57 | 9,43 | 10,87 | 13,67 |
| DOW | 1,04 | 0,63 | 0,63 | 3,91 | 4,74 | 4,84 |
| IBS vàng | 3,86 | 1,17 | 1,17 | 2,88 | 4,77 | 5,47 |
| **Cả sổ** | 160,43 | 3,48 | 4,80 | 9,52 | 19,22 | 21,17 |

**16 hệ, K = 30** (g2, x1 bị ép lên 0,01):

| Nhóm | Lãi 6 tháng (USD) | DD ngày | DD phiên (ước) | MC DD 99% đủ lợi thế | MC DD 99% ½ lợi thế | (½ lợi thế, lot lý tưởng) |
|---|---|---|---|---|---|---|
| r5L vàng (7 hệ) | 56,86 | 3,67 | 6,88 | 11,03 | 14,68 | 18,35 |
| r5L US500 (5 hệ) | 35,39 | 2,49 | 3,41 | 6,82 | 11,36 | 11,60 |
| r5L tổng (lớp chung) | 92,25 | 3,80 | 8,02 | 13,46 | 19,76 | 11,74 |
| IBS US500 | -0,05 | 1,26 | 1,26 | 2,95 | 2,92 | 2,92 |
| V19 | 1,84 | 1,54 | 1,54 | 6,26 | 7,53 | 8,20 |
| DOW | 0,59 | 0,39 | 0,39 | 2,38 | 2,86 | 2,91 |
| IBS vàng | 3,86 | 1,17 | 1,17 | 2,88 | 4,77 | 3,28 |
| **Cả sổ** | 98,49 | 3,55 | 7,49 | 11,30 | 20,47 | 12,70 |

**16 hệ, K = 100:**

| Nhóm | Lãi 6 tháng (USD) | DD ngày | DD phiên (ước) | MC DD 99% đủ lợi thế | MC DD 99% ½ lợi thế | (½ lợi thế, lot lý tưởng) |
|---|---|---|---|---|---|---|
| r5L vàng (7 hệ) | 202,64 | 5,34 | 16,87 | 30,61 | 61,18 | 61,18 |
| r5L US500 (5 hệ) | 121,18 | 8,46 | 11,49 | 22,89 | 38,66 | 38,66 |
| r5L tổng (lớp chung) | 323,82 | 10,16 | 14,01 | 24,06 | 39,12 | 39,12 |
| IBS US500 | -0,18 | 4,21 | 4,21 | 9,85 | 9,74 | 9,74 |
| V19 | 6,21 | 6,16 | 6,16 | 20,06 | 24,46 | 27,34 |
| DOW | 2,08 | 1,29 | 1,29 | 7,91 | 9,59 | 9,69 |
| IBS vàng | 7,72 | 2,34 | 2,34 | 5,76 | 9,53 | 10,95 |
| **Cả sổ** | 339,64 | 7,27 | 10,02 | 19,36 | 40,93 | 42,33 |

**13 hệ, K = 40:**

| Nhóm | Lãi 6 tháng (USD) | DD ngày | DD phiên (ước) | MC DD 99% đủ lợi thế | MC DD 99% ½ lợi thế | (½ lợi thế, lot lý tưởng) |
|---|---|---|---|---|---|---|
| r5L vàng (5 hệ, bỏ g2, x1) | 51,52 | 2,61 | 5,11 | 9,98 | 22,06 | 26,77 |
| r5L US500 (5 hệ) | 47,46 | 3,39 | 4,56 | 9,07 | 15,01 | 15,46 |
| r5L tổng (lớp chung) | 98,98 | 3,27 | 4,79 | 8,24 | 18,46 | 20,71 |
| IBS US500 | -0,07 | 1,68 | 1,68 | 3,94 | 3,90 | 3,90 |
| V19 | 1,65 | 1,86 | 1,86 | 6,71 | 7,92 | 10,93 |
| DOW | 0,81 | 0,51 | 0,51 | 3,14 | 3,80 | 3,87 |
| **Cả sổ** | 101,37 | 2,62 | 3,84 | 7,67 | 19,82 | 22,54 |

**13 hệ, K = 30:**

| Nhóm | Lãi 6 tháng (USD) | DD ngày | DD phiên (ước) | MC DD 99% đủ lợi thế | MC DD 99% ½ lợi thế | (½ lợi thế, lot lý tưởng) |
|---|---|---|---|---|---|---|
| r5L vàng (5 hệ, bỏ g2, x1) | 36,38 | 1,83 | 3,66 | 7,15 | 15,73 | 20,08 |
| r5L US500 (5 hệ) | 35,39 | 2,49 | 3,41 | 6,82 | 11,36 | 11,60 |
| r5L tổng (lớp chung) | 71,76 | 2,43 | 3,35 | 5,69 | 12,41 | 15,53 |
| IBS US500 | -0,05 | 1,26 | 1,26 | 2,95 | 2,92 | 2,92 |
| V19 | 1,84 | 1,54 | 1,54 | 6,26 | 7,53 | 8,20 |
| DOW | 0,59 | 0,39 | 0,39 | 2,38 | 2,86 | 2,91 |
| **Cả sổ** | 74,15 | 1,80 | 2,48 | 5,06 | 13,66 | 16,91 |

- Nhóm **r5L vàng** là nơi DD tập trung (K = 50: ½ lợi thế 31,1 USD, lớn hơn cả sổ 19,2 USD do bù trừ với US500 và hệ thêm). V19 là hệ thêm có DD lớn nhất (10,9 USD ở K = 50, lãi 6 tháng chỉ 1,9 USD).
- Các nhóm khác cho thấy IBS US500 lỗ nhẹ trong 6 tháng (−0,09 ở K = 50), DOW +1,04, IBS vàng +3,86.

## 4. Toàn sổ theo K

**16 hệ** (làm tròn 0,01, lot min):

| K | Lãi 6 tháng (USD) | PF ngày | DD ngày | DD phiên (ước) | MC DD 99% đủ lợi thế | MC DD 99% ½ lợi thế | (lot lý tưởng, không làm tròn) | Tỷ lệ làm tròn / lý tưởng | Lot vàng mở max (cent) | Lot US500 mở max (cent) |
|---|---|---|---|---|---|---|---|---|---|---|
| 20 | 70,7 | 5,82 | 2,91 | 5,44 | 9,11 | 14,64 | 8,47 | 1,73 | 0,04 | 1,20 |
| 25 | 91,2 | 6,52 | 2,62 | 5,20 | 9,42 | 16,59 | 10,58 | 1,57 | 0,05 | 1,50 |
| 30 | 98,5 | 6,04 | 3,55 | 7,49 | 11,30 | 20,47 | 12,70 | 1,61 | 0,06 | 1,80 |
| 40 | 125,4 | 6,69 | 3,36 | 5,44 | 10,16 | 18,67 | 16,93 | 1,10 | 0,08 | 2,40 |
| 50 | 160,4 | 7,18 | 3,48 | 4,80 | 9,52 | 19,22 | 21,17 | 0,91 | 0,10 | 3,00 |
| 60 | 179,6 | 6,34 | 4,52 | 5,65 | 10,89 | 23,71 | 25,40 | 0,93 | 0,12 | 3,60 |
| 70 | 214,8 | 6,74 | 4,89 | 6,16 | 11,64 | 27,34 | 29,63 | 0,92 | 0,14 | 4,20 |
| 100 | 339,6 | 7,33 | 7,27 | 10,02 | 19,36 | 40,93 | 42,33 | 0,97 | 0,20 | 6,00 |
| 150 | 508,5 | 7,37 | 11,03 | 15,21 | 29,67 | 62,89 | 63,50 | 0,99 | 0,30 | 8,98 |
| 190 | 627,6 | 7,29 | 13,21 | 17,08 | 32,70 | 73,18 | 80,43 | 0,91 | 0,38 | 11,38 |

**13 hệ:**

| K | Lãi 6 tháng (USD) | PF ngày | DD ngày | DD phiên (ước) | MC DD 99% đủ lợi thế | MC DD 99% ½ lợi thế | (lot lý tưởng, không làm tròn) | Tỷ lệ làm tròn / lý tưởng | Lot vàng mở max (cent) | Lot US500 mở max (cent) |
|---|---|---|---|---|---|---|---|---|---|---|
| 20 | 46,3 | 5,09 | 1,27 | 1,76 | 3,59 | 9,44 | 11,27 | 0,84 | 0,04 | 1,20 |
| 25 | 68,3 | 5,73 | 1,70 | 2,50 | 5,09 | 13,52 | 14,09 | 0,96 | 0,05 | 1,50 |
| 30 | 74,2 | 5,68 | 1,80 | 2,48 | 5,06 | 13,66 | 16,91 | 0,81 | 0,06 | 1,80 |
| 40 | 101,4 | 5,82 | 2,62 | 3,84 | 7,67 | 19,82 | 22,54 | 0,88 | 0,08 | 2,40 |
| 50 | 134,9 | 5,96 | 3,10 | 4,56 | 9,21 | 24,96 | 28,18 | 0,89 | 0,10 | 3,00 |
| 60 | 157,8 | 5,73 | 3,73 | 5,25 | 11,04 | 29,19 | 33,81 | 0,86 | 0,12 | 3,60 |
| 70 | 186,8 | 5,86 | 4,25 | 6,17 | 13,24 | 35,17 | 39,45 | 0,89 | 0,14 | 4,20 |
| 100 | 277,6 | 5,81 | 6,50 | 9,78 | 20,63 | 54,96 | 56,36 | 0,98 | 0,20 | 6,00 |
| 150 | 416,2 | 5,78 | 9,90 | 14,78 | 31,02 | 83,05 | 84,54 | 0,98 | 0,30 | 8,98 |
| 190 | 525,4 | 5,80 | 12,13 | 18,27 | 39,41 | 104,74 | 107,08 | 0,98 | 0,37 | 11,38 |

- Cột "Tỷ lệ làm tròn / lý tưởng" > 1 nghĩa là ép lot min làm DD cao hơn lot lý tưởng. 16 hệ ở K = 20–30 cao gấp 1,6–1,7 lần (g2, x1 bị ép); từ K = 50 trở lên ≈ 0,9–1,0 (làm tròn xuống giảm lot nhẹ).
- Dao động không đơn điệu ở K nhỏ là tác động của làm tròn từng vị thế (số lệnh ít, 128 ngày). Đừng đọc chênh dưới 10% giữa hai K liền nhau.
- Lot mở tối đa (cent) gần đúng trần: vàng 0,20 × K/100, US500 6 × K/100.

K tối thiểu để lot lý tưởng ≥ lot min, từng hệ:

| Hệ | Lot sim nhỏ nhất (lot chuẩn) | K min theo lệnh nhỏ nhất | K min theo lot demo |
|---|---|---|---|
| g2 | 0,030 | 33,3 | 33,3 |
| x1 | 0,020 | 50,0 | 50,0 |
| xs2 | 0,090 | 11,1 | 11,1 |
| xs4 | 0,080 | 12,5 | 12,5 |
| xs6 | 0,080 | 12,5 | 12,5 |
| xs7 | 0,120 | 8,3 | 8,3 |
| xs10 | 0,120 | 8,3 | 8,3 |
| u13 | 1,670 | 8,4 | 8,4 |
| u12 | 1,290 | 10,9 | 10,9 |
| u2 | 1,050 | 13,3 | 13,3 |
| up1 | 1,410 | 9,9 | 9,9 |
| up2 | 1,610 | 8,7 | 8,7 |
| ibs_us500 | — | — | 14,0 |
| dow | 0,717 | 19,5 | 11,1 |
| ibs_vang | — | 46,8 | 41,6 |
| v19 | — | 39,4 | 26,7 |

(IBS vàng tính theo giá vàng trung bình đến cao nhất trong cửa sổ, 3.540–4.680. V19: K min = SL thực (trung vị / P90) vì rủi ro mục tiêu 0,01 × K phải đủ cho 0,01 oz.)

## 5. V19 ở lot min 0,01

SL thực suy từ deals Exness v19g: rủi ro 1% số dư / (lot × 100). Trung vị **26,7 USD**, P25 20,7, P75 31,3, P90 39,4, tối đa 88,5 (VPS-006 giả định 15). 154 lệnh từ 09/2025 (14 tháng).

| K | Lot cent P10 | P50 | P90 | Lệnh bị ép lên 0,01 | Rủi ro mục tiêu (USD) | Rủi ro thực P50 (USD) | Rủi ro thực P50 % K | P90 % K | Lãi từ 09/2025 (USD) | DD từ 09/2025 (USD) | Lãi 6 tháng (USD) | DD 6 tháng (USD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | 0,010 | 0,010 | 0,010 | 76% | 0,20 | 0,27 | 1,33% | 1,97% | 8,81 | 4,39 | 1,84 | 1,54 |
| 25 | 0,010 | 0,010 | 0,010 | 58% | 0,25 | 0,27 | 1,07% | 1,58% | 8,57 | 4,39 | 1,84 | 1,54 |
| 30 | 0,010 | 0,010 | 0,010 | 29% | 0,30 | 0,28 | 0,92% | 1,31% | 9,89 | 4,39 | 1,84 | 1,54 |
| 40 | 0,010 | 0,010 | 0,020 | 9% | 0,40 | 0,30 | 0,74% | 0,99% | 12,81 | 4,70 | 1,65 | 1,86 |
| 50 | 0,010 | 0,010 | 0,030 | 4% | 0,50 | 0,37 | 0,74% | 0,96% | 16,31 | 6,42 | 1,88 | 3,57 |
| 60 | 0,010 | 0,020 | 0,030 | 1% | 0,60 | 0,51 | 0,85% | 0,97% | 22,97 | 4,89 | 4,33 | 3,22 |
| 70 | 0,010 | 0,020 | 0,040 | 1% | 0,70 | 0,57 | 0,82% | 0,97% | 27,96 | 4,82 | 5,20 | 3,74 |
| 100 | 0,020 | 0,030 | 0,060 | 0% | 1,00 | 0,88 | 0,88% | 0,98% | 40,34 | 8,56 | 6,21 | 6,16 |
| 150 | 0,030 | 0,050 | 0,090 | 0% | 1,50 | 1,39 | 0,92% | 0,98% | 64,87 | 12,50 | 11,15 | 9,55 |
| 190 | 0,040 | 0,070 | 0,110 | 0% | 1,90 | 1,77 | 0,93% | 0,98% | 88,88 | 13,60 | 16,18 | 10,86 |

- Ở K = 50, 4,5% lệnh bị ép lên 0,01 và rủi ro thực P50 là 0,37 USD (0,74% K), thấp hơn mục tiêu 0,50 USD (1%) do làm tròn xuống. Ở K ≤ 30, hầu hết lệnh là 0,01, rủi ro thực lên 0,9–1,3% K (K = 20 là 1,3%).
- Lãi V19 rất nhỏ ở vốn nhỏ (K = 50: +1,88 USD trong 6 tháng, +16,3 từ 09/2025 với DD 6,4 USD). V19 đóng góp rủi ro nhiều hơn lãi ở cửa sổ này.

## 6. IBS US500, DOW và IBS vàng ở lot nhỏ

| K | IBS US500 lot cent | DD lịch sử 2016–2026 (lot cố định, USD) | DD theo giá US500 hiện tại (USD) | DOW lot cent (TB) | Lệch lot do làm tròn | DOW DD 2019–2026 (USD) | DOW lãi 2019–2026 (USD) | IBS vàng DD 2016–2026 (USD) | IBS vàng lãi 2016–2026 (USD) |
|---|---|---|---|---|---|---|---|---|---|
| 20 | 0,20 | 1,23 | 2,56 | 0,25 | -1,1% | 0,76 | 8,52 | 2,26 | 18,28 |
| 30 | 0,30 | 1,85 | 3,84 | 0,37 | -2,4% | 1,12 | 12,84 | 2,26 | 19,69 |
| 50 | 0,50 | 3,09 | 6,39 | 0,63 | -0,3% | 1,89 | 21,57 | 4,52 | 23,12 |
| 100 | 1,00 | 6,17 | 12,78 | 1,26 | -0,3% | 3,80 | 43,27 | 11,30 | 45,50 |
| 190 | 1,90 | 11,73 | 24,29 | 2,40 | -0,1% | 7,23 | 82,35 | 22,14 | 95,13 |

- **IBS US500:** lot cent = K/100, lot min 0,14 chỉ ép khi K < 14, nên làm tròn không méo. DD lịch sử 2016–2026 với lot cố định là 6,2% K nhưng lot cố định ở giá cũ (US500 từ 2.000) có notional nhỏ hơn hiện nay. **Theo giá US500 hiện tại (7.366) DD là 12,8% K** (15,6% notional). Trong cửa sổ 6 tháng IBS US500 lỗ nhẹ (−0,09 USD ở K = 50).
- **DOW:** lot TB 0,63 cent ở K = 50 (≥ 0,14 min luôn), lệch do làm tròn −0,3% (K = 20: −1,1%). DD 3,8% K, ổn định theo K. Lãi 2019–2026 21,6 USD ở K = 50 (381 lệnh). Lô 6 tháng gần: +1,04.
- **IBS vàng:** K min 35–47 (giá vàng 3.540–4.680, trung bình 42). Ở K = 50 lot oz = K/giá ≈ 0,011–0,014 làm tròn xuống 0,01 (méo −6% đến −29%). Dưới K ≈ 35–47 (tùy giá) bị ép lên 0,01 (rủi ro lớn hơn thiết kế). Vì thế DD lịch sử của IBS vàng đứng yên ở 2,26 USD cho K = 20 và 30 (lot 0,01 oz cố định).

## 7. Lệnh tay vàng 0,05 lot (magic 0, không tính vào trần)

Giả định: giữ mua liên tục 0,05 lot cent (0,05 oz) suốt 01/06–25/11/2026; swap −0,469 USD/oz/đêm (thứ Tư ×3) = −4,2 USD. Giá vàng 4.540 → 3.620 (thấp 3.540, cao 4.680, DD giá tối đa 24%). Lệnh tay một mình: lãi **−52,4 USD**, DD ngày 59,1, ngày xấu nhất −8,8. Tương quan PnL ngày với nhóm r5L: 0,09–0,16.

| Sổ | K | DD ngày không tay | DD ngày có tay (thực tế 06–11) | Lãi không tay | Lãi có tay | MC ½ lợi thế không tay | MC ½ lợi thế có tay | Vốn DD ≤ 70% không tay | có tay | Lệnh tay / trần vàng |
|---|---|---|---|---|---|---|---|---|---|---|
| 16he | 30 | 3,55 | 25,72 | 98,5 | 46,1 | 20,48 | 176,10 | 29,2 | 251,6 | 83% |
| 16he | 50 | 3,48 | 15,63 | 160,4 | 108,0 | 19,22 | 81,99 | 27,5 | 117,1 | 50% |
| 16he | 100 | 7,27 | 14,08 | 339,6 | 287,3 | 40,93 | 69,42 | 58,5 | 99,2 | 25% |
| 16he | 190 | 13,21 | 16,27 | 627,6 | 575,2 | 73,21 | 86,54 | 104,6 | 123,6 | 13% |
| 13he | 30 | 1,80 | 27,93 | 74,2 | 21,8 | 13,65 | 123,03 | 19,5 | 175,8 | 83% |
| 13he | 50 | 3,10 | 18,04 | 134,9 | 82,5 | 24,96 | 100,93 | 35,7 | 144,2 | 50% |
| 13he | 100 | 6,50 | 18,38 | 277,6 | 225,2 | 54,94 | 89,30 | 78,5 | 127,6 | 25% |
| 13he | 190 | 12,13 | 20,80 | 525,4 | 473,0 | 104,75 | 117,70 | 149,6 | 168,2 | 13% |

- "DD ngày có tay" là kết quả quan sát thực tế của cửa sổ. "MC ½ lợi thế có tay" khử trôi giá của lệnh tay (chỉ giữ độ biến động) để đo riêng tác động biến động.
- Lệnh tay mang rủi ro biến động lớn hơn cả sổ ở K = 50–100: vốn DD ≤ 70% của 16 hệ K = 50 từ 27,5 lên 117 USD; K = 100 từ 58,5 lên 99,2; K = 190 từ 104,6 lên 123,6. Tỷ lệ tay / trần vàng của sổ: K = 30 là 83%, K = 50 là 50%, K = 100 là 25%, K = 190 là 13%.
- Lệnh tay không bị lớp chung đếm, nên tổng lot vàng mở có thể bằng trần + 0,05.

Cú sốc giá thuần túy (lệnh tay 0,05 lot, mua):

| Giá vàng (USD) | Giảm | Lệnh tay lỗ (USD) | % vốn 25 USD | 30 USD | 50 USD | 100 USD |
|---|---|---|---|---|---|---|
| 3620 | 5 | 9,05 | 36% | 30% | 18% | 9% |
| 3620 | 10 | 18,10 | 72% | 60% | 36% | 18% |
| 3620 | 15 | 27,15 | 109% | 90% | 54% | 27% |
| 3620 | 20 | 36,20 | 145% | 121% | 72% | 36% |
| 3620 | 25 | 45,25 | 181% | 151% | 90% | 45% |
| 4000 | 5 | 10,00 | 40% | 33% | 20% | 10% |
| 4000 | 10 | 20,00 | 80% | 67% | 40% | 20% |
| 4000 | 15 | 30,00 | 120% | 100% | 60% | 30% |
| 4000 | 20 | 40,00 | 160% | 133% | 80% | 40% |
| 4000 | 25 | 50,00 | 200% | 167% | 100% | 50% |

## 8. Vốn tối thiểu (tóm tắt)

| Sổ, K | DD ≤ 70% (½ lợi thế) | ≤ 50% | ≤ 30% | m = K/vốn ở 70% | DD ≤ 70% (đủ lợi thế) | ≤ 50% | ≤ 30% |
|---|---|---|---|---|---|---|---|
| 16 hệ, K = 50 (lot min) | 27,5 | 38,4 | 64,1 | 1,82 | 13,6 | 19,0 | 31,7 |
| 13 hệ, K = 40 | 28,3 | 39,6 | 66,1 | 1,41 | 11,0 | 15,3 | 25,6 |
| 13 hệ, K = 30 (V19 ép min 29% lệnh) | 19,5 | 27,3 | 45,5 | 1,54 | 7,2 | 10,1 | 16,9 |
| 13 hệ, K = 25 (V19 ép min 58% lệnh, như VPS) | 19,3 | 27,0 | 45,1 | 1,29 | 7,3 | 10,2 | 17,0 |

- m = K / vốn. Ví dụ 16 hệ K = 50 với vốn 27,5 USD ứng với m = 1,82 (cơ sở ½ lợi thế, 70%).
- Dưới K hợp lệ (16 hệ: K < 50; 13 hệ: K < 40) có thể chạy nhưng g2, x1, V19 bị ép lot min: DD % tăng. Bảng đầy đủ: `19_von_toi_thieu.csv`.
- Tất cả chưa tính **lệnh tay vàng** (bảng 7), trượt giá real, và khả năng hệ nào đó hết lợi thế. Lãi 6 tháng ở K nhỏ (ví dụ 160 USD ở K = 50) là kết quả của một chế độ thị trường, không phải kỳ vọng.

## 9. So với VPS-006 và các hạn chế

- VPS-006 (16 hệ, K = 50): DD bảo thủ 15,9 USD, vốn 22,6 / 31,7 / 52,8. Ở đây K = 50 cho MC đủ lợi thế 9,5 USD và ½ lợi thế 19,2 USD, vốn 27,5 / 38,4 / 64,1 (½ lợi thế). Hai kết quả cùng bậc; khác phương pháp (VPS dùng hệ số 1,73 trên DD lot_dd, ở đây MC trực tiếp trên PnL ngày mô phỏng).
- VPS-006 (b2, 13 hệ, K = 25, vốn ≈ 10,5 USD) gần cột "đủ lợi thế" của đây (7,3 USD ở K = 25), nhưng cột ½ lợi thế là 19,3 USD.
- VPS-006 lấy SL V19 ≈ 15 USD, deals cho 26,7 USD; K min V19 là 27–39, không phải 15.
- 128 ngày, một chế độ thị trường. MC lấy mẫu từ 128 ngày đó; mọi con số "12 tháng" là ngoại suy. Lãi r5L phần lớn đến từ chế độ vàng giảm và US500 tăng của giai đoạn đó.
- Mô phỏng chỉ đo PnL, không mô phỏng ký quỹ hay stop-out của cent (đòn bẩy 2000, ký quỹ 1,9 USD cho K = 50 theo VPS-006).
- Lot làm tròn từng vị thế; EA thật làm tròn theo bước lot của sàn (cùng 0,01) nhưng có thể khác ở vị thế nhồi.
- Trượt giá giữ 0 (như file 18 bản thường); trượt giá +0,30/+0,5 làm lãi r5L giảm 9% ở file 18.
- Không đụng real hay demo; không có quyết định nào ở đây, mọi thay đổi (m, K, bỏ hệ, lệnh tay) do Anh chốt.

## Tệp

- `19_bo_rut_gon.csv` (bảng 2, mọi cấu hình), `19_von_nho_tong.csv` (toàn sổ theo K, lot làm tròn và lý tưởng, vốn tối thiểu), `19_von_nho_nhom.csv` (DD từng nhóm), `19_von_toi_thieu.csv`, `19_k_min_tung_he.csv`, `19_v19_lot_nho.csv`, `19_ibs_dow_lot_nho.csv`, `19_ibs_us500_dd_gia_hien_tai.csv`, `19_von_nho_lichsu_dd.csv`, `19_lenh_tay_vang.csv`, `19_lenh_tay_soc_gia.csv`.
