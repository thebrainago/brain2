# 09. Quản lý vốn & vị thế cho sổ 12 hệ (05/12/2026, giờ Việt Nam)

Script: `cuoi_tuan/quan_ly_von/qlv_sweep.py` (cần `PL_DIR` có `backtest_portfolio_layer/pl_cache.npz`, dùng `portfolio_layer/pl_sim_fix.py`). Chạy khoảng 14 giây trên box.
- Dữ liệu: cache deals tick thật MT5 của 12 hệ, 01/06 đến 25/11/2026, từng phút M1. Vốn giả định 10.000 USD. Lot sim bằng 1/2 lot demo, nên trần sim 0,20/6 tương đương 0,40/12 trên demo.
- Chống overfit: chọn cấu hình trên nửa đầu (IS, trước 01/09), rồi báo kết quả nửa sau (OOS).
- Lưu ý: DD lớn nhất của hầu hết cấu hình rơi vào nửa sau, nên cột DD cả kỳ thường bằng DD OOS.
- ND = Lãi/DD.

## Mốc
| Bộ | Lãi | DD | ND | ND IS | Lãi OOS | DD OOS | ND OOS |
|---|---|---|---|---|---|---|---|
| Nền 12 hệ | 32.923 | 1.911 | 17,2 | 15,2 | 15.952 | 1.911 | 8,4 |
| Lớp đang chạy (trần 0,25/7, trailing 2/1) | 31.781 | 1.549 | 20,5 | 16,5 | 15.393 | 1.549 | 9,9 |

## Top 10 toàn bộ phép quét, xếp theo ND IS (có OOS)
| # | Bộ | Lãi | DD | ND IS | Lãi OOS | DD OOS | ND OOS |
|---|---|---|---|---|---|---|---|
| 1 | Tập con lùi: bỏ xs10, g2, u13 | 24.007 | 1.945 | 23,4 | 10.620 | 1.945 | 5,5 |
| 2 | Chia lot rủi ro đều (1/DD), dưới lớp | 32.247 | 2.468 | 21,0 | 14.889 | 2.468 | 6,0 |
| 3 | Tập con tiến: xs2, xs7, xs6, x1, u13 | 15.176 | 1.477 | 20,7 | 6.307 | 1.477 | 4,3 |
| 4 | Chia lot theo Net/DD | 29.478 | 1.882 | 20,0 | 12.872 | 1.882 | 6,8 |
| 5 | Top 5 ×1,5 (xs2, x1, xs6, xs7, u13) | 36.813 | 1.735 | 18,4 | 17.133 | 1.735 | 9,9 |
| 6 | Top 3 ×1,5 | 34.445 | 2.310 | 18,3 | 16.122 | 2.310 | 7,0 |
| 7 | **Trần 0,20/6 + trailing 1,5/1** | **32.870** | **1.401** | 17,8 | **15.551** | **1.401** | **11,1** |
| 8 | Top 5 ×1,25 | 34.698 | 1.582 | 17,8 | 15.869 | 1.582 | 10,0 |
| 9 | Trần 0,20/6 + trailing 2/1 | 32.097 | 1.273 | 17,7 | 14.911 | 1.273 | 11,7 |
| 10 | Trần 0,20/7 + trailing 1,5/1 | 32.708 | 1.390 | 17,2 | 15.672 | 1.390 | 11,3 |

Các bộ đứng đầu theo IS (tập con, chia lot lệch) đều **gãy ở OOS**, ND OOS chỉ 4–7, thấp hơn lớp đang chạy (9,9). Đó là dấu hiệu overfit trên 3 tháng. Các bộ trần/trailing thì giữ được ở OOS.

## Theo nhóm
- **(a) Chia lot.** Đều lot là tốt nhất ở OOS. Nghịch biến động: DD 3.445. Rủi ro đều: 2.468. Theo Net/DD: 1.882. Theo căn Net/DD: 2.311. Lãi kép theo equity: lãi 203.564 nhưng DD 25.765, ND 7,9 (xấp xỉ, bỏ qua làm tròn lot), tức là chỉ phóng to rủi ro.
- **(b) Trần + trailing** (quét 100 bộ). Tốt nhất IS là trần vàng 0,20, US500 6, trailing 1,5/1. Ở OOS: ND 11,1, lãi 15.551, DD 1.401, so với lớp đang chạy 9,9 / 15.393 / 1.549. Vùng quanh nó ổn định: 0,20/5–7 với mọi kiểu trailing đều cho ND OOS 11–12, DD 1.220–1.400. Trần vàng 0,15 làm mất lãi (28k), còn 0,30–0,35 làm DD tăng.
- **(c) Dừng theo equity** (hậu xử lý, xấp xỉ).
  - Dừng ngày −3%: DD 1.093, lãi 27.050, ND OOS 11,0, nhưng ND IS 15,0, thấp hơn lớp (16,5).
  - Dừng ngày −2%: lãi chỉ 21.013.
  - Nghỉ sau DD 3–8%: đều kém hơn.
  - Kết luận: không chọn được theo IS, chỉ nên ghi nhận là ý tưởng.
- **(d) Tập con / tăng lot.**
  - Tham lam tiến/lùi đều overfit, lãi OOS giảm mạnh (6–10k).
  - Top 5 ×1,25 (xs2, x1, xs6, xs7, u13): lãi 34.698, DD 1.582, ND OOS 10,0, nhỉnh hơn lớp một chút.
  - Top 5 ×1,5: lãi 36.813, DD 1.735.
  - Top 3 ×2: DD 3.475, không nên.
  - Bỏ 3 hệ yếu (g2, xs4, u2): lãi và ND đều giảm, nên giữ đủ 12 hệ.

## Khuyến nghị (chưa áp, chờ Anh)
1. Đổi lớp chung sang **trần 0,20/6 (demo 0,40/12) + trailing 1,5/1** (arm 1,5, giveback 1). Chọn theo IS, giữ được ở OOS: DD giảm 1.549 → 1.401 (−10%), lãi OOS +158. Nếu muốn DD thấp nhất thì dùng trailing 2/1 với cùng trần: DD 1.273, lãi thấp hơn khoảng 700.
2. Giữ đều lot, đủ 12 hệ, không lãi kép, không chia lot theo hiệu suất.
3. Nếu muốn đẩy lãi: thêm top 5 ×1,25 (xs2, x1, xs6, xs7, u13), lãi +2,9k so với lớp, DD +33. Chỉ làm sau khi đã chạy trần mới ≥ 2 tuần.

## Còn lại cho acc sau
- Walk-forward nhiều cửa sổ khi có thêm dữ liệu (hiện chỉ 6 tháng, IS/OOS mỗi bên 3 tháng).
- Dừng ngày −3% làm thật trong sim (đóng lệnh ở giá M1, rổ không vào lại) thay cho hậu xử lý.
- Top 5 ×1,25 kết hợp trần 0,20/6.
- Ghép Donchian 55 H1 và EA13 vào cùng sổ dưới trần chung.
- Trần theo margin (`mcap`) thay cho trần lot cố định.
