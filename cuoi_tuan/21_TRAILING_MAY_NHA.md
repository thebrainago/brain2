# NV-005 — Hệ 17 và quản lý lệnh V19 (tối 11/12/2026, bot VPS chạy thay máy nhà)

## A. Hệ 17 — xong
Xem [`nghien_cuu/he17/KET_QUA_DAI_1990_2026.md`](../nghien_cuu/he17/KET_QUA_DAI_1990_2026.md). Tóm tắt: ^GSPC 1990–2026, 234 lệnh, PF 2,98, DD 16,8%; 40% cuối (từ 2012) 102 lệnh PF 2,38; trước 2024 PF 3,09 → lợi thế có trước 2024, đạt mục 4 NV-003. Điểm yếu: 2016–2023 PF 1,37; trùng IBS nhiều (194/234 lệnh). Lọc IBS bằng RSI: không đề xuất; tăng cỡ 2x khi RSI<25: lãi +21%, DD +25%, p 0,08 → chỉ cân nhắc.

## B1. V19 vàng — lưới quản lý lệnh (đã chạy)
- Lệnh: deals Tester `v19g_fix_deals.csv` (01/09/2025 → 09/10/2026, **205 lệnh** có giá phủ; lệnh sau 09/10 bị bỏ vì hết dữ liệu giá).
- Giá: HistData XAUUSD M5 (BID, giờ server, `du_lieu_fx/hd28/` trên box); khớp giá vào trung vị 0,36 điểm. ATR(H1,14) **đóng băng lúc vào lệnh**. SL chỉ siết, không bao giờ ở mức lỗ, không vào lại. Kiểm SL của nến trước rồi mới cập nhật đỉnh (thận trọng). Không có SL/TP gốc trong deals nên dùng đơn vị ATR thay R; lối thoát gốc giữ nguyên nếu không bị quản lý đóng trước.
- Chia đôi theo số lệnh tại 18/03/2026.

| Cấu hình | Lãi | PF | DD | Nửa 1 lãi / DD | Nửa 2 lãi / DD |
|---|---|---|---|---|---|
| **Gốc** | **6.317** | 1,31 | 3.819 | 3.111 / 3.819 | **3.206** / 1.655 |
| Giveback: đỉnh ≥2 ATR, đóng khi còn <70% | 4.798 | 1,26 | 3.589 | 2.954 / 3.589 | 1.844 / 1.292 |
| BE +1 ATR khóa 0,1 ATR | 4.356 | 1,34 | 2.665 | 3.320 / 2.665 | 1.036 / 1.413 |
| BE +0,75 ATR khóa 0,1 | 3.968 | 1,35 | 2.038 | 2.701 / 2.038 | 1.267 / 1.395 |
| BE +0,5 ATR khóa 0 | 3.499 | 1,40 | 1.394 | 1.370 / 1.394 | 2.129 / 1.188 |
| BE +0,3 ATR khóa 0 | 2.733 | 1,40 | 925 | 494 / 925 | 2.240 / 787 |
| Trail 1,0/0,5 ATR | 2.820 | 1,22 | 2.175 | 2.106 / 2.175 | 714 / 1.357 |
| Trail 0,5/0,1 ATR | 2.252 | 1,27 | 1.220 | 1.541 / 835 | 712 / 1.220 |
| Trail 0,3/0,3 ATR | 3 | 1,00 | 919 | −89 / 836 | 91 / 919 |
| Giveback 0,5 ATR, đóng khi <50% | −2.727 | 0,73 | 3.380 | | |

Bảng đủ 50 cấu hình: [`trailing_may_nha/v19_grid.csv`](trailing_may_nha/v19_grid.csv), mã `trailing_may_nha/v19grid.py`.

