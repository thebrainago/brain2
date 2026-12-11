# Lưới 3 trục quản lý lệnh (khóa lãi A × ngưỡng kích hoạt B × tốc độ đẩy C) — chạy trên box, 11/12/2026

Nghiên cứu, không đổi demo/real/he_run. Làm trên box (máy nhà hết token). Nối tiếp [`20_TRAILING_16HE.md`](20_TRAILING_16HE.md). Mã + bảng: `cuoi_tuan/luoi_3_truc/`.

## 1. Tóm tắt (đọc phần này là đủ)
1. **Trục C (tốc độ đẩy) quyết định gần hết.** Trung bình 7 hệ có lợi: không đẩy (chỉ giữ hòa vốn) −39 USD/ô; bám đỉnh 0,1 ATR +379; 0,2 → +360; 0,3 → +321; 0,5 → +236. **Trục A (mức khóa +0,05…+0,3 ATR) gần như vô hiệu** khi đã có trail (trail bám đỉnh luôn cao hơn mức khóa). **Trục B:** 0,3 ATR hại (−26/ô), 0,5–1,5 ATR đều tốt (+320…+378).
2. **Sổ 12 hệ r5L (qua lớp chung: trần lot 0,20/6 + trailing rổ 1,5/1, lot sim):** gốc 32.870 · đang chạy (1/0,2 cho 5 hệ) 36.113 · đề xuất cũ 20_TRAILING 37.067 · **lưới mới "an toàn" (7 hệ, k ≥ 0,2) 37.855, DD 1.189, PF 2,69** · lưới mới "tốt nhất" 38.268, DD 1.189. Mọi con số tính lại bằng ATR lúc vào + xử lý gap (xem mục 6), nên thấp hơn 20_TRAILING vài trăm.
3. **Walk-forward thật** (chọn cấu hình chỉ trên IS 06–08/2026, đo OOS 09–11): 7 hệ g2, x1, u13, u12, u2, up1, up2 → **OOS 18.201 so với đang chạy 17.284 (+917)**, DD 1.188 so với 1.286. Đây là phần đáng tin nhất; phần còn lại chọn trên cả hai nửa nên lạc quan.
4. **Scalp xs2/xs4/xs6/xs7/xs10: mọi ô đều ≤ 0** (0/216 ô "ok", chỉ 10/216 ô của xs2 dương, tối đa +24; xấu nhất −2.600). **Giữ nguyên, không quản lý thêm.**
5. **V19: 0/144 ô tốt hơn gốc** (tốt nhất −788 USD; 113 ô giảm DD nhưng đều mất lãi). Đã có SL 2 ATR/TP 4 ATR của EA, thêm BE/trail chỉ cắt các lệnh thắng 2R. **Không bật.** Mọi ô V19 **đều là quản lý chồng lên SL/TP sẵn có của EA.**
6. **IBS US500:** sau khi sửa gap, chỉ 4/216 ô đạt, đều kém ổn định (stab ≤ 0,6). Ứng viên duy nhất đáng ghi: hòa vốn ở +1,0 ATR(H1), khóa +0,05 ATR, không trail → lãi +218, DD 412 so với 985, nhưng dữ liệu chỉ H1 → **chưa dùng**, cần chạy lại bằng M15/tick.
7. **Tuần 07–11/12:** sửa lỗi ATR-lúc-vào **không tự cứu** lệnh u13 −745,76 nếu giữ ngưỡng 1,0 ATR (đỉnh chỉ 0,77 ATR của ATR lúc vào = 32,99); chỉ ngưỡng ≤ 0,7 ATR mới giữ được (+69). Xem mục 5.

