# 12 — Thử 12 hệ r5L và IBS R6b trên các cặp FX (05/12/2026)

## 1. Cặp FX có dữ liệu
- **Kho tick Exness công khai** (ticks.ex2archive.com) có đủ **EURUSDm, GBPUSDm, USDJPYm, AUDUSDm, USDCADm, USDCHFm, NZDUSDm** (cả EURJPYm, GBPJPYm, EURGBPm), từ 01/2020 đến 11/2026.
- **Tester XM ở máy nhà**: chỉ có tick thật của EURUSD (p4/mt5_tay), nên không dùng làm chuẩn.
- Đã tải 7 cặp chính về box (M1 01/2020–11/2026) và về máy nhà (tick 08/2025–11/2026). Đã nạp thành 7 custom symbol `*_EX` trong `D:\cuoi_tuan\mt5_ex`: digits 5 (JPY là 3), contract 100k. Với cặp USDxxx, contract được quy về USD bằng giá trung vị OOS. Swap đặt bằng 0.

## 2. Cách làm (chống overfit)
- **IS** 01/2020–08/2025 (vàng và US500 tham chiếu: 01/2022–08/2025). **OOS = 09/2025–11/2026**, đúng cửa sổ yêu cầu. Chỉ chọn tham số trên IS (net/DD), rồi chạy một lần trên OOS.
- **Chuẩn hoá**: mọi lệnh (hoặc mỗi lớp rổ) ≈ **10.000 USD danh nghĩa**, cùng cửa sổ OOS, cùng mã nguồn cho FX, vàng và US500. So sánh bằng chỉ số không phụ thuộc lot: PF và net/DD. Spread lấy theo tick thật Exness Standard, cộng trượt giá 0,5 spread cho rổ. Chưa tính swap.
- **Monte Carlo**:
  - Bootstrap 5.000 lần chuỗi lệnh OOS, báo P(lãi) và phân vị 5%.
  - "Láng giềng": trung vị OOS của các cấu hình chỉ khác 1 tham số.
  - Tỉ lệ cấu hình trong lưới có OOS dương.
- **Lưới tham số**:
  - IBS: 600 bộ (ngưỡng 0,1–0,3; giữ 1–10 ngày; thoát kiểu 0/1; MA 0/50/100/200; mua, bán đối xứng hoặc cả hai).
  - g2: 864 bộ (gap 0,12–0,75 × ATR H1; chốt rổ 0,06–0,35 × ATR; số lớp 2–4; adx; phiên; có hoặc không có stop sau thang).
  - xs7: 600 bộ (SL 0,25–1,0 ATR; TP 0,5–2,0 ATR; giữ 15–120 phút; adx; phiên).
- **Xác nhận MT5 Model 4** (100% tick thật Exness): IBS R6b nguyên bản trên 7 cặp `*_EX`, truyền đủ input, lot cố định ≈ 10k danh nghĩa.

## 3. 12 hệ r5L: chuyển được gì
- **10/12 hệ không chuyển được**: x1, xs2, xs4, xs6, xs10, u2, u12, u13, up1 và up2 dùng order-flow của hợp đồng tương lai CME/COMEX (sweep, delta, imbalance, lệnh lớn, absorb). FX spot ở Exness chỉ có bid/ask, không có khối lượng hay phía khớp, nên không có dữ liệu tương đương.
- **Chuyển được 2 hệ, chỉ dùng giá**:
  - **g2** `lnor_break_trend` (phá biên mở cửa London 08:00–08:30 theo phía EMA55 H1), chạy bằng engine rổ r5L (engine2: thang DCA, chốt tổng, khoá cuối tuần). Gap và chốt được quy theo ATR.
  - **xs7** `day_ext_fail`, đã **bỏ bộ lọc delta d15** (nên đây là bản chế, không phải nguyên bản), chạy kiểu scalp SL/TP/giữ.
