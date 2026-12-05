# Lớp quản lý chung 12 hệ: kiểm tra bản đang chạy so với mô phỏng (05/12/2026, giờ Việt Nam)

## Phát hiện: lớp chung đã chạy trên demo từ 02/12/2026
Không cần viết EA `PL_Guard.mq5` mới. Lớp chung (trần lot + trailing ATR chung) đã triển khai trên VPS demo từ 02/12/2026 (commit 948c5138, nhánh `grok/portfolio-layer`), gồm 3 phần:
- `he_2911/he_layer.py`, chạy trong tiến trình `he_run.py`, không thêm process:
  - `cap_block`: không ghi tín hiệu rổ MỚI khi tổng lot magic 2026112901..99 trên symbol, cộng lệnh vừa ghi chưa kịp mở, cộng lot mới vượt trần.
  - `tick`: khoảng 5 giây một lần, tính lãi thả nổi theo symbol (profit + swap). X = ATR(H1,14) × tổng lot × contract. Khi đỉnh ≥ 2X và lãi tụt khỏi đỉnh ≥ 1X thì đóng hết lệnh 20261129xx của symbol đó.
  - Trước khi đóng lệnh luôn kiểm login demo và trade_mode = DEMO.
- `BRAIN_XuLiLenh_r5L.mq5` (ex5 biên dịch 02/12): `DuocTran()` chặn tầng nhồi và rổ mới khi tổng lot magic 2026112901..99 trên symbol vượt `InpTranLotVang` 0,50 / `InpTranLotSpx` 14.
- `he_config.json` → `layer`: on, cap_XAU 0,50, cap_US500 14, arm 2, giveback 1.
  - Trần 0,50/14 đúng bằng 2 × (0,25/7) của mô phỏng, vì lot demo hiện tại gấp 2 lot dùng trong `pl_prep.DEMO_LOT` (ví dụ g2 0,06 so với 0,03, u2 2,10 so với 1,05).
- EA13 (magic 20261214) nằm ngoài dải magic nên không bị tính. Tài khoản real không bị đụng, vì lớp chỉ chạy trên terminal demo và có kiểm demo.
- Bằng chứng lớp đang chạy: `he_run.log` có dòng "LAYER XAU/US500 ..." mỗi 5 phút, và "BO RO u2 BAN ...: tran_lot 13.36+0.00+2.10>14.00" (05/12 02:39). Nếu gắn thêm một EA giám sát thứ hai thì trailing sẽ chạy hai lần và đóng chồng lệnh, nên không gắn.

## Kiểm logic so với pl_sim
`pl_live_check.py` chạy lại đúng hàm `cap_decide`/`trail_decide` của `he_layer.py` trên cache deals 12 hệ (01/06–25/11/2026, từng phút M1). Cần `PL_DIR` trỏ tới bản checkout nhánh `grok/portfolio-layer` và có `pl_cache.npz`.

| Bộ | Lãi | DD equity | PF | Số lệnh |
|---|---|---|---|---|
| pl_sim (số đã báo) | 31.996 | 1.390 | 2,19 | 2.522 |
| Logic he_layer | 31.781 | 1.549 | 2,17 | 2.530 |

- Phần trần lot khớp tuyệt đối với pl_sim: 31.071 / 1.549 / 2.473 lệnh ở cả hai bên.
- Phần trailing lệch, do **lỗi trong pl_sim**: đỉnh lãi `peakF` chỉ được xóa khi bước 4 có chạy (`no > 0`). Khi sách hết lệnh, đỉnh cũ vẫn giữ lại, nên rổ sau bị đóng ngay phút đầu (ví dụ 24/06/2026 15:02, US500 đóng ở +3,1). `he_layer` xóa đỉnh khi symbol hết lệnh, tức là bản chạy thật đúng.
- `pl_sim_fix.py` là pl_sim đã sửa lỗi này (thêm xóa đỉnh khi `no == 0`). Chạy lại bằng `pl_fix_run.py`, kết quả:

| Bộ (đã sửa) | Lãi | DD | PF | Lãi OOS | DD OOS |
|---|---|---|---|---|---|
| Nền 12 hệ | 32.923 | 1.911 | 2,01 | 15.952 | 1.911 |
| u2 ×0,5 | 32.061 | 1.671 | 2,02 | 15.445 | 1.671 |
| Chỉ trần 0,25/7 | 31.071 | 1.549 | 2,15 | 15.532 | 1.549 |
| Chỉ trailing 2/1 | 33.868 | 1.911 | 2,07 | 16.453 | 1.911 |
| **Lớp chung (trần + trailing 2/1)** | **31.781** | **1.549** | 2,17 | 15.393 | 1.549 |
| Lớp chung + u2 ×0,5 | 31.095 | 1.575 | 2,15 | 15.069 | 1.575 |
| Lớp, trailing 1,5/1 | 31.956 | 1.390 | 2,19 | 15.607 | 1.390 |
| Lớp, trần 0,20/6 | 32.097 | 1.273 | 2,28 | 14.911 | 1.273 |

Kết luận:
- Lớp chung thật giảm DD khoảng 19% (1.911 → 1.549), không phải 27% như số cũ.
- Phần giảm DD gần như đến hết từ trần lot. Trailing 2/1 không giảm DD mà chỉ thêm lãi.
- Gộp thêm u2 ×0,5 lại kém hơn (lãi −686, DD +26). Vì vậy đã trả u2 về 2,10.
- Trailing 1,5/1 hoặc trần 0,20/6 cho DD thấp hơn, nhưng đó là điểm tối ưu đơn lẻ trên 6 tháng dữ liệu. Chưa đổi cấu hình chạy thật, chờ Anh quyết.

Khác biệt nhỏ còn lại giữa bản chạy thật và mô phỏng:
- F thật có cộng swap, kiểm mỗi 5 giây; mô phỏng dùng giá đóng nến M1, không cộng swap.
- Khi tầng nhồi bị chặn, EA thử lại ở tick sau; mô phỏng bỏ hẳn tầng đó.
- Sau khi lớp đóng rổ, EA có thể mở rổ mới ở tín hiệu sau; deals mô phỏng không có rổ này.
