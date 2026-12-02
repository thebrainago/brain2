# Lớp quản lý chung cho 12 hệ sách Cân bằng 29/11 (portfolio layer)

Ngày chạy: 02/12/2026 trên box (Linux). Không đụng VPS, không Strategy Tester. Chỉ là đề xuất, **chưa triển khai lên demo**.

## Dữ liệu và cách làm
- Lệnh: deals MT5 100% tick thật từng hệ (XM GOLD.i# / US500Cash#, 01/06–25/11/2026, nhánh `grok/scenarios-v3`, giống `backtest_gop_2911`). Deals đã gồm spread thật và swap của XM, XM không thu commission.
- Lot quy về lot demo đang chạy (×1,5, vốn tham chiếu 10.000 USD): g2 0,03; x1 0,02; xs2 0,09; xs4 0,08; xs6 0,08; xs7 0,12; xs10 0,12; u13 1,67; u12 1,29; u2 1,05; up1 1,41; up2 1,61.
  Kiểm: lot đúng tỉ lệ sách (không làm tròn) ra lãi 31.786 USD = 211,90 × 150 của `backtest_gop_2911`.
- Giá M1 + basis y hệt `gop_2911.py`. Đánh giá thả nổi từng phút (equity giá đóng nến và equity xấu nhất trong nến).
- Lớp chung chỉ được: không cho vào rổ mới (bỏ cả rổ), giảm lot, gộp vào rổ hệ khác, bỏ tầng nhồi khi vượt trần, đóng sớm ở giá đóng nến M1. Rổ bị đóng sớm thì các tầng sau của rổ đó không vào nữa. Điểm vào/ra còn lại giữ nguyên theo deals.
- Chia IS 01/06–31/08, OOS 01/09–25/11. Chọn trên IS theo lãi/DD, giữ ≥ 75% lãi IS của nền. Walk-forward neo theo tháng (08, 09, 10, 11). Lân cận tham số trong `ket_qua/lan_can.csv`.

## Kết quả (USD trên demo 10.000)
| Bộ | Lãi | DD equity | DD đóng | PF | Lãi OOS | DD OOS | Lãi/DD OOS | Ký quỹ đỉnh (1:200) | Lot vàng max | Lot US500 max | Lệnh |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Nền (12 hệ độc lập) | 32.923 | 1.911 | 815 | 2,01 | 15.952 | 1.911 | 8,35 | 1.276 | 0,41 | 28,70 | 2.847 |
| **Đề xuất** | 31.996 | 1.390 | 777 | 2,19 | 15.568 | 1.390 | 11,20 | 736 | 0,25 | 6,97 | 2.522 |

Walk-forward 4 tháng (08–11): lãi 20.074 so với nền 19.981; DD tháng xấu nhất 1.456 so với 1.911.
Tương quan lãi/lỗ ngày vàng – SPX: 0,14 (thấp, gộp hai sách là có lợi).

## Bộ luật đề xuất
1. Trần tổng lot mỗi symbol, cho mọi hệ cộng lại: XAUUSDm 0,25 lot, US500m 7 lot. Lệnh mới hay tầng nhồi làm vượt trần thì bỏ (rổ mới bị bỏ cả rổ). Không đụng lệnh đang mở.
2. Trailing chung theo symbol: lãi thả nổi tổng của symbol ≥ 2 × ATR(H1,14) × (tổng lot × contract) thì kích hoạt; tụt khỏi đỉnh 1 × ATR × (tổng lot × contract) thì đóng hết lệnh symbol đó.
Vùng ổn định: trần vàng 0,20–0,30 × US500 6–8 có trailing đều cho DD 1.390–1.401, lãi 31.500–33.700. Trần vàng 0,15 làm xấu đi rõ (DD 1.640+), US500 ≥ 8 không trailing DD quay về ~1.900.

## Các họ luật không nên dùng (đã thử)
- Giới hạn số hệ cùng chiều: 2 hệ giảm DD còn 1.455 nhưng mất 11% lãi; 3–4 hệ gần như không đổi.
- Khoảng cách tối thiểu giữa lệnh cùng chiều (1–12 USD vàng / 5–60 điểm SPX, 0,25–2 ATR): DD giảm còn 1.240–1.500 nhưng mất 20–39% lãi, lãi/DD kém nền.
- Giảm 50% lot hay gộp rổ khi gần nhau: lãi/DD kém nền.
- Cắt lỗ tổng (750–1.500 USD), giữ tối đa 12–120 giờ, cắt lệnh kẹt (thua ≥ 300 USD sau 12–48 giờ) hay dùng quỹ lãi để đóng dần: đều làm DD **tăng** (cắt đúng đáy của rổ hồi quy). Hedge khoá lỗ về tiền giống cắt, thêm swap và spread, không đề xuất.
- Chốt lãi tổng cố định 1.000–2.000 USD: không bao giờ chạm. Trần ký quỹ 5–15% equity: gần như không tác dụng.

## Giới hạn
- Không phải Strategy Tester; spread giả định vàng 0,25, SPX 0,6 khi đóng sớm lệnh bán. Phí Exness (XAUUSDm ~0,20) gần XM.
- Bỏ một tầng nhồi vẫn giữ giá đóng rổ theo deals gốc (xấp xỉ).
- Chỉ 6 tháng dữ liệu, một đợt DD lớn nhất (09/2026) chi phối DD; lấy giữa vùng ổn định để tránh khớp quá.

## Triển khai lên EA (chưa làm)
Cần một chốt chung vì 12 EA chạy độc lập trên 12 chart: hoặc (a) `he_run.py` đọc vị thế demo (đã đọc trong `he_lots.py`) và không ghi tín hiệu mới khi vượt trần, cộng một EA/khối "giám sát sách" trên 1 chart đóng hết lệnh symbol khi trailing chạm; hoặc (b) sửa `BRAIN_XuLiLenh_r5L` kiểm tổng lot mọi magic 20261129xx trên symbol trước khi vào/nhồi. Phải chạy thử trên demo khi sách phẳng.

## Chạy lại
`python3 pl_prep.py` (cần deals ở `../backtest_gop_2911/deals` hoặc biến `DEALS`, giá như `gop_2911.py`) → `python3 pl_run.py` → `python3 pl_final.py`.
File: `ket_qua/ho_luat.csv` (từng họ), `to_hop.csv` (2.300 tổ hợp), `walk_forward.csv`, `lan_can.csv`, `so_sanh_de_xuat.csv`, `thang.csv`, `equity_h1.csv`, `tong_hop.json`.

## Nhân lot demo (02/12/2026)
Lot cố định trên vốn 10.000, làm tròn nửa lên bước 0,01 (US500 min 0,14). Trần 0,25k / 7k, trailing ATR 2/1. Chạy: `python3 pl_scale.py` → `ket_qua/nhan_lot.csv`, `nhan_lot.json`.
Đề xuất ×2 so với lot demo hiện tại (đã ×1,5): DD 2.779 (27,8% vốn), thử sức 1,5 lần 4.168 (41,7%). Trần vàng 0,50 / US500 14. ×2,5 sát ngưỡng (DD 34,7%, thử 1,5 lần 52,1%). Không đơn nào xuống mức ký quỹ 100% hay 50% (1:200).
