# 14. Sổ 14 hệ trong một tài khoản: tối ưu chưa, vốn tối thiểu, 3 chế độ lot

Ngày 05/12/2026, khoảng 23:00 (giờ Việt Nam). Mã và số liệu ở `cuoi_tuan/so14he_von/`. Chạy trên box, không đụng VPS.

**Phạm vi (Anh chốt 05/12, 22:56–22:59):**
- **Sổ 14 hệ, một tài khoản, một terminal:** 12 hệ r5L, IBS R6b US500 (magic 20261220) và IBS vàng i25-h3-MA50 (magic 20261222).
- **EA13 bỏ:** không tính vào bất kỳ con số nào. Con số "112 USD" cũ hết hiệu lực.
- **V19 Donchian55:** chỉ là phần thêm riêng, không nằm trong sổ.

**Quy ước:**
- "USD" ở tài khoản cent nghĩa là USC/100.
- **m** = hệ số lot so với bảng lot sim (`pl_prep.DEMO_LOT`) trên vốn 10.000.
  - Ví dụ: tài khoản cent 10.000 USC (100 USD) với m = 1 thì x1 0,02, g2 0,03, u13 1,67 lot cent.
  - "Lot 1× sách" của file 08 tương ứng m ≈ 0,67.
- File 09 ghi "lot sim = 1/2 lot demo". File 08 lại ghi bảng này là "lot demo ×1,5". Hai file lệch nhau, nên bảng dưới đây ghi **lot cent cụ thể** để không phụ thuộc cách quy đổi.

## 1. Công thức hiện tại đã tối ưu chưa?

Cấu hình đang xét: trần 0,20/6 (sim), trailing 1,5/1, đều lot, đủ 12 hệ r5L. Hai hệ IBS đứng ngoài lớp chung.

### 1.1. Những gì đã tìm

| Hạng mục | Số cấu hình | Kết quả |
|---|---|---|
| Tập con hệ (file 10) | 4.095 | Đủ 12 hệ là tốt nhất. PBO (CSCV, 20 cách chia 3/3 tháng) = 0,10 |
| Quản lý lệnh: trần, trailing, SL rổ, giữ tối đa, dừng ngày, max_same (file 10) | 11.100 | Cấu hình hiện tại: hạng 2 ở IS, hạng 298 ở OOS (top 2,7%). **Không cấu hình nào hơn nó ở cả IS lẫn OOS.** PBO = 0,30 |
| Chia lot: 9 cách (risk parity, nghịch vol, net/DD, căn, lãi kép, vol-target) (file 09/10) | 9 | Đều lot vẫn tốt nhất theo net/DD |
| Trần / trailing (file 09) | 100 | Chọn 0,20/6 + 1,5/1 theo IS, giữ được ở OOS |
| Dừng theo equity / ngày (file 10) | nhiều | Dừng −3%/ngày thật: 27.151 / 1.452 → kém hơn |

### 1.2. Test mới đêm nay

| Test (chưa làm trước đây) | Cách đo | Kết quả | Kết luận |
|---|---|---|---|
| Deflated Sharpe | Sharpe ngày 0,70 (năm hóa ≈ 11), T = 131 ngày, độ lệch Sharpe giữa các cấu hình 0,085 | Ngưỡng SR khi N = 15.195 phép thử: 0,34. **DSR ≈ 1,00** | Lợi thế có thật trong mẫu, kể cả sau khi trừ số lần thử ở lớp quản lý lệnh. Chưa trừ số lần thử khi thiết kế EA (không biết con số này) |
| Trọng số từng hệ, co rút về đều lot (walk-forward: học các tháng trước, test T8–T11) | λ = 0,25 / 0,5 / 1 | Đều lot: 19.892 / DD 1.401<br>λ 0,25: 18.568 / 1.324<br>λ 0,5: 17.519 / 1.322<br>λ 1: 14.966 / 1.866 | **Giữ đều lot.** Co rút chỉ đổi lãi lấy DD |
| Theo chế độ thị trường: vol-target 10/20 ngày (OOS, DD theo ngày) | Gốc 13.121 / 755 | 12.344 / 964 và 11.967 / 984 | Kém hơn, bỏ |
| Hạ ½ lot khi DD > 300 | Gốc 13.121 / 755 | 11.501 / 590 (net/DD 19,5 so với 17,4) | Hơi tốt hơn nhưng chỉ 1 tham số, 6 tháng. **Chưa áp dụng, theo dõi** |
| Tăng 1,5× khi DD > 300 | Gốc 13.121 / 755 | 14.740 / 920 | Net/DD kém hơn, bỏ |
| Spread ×1,5 / ×2 | Cả kỳ | 31.397 / PF 2,26<br>29.994 / PF 2,18 | Chịu được |
| Trượt giá mỗi lệnh vào (vàng $ / US500 điểm) | 0,5/1, 1/2, 2/4 | 27.411 / PF 2,04<br>22.120 / PF 1,80<br>10.730 / PF 1,34, DD 2.001 | **Rất nhạy với trượt giá.** Phải đo khớp lệnh demo so với backtest |
| Thoát riêng từng hệ, dời điểm vào trên tick | — | Không làm được trên sim lớp chung, vì deals do EA quyết định. Cần chạy lại từng EA trên MT5 | Chưa làm |
| Trọng số IBS US500 trong sổ (×0 / 0,5 / 1 / 2 / 3) | 6 tháng | IS +461, OOS −436 ở ×1. 10 năm: 6.692 / DD 2.105 | Giữ ×1 (đa dạng hóa, tương quan 0,10) |

