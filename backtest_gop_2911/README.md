# Gộp 12 hệ sách Cân bằng 29/11 trên một dòng thời gian

Ngày chạy: 01/12/2026. Máy: box (Linux). Máy nhà DESKTOP-05PNLGF tắt (không gọi được), VPS không được chạy Strategy Tester, nên **không có phiên MT5 Strategy Tester gộp**. Thay vào đó dựng lại đường vốn mark-to-market từng phút từ deals MT5 100% tick thật của từng hệ (đúng bộ deals 29/11 đã dùng), rồi cộng lên một trục thời gian.

## Cách làm
- Lệnh: `grok_systems/v3/r4/deals/*.csv` nhánh `origin/grok/scenarios-v3` (XM GOLD.i# / US500Cash#, 01/06–25/11/2026). Lấy ra thư mục `deals/` cạnh script:
  `for n in v5_G30_g2_003 v5_G30_x1_004 v5_G30_xs2_095 v6_xs4_03 v6_xs6_03 v6_xs7_03 v7_xs10_03 v5_n_u13_30 v5_n_u12_30 v5_G30_u2_03 v7_up1_20 v7_up2_20; do git show origin/grok/scenarios-v3:grok_systems/v3/r4/deals/$n.csv > deals/$n.csv; done`
- Lot: scale tuyến tính như 29/11, USD = lãi deal × lot cent / lot chạy / 100. Lot: vàng g2 0,02; x1 0,01; xs2 0,06; xs4 0,05; xs6 0,05; xs7 0,08; xs10 0,08. SPX u13 1,11; u12 0,86; u2 0,70; up1 0,94; up2 1,07.
- Giá M1 để tính lãi/lỗ thả nổi: HistData M1 (01/06–30/09, lùi 1 giờ cho khớp UTC mùa hè), từ 01/10: vàng = Exness XAUUSDc M1 (bar có sẵn trong terminal thật, chỉ đọc), SPX = Dukascopy USA500IDXUSD M1. Basis = trung vị trượt (51 deal) của giá khớp deal trừ giá giữa nến. 99,7% deal vàng và 99,4% deal SPX nằm trong biên nến sau hiệu chỉnh.
- DD = max(đỉnh equity đóng nến − equity xấu nhất trong nến), cùng định nghĩa với `mt5eq.py`/`joint5.py` ngày 29/11.
- Kiểm lại: sách vàng ra 129,62 USD, DD 8,16 lúc 01/07 14:15 (29/11: 8,10 cùng thời điểm); SPX 82,29 USD, DD 9,50 lúc 13/08 21:35 (29/11: 9,49 cùng thời điểm). Giờ ghi theo UTC+7.

## Kết quả chính (USD, sách cent 100 USD)
| Sách | Lãi | DD gộp | Ngày DD (UTC+7) | Tổng DD từng hệ cộng lại |
|---|---|---|---|---|
| Vàng 7 hệ | 129,62 | 8,16 | 01/07 14:15 | 35,98 |
| SPX 5 hệ | 82,29 | 9,50 | 13/08 21:35 | 23,26 |
| Gộp 12 hệ | 211,90 | 8,85 | 17/09 02:27 | 59,24 |

- 8,10 và 9,49 của 29/11 **đã là DD gộp theo sách** (không phải cộng từng hệ). Cộng từng hệ sẽ là 36 và 23.
- Gộp cả 12 hệ một tài khoản: DD 8,85, thấp hơn 8,10 + 9,49 = 17,59 và gần bằng DD sách vàng một mình.
- Theo tháng: `ket_qua/thang.csv` (12 hệ: 06 +43,20; 07 +39,53; 08 +23,09; 09 +25,50; 10 +27,05; 11 +53,54 đến 25/11).
- Từng hệ: `ket_qua/tung_he.csv` (PF và lãi/lệnh tính trên deal đóng, đã gồm swap/phí). Tập con 2–4 hệ: `ket_qua/tap_con_2_4.csv`.
- Không tập con 2–4 hệ nào có lãi/DD bằng cả 12 hệ (23,9); tốt nhất khoảng 15,6.

## Giới hạn
- Không phải phiên Strategy Tester; spread giả định vàng 0,25, SPX 0,6 cho phía mua lại lệnh bán khi tính thả nổi. Hai hệ chạy chung không đổi điểm vào/ra (deals độc lập), giống EA chạy mỗi hệ một chart.
- Chưa tính giới hạn ký quỹ chung của một tài khoản 100 USD.

Chạy lại: `python3 gop_2911.py` (biến môi trường `DEALS`, `DUKA`, `EXG` trỏ tới deals, file Dukascopy .bi5 và CSV Exness XAUUSDc).
