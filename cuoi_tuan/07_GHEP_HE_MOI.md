# Ghép hai hệ mới vào sổ 12 hệ (05/12/2026, giờ Việt Nam)

Mục tiêu: xem V19 Donchian55 vàng và IBS R6 SP500 có cải thiện sổ 12 hệ không. Chỉ test và mô phỏng, **không triển khai gì**.

## Cách làm
- Test MT5 trên `E:\mt5_tester\p4` (một test một lúc, chờ worker EA13 xong). Model 4 tick thật, vốn 10.000 USD. Script máy nhà: `D:\cuoi_tuan\ghep\` (`v19_queue.ps1`, `ibs_queue.ps1`, `ibs_run.ps1`, `parse_deals.py`).
- Mã trong repo: `qll/V19_Risk.mq5` (V17_19_Breakout + `InpD1Ema` lọc D1 EMA + `InpRiskPct`, `InpMaxLot`), `ea_ibs_r6/BRAIN_IBS_R6b.mq5` (thêm `InpExitMode` 1 = thoát khi đóng cửa > đóng cửa hôm trước), `ghep_he_moi/` (`ghep_lib.py`, `ghep_v19.py`, `ghep_ibs.py`, `parse_deals.py`, hai file kết quả csv).
- Ghép: deals test (giờ Athens → UTC) thành vị thế, đưa vào `pl_sim_fix.py` cùng cache 12 hệ (01/06–25/11/2026, lớp chung trần 0,25/7, trailing 2/1). Nền lặp lại đúng: **31.781 / DD 1.549 / PF 2,17**.
- Lot theo rủi ro quy về vốn tham chiếu 10.000 USD cố định (không lãi kép) khi ghép. Ba kiểu ghép: (1) trong lớp chung (V19 chịu trần vàng 0,25), (2) ngoài lớp chung, magic riêng, cộng equity độc lập (giống EA13, đúng cách sẽ chạy thật), (3) chạy riêng.
- Lưu ý: cửa sổ ghép chỉ 6 tháng (06–11/2026); V19 trong cửa sổ này yếu hơn trung bình 15 tháng.

## 1. V19 Donchian55 H1 (GOLD.i#, 01/09/2025–25/11/2026, tick thật, SL 1,5 / TP 3 ATR)
Test riêng 15 tháng (vốn 10.000, lãi kép khi theo rủi ro):

| Biến thể | Lãi | PF | Lệnh | DD equity |
|---|---|---|---|---|
| Lot cố định 0,05 (đối chứng, khớp +7.198) | 7.198 | 1,32 | 234 | 4.653 (27,5%) |
| Rủi ro 0,5% | 3.363 | 1,39 | 234 | 990 (7,8%) |
| Rủi ro 1% | 7.782 | 1,37 | 234 | 2.381 (12,9%) |
| 0,05 + D1 EMA200 | 4.550 | 1,35 | 154 | 3.041 (18,6%) |
| 0,5% + D1 EMA200 | 2.630 | 1,50 | 154 | 756 (5,9%) |
| 1% + D1 EMA200 | 6.026 | 1,48 | 154 | 1.842 (11,3%) |

Lọc D1 EMA200 bỏ khoảng 1/3 số lệnh, PF tăng 1,32–1,37 lên 1,35–1,50, nhưng lãi giảm; lãi/DD gần như không đổi (rủi ro 1%: 3,27 cả hai).

Ghép vào sổ 12 hệ (cửa sổ 06–11/2026), so với nền 31.781 / DD 1.549 / PF 2,17:

| V19 | Lệnh | Ngoài lớp chung: lãi / DD / PF | Trong lớp chung: lãi / DD / PF | Lãi OOS (09–11) ngoài lớp |
|---|---|---|---|---|
| 0,05 cố định | 98 | 34.330 / 1.426 / 1,97 | 32.680 / 1.426 / 1,97 | 15.552 |
| 0,05 + D1 | 60 | 32.717 / 1.390 / 2,01 | 32.184 / 1.390 / 2,03 | 15.933 |
| 0,5% | 98 | 32.565 / 1.390 / 2,08 | 31.788 / 1.390 / 2,09 | 15.430 |
| 0,5% + D1 | 60 | 32.217 / 1.390 / 2,11 | 31.922 / 1.390 / 2,13 | 15.686 |
| 1% | 98 | 33.353 / 1.390 / 2,01 | 32.331 / 1.390 / 2,03 | 15.479 |
| 1% + D1 | 60 | 32.672 / 1.390 / 2,06 | 32.440 / 1.390 / 2,09 | 15.988 |

(OOS nền: 15.393.) Tương quan lãi ngày V19 với sổ: 0,01–0,02 (gần như độc lập).

**Kết luận V19:** cải thiện nhẹ nhưng có thật: lãi sổ +2,8% đến +8% (ngoài lớp chung), DD sổ giảm 8–10% (1.549 → 1.390–1.426), lãi/DD sổ từ 20,5 lên 23,5–24,1. PF sổ giảm nhẹ (2,17 → 1,97–2,11) vì PF V19 thấp hơn các hệ khác. Đặt trong lớp chung thì trần vàng 0,25 chặn bớt lệnh V19, lãi thêm ít hơn. Hạn chế: chỉ 6 tháng, V19 trong cửa sổ này chỉ +0,8k đến +2,5k; DD giảm chỉ vì một đoạn V19 lãi đúng lúc sổ sụt, chưa chắc lặp lại.
**Đề xuất cỡ lot:** rủi ro 1% có lọc D1 EMA200 (PF 1,48, DD riêng 11,3%, lãi sổ +891, DD sổ 1.390). Chạy ngoài lớp chung, magic riêng (ví dụ 20261219), chỉ trên demo, lot tối đa tạm 0,10 như EA13. Chưa triển khai, chờ Anh.

## 2. IBS R6 SP500 (US500Cash# D1, 2016–10/2026, Model 4, 10.000 USD danh nghĩa mỗi lệnh)
Nền khớp báo cáo cũ (+4.377,5, PF 1,27, DD 38%). Thoát: "đỉnh" = đóng cửa > đỉnh hôm trước (gốc); "tăng" = đóng cửa > đóng cửa hôm trước (nến tăng đầu tiên). Giữ tối đa N ngày.

| Biến thể | Lệnh | Lãi | Trước swap | Swap (tỉ lệ) | PF | DD equity | CAGR | Sharpe | Giữ TB |
|---|---|---|---|---|---|---|---|---|---|
| Gốc: đỉnh, 10 ngày | 271 | 4.378 | 9.652 | −5.274 (55%) | 1,27 | 3.880 (38,0%) | 3,6% | 1,15 | 5,6 ngày |
| đỉnh, 5 ngày | 293 | 4.484 | 9.261 | −4.776 (52%) | 1,27 | 3.338 (32,7%) | 3,7% | 1,48 | 4,6 |
| đỉnh, 3 ngày | 321 | 1.603 | 5.613 | −4.011 (71%) | 1,08 | 4.368 (42,8%) | 1,5% | 0,58 | 3,6 |
| đỉnh, 2 ngày | 349 | 5.179 | 8.516 | −3.338 (39%) | 1,28 | 2.265 (16,6%) | 4,1% | 2,56 | 2,7 |
| đỉnh, 1 ngày | 393 | 5.118 | 6.996 | −1.878 (27%) | 1,34 | 1.521 (15,0%) | 4,1% | 3,59 | 1,4 |
| tăng, 10 ngày | 354 | 6.595 | 9.548 | −2.953 (31%) | 1,46 | 2.530 (24,7%) | 5,1% | 3,20 | 2,4 |
| **tăng, 5 ngày** | 356 | **6.970** | 9.888 | −2.918 (30%) | **1,47** | 2.157 (21,0%) | **5,3%** | 3,48 | 2,4 |
| tăng, 3 ngày | 361 | 6.864 | 9.691 | −2.827 (29%) | 1,46 | 1.711 (16,7%) | 5,2% | 3,70 | 2,2 |

Kết quả không đơn điệu theo số ngày giữ (3 ngày kiểu "đỉnh" xấu bất thường, 2 ngày và 1 ngày tốt): coi 1–2 ngày kiểu "đỉnh" là tốt nhưng chưa chắc ổn định. Ổn định hơn là thoát "nến tăng đầu tiên": ba mức 10/5/3 ngày đều PF 1,46–1,47, lãi +51% đến +59% so với gốc, swap giảm từ 55% xuống ~30%. **Rõ ràng tốt hơn gốc: thoát "tăng" (khuyến nghị 5 ngày, hoặc 3 ngày nếu cần DD thấp 16,7%).** CAGR vẫn chỉ 5,3% vì vốn danh nghĩa 1 lần/lệnh, chưa dùng đòn bẩy; mẫu 271–361 lệnh trên một mã, chưa walk-forward.

Ghép vào sổ 12 hệ (06–11/2026, chỉ 9–17 lệnh trong cửa sổ): IBS cộng thêm −488 đến +357 vào lãi (u3 +357, u5/u10 +304, gốc −164), DD sổ không đổi 1.549. Tức **không ảnh hưởng đáng kể tới sổ**; giá trị của IBS nằm ở đa dạng hoá SP500 dài hạn, không phải ở 6 tháng này.

## Việc còn lại (cho acc sau)
1. Thử "tăng" + lọc MA200 (`InpDungMA200=true`) và `InpIbsMax` 0,15/0,25, giữ 5 ngày; walk-forward theo năm cho cả hai biến thể "tăng" và "đỉnh 1–2 ngày". Script mẫu: sửa `D:\cuoi_tuan\ghep\ibs_queue.ps1`, chạy `ibs_run.ps1` (ghi nhận: hàng đợi `ibs_queue2.ps1` chưa chạy, đã dừng).
2. Nếu Anh duyệt: đưa `BRAIN_IBS_R6b` (InpExitMode=1, InpMaxHold=5) lên demo (chỉ US500, lot = 10.000/giá), V19_Risk (InpRiskPct=1, InpD1Ema=200, magic 20261219) lên demo `XAUUSDm`, ngoài lớp chung.
3. Ghép V19 trên 15 tháng cần deals sổ 12 hệ dài hơn 6 tháng (hiện chỉ có 01/06–25/11/2026).
4. Tái tạo: `PL_DIR=<checkout grok/portfolio-layer> PL_CACHE=<pl_cache.npz> python ghep_he_moi/ghep_v19.py <thư_mục_deals>` (file `v19*_deals.csv`), `ghep_ibs.py` (file `ibs_*_deals.csv`); deals tạo bằng `parse_deals.py r_<tên>.htm out.csv`. Deals và cache không commit.
