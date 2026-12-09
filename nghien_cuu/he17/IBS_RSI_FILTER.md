# IBS US500 + xác nhận Connors RSI25: lọc lệnh hay tăng cỡ? (VPS, 09/12/2026)

Anh duyệt làm tiếp ("Uh test đi"). Chỉ nghiên cứu: không chạy Strategy Tester, không gắn gì, không đụng real.
Script: [`ibs_rsi_filter.py`](ibs_rsi_filter.py).

## Cách làm
- **IBS US500 (R6b) đúng spec demo** (`ban_giao/THONG_SO_BACKTEST_VPS_2026_12_05.md`): D1, chỉ mua, vào khi IBS nến vừa đóng < 0,2, MA200 tắt, thoát khi đóng cửa nến vừa đóng > đóng cửa nến trước đó, giữ tối đa 5 ngày, **1,0 lot cố định**.
- **Xác nhận RSI25** trên nến tín hiệu (nến vừa đóng): RSI(4, Wilder) < ngưỡng **và** Close > SMA200. Ngưỡng chính 25; thử thêm 30, 35.
- Dữ liệu: D1 `US500m` của terminal demo, 16/07/2019 → 07/12/2026 (2.271 nến, bỏ nến hôm nay). Chi phí: spread 0,40 điểm, swap mua −1,578 USD/lot/đêm (×3 thứ Sáu). Hoa hồng 0. Không lãi kép.
- Chia 60% đầu (→ 10/01/2024) / 40% cuối. Không có tham số để walk-forward thật.
- Biến thể: **A** IBS một mình. **B** IBS chỉ lấy lệnh có xác nhận (B25/B30/B35). **C** IBS cỡ 1 lot, 2 lot khi có xác nhận (C 25, C 30). **D** IBS bỏ lệnh khi RSI không xác nhận = trùng B, nên không tính riêng.

## Kết quả (USD, 1 lot IBS)
| Biến thể | Kỳ | Lệnh | Thắng | PF | Lãi ròng | Max DD | Lãi/DD |
|---|---|---|---|---|---|---|---|
| A: IBS một mình | toàn kỳ | 287 | 68,3% | 1,38 | +1.960 | 877 | 2,23 |
| | 60% đầu | 173 | 69,4% | 1,39 | +1.065 | 444 | 2,40 |
| | 40% cuối | 114 | 66,7% | 1,36 | +895 | 877 | 1,02 |
| B25: lọc RSI<25 | toàn kỳ | 52 | 75,0% | 3,11 | +1.148 | 238 | 4,83 |
| | 60% đầu | 24 | 62,5% | 1,25 | +107 | 238 | 0,45 |
| | 40% cuối | 28 | 85,7% | 9,98 | +1.041 | 122 | 8,53 |
| B30: lọc RSI<30 | toàn kỳ | 67 | 76,1% | 3,03 | +1.333 | 236 | 5,64 |
| | 60% đầu | 32 | 68,8% | 1,41 | +202 | 236 | 0,85 |
| | 40% cuối | 35 | 82,9% | 7,71 | +1.131 | 122 | 9,27 |
| B35: lọc RSI<35 | toàn kỳ | 83 | 72,3% | 2,31 | +1.299 | 273 | 4,75 |
| | 60% đầu | 41 | 68,3% | 1,50 | +292 | 261 | 1,12 |
| | 40% cuối | 42 | 76,2% | 3,49 | +1.007 | 273 | 3,68 |
| C: 2x khi RSI<25 | toàn kỳ | 287 | 68,3% | 1,49 | +2.773 | 896 | 3,09 |
| | 60% đầu | 173 | 69,4% | 1,36 | +1.110 | 601 | 1,85 |
| | 40% cuối | 114 | 66,7% | 1,64 | +1.663 | 896 | 1,86 |
| C: 2x khi RSI<30 | toàn kỳ | 287 | 68,3% | 1,51 | +2.959 | 896 | 3,30 |
| | 60% đầu | 173 | 69,4% | 1,38 | +1.187 | 601 | 1,98 |
| | 40% cuối | 114 | 66,7% | 1,67 | +1.772 | 896 | 1,98 |

Lưu ý: B có thể có **nhiều** lệnh xác nhận hơn số lệnh xác nhận trong A (B25: 52 so với 34). Lý do: khi bỏ một lệnh không xác nhận, IBS đang rảnh nên lấy được tín hiệu sau đó, trong khi ở A lệnh cũ vẫn đang mở. Vì vậy so sánh công bằng giữa "có xác nhận" và "không xác nhận" dùng các lệnh của A (bên dưới).

