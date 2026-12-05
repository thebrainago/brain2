# 17 — Retest mua US500 thứ Hai với chi phí Exness thật

06/12/2026 khoảng 00:00–00:10, giờ Việt Nam.

EA: cuoi_tuan/mo_rong/mt5/BRAIN_DOW.mq5, magic 20261230, US500m H1, InpThu=1 InpGioVao=0 InpPhutVao=5 InpGioGiu=24 InpDanhNghia=10000. Không đụng VPS, demo, hay E:\brain2_grok.

## Kết luận (đọc cái này trước)

**Được gắn demo lot nhỏ để quan sát. Chưa đủ điều kiện gộp vào sổ 14 hệ, chưa lên real.**

- Model 4 tick thật Exness, 01/09/2025–30/11/2026, chi phí VPS đã cắm đúng: **+1 703,27 / PF 2,46 / 64 lệnh / DD vốn chủ 275,64 (2,36%) / swap −141,32**. Trượt +0,5 điểm/lệnh vào còn +1 658,50 (PF 2,40); đuôi +2 điểm còn +1 524,17 (PF 2,23).
- Đối chứng ngày khác trên cùng cửa sổ tick thật: thứ Ba −22,52 (PF 0,99); thứ Tư +24,14 (PF 1,01); thứ Năm −1 208,84 (PF 0,58); thứ Sáu −1 235,33 (PF 0,60, swap nhân 3 = −430,42). Hiệu ứng không phải chỉ vì chỉ số tăng.
- Giờ vào 01:00 / 02:00 server vẫn dương nhưng yếu hơn (+1 493,85 và +1 389,71). Đóng khoảng cuối thứ Hai (InpGioGiu=21, không qua đêm, swap 0): **+2 030,06 / PF 2,97**.
- Lịch sử dài M1 Exness 05/08/2019–30/11/2026 (spread cố định 0,40, cùng swap): +7 698, PF 1,80, 381 lệnh. Năm 2020 chiếm +4 026; 2019 −420; 2024 −17; 2022 chỉ +106. Nếu dùng spread lịch sử (trung vị lúc vào ~1,47, đắt hơn 0,40 hiện tại) thì 2022 −42, 2024 −128, cả mẫu +6 880. Holm toàn bộ phép thử ở MN-5 vẫn không đạt — đây là ứng viên quan sát, không phải cạnh đã chứng minh.

Đề xuất nếu Anh cho gắn demo: InpDanhNghia=5642 (~0,76 lot US500m khi giá ~7.367), không gắn full m=2.

## 1. Chi phí và cách chạy

Nguồn chi phí: an_giao/THONG_SO_BACKTEST_VPS_2026_12_05.md (05/12/2026).

| Mục | Giá trị dùng |
|---|---|
| Spread | 0,40 điểm cố định (tick thật Exness đã có spread trong tick) |
| Hoa hồng | 0 |
| Swap mua | mode 1 (theo điểm): **−157,8** / bán **0** / nhân 3 **thứ Sáu** = −1,578 USD/lot/đêm |
| Lot min / bước | **0,14 / 0,01** (trước đó custom symbol đang bước 0,10 — đã sửa) |
| Contract / point | 1 / 0,01; 1 điểm chỉ số = 1 USD/lot chuẩn |

Đã cắm lên custom US500m_EX tại tester D:\cuoi_tuan\mt5_ex: mode=1 long=-157.80 short=0 roll=5 min=0.14 step=0.01 tickval=0.01. Model 4, mọi input đã chạy, chất lượng **100% tick thật**, 67.498.768 tick, 7.320 nến H1.

Đối chiếu lệnh đầu 01/09/2025: mua 1,54 lot giá 6.482,29, đóng 02/09 00:05, swap **−2,43** (= 1,54 × 1,578). Thứ Sáu: swap lệnh đầu **−7,24** (= 1,53 × 1,578 × 3). Đúng.

Test cũ (cùng EA, cùng cửa sổ) dùng swap −1,31 USD/lot và bước lot 0,10: +1 685,33, swap −113,71, lot 1,50 thay vì 1,54. Số mới tin hơn.

**XM E:\mt5_tester\p4:** tick thật US500Cash# chỉ có từ **07/2025–11/2026**, trùng cửa sổ Exness. Symbol môi giới (không phải custom) **không đặt được** swap mode 1 / −157,8 điểm (đang là lãi suất, swap mua −1,34, rollover thứ Sáu). Thanh lịch sử có từ 2016 nhưng không phải tick thật, nên **không chạy Model 4 2016–2026** — kết quả sẽ vừa sai tick vừa sai swap. Lịch sử dài bên dưới dùng M1 Exness 08/2019–11/2026; **không có dữ liệu Exness 2016–07/2019**. Sim M1 cửa sổ trùng Model 4: +1 723 so với +1 703 của tester (lệch ~1,2%, swap khớp −141,31).

## 2. Model 4 tick thật Exness, 01/09/2025–30/11/2026, danh nghĩa 10.000 USD

