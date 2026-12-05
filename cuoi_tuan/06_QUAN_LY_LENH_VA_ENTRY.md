# Việc 6 cuối tuần: quản lý lệnh hệ kết hợp, EA13 quét trần/cắt rổ, entry V17–V19 trên MT5 tick

Ngày làm: 05/12/2026 (giờ Việt Nam). Tester MT5 portable `E:\mt5_tester\p4` trên máy nhà, XM `GOLD.i#`. Không đụng VPS, không đụng tài khoản real.

## 1. Lớp quản lý chung + u2 ×0,5 (12 hệ)

Mã: `qll/pl_u2half.py`, dùng `pl_run.py` và cache của `backtest_portfolio_layer` (nhánh `grok/portfolio-layer`). Vị thế lấy từ deals MT5 tick thật của 12 hệ (01/06–25/11/2026). Lớp chung chỉ mô phỏng bằng Python từng phút M1 trên các deals đó, chưa có EA nên chưa chạy được trong Strategy Tester. Đơn vị: USD trên demo 10.000, lot demo ×1,5. Kết quả ở `qll/pl_u2half.json`.

| Bộ | Lãi | DD equity | PF | Lãi/DD | Lãi OOS | DD OOS | Lot vàng max | Lot US500 max |
|---|---|---|---|---|---|---|---|---|
| Nền 12 hệ | 32.923 | 1.911 | 2,01 | 17,22 | 15.952 | 1.911 | 0,41 | 28,7 |
| u2 ×0,5 | 32.061 | 1.671 | 2,02 | 19,19 | 15.445 | 1.671 | 0,41 | 24,5 |
| Lớp chung (vàng 0,25, US500 7, trailing ATR 2/1) | 31.996 | **1.390** | 2,19 | **23,02** | 15.568 | 1.390 | 0,25 | 6,97 |
| Lớp chung + u2 ×0,5 | 31.280 | 1.394 | 2,17 | 22,44 | 15.278 | 1.394 | 0,25 | 6,95 |
| Lớp chung + u2 ×0,5, vàng 0,20 | 32.011 | 1.394 | 2,29 | 22,96 | 15.278 | 1.394 | 0,20 | 6,95 |

Lân cận (lớp chung + u2 ×0,5): vàng 0,20–0,30 × US500 6–8 cho DD 1.394–1.424, lãi 30.542–32.330. Đổi trailing (1,5/1; 2,5/1; 2/0,75; 2/1,25) gần như không đổi (DD 1.394, lãi 31.207–31.295).

**Kết luận:** khi đã có lớp chung thì giảm u2 ×0,5 không giảm thêm DD (1.394 so với 1.390) mà mất khoảng 700 lãi. Hai cách giải cùng một đợt DD tháng 09. Lớp chung tốt hơn u2 ×0,5 đứng riêng (DD 1.390 so với 1.671). Nếu triển khai lớp chung lên demo thì có thể trả u2 về lot cũ. Lớp chung chưa có EA (xem mục "Triển khai" trong README của `backtest_portfolio_layer`). Trong lúc chưa có, giữ u2 ×0,5 như hiện tại.

## 2. EA13 v2 (vàng): quét trần lot và cắt rổ

`ea13/EA13_v2.mq5` v1.01 (đã có `InpMaxTotalLots`, `InpBasketSLpct`; tester đặt `InpDemoOnly=false`). Model 4 tick thật, 01/09/2025–25/11/2026, vốn 10.000, lot 0,01. Trần áp cho cả `InpMaxTotalLots`, `InpMaxBuyLots` và `InpMaxSellLots`. Mọi input đều được truyền đủ (`D:\cuoi_tuan\ea13\sweep.ps1`).

| Bộ | Lãi | PF | Lệnh | Thắng | DD equity |
|---|---|---|---|---|---|
| Gốc (trần buy/sell 0,25, không trần tổng, cắt rổ 5%) | 4.543,24 | 1,27 | 1.267 | 78,4% | 2.530 (17,4%) |
| Trần 0,15 / 0,25 / 0,35, cắt rổ 3% | 2.729,65 | 1,15 | 1.327 | 78,3% | 3.146 (22,1%) |
| Trần 0,15 / 0,25 / 0,35, cắt rổ 5% | 4.543,24 | 1,27 | 1.267 | 78,4% | 2.530 (17,4%) |
| Trần 0,15 / 0,25 / 0,35, cắt rổ 8% | 2.868,58 | 1,17 | 1.198 | 77,5% | 4.222 (28,1%) |

- Bản gốc tái hiện đúng số đã báo (+4.543,24).
- Các trần 0,15, 0,25 và 0,35 cho kết quả **y hệt nhau**, tức là EA chưa bao giờ giữ quá 0,15 lot. Trần lot chỉ có tác dụng ở mức thấp hơn 0,15 (đang test 0,10 và 0,05, chính là mức đang chạy demo).
- Cắt rổ 5% tốt nhất. Ở mức 3%, EA cắt rổ quá sớm đúng đáy. Ở mức 8%, lỗ mỗi rổ sâu hơn mà không hồi đủ. Giữ 5%.

(Đang chạy: trần 0,10 và 0,05; walk-forward 3 đoạn cho cắt rổ 3/5/8%.)

## 3. Entry V17–V19 trên MT5 tick

EA `qll/V17_19_Breakout.mq5` dịch từ `vang/ma/tin_hieu.py` + `mo_phong.py`: một vị thế một lúc; tín hiệu ở nến H1 vừa đóng, vào lệnh ở đầu nến sau; SL/TP = k × ATR14 Wilder. Lot cố định 0,05 (Python dùng lãi kép 2% mỗi lệnh, nên ở đây so sánh PF và tỉ lệ thắng, không so CAGR).

| Setup | Python 2014–2026 (OHLC) | MT5 tick 01/09/2025–25/11/2026: lãi / PF / lệnh / thắng / DD |
|---|---|---|
| V17 Donchian20 + EMA55, SL 2 / TP 4 ATR | PF 1,26, thắng 42,0% | +1.546,85 / 1,04 / 265 / 35,5% / 5.600 (37,2%) |
| V18 Fractal H1, SL 2 / TP 4 ATR | PF 1,36, thắng 42,3% | +6.777,40 / 1,16 / 316 / 35,8% / 5.340 (26,1%) |
| V19 Donchian55 H1, SL 1,5 / TP 3 ATR | PF 1,40, thắng 44,0% | +7.198,00 / 1,32 / 234 / 42,3% / 4.653 (27,5%) |

Lot 0,05 là quá lớn với vàng giá ~4.000 (ATR H1 lớn), nên DD 26–37%. Muốn DD dưới 15% thì dùng 0,02 (lãi và DD giảm theo tỉ lệ, PF giữ nguyên).
(Đang chạy: M1 OHLC 01/2020–11/2026 cho cả ba.)
