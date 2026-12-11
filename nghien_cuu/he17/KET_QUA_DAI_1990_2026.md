# Hệ 17 (Connors RSI25) + IBS/RSI trên S&P 500 dài 1990–2026 (NV-004 / NV-005 A)

Chạy 11/12/2026 tối (UTC+7) bởi bot VPS. Máy nhà không có D1 S&P dài hơn bản demo (chỉ US500Cash XM vài năm), nên dùng **^GSPC D1 (Yahoo) 02/01/1990–09/12/2026, 9.303 nến**; vàng dùng **GC=F D1 08/2000–12/2026**. Script giữ nguyên luật đóng băng (`he17_bt.py`, `ibs_rsi_filter.py`); chỉ sửa một điểm: **spread 0,40 và swap 1,578 USD/lot/đêm được co theo giá** (`× giá/giá cuối`) để chi phí giữ đúng tỷ lệ % như hiện nay. Bản không co giá (spread/swap cố định theo điểm) làm năm 1990s gánh swap ~0,4%/đêm → vô nghĩa, đã loại.

## Hệ 17 US500 (vốn danh nghĩa 10.000, không lãi kép)
| Giai đoạn | Lệnh | Lãi ròng | PF | Thắng |
|---|---|---|---|---|
| Toàn kỳ 1990–2026 | 234 | 17.290 | 2,98 | 79% |
| 60% đầu (đến 22/02/2012) | 132 | 11.514 | 3,54 | 80% |
| 40% sau (từ 2012) | **102** | 5.776 | 2,38 | 78% |
| Trước 2024 | 210 | 15.718 | 3,09 | 80% |
| Từ 2024 | 24 | 1.571 | 2,33 | 79% |
| 1990–2007 | 115 | 10.276 | 3,86 | 80% |
| 2008–2023 | 95 | 5.443 | 2,38 | 79% |
| 2016–2023 | 46 | 1.000 | **1,37** | 70% |

- DD tối đa 16,8% danh nghĩa (MC khối 50%/95%: 15,4% / 23,9%). Placebo p = 0,000 (cả khi lọc MA200).
- Chịu chi phí: spread x2 → 17.160 (PF 2,96); stop 10% → 16.600; bỏ swap → 20.899.
- Năm lỗ: 2004, 2011, 2018 (−847), 2019, 2020, 2022, 2023 — **2016–2023 yếu rõ** (PF 1,37).
- Trùng IBS: 194/234 lệnh vào khi IBS cũng đang mở; 42% ngày giữ lệnh trùng IBS; tương quan ngày 0,28, tháng 0,08.

**Kết luận hệ 17 US500:** lợi thế **có trước 2024** (không chỉ 2024+). Đạt mục 4 NV-003: 102 lệnh ở 40% cuối, PF 2,38. Rủi ro: lợi thế giảm dần theo thời gian (1990s PF 3,9 → 2016–23 PF 1,4) và trùng nhiều với IBS → thêm vào sổ chủ yếu là tăng cỡ lệnh IBS chứ không đa dạng hóa nhiều.

**Vàng (GC=F):** 134 lệnh, PF 2,07, IS/OOS 2,08/2,06 nhưng placebo p 0,048 (lọc MA 0,053), 2016–2023 PF 1,28 → yếu, **không đề xuất**.

## IBS US500 + RSI (1 lot cố định, đơn vị USD điểm; chia 60/40 tại 22/02/2012)
| Biến thể | Lệnh | Lãi | PF | DD | IS60 lãi/PF | OOS40 lãi/PF | Trước 2024 | Từ 2024 |
|---|---|---|---|---|---|---|---|---|
| A IBS một mình | 1374 | 4.219 | 1,44 | 510 | 895 / 1,23 | 3.324 / 1,57 | 2.959 | 1.259 |
| B25 (chỉ lệnh có RSI<25) | 221 | 1.519 | 2,50 | 353 | 443 / 3,13 | 1.076 / 2,34 | 753 | 766 |
| B30 | 315 | 1.141 | 1,60 | 510 | 400 / 1,90 | 741 / 1,51 | 591 | 549 |
| B35 | 401 | 1.550 | 1,68 | 510 | 347 / 1,56 | 1.203 / 1,73 | 766 | 784 |
| C 2x khi RSI<25 | 1374 | 5.113 | 1,49 | 636 | 1.179 / 1,30 | 3.933 / 1,60 | 3.252 | 1.861 |
| C 2x khi RSI<30 | 1374 | 5.068 | 1,45 | 1.021 | 1.213 / 1,29 | 3.855 / 1,55 | 3.368 | 1.702 |

- Kiểm ý nghĩa (lãi/lot lệnh có xác nhận − không xác nhận): RSI<25: +3,65, p 0,08 (IS p 0,07; OOS p 0,29). RSI<30/35: không ý nghĩa (p 0,31–0,61).
- **Kết luận:** lọc B làm mất ~2/3 lãi → **không đề xuất lọc**. Tăng cỡ C 2x khi RSI<25: lãi +21%, DD +25% (510 → 636), có ích ở cả trước 2024 và từ 2024 nhưng ý nghĩa thống kê yếu (p 0,08) → chỉ "có thể cân nhắc", không phải ưu tiên. RSI<30 làm DD gấp đôi → loại.

## Tệp
- `he17_result_dai_1990.json`, `ibs_rsi_result_dai_1990.json` (kết quả tóm tắt). Dữ liệu ^GSPC/GC=F tải lại được từ Yahoo, không đưa vào repo.
