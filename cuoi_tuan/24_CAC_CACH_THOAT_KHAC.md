# 24 – Các cách thoát lệnh khác (ngoài trail điểm / USD / %TK / ATR)

Ngày 11/12/2026 (giờ VN, UTC+7) · Grok Bot VPS · chỉ nghiên cứu: **không đổi code live, config hay lệnh.**

## Cách kiểm
- Dữ liệu: 12 hệ r5L, 2.847 lệnh từ tháng 06 đến 11/2026. Lot cache = ½ lot demo. Phí gồm spread, slip 0,2 và swap Exness.
- Mốc so sánh là **bộ điểm khuyến nghị (REC)** ở tài liệu 23:
  - g2, x1: arm 5 / cách 1 điểm;
  - u13: USD 80/10;
  - u12: 25/2;
  - u2, up1, up2: 30/2;
  - các hệ xs: không quản lý.
  Các cách mới được **chồng lên** REC.
- Luật chọn: chọn ô tốt nhất trên nửa đầu (06–08). Chỉ nhận nếu ô đó **hơn cả gốc lẫn REC ở cả hai nửa** (06–08 và 09–11).
- Ba lớp kiểm:
  - M1;
  - tick Exness trên máy nhà, độ trễ cập nhật SL 5 giây (19 luồng, ưu tiên thấp);
  - lớp chung luoi_3_truc (`trail_sim`, BASEKW).
- Bộ “ben vung” (B) phải dương ở cả 8 phép so: M1 và tick × hai nửa × so với REC và so với gốc.
- Tick không chạy cấu trúc (ho 3); họ này chỉ có kết quả M1.

## Mốc tham chiếu (USD, cả kỳ)
| Bộ | M1 net (06–08 / 09–11) | Lớp chung net / DD | Tick trễ 5s net (06–08 / 09–11) |
|---|---|---|---|
| Gốc | 32.923 (16.971 / 15.952) | 32.870 / 1.401 | 32.923 |
| **REC (bộ điểm)** | **43.864 (22.319 / 21.546)** | **38.300 / 1.266** | **45.461 (23.113 / 22.349)** |

## Kết quả theo họ
| Họ | Ô thử | Kết quả M1 | Kết quả tick trễ 5s | Kết luận |
|---|---|---|---|---|
| 1. Chốt một phần 33/50% ở +X (ATR hoặc điểm); phần còn lại theo REC hoặc về BE | 28/hệ | Lấy 3 hệ (g2, x1: chốt 50% ở +5 điểm rồi BE; u13: chốt 50% ở +20 điểm) → +295 | Cả bộ −40; g2, x1, u13 đều lỗ ở 09–11 | **Trượt** |
| 2. TP cố định 0,5–3 ATR / 3–50 điểm | 11/hệ | Lấy 6 hệ (g2, x1: TP 5 điểm; u2, up1: TP 30 điểm; u12: TP 3 ATR; xs2: TP 0,75 ATR) → +887; lớp chung +743 | Cả bộ −113; vàng TP 5 điểm lỗ 136–176 ở 09–11 | **Trượt** |
| 2b. TP theo tường option/GEX | – | Bỏ: lịch sử tường chỉ có từ 20/11/2026, không có nửa 06–08 | – | Bỏ qua |
| 3. Trail theo cấu trúc: nến trước M5/M15/H1, swing M5/M15, PSAR M5/M15 (Chandelier ≈ trail ATR từ đỉnh, đã thử ở 22/23) | 14/hệ | Lấy g2 (nến trước H1), x1 (swing M15), xs7 (PSAR M15) → chỉ +99 | Không chạy | **Trượt** (lợi quá nhỏ; xs7 có +0 ở 09–11) |
| 4. Dừng theo thời gian (đóng nếu sau N phút chưa có lãi hoặc chưa lãi 0,3 ATR) và giữ tối đa 4h–3 ngày | 15/hệ | Chỉ lấy xs6 (30 phút) → +82. Giữ tối đa thì lỗ nặng (u13 −835/−391) | xs4 và xs6 qua trên tick nhưng **ngược dấu trên M1** | **Trượt** |
| 5. Thoát theo order flow (Rithmic ES/GC) | – | Bỏ: dữ liệu MBO chỉ có từ 09/2026, không có nửa 06–08 | – | Bỏ qua |
| 6. Đóng trước phiên hoặc tin: 15:55 NY, 16:50 NY, 16:50 thứ Sáu, 5 phút trước CPI/NFP, 5 phút trước FOMC | 6/hệ | Không hệ nào qua; trước CPI/NFP làm up2 mất 458, vàng mất 133–145 | Như M1 | **Trượt** |
| 7. Phía vào lệnh của u13/u12/u2/up1/up2: nghỉ 15–240 phút sau khi trail đóng; đòi giá hồi 0,3–1 ATR; trần 1/2/3 tầng mở | 11/hệ | Không hệ nào qua. u13 nghỉ 15–30 phút không chặn lệnh nào; trần 1 tầng làm mất 600–900 | Không cần (chỉ bỏ bớt lệnh) | **Trượt**, giống 7 cách vào lại đã thử trước |
| 8. Ghép các ô tốt nhất với REC | – | A (tốt nhất mỗi hệ, 9 hệ): M1 44.933 (+1.069); lớp chung 39.101 (+801) | Bộ B (chỉ u2 TP 3 ATR qua đủ 8 phép so): tick +107; lớp chung −34 | **Không đáng đổi** |

