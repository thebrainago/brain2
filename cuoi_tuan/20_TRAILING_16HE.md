# 20 — Trailing và quản lý lệnh cho 16 hệ (11/12/2026, giờ Việt Nam UTC+7)

**Chỉ nghiên cứu. Không đổi he_run, EA, cấu hình hay lệnh nào trên demo/real.** Anh là người chốt.

Mã: `cuoi_tuan/trailing_16he/` (`mg.py` tính lối thoát từng lệnh, `run.py` đưa vào `trail_sim` lớp chung, `grid.py` lưới từng hệ, `port.py` cả sổ + walk-forward, `diag.py` chẩn đoán tuần). Kết quả: `luoi_tung_he.csv` (77 cấu hình × 12 hệ), `portfolio.csv`, `wf_pick.json`.

## 1. Chẩn đoán tuần 07–11/12 (demo, đọc chỉ-đọc từ terminal)
- 55 lệnh mở trong tuần. 52 đã đóng: **+405 USD**. Lệnh còn mở mở trong tuần: −900. Equity demo lúc 14:40 thấp hơn balance khoảng 3.120 USD.
- **Lỗ chính không phải do “lãi đẹp rồi trả lại”**, mà do **rổ u13 kẹt**: 3 lệnh BUY US500 (mở 04/12 21:33, 04/12 22:07, 10/12 21:48) thả nổi ≈ −2.950. Hai lệnh đầu mở trước khi bật trailing từng lệnh (09/12); lệnh thứ ba đi lãi tối đa 0,74 ATR (≈ 85 USD) — chưa tới mốc kích hoạt 1,0 ATR nên trailing không chạy. Trailing rổ 1,5/1 không kích hoạt vì rổ chưa bao giờ lãi đủ 1,5 ATR.
- **Lệnh SELL vàng hôm nay = V19** (magic 20261219): SELL 0,06 @3666,32 lúc 07:00; giá xuống thấp nhất 3641,48 lúc 11:07 (lãi tối đa 24,8 điểm ≈ 0,96 ATR H1 ≈ +149 USD ≈ 0,66R). 14:40 giá 3687,85 → −129. SL 3703,92 / TP 3591,30 (2R). **V19 nằm ngoài cả lớp chung lẫn trailing từng lệnh**, không có BE/trailing nên lãi trả lại hết.
- 7 lệnh đã đóng từng lãi ≥ 30 USD rồi lỗ: đều là scalp vàng xs10/xs2/xs4/xs6, lãi tối đa chỉ 0,11–0,55 ATR (tổng đỉnh 726, kết quả −1.110), đóng bởi SL/giữ tối đa của EA. Mọi lệnh đã lãi ≥ 1 ATR trong tuần đều đóng có lãi (5 lệnh, +305).

## 2. Cách test
- Dữ liệu: 2.847 vị thế thật của 12 hệ r5L (deals MT5 Model 4, tick thật), giá M1 01/06–25/11/2026 (`pl_cache.npz`). Đây là chuỗi dài nhất có vị thế cấp lệnh; không có tick/M1 dài hơn cho các hệ này mà không chạy lại Strategy Tester.
- Mỗi lệnh được quản lý bằng high/low M1, trượt 0,2 điểm mỗi lần thoát do trailing, swap Exness cho lệnh mua (−46,92 vàng / −1,578 US500 mỗi lot mỗi đêm). Lối thoát mới đưa vào mô phỏng lớp chung đang chạy (trần 0,20/6 lot sim, trailing rổ 1,5/1) → số liệu là **của cả sổ 12 hệ**.
- Kiểm tra lại: tái lập round2 09/12 (US5 + x1, kích hoạt 1/0,2) ra 37.556 / DD 1.286 so với 37.590 / 1.286 đã báo.
- Lưới mỗi hệ (77 cấu hình): trailing ATR (kích hoạt 0,3–2 ATR × cách 0,1–1 ATR), về hòa vốn (0,5/1 ATR, khóa 0–0,1 ATR), TP cố định 0,5–3 ATR, giveback (đỉnh ≥ 0,5/1/2 ATR, đóng khi còn < 30/50/70% đỉnh), swing/chandelier (đáy/đỉnh 15/60/240 phút sau khi kích hoạt), thoát theo thời gian 4–48 giờ (có/không điều kiện lãi), BE + trailing, chốt 50% rồi để nguyên hoặc trailing.
- Lọc vững: tốt hơn ở **cả IS (06–08) lẫn OOS (09–11)**, DD sổ không tăng quá 2%, và với trailing thì ≥ 50% ô lân cận cũng qua.

