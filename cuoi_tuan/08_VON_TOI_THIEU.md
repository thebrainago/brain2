# Vốn tối thiểu cho sách hệ (30 / 50 / 100 USD)

Ngày tính: 05/12/2026, giờ Việt Nam (Asia/Saigon). Chỉ dùng số backtest đã có trong repo, cộng thông số symbol đo được (hoặc ghi rõ nguồn nếu lấy từ báo cáo cũ). Không chạy tester máy nhà.

**Cách đọc 30u / 50u / 100u:** tiền thật trên tài khoản cent, tức 3.000 / 5.000 / 10.000 USC (100 USC = 1 USD).

## Câu trả lời ngắn

Trên **Exness cent** (`XAUUSDc`, `US500c`), **sách 12 hệ + lớp chung** chạy được từ khoảng **28 USD** (2.767 USC) nếu dùng lot 1× sách (x1 đã ở lot tối thiểu 0,01). Cả 30, 50 và 100 USD đều đủ cho mốc DD 30% và bộ đệm ký quỹ, **với điều kiện chỉ chạy 12 hệ, không gắn EA13**.

**Không nên** dùng lot 1,5× (mức demo/backtest) trên 30 USD (DD 51,6%) hay 50 USD (DD 31,0%). Mức 1,5× chỉ hợp từ khoảng 52 USD.

**EA13 v2** (lot 0,01, không nhỏ hơn được): 30 USD không đủ (DD 84%). 50 USD trượt mốc 50% (DD 50,6%). Cần khoảng **84 USD** (8.434 USC) để DD ≤ 30%. 100 USD thì được (DD 25,3%).

**Nếu 12 hệ và EA13 cùng một tài khoản** (đúng kế hoạch demo hiện tại, nhưng chưa có đường equity chung): cộng DD kiểu xấu nhất cần khoảng **112 USD**. 30 và 50 USD không đủ. 100 USD chỉ đạt mốc 50%, chưa đạt mốc 30%.

Trên **XM Micro**, 30 / 50 / 100 USD **không chạy được** sách 12 hệ đúng tỉ lệ lot. Lot tối thiểu 0,1 (US500 bước 0,1) làm mọi hệ bị làm tròn lên min. Vốn tối thiểu khoảng **417 USD** nếu giữ tỉ lệ (US500 nhỏ nhất = 0,1).

## 1. Thông số symbol

### Exness cent — đo trực tiếp 05/12/2026 (chỉ đọc, Python `symbol_info` / `order_calc_margin` / `order_calc_profit`, không đặt lệnh, không `symbol_select`)

Terminal Exness real, đòn bẩy **1:2000**, tiền tài khoản **USC**, margin call 60%, stop-out 0% (RETAIL_HEDGING). Giá lấy nến cuối phiên: vàng ask 3.794,831 lúc 05/12/2026 04:57 giờ Việt Nam; US500 đóng 7.296,00 lúc 05/12/2026 04:54 giờ Việt Nam. `US500c` lúc đo không nằm trong Market Watch (`visible=false`) nhưng vẫn đọc được thông số và lịch sử.

| Symbol | Lot min | Bước | Contract | Tick value / tick size | 1 lot dịch 1 đơn vị giá | Ký quỹ (đòn bẩy 1:2000) |
|---|---:|---:|---:|---|---|---|
| `XAUUSDc` | 0,01 | 0,01 | 1 (1 oz) | 0,1 USC / 0,001 | **0,01 lot = 1 USC / 1 USD giá** | 0,01 lot ≈ 1,9 USC (giá 3.794,831) |
| `US500c` | **0,14** | 0,01 | 0,01 | 0,01 USC / 0,01 | **1 lot = 1 USC / 1 điểm** | 0,14 lot ≈ 0,51 USC; 1 lot ≈ 3,65 USC (giá 7.296) |

`currency_profit` trên MT5 ghi USD, nhưng `order_calc_profit` trả về đơn vị tài khoản: 0,01 lot vàng lãi 1,0 khi giá tăng 1 USD; 1 lot US500 lãi 1,0 khi chỉ số tăng 1 điểm. Đó là **USC**.

### XM Micro — không đo lại hôm nay; lấy báo cáo `reports/phi_san/XMGlobal-MT5_10/` (đo 20/10/2026, server XMGlobal-MT5 10, tài khoản USD, đòn bẩy 1:1000, margin call 50%, stop-out 20%)