## 2. Phương pháp
- **Dữ liệu và độ phân giải:** 12 hệ r5L: vị thế + M1 (06–11/2026, 2.847 lệnh, không có tick). V19: chỉ 98 lệnh từ 06/2026 vì chỉ XM M1 khớp giá deals (M5 histdata trước 06/2026 lệch 5–70 điểm so với deals, đã loại). IBS US500: 293 lệnh trên H1 (2016–2026), **không biết thứ tự trong nến**. Chưa có dữ liệu cho IBS vàng và DOW → chưa chạy.
- **Quy tắc mỗi lệnh:** đơn vị u = ATR(H1,14) của nến H1 đã đóng cuối cùng **trước lúc vào** (V19: R = 2 ATR). Khi lãi đỉnh ≥ B·u thì SL = A·u (luôn ≥ giá vào, không bao giờ đóng ở mức lỗ), rồi nếu K>0 thì SL = max(SL, đỉnh − K·u), chỉ dời khi tiến ≥ bước S·u. SL kiểm trước khi cập nhật đỉnh trong cùng nến (bảo thủ). Nếu nến mở cửa đã xuyên qua SL (gap) thì thoát ở giá mở cửa, không ở SL.
- **Chi phí:** spread theo hệ (vàng 0,25 / US500 0,6 điểm; V19 XM spread nằm sẵn trong giá), trượt 0,2 điểm mỗi lần thoát bằng trail (thử 0,5 và 1,0: sổ chỉ đổi vài chục USD, xem `r5l_so_12he.csv`), swap mua Exness (vàng −46,92/lot/đêm, US500 −1,578).
- **Lưới:** A ∈ {0; 0,05; 0,1; 0,2; 0,3} ATR; B ∈ {0,3; 0,5; 0,7; 1; 1,5} ATR (A < B); C: K ∈ {0 (không đẩy); 0,1; 0,2; 0,3; 0,5} × S ∈ {0,03; 0,1} → **216 ô/hệ**. V19: đơn vị R (= 2 ATR), A ∈ {0; 0,05; 0,1; 0,25}R, B ∈ {0,3; 0,5; 0,75; 1}R, K ∈ {0; 0,05; 0,1; 0,15; 0,25}R × S ∈ {0,015; 0,05}R, **144 ô**; IBS **216 ô**.
- **Sổ:** mỗi ô đổi lệnh của đúng một hệ rồi chạy lại cả lớp chung (trần lot + trailing rổ). Tách IS/OOS 01/09/2026 (r5L), trung vị thời gian (V19), 01/01/2024 (IBS).
- **"Ô tốt" (ok)** = lãi sổ tăng ở cả IS và OOS và DD không quá 102% gốc. **Ổn định (stab)** = tỷ lệ ô lân cận (±1 bước trên A, B, K, S) cũng ok. Đề xuất chỉ lấy ô ok có stab ≥ 0,6.
- "% đỉnh giữ" = Σ lãi / Σ lãi đỉnh (MFE) trên lệnh từng có lãi.

## 3. Từng hệ r5L (số liệu cột "Riêng hệ" là chạy riêng hệ đó, không qua lớp chung)
Bộ "an toàn" (k ≥ 0,2). Δ sổ = đổi lãi cả sổ qua lớp chung; ô ok/ 216.

| Hệ | Cấu hình A / B / K / S (ATR) | Δ sổ (IS / OOS) | Riêng hệ: lãi, PF, thắng %, giữ % (gốc → mới) | stab | ô ok |
|---|---|---|---|---|---|
| g2 | 0,2 / 0,3 / 0,2 / 0,03 | +378 (+161 / +218) | 2.396, 7,5, 85%, 60% → 2.774, 15,2, 91%, 77% | 0,8 | 46 |
| x1 | 0,05 / 0,5 / 0,2 / 0,03 | +963 (+405 / +559) | 3.159, 3,8, 82%, 51% → 4.341, 8,7, 91%, 81% | 1,0 | 154 |
| u13 | 0,05 / 1,5 / 0,2 / 0,03 | +703 (+397 / +307) | 3.119, 2,8, 87%, 55% → 4.744, 7,2, 93%, 92% | 1,0 | 160 |
| u12 | 0,05 / 1,0 / 0,2 / 0,1 | +605 (+366 / +240) | 2.172, 3,6, 88%, 49% → 3.076, 11,9, 95%, 74% | 0,86 | 132 |
| u2 | 0,05 / 1,5 / 0,2 / 0,03 | +704 (+168 / +536) | 1.724, 1,9, 82%, 24% → 3.687, 5,9, 93%, 59% | 0,83 | 40 |
| up1 | 0,05 / 0,7 / 0,2 / 0,03 | +709 (+471 / +240) | 2.993, 2,9, 83%, 43% → 4.325, 15,5, 94%, 68% | 1,0 | 168 |
| up2 | 0,05 / 1,0 / 0,2 / 0,1 | +440 (+229 / +212) | 2.351, 2,7, 84%, 46% → 3.780, 9,3, 94%, 81% | 1,0 | 132 |
| xs2, xs4, xs6, xs7, xs10 | không quản lý | — | mọi ô ≤ 0 (xấu nhất −2.600) | — | 0 |

