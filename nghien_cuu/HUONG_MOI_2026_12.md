# Hướng mới 12/2026: còn mảng nào để thêm lãi? (máy nhà, 09/12/2026, giờ UTC+7)

Yêu cầu của Anh (09/12 16:12, không bắt buộc): tìm mảng chưa khai thác, phần tính nặng do máy nhà làm, VPS chỉ nhận kết quả. Anh không kỳ vọng nhiều, nên chỉ chạy sàng lọc rẻ bằng Python.

## Kết luận

- **Không có phương án khả thi.** Thêm 3 giả thuyết mới (7 phép thử), **không phép nào qua đủ cổng**. Không chạy MT5, không đề xuất gì cho demo.
- Gần như mọi hướng hợp lý trên mã có trên tài khoản cent đều đã thử (bảng kiểm kê dưới). Sổ 16 hệ hiện tại vẫn là phương án tốt nhất.
- Chỉ có một điểm đáng ghi: **H3c, mua US500 ngày trước lễ sàn Mỹ**, có lãi ở cả hai giai đoạn (PF 2,76 / 1,81) nhưng **không hơn placebo** (p = 0,11; Holm 0,77) và chỉ khoảng 8 lệnh/năm. Chỉ đưa vào danh sách theo dõi, không lên demo.

## 1. Kiểm kê: những gì đã thử (không test lại)

| Mảng | Nguồn | Kết quả |
|---|---|---|
| 12 hệ r5L (vàng, US500, dựa order-flow CME/COMEX) | cuoi_tuan 10, 14, 18 | **Đang chạy demo** |
| IBS US500 R6b | cuoi_tuan 11, 16 | **Đang chạy demo** |
| IBS vàng i25-h3-MA50 | cuoi_tuan 13 | **Đang chạy demo** |
| V19 Donchian55 vàng | cuoi_tuan 07 | **Đang chạy demo** |
| Mua US500 thứ Hai (DOW) | cuoi_tuan 15, 17 | **Đang chạy demo** |
| Lớp quản lý chung: trần, trailing, SL rổ, giữ tối đa, dừng ngày, tập con hệ, 9 cách chia lot (risk parity, vol-target, lãi kép…) | cuoi_tuan 06, 09, 10, 14 | Khoảng 15.000 cấu hình. Cấu hình hiện tại tốt nhất ngoài mẫu |
| EA13 (vàng, US500) | cuoi_tuan 05, 10 | Bỏ |
| 12 hệ và IBS sang 7 cặp FX | cuoi_tuan 12 | Lỗ cả khi chỉnh lại. 10/12 hệ r5L cần order-flow CME nên không chuyển sang mã khác được |
| 14 họ chiến lược (Donchian, TSMOM, MA cross, Bollinger, RSI2, pullback, vol breakout, chu kỳ, TOM…) trên 21 mã Exness | cuoi_tuan 15 | Khoảng 4.000 cấu hình, quanh mức tung đồng xu, không qua Holm |
| Liên thị trường (240 cặp lead-lag), cặp vàng/bạc, vàng với DXY/USDJPY/dầu | cuoi_tuan 15 | Loại (chỉ còn hồi quy ngắn hạn của chỉ số, đã nằm trong IBS) |
| ML gradient boosting walk-forward | cuoi_tuan 15 | Loại |
| Lọc chế độ cho IBS (biến động, ADX, VIX, Hurst, COT, USD…) | cuoi_tuan 15 | Loại |
| Giờ trong ngày H1, qua đêm, gap fill, FOMC, VIX>25, COT | cuoi_tuan 15 | Loại |
| Bạc, dầu, BTC, USTEC, US30 | cuoi_tuan 15 | Không có lợi thế sau phí, hoặc trùng US500 (tương quan 0,8–0,96) |
| IBS JP225, mua JP225 sau Dow giảm | cuoi_tuan 15, 16 | Loại vì không có trên tài khoản cent |
| Order-flow CME mở rộng, CPI/NFP, VIX/VVIX, lợi suất, funding BTC | cuoi_tuan 16 | Không có ứng viên đủ mạnh |
| ORB London vàng (V15, V16) | cuoi_tuan 02 | Bỏ |
| 11 hiệu ứng lý thuyết (Gotobi, fix London, pre-FOMC, TOM, close→open, nến 12:00 vàng, USDCAD 7–8, USDJPY sau fix, chữ V USD, mùa vụ vàng, tái cân bằng) | nghien_cuu/theory_catalog/KET_QUA_LO_THEORY.md | Không lên demo |

Những hướng **không test vì không có cơ sở** sau kiểm kê:
- Cặp spread vàng–US500: không có quan hệ kinh tế để đồng tích hợp, và lead-lag vàng đã không ổn định.
- Thêm lớp danh mục mới: đã quét khoảng 15.000 cấu hình.
- Chuyển r5L sang mã khác: phần lớn hệ phụ thuộc order-flow CME.