## 3. Kết quả cả sổ (USD, lot sim; demo ≈ ×1,9)
| Bộ | Lãi | DD | PF | Thắng % | IS | OOS |
|---|---|---|---|---|---|---|
| Không trailing từng lệnh | 32.870 | 1.401 | 2,34 | 80,4 | 17.318 | 15.551 |
| **Đang chạy** (1/0,2 cho x1, u13, u12, up1, up2) | 36.540 | 1.286 | 2,59 | 82,8 | 19.129 | 17.411 |
| 1/0,2 cho cả 12 hệ | 37.316 | 1.286 | 2,66 | 83,6 | 19.480 | 17.835 |
| **Đề xuất theo hệ** (bảng 4) | **37.564** | **1.156** | 2,67 | 84,7 | 19.663 | 17.902 |
| Đề xuất + u2 trailing 2/0,2 | 38.322 | 1.156 | 2,72 | 85,1 | 20.059 | 18.263 |
| Đề xuất, x1 dùng TP 0,5 ATR | 37.723 | 1.156 | 2,68 | 84,8 | 19.774 | 17.949 |
| Đề xuất, bỏ trailing rổ 1,5/1 | 36.813 | 1.156 | 2,62 | 84,6 | 18.896 | 17.917 |
| Đề xuất, bỏ trần lot | 40.389 | 1.579 | 2,48 | 83,5 | 20.895 | 19.494 |
| Đề xuất, trượt 0,5 điểm | 37.479 | 1.157 | 2,66 | 84,7 | 19.623 | 17.856 |
| Walk-forward (chọn tốt nhất IS từng hệ) | 37.822 | 1.365 | 2,73 | 85,1 | 20.365 | **17.458** |

Đọc kết quả:
- Trailing từng lệnh đang chạy đã lấy phần lớn lợi ích (+3.670 so với không trailing). Phần tinh chỉnh thêm chỉ **+1.024 lãi, −130 DD** (OOS +491).
- Walk-forward chọn thuần theo IS chỉ hơn bản đang chạy +47 ở OOS → **không nên chạy theo cấu hình “tốt nhất” của từng hệ**; chỉ đổi những chỗ có lý do rõ và lân cận ổn định.
- Trần lot vẫn là thứ giảm DD chính; trailing rổ 1,5/1 thêm ≈ 750 lãi, không đổi DD.

## 4. Đề xuất theo hệ
| Hệ | Nay | Đề xuất | Δ sổ (IS / OOS) | Riêng hệ: lãi, PF, thắng %, giữ % đỉnh (gốc → mới) |
|---|---|---|---|---|
| g2 | không | **trailing 0,3/0,2 ATR** (lân cận 3/3) | +329 (+145 / +185) | 2.396, 7,5, 85%, 60% → 2.726, 13,9, 90%, 75% |
| x1 | 1/0,2 | **0,5/0,1** (3/3) — hoặc TP 0,5 ATR (+1.291) | +1.132 (+518 / +614) so với không; 1/0,2 là +718 | 3.159, 3,8, 82%, 51% → 4.566, 9,5, 91%, 86% |
| u13 | 1/0,2 | **0,7/0,1** (3/3) | +721 (+247 / +475); 1/0,2 là +547 | 3.119, 2,8, 87%, 55% → 4.775, 15,9, 96%, 93% |
| u12 | 1/0,2 | giữ 1/0,2 (4/4) | +621 (+367 / +255) | 2.172 → 3.248, PF 17,7, 97%, 79% |
| up1 | 1/0,2 | giữ 1/0,2 (4/4) | +676 (+540 / +137) | 2.993 → 4.623, PF 15,8, 94%, 74% |
| up2 | 1/0,2 | giữ 1/0,2 | +438 (+227 / +212) | 2.351 → 3.704 (TP 1 ATR tương đương) |
| u2 | không | không đổi; 2/0,2 chỉ theo dõi (1/0,2 thua IS −141; 2/x chỉ lân cận 1–2/3) | +445 | 1.724, giữ đỉnh 24% |
| xs2, xs4, xs6, xs7, xs10 | không | **không quản lý thêm** | mọi trailing/BE/TP đều lỗ, tệ nhất −1.300 đến −2.400 | scalp cần chỗ thở; lệnh lãi 0,1–0,5 ATR rồi lỗ là chi phí bình thường của hệ |
| V19, IBS vàng, DOW | không | chưa test được (mục 5); V19 đề xuất **chạy shadow** BE ở +0,5R | — | — |
| IBS US500 | thoát D1 tăng / 5 ngày | giữ (15 năm, round2: không TP/trailing nào thắng) | — | — |

Không nên dùng: thoát theo thời gian (−1.000 đến −3.500 mỗi hệ rổ), giveback % trên hệ scalp, chốt 50% ở 0,5 ATR cho xs.

## 5. Chưa test được
- **V19, IBS vàng, DOW**: không có vị thế cấp lệnh trên box (chỉ có chuỗi equity / báo cáo tổng), VPS không được chạy Strategy Tester. Lệnh V19 hôm nay: lãi tối đa 0,66R; quy tắc BE ở +0,5R sẽ cứu lệnh này nhưng **chưa kiểm định**. Cần chạy lại V19 trên tester máy nhà (deals) rồi test BE 0,5R / trailing 1R trên dữ liệu 2024–2026.
- Dữ liệu 12 hệ chỉ 6 tháng (06–11/2026). Không có tick ⇒ thứ tự high/low trong cùng một phút M1 là giả định.
- Khi trailing đóng một tầng, mô phỏng vẫn cho các tầng sau của rổ vào theo deals gốc; EA thật có thể mở tầng/rổ khác.

## 6. Nếu Anh duyệt (chưa làm)
Chỉ sửa `trail_pertrade` trong `he_config.json` (he_trail đọc lại mỗi ~20 s), không restart: thêm g2 (cần cho phép kích hoạt/cách riêng theo magic: he_trail hiện chỉ có một cặp arm/back cho mọi magic → cần sửa nhỏ he_trail để đọc tham số theo hệ), x1 0,5/0,1, u13 0,7/0,1. V19 BE: chạy shadow trước.