Ghi chú: A từ 0 đến 0,2 cho cùng kết quả trong hầu hết hệ vì trail bám đỉnh đã cao hơn mức khóa; chọn 0,05 ATR để luôn có chút lãi khóa. Bộ "tốt nhất" dùng K = 0,1 (g2, x1, u13, u2, up1) — lãi nhiều hơn 150–400 nhưng nhạy hơn với trượt giá/trễ thật (M1 không có tick) nên không khuyến nghị làm mặc định.

## 4. Cả sổ 12 hệ r5L qua lớp chung (lot sim; demo ≈ ×1,9)
| Bộ | Lãi | DD | PF | Thắng % | IS | OOS |
|---|---|---|---|---|---|---|
| Gốc (không trail từng lệnh) | 32.870 | 1.401 | 2,34 | 80,4 | 17.318 | 15.551 |
| Đang chạy 1/0,2 cho x1, u13, u12, up1, up2 | 36.113 | 1.286 | 2,56 | 82,4 | 18.829 | 17.284 |
| 1/0,2 cho cả 12 hệ | 36.153 | 1.286 | 2,59 | 83,0 | 18.779 | 17.374 |
| 1 ô duy nhất cho 12 hệ (1,0/0,1) | 36.276 | 1.285 | 2,59 | 83,0 | 18.850 | 17.426 |
| Đề xuất 20_TRAILING (g2 0,3/0,2; x1 0,5/0,1; u13 0,7/0,1; 3 hệ còn lại 1/0,2) | 37.067 | 1.286 | 2,63 | 84,3 | 19.311 | 17.756 |
| **Lưới mới "an toàn" (7 hệ, k ≥ 0,2)** | **37.855** | **1.189** | 2,69 | 84,9 | 19.624 | 18.231 |
| Lưới mới "tốt nhất" | 38.268 | 1.189 | 2,72 | 85,2 | 19.790 | 18.478 |
| Walk-forward 7 hệ (chọn chỉ trên IS) | 37.901 | 1.188 | 2,69 | 84,9 | 19.700 | **18.201** |
| Walk-forward cả 12 hệ (kéo theo xs6/xs10) | 36.571 | 1.188 | 2,69 | 85,3 | 19.789 | 16.782 |

- Trượt thoát 0,5 / 1,0 điểm: bộ "an toàn" 37.766 / 37.619 (DD 1.190). Ổn.
- Walk-forward 12 hệ xấu vì nó chọn nhầm ô cho xs6 và xs10 ở IS — thêm bằng chứng không đụng vào xs.
- 20_TRAILING cũ ghi 36.540 (đang chạy) và 37.564 (đề xuất); số mới thấp hơn do ATR lúc vào và xử lý gap. Chênh nhau, **thứ tự không đổi**.

### Sổ 16 hệ (không gộp được DD)
- r5L 12 hệ: bảng trên. V19 (SL/TP của EA): giữ nguyên, 98 lệnh, lãi 2.427, DD 2.269, PF 1,24, thắng 38,8%. IBS US500 (1 lot cố định, H1): giữ nguyên, 293 lệnh, lãi 1.357, DD 985, PF 1,20, thắng 65,2%. IBS vàng và DOW: chưa có dữ liệu → chưa chạy (cần tick/M1 dài; phần Tester máy nhà còn lại).
- V19 và IBS nằm ngoài lớp chung (magic riêng), nên không cộng DD chung ở đây.