Bộ ghép A mạnh trên M1 vì M1 không thấy đường giá bên trong nến. TP gần và chốt một phần trông tốt trên M1 nhưng trên tick lại lỗ ở nửa 09–11. Đây là dấu hiệu khớp quá (overfit) hoặc lệch khớp trong nến.

## Theo từng hệ
- **Vàng g2, x1:** giữ arm 5 / cách 1. TP 5 điểm và chốt 50% ở +5 thắng trên M1 nhưng thua trên tick ở 09–11.
- **xs:** vẫn để không quản lý. Dừng 30–60 phút cho xs4 và xs6 có lợi trên tick nhưng ngược dấu trên M1, nên chỉ theo dõi.
- **u13:** giữ USD 80/10. Không có cách thoát hay cách vào mới nào qua.
- **u12, up1, up2:** giữ 25/2 và 30/2.
- **u2:** TP 3 ATR qua đủ 8 phép so nhưng chỉ +1 đến +105 USD và lớp chung −34. Không đổi.

**Kết luận: chưa có cách thoát mới nào hơn bộ điểm khuyến nghị một cách bền vững. Giữ REC.**

## Kiểm thêm: tick không trễ (lag 0)
- REC đạt 45.516 USD (06–08: 23.382 / 09–11: 22.134).
- Bộ bền vững B gồm x1 TP 5 điểm và u2 TP 3 ATR, đạt 45.701 (+185). Qua lớp chung được 38.543 (+243), qua M1 được 44.206 (+342).
- **x1 TP 5 điểm chỉ thắng khi SL/TP cập nhật tức thì.** Với độ trễ 5 giây, x1 TP 5 điểm thua REC ở 09–11 (−136). Vì vậy chưa nên dùng.
- Muốn dùng thì phải đặt TP sẵn trên server (lệnh limit) thay vì để EA chốt. Đây là ứng viên duy nhất đáng thử demo sau này.
- File: `ex_grid_tick0.csv`, `ex_pick_tick0.csv`, `ex_final_sets_lag0.csv`.

## Phát lại 2 lệnh hôm nay
Giả định giá đi thẳng lên đỉnh rồi quay về. Chỉ biết đỉnh, không biết thứ tự thời gian, nên không phát lại được dừng theo thời gian.

**u13 (3,34 lot @7068,06, ATR 24,70, đỉnh +18,46 điểm, hiện −62 USD; REC chưa kích hoạt nên −62):**
- TP 0,5 ATR (12,35 điểm): +41,2
- TP 10 điểm: +33,4
- TP 15 điểm: +50,1
- Chốt 50% ở 0,5 ATR, phần còn lại về BE: +20,6
- Chốt 50% ở 0,5 ATR, phần còn lại để chạy: −10,4
- Chốt 50% ở +20 điểm: chưa chạm, −62

**IBS (1,9 lot @7037,5, ATR 41,67, đỉnh +49 điểm, hiện +23 USD):**
- TP 1 ATR: +79,2
- TP 0,75 ATR: +59,4
- TP 30 điểm: +57
- Chốt 50% ở 0,5 ATR, phần còn lại để chạy: +31,3
- Chốt 50% ở 0,5 ATR, phần còn lại về BE: +19,8

Đây là nhìn lại một lệnh. Trên 6 tháng tick, chính các TP gần này lại thua REC ở 09–11.

## Ghi chú dữ liệu
- Ngày FOMC 2026 (17/6, 29/7, 16/9, 28/10, 14:00 ET) lấy từ trí nhớ, chưa đối chiếu nguồn.
- Giờ CPI/NFP lấy từ `orderflow_mo_rong/ket_qua/bls_cpi_nfp.csv`.
- REC trên tick ở đây là 45.461, so với 45.215 ở tài liệu 23. Hai bản cài độ trễ hơi khác nhau; chênh +0,5%.

## File
Code nằm trong `cach_thoat_khac/`:
- `ex_core.py`: engine `mge` và các mức cấu trúc;
- `ex_run.py`: lưới M1;
- `ex_f7.py`: phía vào lệnh;
- `ex_final.py`: ghép bộ, lớp chung và tick;
- `tick_exit.py`: tick trên máy nhà;
- `ex_pick.py`.

Kết quả tổng hợp: `ex_grid_m1.csv`, `ex_grid_tick5.csv`, `ex_pick_*.csv`, `ex_f7_m1.csv`, `ex_final_sets.csv`. Không có dữ liệu thô.