Mọi lần: InpDanhNghia=10000, InpMagic=20261230, InpDemoOnly=true, ký quỹ 10.000 USD.

| Cấu hình | Net | PF | Lệnh | DD vốn chủ | Swap | Ghi chú |
|---|---|---|---|---|---|---|
| Thứ Hai 00:05, giữ 24h | **+1 703,27** | **2,46** | 64 | 275,64 (2,36%) | −141,32 | cấu hình gốc |
| + trượt 0,5 điểm/lệnh vào | +1 658,50 | 2,40 | 64 | 231,47 (đóng lệnh) | −141,32 | trừ 0,50 USD × lot mỗi lệnh vào |
| + trượt đuôi 2 điểm/lệnh vào | +1 524,17 | 2,23 | 64 | 233,44 (đóng lệnh) | −141,32 | |
| Thứ Hai 00:05, giữ 21h (gần đóng phiên) | **+2 030,06** | **2,97** | 64 | 285,20 (2,37%) | **0** | một số lệnh đóng 22:00 vì thiếu tick lúc 21:05 |
| Thứ Hai 01:00, giữ 24h | +1 493,85 | 2,24 | 64 | 301,15 (2,62%) | −141,31 | |
| Thứ Hai 02:00, giữ 24h | +1 389,71 | 2,18 | 64 | 233,37 (2,06%) | −141,25 | |
| Thứ Ba 00:05, 24h | −22,52 | 0,99 | 64 | 564,94 (5,64%) | −140,86 | đối chứng |
| Thứ Tư 00:05, 24h | +24,14 | 1,01 | 65 | 951,12 (8,95%) | −143,29 | đối chứng |
| Thứ Năm 00:05, 24h | −1 208,84 | 0,58 | 65 | 1 493,42 (14,63%) | −156,86 | đối chứng |
| Thứ Sáu 00:05, 24h | −1 235,33 | 0,60 | 65 | 1 836,30 (17,72%) | −430,42 | đóng cuối tuần, swap ×3 |

Theo năm (cấu hình gốc, Model 4): **2025** 18 lệnh, net +294,91, profit +336,95, swap −42,04; **2026** 46 lệnh, net +1 408,36, profit +1 507,64, swap −99,28. DD cân bằng đóng lệnh 230,82 (1,98%) — thấp hơn DD vốn chủ vì vốn chủ tính cả lãi/lỗ dở dang trong lệnh.

Lot thực tế 1,27–1,54 (bước 0,01), trung bình 1,399.

## 3. Lịch sử dài — M1 Exness, 05/08/2019–30/11/2026

Cùng luật EA, spread **cố định 0,40**, swap −1,578 USD/lot/đêm, T6 ×3, lot min 0,14 bước 0,01, danh nghĩa 10.000. Có 351 nến M1 thứ Hai 00:05 UTC.

**Thứ Hai 00:05 giữ 24h:** 381 lệnh, net **+7 698**, PF 1,80, DD 675, swap −1 346.

| Năm | Lệnh | Net | PF | DD | Swap |
|---|---|---|---|---|---|
| 2019 (từ 08) | 22 | −420 | 0,54 | 619 | −114 |
| 2020 | 52 | +4 026 | 4,09 | 259 | −259 |
| 2021 | 52 | +533 | 1,43 | 407 | −193 |
| 2022 | 52 | +106 | 1,05 | 675 | −201 |
| 2023 | 52 | +734 | 2,06 | 146 | −192 |
| 2024 | 53 | −17 | 0,98 | 347 | −154 |
| 2025 | 52 | +1 312 | 2,05 | 476 | −133 |
| 2026 (đến 11) | 46 | +1 424 | 2,63 | 231 | −99 |

IS 2019–2023: +4 979, PF 1,78, 230 lệnh. OOS 2024–11/2026: +2 719, PF 1,84, 151 lệnh, DD 476. Cửa sổ 06–11/2026: 26 lệnh, +368 (Model 4 cùng kỳ **+360,49**, DD đóng lệnh 230,82).

Trượt sim cả mẫu: +0,5 điểm → +7 272 (PF 1,74); +2 điểm → +5 993 (PF 1,58). OOS vẫn dương.

Spread lịch sử tại lúc vào (trung vị 1,47) + cùng swap: cả mẫu +6 880, PF 1,69, DD 789; 2022 **−42**; 2024 **−128**; OOS +2 577. Spread 0,40 là mức hiện tại, nên số năm cũ với 0,40 là kịch bản lạc quan.

Đối chứng ngày khác, cả mẫu 2019–2026 (spread 0,40): thứ Ba −1 648 (PF 0,89); thứ Tư +1 658 (PF 1,11, DD 1 447); thứ Năm −3 217 (PF 0,82); thứ Sáu −5 271 (PF 0,73, swap −3 933). Thứ Tư có lãi nhưng PF thấp và DD lớn, không cùng phẩm chất với thứ Hai.