## 2. Ba giả thuyết mới (đăng ký trước)

Luật được đăng ký trước, commit trước khi chạy: [`huong_moi/DANG_KY_TRUOC_HUONG_MOI.md`](huong_moi/DANG_KY_TRUOC_HUONG_MOI.md) (commit 4aa6d216, bổ sung H3c ở commit 08772ba9 trước khi chạy H3c).
- Dữ liệu: M5 XM, US500 2016–11/2026, vàng 2014–11/2026.
- Chi phí: spread và swap Exness.
- Mốc chia giai đoạn: 01/07/2021.
- Cổng: G1 (lãi > 0 và PF > 1,10 ở cả hai giai đoạn), G2 (placebo p < 0,05), G3 (Holm trên 7 phép thử).

Ba giả thuyết:
- **H1**: intraday momentum US500 (Gao và cộng sự 2018). Lấy dấu của biến động từ 16:00 phiên trước đến 10:00 NY, rồi đánh theo dấu đó trong nửa giờ cuối, 15:30→16:00 NY.
- **H2**: cùng ý tưởng cho vàng theo phiên COMEX. Lấy dấu biến động 13:30 phiên trước → 09:00 NY, rồi đánh 13:00→13:30 NY.
- **H3**: hiệu ứng trước ngày lễ sàn Mỹ trên US500.

| Phép thử | Lệnh | Lãi (USD / 10.000 danh nghĩa) | PF | DD % | bp/lệnh | Cũ: lãi / PF | Mới: lãi / PF | Placebo p | Holm p | Đạt? |
|---|---|---|---|---|---|---|---|---|---|---|
| H1a US500 nửa giờ cuối | 2.225 | −5.878 | 0,73 | 58,8 | −2,64 | −3.316 / 0,68 | −2.562 / 0,78 | 1,00 | 1,00 | Không |
| H1b + cùng dấu nửa giờ trước | 1.147 | −2.140 | 0,80 | 21,5 | −1,87 | −1.562 / 0,70 | −579 / 0,90 | 1,00 | 1,00 | Không |
| H2a vàng 13:00→13:30 NY | 3.090 | −3.246 | 0,80 | 32,8 | −1,05 | −2.226 / 0,76 | −1.020 / 0,86 | 0,56 | 1,00 | Không |
| H2b + cùng dấu nửa giờ trước | 1.518 | −1.385 | 0,83 | 13,9 | −0,91 | −783 / 0,82 | −602 / 0,84 | 1,00 | 1,00 | Không |
| H3a giữ qua lễ (luật đăng ký sai thời điểm) | 69 | −2.145 | 0,43 | 23,8 | −31,1 | −743 / 0,52 | −1.402 / 0,37 | 0,99 | 1,00 | Không |
| H3b H3a + giảm 5 ngày | 22 | −827 | 0,46 | 9,7 | −37,6 | −157 / 0,63 | −670 / 0,39 | 0,96 | 1,00 | Không |
| **H3c ngày trước lễ (đúng bài gốc)** | 79 | **+1.293** | **2,08** | 1,9 | +16,4 | +612 / 2,76 | +680 / 1,81 | 0,11 | 0,77 | Không (qua G1, trượt G2/G3) |

Ghi chú:
- H1 và H2 lỗ cả trước phí, nghĩa là trên CFD không có intraday momentum, nếu có thì ngược lại. Đây chỉ là quan sát; mình không test chiều ngược lại vì như vậy là chọn luật sau khi đã thấy kết quả.
- H3c theo năm (bp): 2016 −59, 2017 −53, 2018 +272, 2019 +260, 2020 +119, 2021 +269, 2022 +203, 2023 +119, 2024 +90, 2025 +6, 2026 +67. Có 9/11 năm dương, nhưng lợi thế thu hẹp từ 2024. Mỗi năm chỉ khoảng 8 lệnh, lãi khoảng 1,3%/năm trên danh nghĩa 1×, và placebo ngày thường giữ 1 đêm cũng dương (+1,4 bp/lệnh). Không đủ để lên demo.

Mã: [`huong_moi/hm.py`](huong_moi/hm.py), dùng `eng_base.py` của lô theory, chạy ở `D:\theory_lo` trên máy nhà. Số liệu: [`HUONG_MOI_2026_12.csv`](HUONG_MOI_2026_12.csv).

## 3. Việc tiếp theo

- Không có việc cho VPS.
- Nếu muốn đào tiếp thì lợi ích dự kiến thấp. Hai hướng còn lại cần dữ liệu ngoài: lịch CPI/NFP chính xác và dữ liệu order-flow CME dài hơn. Đề xuất dừng ở đây và tập trung vận hành sổ 16 hệ.
