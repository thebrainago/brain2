# EA13_US500L: EA13 riêng cho US500, chỉ mua, logic trend (05/12/2026)

`EA13_US500L.mq5` viết lại từ đầu (không dùng tham số vàng): vào khi D1 trên EMA dài và/hoặc H1 trên EMA hướng, nhồi đuổi theo ATR H1, trailing theo ATR H1, cắt rổ theo ATR D1 hoặc % vốn, đóng khi gãy trend, tuỳ chọn đóng trong ngày (né swap), khung giờ vào lệnh. `InpDemoOnly` mặc định true. Biên dịch 0 lỗi 0 cảnh báo.

## Kết quả
- MT5 Model 4 tick thật (XM `US500Cash#`, 01/09/2025–25/11/2026, 10.000 USD, 1 lot), 19 lần chạy: tốt nhất noDir +782 / PF 1,08 / DD 2.015 (18,6%); C4_win +147 / PF 1,03 / DD 1.047; base −1.095 / PF 0,88 / DD 2.431. 15/19 lỗ hoặc PF ≤ 1,03.
- Sim Python trên tick Exness `US500m` 2022–11/2026 (M1, swap −1,31/lot/ngày; khớp MT5 base: sim −939 / 380 lệnh so với MT5 −1.095 / 376 lệnh): 13.888 + 9.216 bộ. Không bộ nào (≥ 20 lệnh/năm) lãi đủ 5 năm trừ 4 bộ lãi nhỏ. Walk-forward theo năm (chọn trên các năm trước, test năm sau): OOS 2023–2026 cộng +1.047 đến +1.833, năm 2025 hoặc 2026 âm; top-20 IS → OOS 2025 chỉ 6/20 bộ lãi.
- Bộ chọn bởi walk-forward đem xác nhận MT5 tick thật: C1 −620 (PF 0,95), C2 −300 (PF 0,97).
- **Kết luận: không có lợi thế ổn định, không đưa lên demo.** Với SP500, IBS R6b vẫn là baseline tốt hơn.

## Dữ liệu Exness
Tick Exness công khai `https://ticks.ex2archive.com/ticks/<SYM>/<YYYY>/<MM>/Exness_<SYM>_<YYYY>_<MM>.zip` (UTC, bid/ask). `dl_box.py` tải và dựng M1; `exness_ticks.py` đổi sang nhị phân trên máy nhà; `ImportExness.mq5` tạo custom symbol trong MT5 (chưa chạy xong, việc đã dừng theo yêu cầu chuyển sang sổ 12 hệ).