| Symbol | Lot min | Bước | Contract | 1 lot dịch 1 đơn vị giá | Ký quỹ lot min (giá lúc đo) |
|---|---:|---:|---:|---|---|
| `GOLDmicro` | 0,1 | 0,01 | 1 (1 oz) | 1 lot = 1 USD / 1 USD giá; **min 0,1 lot = 0,10 USD / 1 USD giá** | 0,41 USD (vàng 4.119,25) |
| `US500Cash` | 0,1 | **0,1** | 1 | 1 lot = 1 USD / 1 điểm; **min 0,1 lot = 0,10 USD / 1 điểm** | 0,77 USD (US500 7.677,75) |

Lưu ý: backtest EA13 / V19 / R6 / 12 hệ chạy trên mã tester XM kiểu `GOLD.i#` / `US500Cash#` (contract vàng 100 oz, US500 1 USD/điểm), không phải `GOLDmicro`. Khi đổi sang Micro phải đổi số lot (mục 2).

## 2. Cách quy đổi và giả định (đọc trước khi dùng số)

1. **Sách 12 hệ + lớp chung.** Số gốc: mô phỏng `cuoi_tuan/portfolio_layer/pl_sim_fix.py` trên deals MT5 tick 01/06–25/11/2026, vốn tham chiếu 10.000, lot demo ×1,5 (`pl_prep.DEMO_LOT`: g2 0,03, x1 0,02, …, u2 1,05). Lãi 31.781, DD 1.549, ký quỹ đỉnh mô phỏng 736 (đòn bẩy 1:200, contract chuẩn 100 oz / 1 USD-điểm), lot đỉnh 0,25 vàng / 6,97 US500. Nguồn: `portfolio_layer/README.md`, chạy lại `pl_sim_fix` trên `pl_cache.npz` ngày 05/12.
2. **1 USD trên demo 10.000 USD ở cùng số lot = 1 USC trên cent 10.000 USC.** Đúng với thông số đo hôm nay: 0,01 lot `XAUUSDc` = 1 USC / 1 USD giá, trong khi 0,01 lot chuẩn (contract 100) = 1 USD / 1 USD giá. Phần trăm DD giống nhau; vốn cent 10.000 USC = 100 USD tiền thật.
3. **Lot 1× sách** là bảng `lot_cent` trong `he_systems.py`, thiết kế cho 10.000 USC (100 USD): x1 = 0,01 (đã bằng min vàng Exness), g2 = 0,02, xs2 = 0,06, xs4 = xs6 = 0,05, xs7 = xs10 = 0,08, u2 = 0,70, u12 = 0,86, up1 = 0,94, up2 = 1,07, u13 = 1,11. Đây là mức nhỏ nhất còn giữ đúng tỉ lệ trên Exness (x1 không nhỏ hơn 0,01 được).
4. **Ký quỹ Exness cent** = 0,10 × ký quỹ mô phỏng (vì contract nhỏ hơn 100 lần, đòn bẩy thật 1:2000 lớn hơn 10 lần so với 1:200 trong mô phỏng, rồi đổi USD → USC). Kiểm lại bằng giá hiện tại và lot đỉnh 1×: khoảng 47 USC; số dùng trong bảng là 51,5 USC (đổi từ đỉnh mô phỏng, giá trong cửa sổ test cao hơn giá hiện tại, nên cao hơn một chút).
5. **Bộ đệm ký quỹ:** vốn tối thiểu = max(DD / 0,30 hoặc DD / 0,50; DD + 2 × ký quỹ đỉnh). Tức sau đúng đợt DD lớn nhất, mức ký quỹ (margin level) vẫn ≥ 200%. Trên Exness, stop-out đang là 0% và margin call 60%, nên ràng buộc 30%/50% DD chặt hơn ký quỹ, miễn đòn bẩy còn khoảng 1:2000. Nếu sàn hạ đòn bẩy xuống 1:50 thì ký quỹ tăng khoảng 40 lần, 30 USD sẽ không đủ.
6. **Cửa sổ dữ liệu:** 12 hệ chỉ có 6 tháng (06–11/2026). EA13 v2 và V19 / R6 có cửa sổ dài hơn, DD có thể khác. Chưa walk-forward vốn. Chưa cộng slippage/gap ngoài backtest.
7. **Trần lớp chung** khi đổi scale được nhân cùng tỉ lệ lot (gốc 0,25 / 7 ở lot 1,5×).