### 1.3. Đào sâu dữ liệu: tương quan, giờ, thứ, chu kỳ

**Tương quan PnL ngày:**
- Trung bình giữa các hệ: 0,02.
- Cặp cao nhất: u12–up2 0,71, rồi up1–xs10 0,35.
- Với sổ r5L: IBS US500 0,10, IBS vàng 0,08, V19 −0,02.

**Giờ trong ngày:** 19/24 giờ cùng dấu giữa IS và OOS. Chỉ giờ 4 (giờ server deals) lỗ ở cả hai nửa (−131 / −8), quá nhỏ để lọc.

**Thứ trong tuần:** mọi thứ đều dương ở cả hai nửa. Không có ngày nên bỏ.

**Tự tương quan và chu kỳ:**
- ACF lag 1–10 đều nằm trong ±0,17, tức không có quán tính hay đảo chiều theo ngày.
- Đỉnh phổ mạnh nhất (chu kỳ 5,2 ngày) chiếm 5,1% công suất. Ngưỡng ngẫu nhiên 95% là 10,8%, nên **không có chu kỳ thật**.

**Đã khai thác ở các file khác:**
- Cặp FX (file 12): không có lợi thế.
- IBS vàng (file 13): có lợi thế, đã lên sổ.
- AUDUSD: bỏ.

**Chưa khai thác (thiếu dữ liệu hoặc cần MT5):**
- Lịch tin, DXY, lợi suất.
- Order-flow các mã CME khác ngoài 12 hệ.
- Tối ưu thoát và điểm vào từng EA trên tick.

**Độ tin cậy:** dữ liệu sổ chỉ có 6 tháng (131 ngày).
- Lợi thế có thật trong mẫu (DSR ≈ 1).
- Việc chọn cấu hình quản lý lệnh có rủi ro overfit vừa phải (PBO 0,30).
- **Không khẳng định là "tối ưu nhất"**, chỉ là: không cấu hình nào trong 15.000+ đã thử tốt hơn nó ở cả hai nửa dữ liệu.
- Lợi nhuận thật nhiều khả năng thấp hơn backtest. Bảng rủi ro bên dưới vì thế có thêm kịch bản "còn ½ lợi thế" và "hết lợi thế".

## 2. IBS nằm trong hay ngoài trần lớp chung? → **Ngoài**

- Nếu cho IBS US500 tính vào trần 6 lot: **32,1%** thời gian IBS giữ lệnh (06–11/2026), tổng lot sẽ vượt trần.
  - Lý do: lot sổ r5L ≥ 4,6 trong 22,6% thời gian. IBS khi đó sẽ chặn lệnh r5L, hoặc bị chặn.
- IBS vàng tính vào trần 0,20: chỉ vượt 0,5% thời gian, nhưng không được lợi gì.
- **Kết luận:** giữ hai IBS bằng magic riêng, lớp chung không tính chúng. Chỉ cộng chung ký quỹ và DD (đã gộp trong Monte Carlo ở mục 3).
- **Ký quỹ chung là không đáng kể:**
  - Đỉnh ký quỹ sổ r5L ở m = 1 trên cent 1:2000: 68 USC trên vốn 10.000 USC.
  - Mỗi IBS cần khoảng 5 USC × m.