## 5. Tuần 07–11/12 (demo, M1 demo; ATR lúc vào lấy từ H1 demo)
Đối chiếu: "thực" là kết quả thật; "quản lý" là lệnh nào bị trail đóng sớm thì lấy giá trail, còn lại giữ thực. Chưa mô phỏng tương tác với lớp chung (rổ, trần lot). **Mẫu nhỏ, đừng chọn cấu hình theo tuần này.** Lưu ý: he_trail chỉ chạy thật từ 09/12 10:11 (trước đó shadow).

| Bộ cấu hình | Số lệnh bị trail | Thực | Quản lý | Chênh |
|---|---|---|---|---|
| Đang chạy 1/0,2 (ATR lúc vào) | 4 | −2.382 | −1.281 | +1.102 |
| 20_TRAILING | 7 | −2.278 | −506 | +1.772 |
| Lưới mới "tốt nhất" | 2 | −2.198 | −2.145 | +53 |
| Lưới mới "an toàn" | 2 | −2.198 | −2.152 | +45 |

Phần lớn chênh lệch đến từ **một lệnh rổ cũ** (5208598879 @7318,23 mở 04/12 22:07, đỉnh 7348,32 lúc 23:58 = +1,2 ATR rồi rơi; −1.010 thật so với +52…+84 nếu trail đã chạy lúc đó). Bỏ lệnh này: đang chạy +8, 20_TRAILING +710, lưới mới +45…+53.

1. **Rổ u13 kẹt:** 5208598879: được cứu như trên (nếu trail có từ 04/12). 5208193399 @7377,86 chưa từng lãi → không cấu hình nào cứu được; lệnh thứ ba 5254231646 → mục 4 dưới. Muốn cắt lỗ rổ phải có SL/cắt rổ, nằm ngoài lưới này.
2. **V19 SELL 5257581980:** đỉnh +24,84 điểm = 0,66R (R = 37,6) → BE ở +0,3R/khóa +0,05R thoát +13,8 thay vì −129 (13:42). Một lệnh, nhưng lưới 98 lệnh cho thấy cấu hình này nhìn chung lỗ −965 USD → chỉ phù hợp làm **bảo hiểm shadow**, không bật.
3. **xs giveback:** thử 0,3/0,3 cho xs: tuần này +316 trên 4 lệnh, nhưng cùng cấu hình trên 6 tháng xs2/xs4/xs6/xs7/xs10 đều lỗ (trung bình −1.595 USD/ô với B = 0,3). Tuần này là ngoại lệ.
4. **−745,76 (u13 5254231646):** ATR lúc vào 32,99, đỉnh 25,35 điểm = 0,77 ATR. Cấu hình 1/0,2 và B = 1,5 không kích hoạt → lệnh vẫn ngồi và lỗ ≈ −730. Chỉ B = 0,7 (20_TRAILING) thoát +69 lúc 21:52. **Vậy sửa bug (ATR lúc vào, không đóng ở mức lỗ) là bắt buộc để không bị đóng nhầm, nhưng muốn giữ lãi lệnh này thì cần B ≤ 0,7 ATR cho u13.** Bộ "an toàn" chọn u13 B = 1,5 (lãi nhiều nhất), nhưng ô u13 0,7/0,2 cũng ok (stab 1,0, Δ sổ +702 so với +703, IS +255 / OOS +447). Thay u13 bằng 0,7/0,2 trong bộ an toàn: lãi 37.889, OOS 18.371, **DD 1.287 (so với 1.189)** — mất lợi thế DD nhưng giữ được kiểu lệnh −745. **Đề xuất u13 dùng 0,7/0,2**, Anh quyết đánh đổi DD.