- **Tầng quản trị** (trần 0,20/6, trailing 1,5/1, lot đều) cần đủ 12 luồng lệnh, nên **không dựng lại được cho FX**. Không chạy.
- **Kiểm tra bản port**: cùng mã chạy trên **vàng Exness** cho g2 OOS **−1.563** (DD 11.829). Trong khi đó, g2 trong sổ (MT5 XM 06–11/2026) có lệnh đóng **+2.396**. Nghĩa là phần lãi của sổ không đến từ logic giá thuần mà cần cổng dữ liệu tương lai và tầng quản trị.

## 4. Kết quả OOS 09/2025–11/2026 (USD, ≈10k danh nghĩa/lệnh)
| Cặp | IBS R6b MT5 M4 | IBS R6b Python (PF) | IBS retune (PF, n) | MC P(lãi) retune | g2 tốt nhất IS → OOS | xs7 giá → OOS |
|---|---|---|---|---|---|---|
| EURUSD | −39 (PF 0,91) | −208 (0,84) | −114 (0,79; 33) | 29% | −2.212 (DD 3.515) | +94 (1,08) |
| GBPUSD | −44 (0,90) | −394 (0,67) | −436 (0,48; 37) | 5% | −1.944 | −476 |
| USDJPY | −179 (0,57) | −213 (0,78) | +24 (1,16; 13) | 61% | −5.433 | −244 |
| AUDUSD | −342 (0,61) | +114 (1,13) | +159 (2,20; 9) | 80% | −3.930 | −350 |
| USDCAD | −104 (0,68) | −69 (0,88) | −1.147 (0,23; 25) | 0% | −2.251 | −424 |
| USDCHF | −76 (0,82) | −294 (0,77) | −313 (0,68; 41) | 18% | −2.793 | −335 |
| NZDUSD | −289 (0,68) | +206 (1,22) | +24 (1,06; 11) | 53% | −6.044 | −966 |

Tỉ lệ cấu hình có OOS dương trong lưới:
- IBS: AUD 78%, NZD 40%, EUR 36%; các cặp khác 6–17%.
- g2: 0–15%.
- xs7: 0–2%.

**Baseline cùng cửa sổ** (cùng mã, cùng 10k):
- IBS R6b trên US500 Exness: MT5 M4 **+1.187 / PF 1,93**; Python **+1.291 / PF 2,56**.
- Baseline dài hạn: 6.692 / PF 1,44 / DD 2.105 (XM 2016–11/2026).
- Sổ 12 hệ: 32.787 / DD 1.401 / PF 2,34 (06–11/2026), tức khoảng 47 lần net/DD tính theo năm.

## 5. Kết luận
- **Không cặp FX nào thắng baseline.**
  - IBS R6b trên FX: âm ở cả 7 cặp khi chạy MT5 Model 4 tick thật. Ở bản Python chỉ AUD và NZD dương nhẹ (+114 và +206), thấp hơn khoảng 6 lần so với US500 cùng cửa sổ. Retune cũng không cứu được: cấu hình chọn theo IS đều gãy ở OOS, trừ AUD (+159, chỉ 9 lệnh, chưa đủ tin).
  - Phần r5L chuyển được (g2, xs7 bản giá) âm ở mọi cặp.
- **Ghi chú phụ**: cùng mã chạy trên **vàng** thì IBS lại dương ở OOS (R6b +1.385 / PF 1,61; plateau +1.897 / PF 2,05; 77% lưới OOS dương). Đây là ứng viên đáng thử tiếp, không phải FX.

## 6. File
- `fx_cac_cap/`: fxlib.py (đặc trưng), sim.py (rổ / scalp / IBS), engine2_fx.py (engine r5L, gap/chốt theo ATR), prep.py, sweep.py, ana.py, ana2.py, fx_best.csv, fx_ibs.csv.
- Máy nhà: `D:\cuoi_tuan\mt5_ex\xr\fx_r6b_*.ini`, `summary.txt` (dòng fxR6b_*), import `imp_*.set`.