Giữ đến gần đóng thứ Hai (21h) cả mẫu: +8 586, PF 1,92, gần như không swap — tốt hơn 24h trên dữ liệu này, nhưng chưa có Model 4 xác nhận ngoài cửa sổ 14 tháng.

## 4. Ghép sổ 14 hệ ở m=2 (06–11/2026)

Sổ = 12 r5L (DEMO_LOT × m, trần 0,20/6 × m = 0,40/12 khi m=2) + IBS US500 × m + IBS vàng × m, chuỗi 
14 cùng kỳ 131 ngày giao dịch.

| | Sổ 14 hệ | Thêm DOW (danh nghĩa 10.000 × m) | Tổng |
|---|---|---|---|
| m=1 | net 29 139 / DD 755 | +368 / DD 231 | 29 507 / DD **755** (DD không tăng) |
| **m=2** | net 58 277 / DD 1 510 | **+738** / DD 463 | **59 015 / DD 1 510** (DD không tăng) |

Tương quan PnL ngày với sổ 14 hệ: **−0,10** (với 12 hệ −0,07; IBS US500 −0,23; IBS vàng −0,03). Model 4 cùng kỳ ở danh nghĩa 10.000: +360,49 → nhân đôi tương đương m=2 khoảng +721, cùng hướng với sim.

Lưu ý: số sổ 29 139 (m=1) khác số 33 484 ở báo cáo 15 vì khác chuỗi IBS/vàng trong bộ 
14; phần **cộng thêm và tương quan** ở đây dùng cùng một chuỗi, nên so được.

## 5. Lot trên cent US500c và đề xuất InpDanhNghia demo

Công thức EA: lot = floor(InpDanhNghia / (giá × contract) / 0,01) × 0,01, rồi kẹp min 0,14. Contract demo = 1, contract cent = 0,01. **InpDanhNghia luôn là danh nghĩa USD**, không phải USC (100 USC = 1 USD). Cùng một số InpDanhNghia thì phơi nhiễm USD trên demo và cent gần bằng nhau (lot cent ≈ 100 × lot demo).

Với vốn cent 100 / 200 / 500 USD, k = 0,5 (an toàn) / 1 (trung bình) / 2 (rủi ro), giá tham chiếu 7.367:

| Vốn cent | Chế độ | InpDanhNghia | Lot US500c | Danh nghĩa thực (USD) |
|---|---|---|---|---|
| 100 | An toàn | 50 | 0,67 | ~49 |
| 100 | Trung bình | 100 | 1,35 | ~99 |
| 100 | Rủi ro | 200 | 2,71 | ~200 |
| 200 | An toàn | 100 | 1,35 | ~99 |
| 200 | Trung bình | 200 | 2,71 | ~200 |
| 200 | Rủi ro | 400 | 5,42 | ~399 |
| 500 | An toàn | 250 | 3,39 | ~250 |
| 500 | Trung bình | 500 | 6,78 | ~499 |
| 500 | Rủi ro | 1 000 | 13,57 | ~1 000 |

Cả 9 mức đều **trên min 0,14**, không bị làm tròn lên (min chỉ siết khi InpDanhNghia < ~10,3 USD trên cent, hoặc < ~1.031 USD trên demo). EA tính lot cent đúng.

Demo ~**11.283 USD**, muốn nhất quán m=2 với sổ (k=2, InpDanhNghia = vốn × 2): **InpDanhNghia=22566** → khoảng **3,06 lot** US500m (giá 7.367), danh nghĩa ~22.543 USD (~2 lần vốn tài khoản). **Không khuyến nghị mức này** cho ứng viên chưa chứng minh (VPS đã tính DD xấu 1% của sổ m=2 khoảng 71%).

Mức gợi ý nếu Anh cho chạy demo:

| Mục đích | InpDanhNghia | Lot US500m (giá 7.367) |
|---|---|---|
| Quan sát lot nhỏ | **5642** | ~0,76 |
| m=1 (k=1, vốn × 1) | 11283 | ~1,53 |
| m=2 nhất quán sổ (không khuyến nghị lúc này) | 22566 | ~3,06 |

## 6. Chốt

Ứng viên vẫn dương sau đúng chi phí Exness, đúng bước lot, và đúng swap thứ Sáu nhân 3. Thứ Hai vẫn tách khỏi các ngày khác. Chi phí không phải điểm vỡ (trượt 0,5 hay 2 điểm vẫn dương trên cửa sổ tick thật).

**Chưa gộp sổ / chưa real** vì cạnh chưa vượt kiểm định đa thử, lãi phụ thuộc năm 2020, 2019 và 2024 âm, 2022 gần hòa (âm nếu tính spread cũ), và mới 64 lệnh tick thật. Nếu gắn demo: magic 20261230, US500m H1, InpDemoOnly=true, InpDanhNghia=5642, chưa đổi trần 0,40/12. Chờ Anh chốt rồi mới đưa vào kênh cho VPS.