## 3. Bảng từng thành phần

Đơn vị vốn / DD / ký quỹ: **USC** trên Exness cent, **USD** trên XM Micro. “Vốn 30% / 50%” đã lấy max với bộ đệm ký quỹ (mục 2.5).

| Thành phần | Lot nhỏ nhất dùng để scale | DD đã scale | Ký quỹ đỉnh | Vốn tối thiểu (DD ≤ 30% / 50%) | 30u | 50u | 100u |
|---|---|---:|---:|---|---|---|---|
| 12 hệ + lớp chung, lot 1× sách (Exness) | x1 = 0,01; u2 = 0,70 (> min 0,14) | 830 | 51,5 | **2.767 / 1.660 USC** (≈ 28 / 17 USD) | Được (27,7%) | Được (16,6%) | Được (8,3%) |
| 12 hệ + lớp chung, lot 1,5× (Exness, đúng backtest) | x1 = 0,02 | 1.549 | 73,6 | 5.163 / 3.098 USC (≈ 52 / 31 USD) | Không (51,6%) | Không mốc 30% (31,0%); được mốc 50% | Được (15,5%) |
| 12 hệ, lot tỉ lệ 30 USD rồi làm tròn (Exness) | mọi hệ vàng bị làm tròn, xem mục 4 | 749 | 18,2 | 2.497 / 1.498 USC | Được (25,0%) nhưng x1 nặng gấp 3,3 lần | — | — |
| EA13 v2 vàng (tick, InpLot 0,01, lot đỉnh ~0,05) | 0,01 (không nhỏ hơn được) | 2.530 | ≈ 9,5 | **8.434 / 5.060 USC** (≈ 84 / 51 USD) | Không (84,3%) | Không (50,6%, trượt mốc 50%) | Được (25,3%) |
| V19 Donchian55, lot 0,01 (scale từ lot test 0,05: DD tick 4.653 / 7 năm M1 4.808) | 0,01 | 931 (tick) / 962 (7 năm) | ≈ 1,9 | **3.102 / 1.861 USC** (tick) | Trượt mốc 30% (31,0%) | Được (18,6%) | Được (9,3%) |
| IBS R6, lot min Exness 0,14 (scale từ danh nghĩa 10.000, DD test 3.880) | 0,14 | ≈ 4 | ≈ 0,5 | ≈ 13 / 8 USC | Được | Được | Được |
| IBS R6, giữ danh nghĩa 10.000 như test | lot ≈ 137 trên `US500c` | 3.880 | nhỏ | 12.935 / 7.761 USC (≈ 129 / 78 USD) | Không | Không | Không |
| 12 hệ 1× + EA13, cộng DD xấu nhất (chưa đo chung) | như trên | 3.360 | 61 | **11.201 / 6.720 USC** (≈ 112 / 67 USD) | Không | Không | Không mốc 30% (33,6%); được mốc 50% |
| 12 hệ 1× + EA13, RSS (giả sử không đỉnh cùng lúc, chưa đo) | như trên | 2.663 | 61 | 8.876 / 5.326 USC (≈ 89 / 53 USD) | Không | Không | Được (26,6%) |
| 12 hệ, scale min US500 XM = 0,1 rồi làm tròn | u2 = 0,1; x1 ≈ 0,19 `GOLDmicro` | 125 USD | 14,4 USD | **417 / 250 USD** | Không | Không | Không |
| IBS R6, lot min XM 0,1 | 0,1 `US500Cash` | ≈ 283 USD | ≈ 0,7 USD | **944 / 566 USD** | Không | Không | Không |

Số EA13: tick thật 01/09/2025–25/11/2026, vốn 10.000, lot 0,01, DD equity 2.530,19 (17,4%) — `03_TOI_UU_VA_EA13.md` mục C. Số V19: `06_QUAN_LY_LENH_VA_ENTRY.md`. Số R6: `04_REVIEW_THE_BRAIN.md` mục 8 (danh nghĩa cố định 10.000, đòn bẩy tester 1:30, DD 3.880,49 = 37,99%).

Chạy lại 12 hệ ở lot 1× sách (từng hệ đúng `lot_cent`, trần lớp chung 0,167 / 4,67): lãi 20.514, DD **830**, PF 2,17, ký quỹ mô phỏng 515 → 51,5 USC. DD thấp hơn 1.549 × 2/3 = 1.033 vì ở lot 1,5× hệ x1 đã bị làm tròn 0,015 → 0,02, nên hạ về 0,01 là giảm x1 một nửa chứ không phải còn 2/3.

