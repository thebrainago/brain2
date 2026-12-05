# 13 — Đào sâu IBS trên vàng (XAUUSD) và các hướng phụ (05/12/2026 khuya)

## Tóm tắt
**Ứng viên: IBS vàng "i25-h3-MA50".**
- Mua khi IBS của nến D1 vừa đóng < 0,25 **và** giá đóng cửa > SMA50.
- Thoát khi có nến đóng cửa tăng đầu tiên, hoặc sau tối đa 3 ngày.
- Chỉ lệnh mua, khoảng 10k USD danh nghĩa mỗi lệnh. EA dùng nguyên `BRAIN_IBS_R6b` với input `InpIbsMax=0.25; InpDungMA200=true; InpMaPeriod=50; InpMaxHold=3; InpExitMode=1`.
- Tham số được chọn **chỉ trên giai đoạn 2016–2024** (theo vùng phẳng của net/DD). 2025–11/2026 là OOS.

| Kiểm tra | Ứng viên i25-h3-MA50 | R6b nguyên bản trên vàng |
|---|---|---|
| XM GOLD.i# MT5 Model 4, 2016–11/2026 (swap tester = 0) | **+5.497 / PF 1,69 / DD 856 / 252 lệnh**; lãi 9/11 năm | +2.855 / PF 1,20 / DD 1.403 |
| XM: IS 2016–24 / OOS 2025–26 | 2.794 / **2.703** | 1.970 / 885 |
| Exness MT5 Model 4 tick thật, 09/2025–11/2026, swap mua −46,11 USD/lot/đêm, lot 0,02 | **+2.270 / PF 3,77 / DD 750 (7,1%) / 28 lệnh** | +862 / PF 1,32 / DD 1.665 |
| Python Exness 2016–2026, swap −46,11: IS / OOS 2025–26 | 2.273 (PF 1,32) / **3.180 (PF 4,71, DD 658)** | 92 / 1.494 |
| Cùng cấu hình, swap 0 (Exness miễn swap) / swap −83,83 | OOS 3.293 / 3.088 | 1.666 / 1.353 |

**Độ vững**
- **Láng giềng** (thay 1 tham số):
  - XM: 8/8 bộ đều dương, từ +3.180 đến +6.396 (ngưỡng 0,2/0,3; giữ 2/5; thoát kiểu 0; MA 100/200/tắt).
  - Python: 15/15 láng giềng dương ở OOS, trung vị +2.183.
- **Lưới 600 bộ** (Python, swap −46): 73% bộ có OOS 2025–26 dương; riêng bộ chỉ mua là 77%.
- **Bootstrap 5.000 lần** chuỗi lệnh OOS: P(lãi) = 100%, phân vị 5% = +1.682.
- **Placebo** (mua ngẫu nhiên 41 lệnh, giữ khoảng 2 ngày, cùng 2025–26, có swap): trung vị +508, phân vị 95% = +2.631. Ứng viên đạt +3.180, cao hơn cả mức 95% của placebo, nên không chỉ ăn theo sóng tăng của vàng.
- **Walk-forward theo năm** (mở rộng dần, chọn lại mỗi năm từ 2018 đến 2026, chỉ lệnh mua):
  - Swap 0: 6.661 so với R6b cố định 3.785.
  - Swap −46: 3.147 so với 1.884.
  - Swap −84: 2.989 so với 329.
- **Rủi ro còn lại**:
  - 2025–26 là năm vàng tăng mạnh: một nửa lãi OOS nằm ở năm 2026.
  - 2021 lỗ (−366 trên XM).
  - Kết quả phụ thuộc cách định nghĩa nến D1. Bản thử dịch tick Exness sang giờ đóng cửa New York (`XAUUSDm_NY`) sinh ra nến thứ Bảy rất ngắn nên bị loại; Exness thật dùng giờ UTC, XM dùng GMT+2/+3.
  - Swap: tester XM tính 0 cho GOLD.i#. Trang Exness Standard ghi XAUUSD mua −46,11 USD/lot/đêm, bán 0, gấp 3 vào thứ Tư (theo ibfxw.com, cập nhật 04/12/2026), nhưng XAUUSD thuộc diện miễn swap. Python đã thử cả 3 mức swap.

