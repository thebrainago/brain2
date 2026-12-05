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

| Trần 0,10, cắt rổ 5% (mức demo đang chạy) | 4.543,24 | 1,27 | 1.267 | 78,4% | 2.530 (17,4%) |
| Trần 0,05, cắt rổ 5% | 4.529,94 | 1,28 | 1.244 | 79,0% | 2.682 (18,2%) |

Trần 0,10 cũng y hệt bản gốc, trần 0,05 gần như không đổi. Tức là trên dữ liệu này EA13 hầu như không giữ quá 0,05 lot, nên trần 0,10 trên demo chỉ là chốt an toàn, không làm đổi kết quả so với test.

### Walk-forward 3 đoạn (cắt rổ 3 / 5 / 8%, trần 0,25, Model 4)
| Đoạn | Cắt 3% | Cắt 5% | Cắt 8% | Tốt nhất |
|---|---|---|---|---|
| Đ1 01/09/2025–31/01/2026 | +3.557 / PF 1,80 / DD 9,7% | +2.746 / 1,56 / 13,5% | +3.207 / 1,73 / 12,2% | 3% |
| Đ2 01/02–30/06/2026 | −14 / 1,00 / 16,6% | −617 / 0,92 / 23,1% | −258 / 0,97 / 26,1% | 3% |
| Đ3 01/07–25/11/2026 | +327 / 1,06 / 12,0% | +550 / 1,11 / 13,8% | +962 / 1,20 / 16,6% | 8% |

- Walk-forward thật (chọn mức tốt nhất ở các đoạn trước, chạy đoạn sau): Đ1 chọn 3% → Đ2 −14; Đ1+Đ2 chọn 3% → Đ3 +327. Tổng ngoài mẫu **+313**. Giữ cố định 5% thì ngoài mẫu (Đ2+Đ3) là **−67**.
- Mức cắt tốt nhất đổi theo đoạn, và chạy liền 15 tháng thì 5% lại tốt nhất (vì rổ kéo qua đoạn). Kết luận: **mức cắt rổ không ổn định, không có giá trị nào thắng rõ**. Đoạn 02–06/2026 lỗ hoặc hòa ở cả 3 mức (giá đi ngang rộng rồi đảo chiều sau đỉnh), nên đó là điểm yếu của tín hiệu chứ không phải của mức cắt.
- Giữ 5% như demo đang chạy. Việc đáng làm tiếp là bộ lọc thị trường đi ngang (ADX hoặc khoảng cách giá–EMA55), không phải chỉnh tiếp mức cắt.

## 3. Entry V17–V19 trên MT5 tick

EA `qll/V17_19_Breakout.mq5` dịch từ `vang/ma/tin_hieu.py` + `mo_phong.py`: một vị thế một lúc; tín hiệu ở nến H1 vừa đóng, vào lệnh ở đầu nến sau; SL/TP = k × ATR14 Wilder. Lot cố định 0,05 (Python dùng lãi kép 2% mỗi lệnh, nên ở đây so sánh PF và tỉ lệ thắng, không so CAGR).

| Setup | Python 2014–2026 (OHLC) | MT5 tick 01/09/2025–25/11/2026: lãi / PF / lệnh / thắng / DD |
|---|---|---|
| V17 Donchian20 + EMA55, SL 2 / TP 4 ATR | PF 1,26, thắng 42,0% | +1.546,85 / 1,04 / 265 / 35,5% / 5.600 (37,2%) |
| V18 Fractal H1, SL 2 / TP 4 ATR | PF 1,36, thắng 42,3% | +6.777,40 / 1,16 / 316 / 35,8% / 5.340 (26,1%) |
| V19 Donchian55 H1, SL 1,5 / TP 3 ATR | PF 1,40, thắng 44,0% | +7.198,00 / 1,32 / 234 / 42,3% / 4.653 (27,5%) |

Lot 0,05 là quá lớn với vàng giá ~4.000 (ATR H1 lớn), nên DD 26–37%. Muốn DD dưới 15% thì dùng 0,02 (lãi và DD giảm theo tỉ lệ, PF giữ nguyên).

**M1 OHLC (Model 1) 01/01/2020–25/11/2026**, chất lượng lịch sử 99%, lot 0,05:
| Setup | Lãi | PF | Lệnh | Thắng | DD equity |
|---|---|---|---|---|---|
| V17 | +4.711,10 | 1,06 | 1.440 | 34,8% | 5.326 (30,1%) |
| V18 | +7.304,35 | 1,07 | 1.831 | 34,3% | 5.753 (26,9%) |
| V19 | +7.329,75 | 1,14 | 1.189 | 34,7% | 4.808 (28,3%) |

**Kết luận entry:** cả ba đều yếu hơn Python nhiều (PF Python 1,26–1,40, MT5 dài hạn chỉ 1,06–1,14, tỉ lệ thắng 34–35% so với 42–44%). Lặp lại bài học V5/V9: Python lạc quan. V17 gần hòa vốn, **bỏ**. V18 PF 1,07 dài hạn, **bỏ**. **V19 Donchian55** là ứng viên duy nhất: PF 1,32 trên tick 15 tháng và 1,14 trên 7 năm, DD cao ở lot 0,05. Nếu dùng thì chạy demo lot 0,01–0,02 riêng (magic 20261219), không gộp vào sách trước khi test chung với 12 hệ. So sánh: EA13 v2 PF 1,27 / DD 17%, 12 hệ PF ~2.

## Tóm tắt và việc còn lại
1. Lớp chung tốt hơn u2 ×0,5. Gộp cả hai thì không giảm thêm DD. Việc tiếp: viết EA hoặc khối "giám sát sách" cho lớp chung (trần vàng 0,25, US500 7, trailing ATR 2/1), test trên demo khi sách phẳng, rồi trả u2 về lot cũ.
2. EA13: trần lot từ 0,05 trở lên không có tác dụng. Mức cắt rổ không ổn định qua walk-forward, giữ 5%. Việc tiếp: bộ lọc đi ngang (ADX ≥ 20–25 hoặc |giá − EMA55| ≥ k·ATR) để chữa đoạn 02–06/2026, test Model 4 trên 3 đoạn như trên.
3. Entry: chỉ V19 Donchian55 đáng theo dõi. Việc tiếp: chạy V19 với `InpRiskPct` 0,5–1% thay lot cố định; thử lọc EMA200 (Python PF 1,42); ghép V19 vào equity 12 hệ xem có giảm DD không.
4. Chưa làm: data Exness cho EA13, R6 giữ lệnh ngắn để né swap.

Kịch bản trên máy nhà: `D:\cuoi_tuan\ea13\sweep.ps1`, `wf2.ps1` (EA13), `D:\cuoi_tuan\qll\v_tests.ps1` (V17–V19). Tạo `D:\cuoi_tuan\STOP_TEST` để dừng hàng đợi. Một test một lúc trong `E:\mt5_tester\p4`. Chạy kịch bản sau chỉ khi kịch bản trước đã xong, nếu không terminal sẽ bỏ qua cấu hình mới và kết quả trả về rỗng.