## 6. Giới hạn và cảnh báo
- **Chọn ô trên 216 ô/hệ × 6 tháng**: ổn định lân cận và walk-forward giảm rủi ro nhưng không loại bỏ. Số "OOS" của các bộ "an toàn"/"tốt nhất" không độc lập (ô ok yêu cầu cả hai nửa); chỉ dòng walk-forward là độc lập.
- **M1, không tick**: trail 0,1 ATR trên vàng ≈ 2 điểm; EA thật có trễ và trượt. Hai biên bảo thủ đã dùng (SL kiểm trước đỉnh trong nến; gap thoát ở giá mở) nhưng chưa thay được tick. Cần chạy Tester tick (phần máy nhà của NV-006) cho các ô đề xuất.
- **Lỗi lạc quan đã sửa:** bản đầu của lưới IBS cho +1.322 (thắng 86%) vì giả định thoát đúng giá SL dù gap; sau khi thoát ở giá mở, chỉ còn +330 và ô đó không ok. Kết luận: kết quả IBS rất nhạy với giả định trong nến → không tin.
- V19 chỉ 98 lệnh trên XM M1 (06–11/2026): ít để kết luận về hệ, dù 144 ô đều xấu.
- Chưa test: IBS vàng, DOW, k nhân theo biến động dòng lệnh Fxaurum (không đủ dữ liệu dài).

## 7. Đề xuất (chờ Anh duyệt, không tự đổi)
1. **Sửa he_trail**: ATR lúc vào (không ATR hiện tại), chỉ đóng theo trail khi giá hiện tại còn lãi so với giá vào. Việc này độc lập với cấu hình.
2. Bộ "an toàn" (mục 3) cho g2, x1, u12, u2, up1, up2; u13 dùng 0,7/0,2 (hoặc 1,5/0,2 nếu ưu tiên DD thấp). Không động vào xs, V19, IBS, DOW.
3. Tester tick máy nhà kiểm lại các ô trên trước khi đổi demo.

## 8. File
`cuoi_tuan/luoi_3_truc/`: `r5l_luoi_12he.csv` (2.604 dòng: từng ô × hệ, có Δ, ok, stab), `r5l_so_12he.csv` (các bộ cấu hình), `v19_ibs_luoi.csv`, `picks.json`, `replay_tuan*.csv`, mã `mg2.py` (bộ quản lý lệnh), `r5l.py`, `combo.py`, `ibsv19.py`, `replay.py`, `trail_sim.py`, `run_lib.py`.


## 8. Kiểm lại trên TICK thật (máy nhà, tối 11/12/2026, bot VPS chạy)
**Dữ liệu dài hơn 06/2026: không làm được.** Tester máy nhà (bản `E:\mt5_tester\q1`, EA `BRAIN_XuLiLenh_r5`) đọc tín hiệu vào lệnh từ CSV `brain2\<bộ>_mt5.csv` (ví dụ g2: 273 lệnh 01/06–26/11/2026). Tín hiệu r5L dựng từ dữ liệu dòng lệnh GC/ES chỉ có từ 06/2026, nên chạy 01/08/2025–01/06/2026 cho **0 lệnh** (đã thử g2: `csv=0/273`). Tick thật XM trong tester cũng chỉ có từ 11/08/2025. Muốn có giai đoạn trước 06/2026 phải dựng lại tín hiệu từ dữ liệu dòng lệnh cũ (không có).

**Thay vào đó: chạy lại lưới 3 trục trên tick thật Exness (bid/ask)** cho đúng 2.847 vị thế 12 hệ (06–11/2026, `pl_cache_positions.csv`). Tick `E:\exness_ticks` (XAUUSDm, US500m, 160 triệu tick trong các cửa sổ giữ lệnh). Giờ lệnh khớp tick sau khi kiểm lệch giá: vàng trung vị 0,05, MAD 0,19 điểm; US500 lệch nền ~8 điểm (XM vs Exness), MAD 2,7 → dùng giá vào theo tick Exness, đo lãi tương đối. ATR(H1,14) lúc vào lấy từ cache M1. SL đặt từ tick trước, kiểm từ tick sau, thoát ở giá tick thật (có thể trượt qua SL khi gap). Không mô phỏng bước tối thiểu S (dời SL liên tục). Lưới rút gọn 75 ô: A 0/0,05/0,2 × B 0,3/0,5/0,7/1,0/1,5 × K 0/0,1/0,2/0,3/0,5. Chạy 18 tiến trình song song ưu tiên thấp, ~2 phút. Mã: `luoi_3_truc/tick_grid.py`, `ana_tick.py`; bảng `luoi_3_truc/tick_grid_12he.csv`. IS < 01/09/2026, OOS từ 01/09.

