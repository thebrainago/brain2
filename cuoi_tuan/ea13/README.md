# EA13_TayAnh — đặc tả ngắn

EA một symbol, một chart, magic `20261213`. Không có SL cố định. Mọi mức giá tính theo USD giá vàng.

| Khối | Luật | Mặc định |
|---|---|---|
| Mở rổ BUY | H1: EMA50 > EMA200 và nến H1 vừa đóng nằm trên EMA50; nến M5 vừa đóng tăng và ≥ nến trước | 0,01 lot |
| Nhồi đuổi | Giá ≥ lệnh BUY cao nhất + 10; cách lệnh trước ≥ 15 phút; tối đa 8 lệnh | 0,01 lot/lệnh |
| Nhồi lùi | Giá ≤ lệnh BUY thấp nhất − 20; M5 tăng; EMA50 > EMA200; cách ≥ 30 phút; tối đa 4 lệnh; không SL | 0,01 lot/lệnh |
| Trần lot | Tổng BUY ≤ 0,25; tổng SELL ≤ 0,25 | |
| Trailing BUY | SL = đỉnh − 14, chỉ đặt khi SL ≥ giá vào + 5, chỉ dời lên | |
| Hedge SELL | Chỉ khi breakdown: H1 đóng dưới đáy 24 nến H1 trước, M5 giảm, EMA50 ≤ EMA200 × 1,002. Thêm lệnh khi giá thấp hơn lệnh sell cuối 12, cách ≥ 10 phút | |
| Rổ SELL theo trend giảm | Khi không còn BUY, H1 giảm (EMA50 < EMA200, nến H1 dưới EMA50), M5 giảm | bật |
| Trailing SELL | Lãi ≥ 12 thì SL = đáy + 14; giá hồi quá giá vào TB sell + 30 thì đóng hết sell | |
| Tỉa lỗ | Lãi các lệnh thắng ≥ 1,5 × lỗ của lệnh tệ nhất (lệnh đó lỗ ≥ 10 điểm) thì đóng lệnh tệ nhất cùng các lệnh thắng | |
| Đóng rổ | Tổng P&L ≥ +3% balance thì đóng hết; ≤ −5% balance thì cắt hết | |
| An toàn | Equity < 60% vốn đầu hoặc margin level < 2000% thì ngưng vào lệnh mới | |

Build: MetaEditor trên máy nhà, 0 lỗi, 0 cảnh báo. `sim13_box.py` là mô phỏng M5 trên box. `to_hop_12he.py` là phân tích tổ hợp 12 hệ.
Lỗi nhỏ đã biết: khi thị trường đóng (khoảng 01:00 giờ server), lệnh đóng sell bị từ chối nên log "dong sell" lặp lại mỗi tick. Cần thêm giới hạn 1 lần/phút.

## EA13_v2 (06/12 12:45, giờ Việt Nam)
Giữ nguyên khung rổ v1 (trần lot, nhồi đuổi/lùi, trailing, tỉa lỗ, đóng rổ +3%/−5%). Thay phần chọn hướng:
- Hướng = nến H1 vừa đóng trên EMA55 thì BUY, dưới thì SELL (cùng họ `VANG_HedgeEMA`).
- Lọc (tuỳ chọn, `InpUseFilter`): nến đóng của khung `InpTrendTF` (mặc định D1) phải cùng phía EMA200 thì mới mở rổ / nhồi. Khuyến nghị D1.
- Nhồi đuổi/lùi chỉ theo hướng rổ. Hedge ngược hướng chỉ khi breakdown (H1 đóng phá đáy/đỉnh 24 nến H1 trước, M5 và EMA55 cùng chiều phá), trần hedge 0,08 lot, đóng hedge khi giá hồi ngược 30.
- Đã sửa lỗi log lặp khi thị trường đóng (đóng hedge giới hạn 1 lần/phút).
- Chạy tester: đặt input rõ ràng cho từng lần chạy (tester nhớ input của lần trước).