**Kết luận V19:** không cấu hình nào thắng gốc về lãi ở cả hai nửa. Về hòa vốn sớm (0,3–0,5 ATR) giảm DD mạnh (3.819 → 925–1.394) nhưng mất 45–57% lãi; tỷ lệ lãi/DD tốt hơn ở nửa 1 nhưng kém hơn ở nửa 2 (BE0,5: 1,79 so với gốc 1,94) → không ổn định. Trailing ATR và giveback đều kém gốc. **Đề xuất: giữ V19 không quản lý thêm** (khớp kết quả cũ: BE +0,3R lỗ 965). Lệnh SELL 11/12 (đỉnh 0,66R rồi chạm SL) là trường hợp BE sẽ cứu, nhưng trên 205 lệnh thì BE làm mất nhiều lệnh chạy dài hơn.

## B1. IBS vàng — lưới quản lý lệnh (đã chạy)
- Lệnh sinh lại từ luật IBS vàng (IBS nến D1 trước < 0,25, Close > SMA50, thoát mở cửa khi Close > Close trước hoặc giữ 3 ngày; spread 0,20; 0,1 lot; **chưa tính swap**) trên D1 dựng từ HistData M5 (giờ server) 03/2024 → 09/2026: **71 lệnh**. Quản lý trên M5, cùng quy tắc như V19 (ATR H1 đóng băng lúc vào, SL không bao giờ ở mức lỗ). Chia đôi tại 07/04/2025.
- Gốc: lãi 16.541, PF 3,79, DD 1.399 (nửa 1: 3.313; nửa 2: 13.227).
- Tốt nhất sau gốc: giveback đỉnh ≥2 ATR còn <70% → 15.578 (DD như gốc); BE +1 ATR → 13.565, DD 1.119; trail 1,5/0,1 → 12.469, DD 1.119.
- **Không cấu hình nào thắng gốc ở cả hai nửa** → giữ lối thoát gốc của IBS vàng (giống IBS US500). Bảng: [`trailing_may_nha/ibsvang_grid.csv`](trailing_may_nha/ibsvang_grid.csv), mã `ibsvang_grid.py`. Lưu ý: chỉ 71 lệnh, 2,5 năm, gần như toàn giai đoạn vàng tăng mạnh.

## B1. DOW US500 — lưới quản lý lệnh (đã chạy)
- Lệnh sinh lại từ luật DOW (mua thứ Hai nến đầu tiên từ 00:05 giờ server, giữ 24 giờ, danh nghĩa 10.000, spread 0,40; **chưa tính swap**) trên HistData SPXUSD M5 01/2024 → 10/2026: **144 lệnh** (nhiều hơn 64 lệnh tick thật của `R_dow_mon24_deals.csv`). Lưu ý: HistData mở phiên thứ Hai lúc 01:00–02:00 server nên giờ vào trễ hơn EA ~1–2 giờ. Quản lý trên M5 như V19 (ATR H1 đóng băng lúc vào, SL không ở mức lỗ). Chia đôi tại 26/05/2025.
- Gốc: lãi 3.707, PF 2,46, thắng 65%, DD 426 (nửa 1: 1.034 / DD 426; nửa 2: 2.673 / DD 140).
- Gần nhất: giveback đỉnh ≥2 ATR còn <70% → 3.182; **BE +1 ATR khóa 0,1 ATR → 3.085, PF 3,01, DD 278** (nửa 1: 922 / 278; nửa 2: 2.163 / 85); trail 2,0/0,1 → 3.036.
- **Không cấu hình nào thắng gốc ở cả hai nửa** → giữ DOW gốc. Nếu muốn giảm DD: BE +1 ATR khóa 0,1 giảm DD 35% nhưng mất 17% lãi (chỉ là lựa chọn, không đề xuất). Bảng: [`trailing_may_nha/dow_grid.csv`](trailing_may_nha/dow_grid.csv).

## B2/B3 + NV-006 (12 hệ r5L trên tick dài) — chưa chạy
Kết quả box (M1 06–11/2026) vẫn là mốc: gốc 32.870/DD 1.401; đề xuất walk-forward 37.901/1.188. Chưa có tick dài hơn trước 06/2026 cho 12 hệ (cần chạy lại Tester Model 4 trên máy nhà — nhiều giờ).