- **Input IBS trên tài khoản cent:** `InpDanhNghia` = **vốn (USD) × k**, với k = 0,5 / 1 / 2 theo chế độ.
  - EA tính lot = DanhNghia / (giá × contract), theo USD.
  - Không để 10000 trên tài khoản cent nhỏ, vì sẽ to gấp ~100 lần.

## 3. Vốn tối thiểu

**Cách tính:**
- Sổ r5L lấy từ sim M1 đã làm tròn lot theo bước cent (min vàng 0,01, US500c 0,14).
- Cộng PnL ngày của 2 IBS.
- Bootstrap khối 5 ngày, 20.000 đường, 12 tháng.
  - Sổ r5L dùng mẫu 06–11/2026. IBS dùng lịch sử dài 2016–2026.
- DD nhân hệ số trong phiên (DD M1 / DD ngày) để không đánh giá thấp.

| m | Lot ví dụ (x1, xs7, u13) | Lãi 6 th backtest (USC) | DD lịch sử | MC DD 95% | MC DD 99% | Ký quỹ đỉnh cent |
|---|---|---|---|---|---|---|
| 0,25 (lot nhỏ nhất) | 0,01 / 0,03 / 0,42 | 8.805 | 563 | 833 | 1.008 | 17 |
| 0,5 | 0,01 / 0,06 / 0,84 | 17.403 | 695 | 1.137 | 1.337 | 34 |
| 0,67 (= lot 1× sách) | 0,01 / 0,08 / 1,12 | 21.471 | 826 | 1.218 | 1.476 | 44 |
| 1 | 0,02 / 0,12 / 1,67 | 33.677 | 1.401 | 2.029 | 2.442 | 68 |
| 2 | 0,04 / 0,24 / 3,34 | 67.354 | 2.801 | 4.066 | 4.950 | 135 |

Ghi chú: m = 0,75 và 1,25 có DD cao bất thường (1.565 và 2.296) do làm tròn lot x1/g2. Chỉ nên dùng m = 0,25 / 0,5 / 1 / 2 / 2,5 / 3…

**Vốn tối thiểu (cent, lot nhỏ nhất m = 0,25):**

| Ngưỡng | Vốn tối thiểu |
|---|---|
| MC DD 99% ≤ 20% (An toàn) | **50 USD** |
| MC DD 99% ≤ 30% (Trung bình) | **34 USD** |
| MC DD 99% ≤ 50% (Rủi ro) | 20 USD |
| Tài khoản Exness chuẩn (USD, cùng số lot) | ×100: **5.000 / 3.400 / 2.000 USD** |

**Đối chiếu số cũ:**
- **28 USD (file 08):** tính lại ở m = 0,67, chỉ 12 hệ, DD lịch sử 826 / 0,30 = 2.753 USC ≈ **28 USD (khớp)**. Nếu dùng MC 99% và gộp 2 IBS: 1.476 / 0,30 ≈ **49 USD**.
- **112 USD (file 08, có EA13):** **bỏ**, vì EA13 không còn trong sổ.

## 4. Ba chế độ lot (cent)

**Quy tắc:** lot mỗi hệ = lot cent ở bảng m × (vốn USD / 100) × k, với k: **An toàn 0,5 / Trung bình 1 / Rủi ro 2**.
- Trần lớp chung đổi theo: cap_g = 0,20 × m, cap_u = 6 × m (m = k × vốn/100).
- IBS: `InpDanhNghia` = vốn USD × k.

### 4.1. Theo vốn 100 USD (số liệu tăng tỉ lệ với vốn)

| Chế độ | Lot ví dụ (x1, xs7, u13) | Lãi 6 th backtest | DD lịch sử | MC DD 99% (12 th) | P(DD>30%) đủ / ½ / 0 lợi thế | P(DD>50%) đủ / ½ / 0 lợi thế |
|---|---|---|---|---|---|---|
| An toàn | 0,01 / 0,06 / 0,84 | 174 USD | 7 USD (7%) | 13 USD (13%) | 0% / 0% / 76% | 0% / 0% / 36% |
| Trung bình | 0,02 / 0,12 / 1,67 | 337 USD | 14 USD (14%) | 24 USD (24%) | 0% / 0,6% / 94% | 0% / 0% / 69% |
| Rủi ro | 0,04 / 0,24 / 3,34 | 674 USD | 28 USD (28%) | 49 USD (49%) | 0,6% / 15% / 99% | 0% / 1,2% / 92% |