## Hiệu ứng danh mục (PnL theo ngày)
| Cửa sổ | Không có IBS vàng | Có IBS vàng | Tương quan với IBS vàng |
|---|---|---|---|
| 06–11/2026: sổ 12 hệ + EA13 + V19 + IBS US500 | 35.598 / DD 1.015 | **36.463 / DD 1.057** | 12 hệ 0,03; EA13 −0,05; V19 0,09; IBS US500 0,01 |
| 09/2025–11/2026: EA13 + V19 + IBS US500 | 11.811 / DD 2.167 / PF 1,73 | **14.639 / DD 2.073 / PF 1,88** | khoảng 0 |

Ghi chú cách tính:
- Sổ 12 hệ lấy từ sim tầng quản trị (equity theo ngày).
- EA13, V19 và IBS US500 lấy từ lệnh MT5 XM, tính theo ngày đóng lệnh.
- IBS vàng lấy từ Python, swap −46.
- DD ở đây tính theo ngày, nên thấp hơn DD trong ngày.

## Các hướng phụ
- **IBS US500 giữ 3 ngày** (XM 2016–2026): lãi gần như R6b. IS 4.719 so với 4.781; OOS 2025–26 là 1.705 so với 1.911. DD thấp hơn hẳn: 1.367 so với 2.105. Exness M4: +1.260 / PF 2,04 / DD 4,8% so với +1.187 / PF 1,93 / DD 7,1%. Đây là lựa chọn giảm DD chứ không tăng lãi. Chưa đủ để đổi.
- **AUDUSD IBS với lịch sử dài (2016–2026)**: R6b IS −1.606 (PF 0,86). Bộ chọn trên IS ra OOS +12. Walk-forward −1.434. **Bỏ hướng này.** Kết quả AUD +159 trước đây chỉ là may (9 lệnh).
- **Vì sao V19 yếu trên Exness** (09/2025–11/2026: XM +6.026, Exness +2.799):
  - So sánh trước đây dùng bước lot Exness 0,01 (lot trung vị 0,04 so với XM 0,001 / trung vị 0,055). Quy cùng lot 0,05: XM +4.550 / PF 1,35, Exness +2.307 / PF 1,17. **Trên tài khoản Exness cent, bước 0,01 lot cent = 0,0001 lot chuẩn**, nên khoảng cách bước lot đó **không áp dụng** khi chạy trên demo cent.
  - Phần chênh còn lại là do khác nguồn giá và cách dựng nến D1 (Exness UTC có nến Chủ nhật rất ngắn). Bản dịch sang giờ New York cho V19 +2.973, chưa đóng được khoảng cách.
- **Duyệt demo (05/12/2026 22:47 giờ Việt Nam):** IBS vàng i25-h3-MA50 đã được duyệt gắn lên demo Exness XAUUSDm D1, magic 20261222. Hướng dẫn cho VPS: `ban_giao/MAY_NHA_SANG_VPS.md`. Chi tiết và cách hoàn lại cũng ghi trong `03_TIEN_DO.md`. Chưa triển khai từ máy nhà.

## File
- `ibs_vang/`:
  - d1.py: dựng D1 theo giờ đóng cửa New York từ M1 Exness, với spread đầu ngày.
  - ibs2.py: sim IBS có swap và lot theo danh nghĩa.
  - run.py, ana.py: lưới 600 bộ × 3 mức swap; IS/OOS, láng giềng, bootstrap, walk-forward.
  - port.py: hiệu ứng danh mục.
  - xm_gold_ibs.csv: các lần chạy XM M4.
- Máy nhà:
  - `D:\cuoi_tuan\ibs_xau\` (lệnh XM).
  - `D:\cuoi_tuan\mt5_ex\xr\summary.txt` (các dòng xauIBS_*, v19_xauNY, ea13v2_xauNY).
  - Swap của `XAUUSDm_EX` đã đặt −46,11 / 0.