Lãi ròng theo năm: A: 2020 +277, 2021 +467, 2022 +390, 2023 −53, 2024 +16, 2025 +521, 2026 +341. B25: 2020 +16, 2021 +328, 2022 −166, 2023 −54, 2024 +196, 2025 +192, 2026 +636. C(25): 2020 +329, 2021 +711, 2022 +225, 2023 −120, 2024 +92, 2025 +630, 2026 +906.

## Kiểm ý nghĩa: lệnh IBS có xác nhận so với không xác nhận (lãi/lệnh trên 1 lot, các lệnh của A)
Bootstrap 20.000 lần (khoảng tin cậy 95% của hiệu) và hoán vị nhãn (p một phía).

| Ngưỡng | Kỳ | Lệnh có / không xác nhận | Lãi TB có xác nhận | Lãi TB không xác nhận | Hiệu | CI 95% | p hoán vị |
|---|---|---|---|---|---|---|---|
| 25 | toàn kỳ | 34 / 253 | +23,9 | +4,5 | +19,4 | [−4, +42] | 0,070 |
| 25 | 60% đầu | 15 / 158 | +3,0 | +6,4 | **−3,4** | [−37, +27] | 0,60 |
| 25 | 40% cuối | 19 / 95 | +40,4 | +1,3 | +39,1 | [+6, +73] | 0,056 |
| 30 | toàn kỳ | 49 / 238 | +20,4 | +4,0 | +16,4 | [−2, +35] | 0,071 |
| 30 | 60% đầu | 23 / 150 | +5,3 | +6,3 | −0,9 | [−27, +23] | 0,54 |
| 30 | 40% cuối | 26 / 88 | +33,7 | +0,2 | +33,5 | [+5, +63] | 0,059 |
| 35 | toàn kỳ | 67 / 220 | +14,7 | +4,4 | +10,2 | [−7, +27] | 0,15 |
| 35 | 60% đầu | 32 / 141 | +6,0 | +6,2 | −0,2 | [−21, +20] | 0,51 |
| 35 | 40% cuối | 35 / 79 | +22,6 | +1,3 | +21,2 | [−8, +51] | 0,14 |

## Đánh giá theo tiêu chí NV-003 (áp cho từng phương án)
| # | Tiêu chí | A | B25 | C 2x (25) |
|---|---|---|---|---|
| 1 | Lãi ròng > 0 toàn kỳ và giai đoạn mới | Đạt | Đạt (nhưng 60% đầu chỉ +107) | Đạt |
| 2 | PF ≥ 1,2 toàn kỳ, ≥ 1,1 giai đoạn mới | Đạt (1,38 / 1,36) | Đạt (3,11 / 9,98); 60% đầu 1,25 | Đạt (1,49 / 1,64) |
| 3 | DD ≤ 20% danh nghĩa 10.000, MC p95 ≤ 30% | DD 877 = 8,8% (MC chưa chạy) | 238 = 2,4% | 896 = 9,0% |
| 4 | ≥ 60 lệnh giai đoạn mới | Đạt (114) | **Trượt** (28; B30 35; B35 42) | Đạt (114) |
| 5 | Placebo p ≤ 0,10 | — | So nhóm có/không xác nhận: toàn kỳ 0,07, **60% đầu 0,60** | như B |
| 7 | Tương quan với IBS | — | B là tập con của IBS nên tương quan cao theo bản chất | C chính là IBS |

## Kết luận
- **Lọc lệnh (B/D): không đề xuất.** Toàn kỳ trông đẹp (PF 3,1, lãi/DD 4,8), nhưng gần như toàn bộ lợi thế đến từ 40% cuối (2024–2026). Ở 60% đầu, lệnh có xác nhận **không** tốt hơn lệnh không xác nhận (hiệu −3,4 USD/lệnh, p 0,60), và B25 chỉ lãi/DD 0,45 so với 2,40 của A. Bỏ 80% số lệnh IBS (287 → 52) cũng làm số lệnh giai đoạn mới dưới 60 (mục 4 trượt). Ngưỡng nới 30/35 cho cùng hình dạng.
- **Tăng cỡ 2x khi RSI xác nhận (C): chưa đề xuất, đưa vào danh sách theo dõi.** Toàn kỳ lãi +2.773 so với +1.960 của A (+41%), DD gần như không đổi (896 so với 877), lãi/DD 3,09 so với 2,23. Nhưng 60% đầu lãi/DD lại thấp hơn A (1,85 so với 2,40); cải thiện chỉ rõ ở 40% cuối. p ≈ 0,07 toàn kỳ, chưa đạt mức 0,10 một cách thuyết phục khi tách kỳ.
- Ý nghĩa: xác nhận RSI25 **không ổn định theo thời gian**. Cần thêm dữ liệu ngoài mẫu (log demo từ nay, hoặc lịch sử S&P dài hơn từ máy nhà) trước khi nói đến đổi cỡ lệnh IBS. Không đổi gì trên demo.