- "0 lợi thế" = các hệ hết cạnh (kỳ vọng bằng 0), đi 12 tháng với lot cố định. Rủi ro lúc đó đến từ độ biến động, không phải từ backtest.
- Lãi 6 tháng backtest (+174% đến +674%) là **số trong mẫu**, không phải dự báo.

### 4.2. Bảng theo vốn (cent, MC 12 tháng, kịch bản còn ½ lợi thế)

| Vốn | Chế độ | m | Lot x1 / u13 | Lãi 6 th backtest | MC DD 99% | P(DD>30%) | P(DD>50%) |
|---|---|---|---|---|---|---|---|
| 50 USD | An toàn | 0,25 | 0,01 / 0,42 | 88 | 10,1 (20%) | 0,1% | 0% |
| 50 USD | Trung bình | 0,5 | 0,01 / 0,84 | 174 | 13,3 (27%) | 1,2% | 0% |
| 50 USD | Rủi ro | 1 | 0,02 / 1,67 | 337 | 24,5 (49%) | 15% | 1,1% |
| 100 USD | An toàn | 0,5 | 0,01 / 0,84 | 174 | 13,4 (13%) | 0% | 0% |
| 100 USD | Trung bình | 1 | 0,02 / 1,67 | 337 | 24,5 (24%) | 0,6% | 0% |
| 100 USD | Rủi ro | 2 | 0,04 / 3,34 | 674 | 48,8 (49%) | 15% | 1,2% |
| 200 USD | An toàn | 1 | 0,02 / 1,67 | 337 | 24,8 (12%) | 0% | 0% |
| 200 USD | Trung bình | 2 | 0,04 / 3,34 | 674 | 49,0 (24%) | 0,5% | 0% |
| 200 USD | Rủi ro | 4 | 0,08 / 6,68 | 1.347 | 99,0 (50%) | 15% | 0,9% |
| 500 USD | An toàn | 2,5 | 0,05 / 4,18 | 853 | 66,5 (13%) | 0% | 0% |
| 500 USD | Trung bình | 5 | 0,10 / 8,35 | 1.684 | 123 (25%) | 0,6% | 0% |
| 500 USD | Rủi ro | 10 | 0,20 / 16,7 | 3.368 | 243 (49%) | 16% | 1,1% |
| 1.000 USD | An toàn | 5 | 0,10 / 8,35 | 1.684 | 124 (12%) | 0% | 0% |
| 1.000 USD | Trung bình | 10 | 0,20 / 16,7 | 3.368 | 244 (24%) | 0,6% | 0% |
| 1.000 USD | Rủi ro | 20 | 0,40 / 33,4 | 6.735 | 490 (49%) | 15% | 1,1% |

**Lưu ý khi vốn nhỏ:** ở 50 USD, An toàn đã chạm lot nhỏ nhất (x1, g2 = 0,01). Vì vậy DD% cao hơn mức An toàn ở vốn lớn.

**Tài khoản Exness chuẩn (USD):** dùng cùng bảng với vốn ×100. Ví dụ 10.000 USD Trung bình = m 1, lot đúng như cột "1".

**Đề xuất:**
- Vốn ≥ 100 USD cent: chế độ **Trung bình**.
- Vốn 50 USD: **An toàn**.
- **Rủi ro** chỉ dùng khi chấp nhận khoảng 15% khả năng mất hơn 30% nếu hệ yếu đi một nửa.

## 5. V19 Donchian55 (phần thêm, ngoài sổ)

- Tương quan với sổ r5L: −0,02.
- Không tính vào vốn, chế độ hay MC ở trên.
- Nếu chạy cùng tài khoản thì cộng thêm DD riêng của V19 vào vốn.

## 6. Việc tiếp

1. **Đo trượt giá thật trên demo** so với backtest (chi phí là điểm yếu lớn nhất).
2. Chạy lại từng EA r5L trên MT5 để thử thoát riêng / dời điểm vào (cần máy nhà).
3. Theo dõi luật "hạ ½ lot khi DD > 300" thêm 2–3 tháng trước khi bàn.