### Từng hệ (riêng hệ, không lớp chung) — tick vs M1
| Hệ | Gốc (tick) | Ô bộ an toàn | Tick: lãi (IS/OOS), DD | M1 (box): lãi (IS/OOS) | Ô ok / 75 |
|---|---|---|---|---|---|
| g2 | 2.396 | 0,2/0,3/0,2 | 2.965 (1.440/1.525), DD 12 | 2.774 (1.394/1.380) | 31 |
| x1 | 3.159, DD 334 | 0,05/0,5/0,2 | 4.288 (2.199/2.089), DD 241 | 4.341 (2.259/2.082) | 56 |
| u13 | 3.119, DD 196 | 0,05/0,7/0,2 | 4.529 (2.245/2.285), DD 89 | 4.757 (2.361/2.396) | 62 |
| u12 | 2.172, DD 104 | 0,05/1,0/0,2 | 3.080 (1.464/1.615), DD 52 | 3.116 (1.519/1.597) | 42 |
| u2 | 1.724, DD 437 | 0,05/1,5/0,2 | 3.433 (1.567/1.866), DD 255 | 3.687 (1.715/1.971) | 54 |
| up1 | 2.993, DD 102 | 0,05/0,7/0,2 | 4.353 (2.218/2.135), DD 41 | 4.325 (2.275/2.051) | 48 |
| up2 | 2.351, DD 130 | 0,05/1,0/0,2 | 3.900 (1.715/2.185), DD 106 | 3.837 (1.670/2.167) | 54 |
| xs2 / xs4 / xs6 / xs7 / xs10 | 3.305 / 2.596 / 2.701 / 2.350 / 4.056 | không quản lý | ô ok: 3 / 0 / 3 / 0 / 0 trên 75; 1/0,2 làm xs10 −327, xs7 −78 | | |

- Tất cả 7 ô bộ an toàn (u13 dùng 0,7/0,2) đều **ok trên tick** (hơn gốc cả IS và OOS, DD không tăng); lệch so với M1 chỉ −5% đến +7%.
- u2: ô 1/0,2 trên tick còn tốt hơn ô an toàn 1,5/0,2 (3.572, DD 149 so với 3.433, DD 255).
- Ô K = 0,1 (bộ "tốt nhất") vẫn cao hơn một ít trên tick (g2 0/0,3/0,1: 3.112; x1 0/0,3/0,1: 4.719), không sụp như lo ngại — nhưng chưa tính trễ khớp lệnh thật.
- xs: gần như không ô nào hơn gốc → **giữ không quản lý** (khớp kết luận M1).

### Cả 12 hệ cộng thẳng (không lớp chung, lot gốc — không so trực tiếp DD với số sổ 32.870/1.401)
| Bộ | Lãi | PF | DD | IS | OOS |
|---|---|---|---|---|---|
| Gốc | 32.923 | 2,01 | 815 | 16.972 | 15.951 |
| Đang chạy 1/0,2 (5 hệ) | 39.290 | 2,39 | 825 | 19.779 | 19.511 |
| Đề xuất 20_TRAILING | 40.294 | 2,46 | 841 | 20.327 | 19.967 |
| **Bộ an toàn + u13 0,7/0,2** | **41.557** | 2,58 | 841 | 20.865 | 20.692 |

**Kết luận:** trên tick thật, thứ tự giữ nguyên như M1 (gốc < đang chạy < 20_TRAILING < bộ an toàn). **Đề xuất ở mục 7 vẫn đứng** (bộ an toàn cho g2, x1, u12, u2, up1, up2; u13 0,7/0,2; không quản lý xs, V19, IBS, DOW). Hạn chế còn lại: chỉ 6 tháng, không có giai đoạn ngoài mẫu trước 06/2026; chưa chạy qua lớp chung trên tick.