## 4. Làm tròn lot: hệ nào bị méo, hệ nào nên bỏ

### Exness cent

Tất cả lot US500 1× sách (0,70–1,11) đều trên min 0,14, bước 0,01 gần như không méo. Chỗ chật là **vàng**, vì x1 đã = 0,01.

Nếu hạ lot theo đúng tỉ lệ vốn (lot_cent × vốn / 10.000 USC) rồi làm tròn nửa lên theo bước 0,01 / min 0,01 và 0,14:

**30 USD (3.000 USC):**
- x1 0,003 → 0,01 (**nặng gấp 3,33 lần**)
- g2 0,006 → 0,01 (×1,67)
- xs4, xs6 0,015 → 0,02 (×1,33)
- xs2 0,018 → 0,02 (×1,11)
- xs7, xs10 0,024 → 0,02 (×0,83)
- US500 gần như giữ nguyên (u2 = 0,21)

Mô phỏng lại cả sách + lớp chung: DD 749 (vẫn gần bằng DD lot 1× là 830, vì x1 bị giữ ở min). Tỉ lệ lot không còn đúng. Nếu **bỏ x1**, DD xuống **304** (vốn 30 USD còn khoảng 10% DD). Bỏ thêm g2 chỉ còn 291, gần như không thêm ích.

**50 USD (5.000 USC):**
- x1 0,005 → 0,01 (×2)
- xs4, xs6 0,025 → 0,03 (×1,20)
- hệ khác gần đúng

Mô phỏng: DD 764. Vẫn chạy được trên 50 USD (15,3%), nhưng x1 nặng gấp đôi thiết kế.

**100 USD (10.000 USC), lot 1×:** không phải làm tròn. Đây là mức “đúng sách”.

Kết luận thực tế trên Exness: với 30–50 USD, **đừng hạ lot xuống dưới 1× rồi để sàn làm tròn**. Dùng nguyên lot 1× sách (DD 830, đã tính trong bảng) hoặc bỏ x1 nếu muốn DD thấp hơn. Không chạy lot 1,5× trên các mức vốn này.

### XM Micro

Muốn giữ tỉ lệ lot, mức nhỏ nhất hợp lệ là scale đến u2 = 0,1 (bước 0,1), lúc đó x1 ≈ 0,19 `GOLDmicro`. DD 125 USD → cần khoảng 417 USD cho mốc 30%.

Nếu cố chạy ở 30 / 50 / 100 USD, **cả 12 hệ đều bị làm tròn lên lot tối thiểu 0,1** (x1 nặng gấp 5–17 lần, u2 nặng gấp 10–32 lần tùy vốn). Tỉ lệ sách mất. DD mô phỏng khoảng 110 USD, lớn hơn cả 100 USD vốn. Muốn chạy Micro thì phải nâng vốn, không phải hạ lot.

## 5. Gợi ý dùng

- **Chỉ 12 hệ trên Exness cent:** 30 USD là sàn thực tế (khoảng 28 USD theo mốc 30%). Lot 1× sách. 50 và 100 USD thoải mái hơn. 100 USD còn dư để thử lot 1,5× (DD 15,5%).
- **Có EA13 trên cùng tài khoản:** không dùng 30 hay 50 USD. Chưa có test chung; nếu cộng DD xấu nhất thì cần khoảng 112 USD. An toàn hơn là chờ đo equity chung, hoặc tách EA13 ra tài khoản khác (EA13 một mình cần khoảng 84 USD).
- **V19:** có thể đi cùng từ 50 USD ở lot 0,01; 30 USD suýt trượt mốc 30%. Chưa ghép vào 12 hệ trên cùng đường vốn.
- **R6:** lot tối thiểu Exness thì 30 USD đủ, nhưng đó là size rất nhỏ (danh nghĩa khoảng 1.000 USC). Bản test gốc danh nghĩa 10.000 và DD 38% thì cần khoảng 129 USD, và bản thân hệ này chưa đủ ngưỡng để đưa vào live (`04_REVIEW_THE_BRAIN.md`).
- **XM Micro:** không dùng 30 / 50 / 100 USD cho sách 12 hệ. Vốn tối thiểu khoảng 417 USD nếu giữ tỉ lệ lot.

Không đổi lot hay gắn thêm hệ trên demo/real từ file này; chỉ là tính vốn.
