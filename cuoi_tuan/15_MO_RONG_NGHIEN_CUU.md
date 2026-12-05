# 15 — Mở rộng nghiên cứu: mã mới, thời điểm, chu kỳ, liên thị trường, phương pháp vào lệnh, ML, dữ liệu ngoài (05/12/2026 khuya, giờ Việt Nam)

## Tóm tắt (đọc cái này trước)
- **Đã thử ~4.000 cấu hình** trên **21 mã Exness** (XAU, XAG, XPT, US500, USTEC, US30, DE30, JP225, USOIL, UKOIL, BTC, DXY, 7 cặp FX chính, EURJPY, GBPJPY), 14 họ chiến lược + chu kỳ + liên thị trường + ML + VIX + COT + FOMC.
- Quy tắc: **chọn tham số chỉ trên IS (đến 31/12/2023), báo cáo OOS 01/2024–11/2026** (≈3 năm). So với **mua-giữ theo mức phơi nhiễm**, placebo vào ngẫu nhiên, bootstrap, hiệu chỉnh đa kiểm định Holm trên 587 lựa chọn.
- **Không ý tưởng nào qua được Holm 5%** khi tính toàn bộ 587 phép thử. Kết luận thật thà: phần lớn "phát hiện" là nhiễu hoặc ăn theo xu hướng tăng của tài sản.
- **2 ứng viên còn đứng vững** (+1 ứng viên phụ chưa MT5: mua JP225 sau ngày US30 giảm >0,5%, OOS +6.107 / PF 1,98) (qua IS + OOS + placebo + bootstrap + **MT5 Model 4 tick thật Exness**), đều tương quan ~0 với sổ 12 hệ:
  1. **Mua chỉ số Mỹ ngày thứ Hai** (US500, giữ 24 giờ từ đầu ngày thứ Hai). MT5 Exness 09/2025–11/2026: **+1.685 / PF 2,50 / DD 272 (2,3%) / 64 lệnh**; các ngày khác trong tuần trên cùng MT5: Thứ 3 +15, Thứ 4 −173, Thứ 5 −1.114, Thứ 6 −900.
  2. **IBS trên JP225 (Nikkei)** — cùng EA `BRAIN_IBS_R6b`, input i20-h3-MA50. MT5 Exness 09/2025–11/2026: **+2.228 / PF 2,55 / DD 1.037 (7,9%) / 30 lệnh**; 4/4 biến thể dương.
- **Đã kiểm và loại**: giữ qua đêm chỉ số Mỹ, gap fill, giờ trong ngày, chu kỳ FFT, ML gradient boosting, bộ lọc chế độ cho 2 hệ IBS, Donchian/TSMOM/MA cross trên mã mới, cặp vàng/bạc, VIX spike, COT, FOMC, BTC/dầu/bạc (không có lợi thế sau phí).

## 1. Dữ liệu và cách test
- Tick Exness công khai (ticks.ex2archive.com) → M1 bid + spread trung bình mỗi phút. Nến D1 kết thúc 17:00 New York.
- **Khớp lệnh**: tín hiệu tại giá đóng cửa D1, vào/thoát ở **giá giữa (mid) lúc 19:00 NY** cộng **nửa spread thực tế phút đó**. Lý do: bản đầu dùng giá mở cửa bid ngay sau rollover/mở cửa tuần — spread lúc đó rất rộng làm bid bị "lõm", tạo lãi giả (ví dụ "mua AUDUSD thứ Hai" OOS +2.895 → sau khi sửa còn +887). Mọi số dưới đây là bản đã sửa.
- Mỗi lệnh 10.000 USD danh nghĩa. Swap ước tính 1,5 bp/đêm (FX 0,5 bp, BTC 3 bp), thứ Tư ×3.
- IS = đầu dữ liệu → 31/12/2023 (vàng/bạc/AUD từ 2016; phần lớn từ 2019–2020; DXY từ 03/2021). OOS = 01/2024 → 30/11/2026.
- Mỗi (mã, họ, chiều) chọn 1 bộ có Sharpe IS cao nhất (≥15 lệnh IS) → báo cáo OOS. Cột "lưới OOS dương" = tỉ lệ toàn bộ lưới của họ đó có OOS > 0.

## 2. Bảng xếp hạng (top theo Sharpe OOS của bộ chọn trên IS)
| # | Ý tưởng | Mã | Tham số | IS net | OOS net | PF | DD | Lệnh | Vượt mua-giữ OOS | Kết luận |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | IBS vàng (đã duyệt demo) | XAUUSD | thr0,3 h3 MA50 | 2.630 | 4.396 | 2,69 | 552 | 84 | +3.243 | đang chạy demo (bản 0,25) |
| 2 | **Mua thứ Hai** | US500 | giữ 1 ngày | 4.460 | 3.370 | 2,07 | 466 | 152 | +2.420 | **ứng viên 1** |
| 3 | Mua thứ Hai | USTEC | giữ 1 ngày | 6.522 | 4.509 | 2,02 | 698 | 152 | +3.410 | cùng hiệu ứng (tương quan 0,96 với US500) |
| 4 | Mua thứ Hai | JP225 | giữ 1 ngày | 2.321 | 4.518 | 1,83 | 564 | 152 | +3.114 | cùng hiệu ứng |
| 5 | **IBS JP225** | JP225 | thr0,2 h1 MA50 | 1.471 | 3.552 | 3,06 | 408 | 61 | +2.951 | **ứng viên 2** (lưới OOS dương 100%) |
| 5b | Liên thị trường: mua JP225 hôm sau khi US30 giảm >0,5% hôm nay | JP225 | ngưỡng 0,5%, chỉ mua | 3.990 | 6.107 | 1,98 | 1.387 | 126 | dương | ứng viên 3 (chưa MT5; chọn sau khi xem bảng lead-lag → nguy cơ data-snooping) |
| 6 | Spread Brent/WTI hồi quy | UKOIL/USOIL | L60 z2 | 3.173 | 2.368 | 14,5 | 438 | 17 | — | **không tin**: PF phi thực tế, nghi do lệch ngày roll hợp đồng CFD |
| 7 | Mua thứ Hai | DE30 / US30 / GBPJPY | | 3.605 / 4.291 / 1.476 | 2.544 / 2.109 / 1.217 | 1,6–1,7 | 185–530 | 148–152 | dương | cùng hiệu ứng "thứ Hai risk-on" |
| 8 | Pullback trong xu hướng | US500 | đáy 5 ngày, trên SMA100 | 2.185 | 2.360 | 3,45 | 458 | 61 | +1.235 | yếu; tương quan 0,27–0,35 với IBS US500 (trùng hệ đang chạy) |
| 9 | RSI2 | US500 / USTEC / US30 | RSI2<10–20 | 2.736 / 6.370 / 2.108 | 3.185 / 3.840 / 2.226 | 2,7–6,5 | 970–1.790 | 42–63 | dương | trùng logic IBS US500, không thêm |
| 10 | Đầu tháng (TOM) | XAUUSD | ngày cuối + 3 ngày đầu | 2.905 | 2.885 | 2,64 | 1.282 | 36 | +1.661 | yếu (2021–2023 ≈ 0) |
| 11 | ML gradient boosting | XAU / US500 / USTEC | walk-forward năm | −1.021 / −2.768 / −2.201 | 4.717 / 3.749 / 4.656 | 1,6–1,7 | 990–2.560 | 120–170 | | **loại**: WF 2021–23 lỗ, OOS dương chỉ nhờ thiên mua trong năm tăng |
| 12 | Mua khi VIX > 25 | US500 | giữ 5 ngày | 1.932 | 2.314 | 17 | 969 | 11 | | quá ít lệnh, trùng IBS US500 |
| 13 | COT nghịch (MM net < phân vị 20%) | XAUUSD | | 1.080 | 1.352 | 2,81 | 1.296 | | | yếu |
| — | Giữ qua đêm (15:59 → 09:30 NY) | US500/USTEC/US30 | | −3.429 / −3.241 / −1.591 | 2.106 / 3.857 / 483 | 1,0–1,2 | 1.870–2.130 | 722 | | **loại**: IS lỗ sau spread + swap |
| — | Gap fill phiên Mỹ | 3 chỉ số | gap 0,2–0,6% | âm (6/6) | −1.415…+971 | | | | | **loại** |
| — | Giờ trong ngày (H1) | 21 mã | 45 giờ có \|t\|>2,5 IS | âm sau phí | 5/45 dương | | | | | **loại** (phí ăn hết) |

Tổng hợp theo họ (bộ chọn trên IS, 21 mã): chỉ **DOW** (27/42 dương, trung vị vượt mua-giữ +465) và **ML** (15/26, nhưng loại vì WF IS âm) có trung vị OOS dương. IBS 17/42, Donchian 15/61, TSMOM 16/42, MA cross 15/32, Bollinger 16/42, RSI2 16/42, Pullback 13/42, Vol breakout 31/63, FOMC 17/42, TOM 11/42, chu kỳ 30/63 — tức quanh mức tung đồng xu. Chi tiết: `mo_rong/ket_qua/selected.csv`.

## 3. Ứng viên 1 — Mua US500 ngày thứ Hai
- Luật: mua đầu ngày thứ Hai (server UTC 00:05), đóng sau 24 giờ (hoặc 21 giờ). Không SL/TP. 1 lệnh/tuần. EA mới `mo_rong/mt5/BRAIN_DOW.mq5` (có `InpDemoOnly`, magic mặc định 20261230 — chưa dùng ở đâu).
- Python theo năm (US500): 2019 −385, 2020 +3.898, 2021 +369, 2022 −201, 2023 +779, **2024 +74, 2025 +1.406, 2026 +1.890**.
- OOS 2024–26: bootstrap P(lỗ) = 0,2%; vượt 98,5% placebo cùng phơi nhiễm. Thứ Hai bán thì lỗ −4.310; các ngày khác mua đều âm hoặc ≈0 (IS và OOS) → không phải chỉ ăn theo đà tăng.
- Phân rã theo giờ NY của nến thứ Hai: lãi rải đều cả phiên Á, phiên Mỹ và tối — không dồn vào một khoảnh khắc (tránh lỗi dữ liệu).
- Lặp lại trên USTEC, JP225, DE30, US30, GBPJPY → hiệu ứng nhất quán, nhưng các chỉ số tương quan 0,8–0,96 nên **chỉ nên chọn 1** (US500).
- **MT5 Model 4 tick thật Exness, 09/2025–11/2026**: giữ 24h +1.685 / PF 2,50 / DD 272 (2,3%); giữ 21h +1.982 / PF 2,98; vào 06:00 +1.536 / PF 2,49. Kiểm chứng ngày khác: T3 +15, T4 −173, T5 −1.114, T6 −900.
- Danh mục 06–11/2026: sổ 14 hệ 33.484 / DD 1.147 → thêm Thứ Hai US500: 33.951 / DD 1.226. Tương quan PnL ngày: sổ 12 hệ 0,03, IBS US500 0,28, IBS vàng −0,01.
- Rủi ro: hiệu ứng lịch phổ biến dễ biến mất; 2022 âm; lãi IS dồn vào 2020. **Holm toàn bộ 587 phép thử: không đạt** — chỉ là ứng viên demo cỡ nhỏ.

## 4. Ứng viên 2 — IBS JP225
- Luật: dùng nguyên `BRAIN_IBS_R6b` trên JP225m D1: `InpIbsMax=0.20; InpDungMA200=true; InpMaPeriod=50; InpMaxHold=3; InpExitMode=1; InpDanhNghia=10000`.
- Python theo năm (h3): 2019 −43, 2020 +1.232, 2021 +59, 2022 −427, 2023 +123, **2024 +981, 2025 +866, 2026 +2.860**. Lưới 27 bộ IBS trên JP225: 100% OOS dương. Bootstrap P(lỗ) 0%; vượt 99,9% placebo.
- **MT5 Model 4 tick thật Exness (JP225m_EX mới nhập), 09/2025–11/2026**: i20-h3-MA50 +2.228 / PF 2,55 / DD 1.037; i20-h1-MA50 +1.091 / PF 1,59; i30-h1-MA50 +2.159 / PF 2,32; i20-h5-không MA +3.323 / PF 2,54. Python cùng kỳ cao hơn (+3.549) do khác cách dựng nến D1 (NY so với UTC) — tin số MT5.
- Danh mục: tương quan với sổ 12 hệ 0,03, IBS US500 0,17–0,30, IBS vàng −0,01…0,24; 06–11/2026 thêm vào: 34.706 / DD 1.147 (DD không đổi).
- Rủi ro: IS 2019–2023 yếu (+944 tổng), lãi dồn 2026 (Nikkei tăng mạnh). Swap JP225 trong tester là giả định (−7,5/lot/đêm). Cần xác nhận JP225m có trên demo Exness và đơn vị lợi nhuận (JPY hay USD).

## 4b. Ứng viên 3 (chưa xác nhận MT5) — mua Nikkei sau ngày Dow giảm
- Luật: nếu US30 (nến D1 NY) giảm > 0,5% → mua JP225 ở 19:00 NY, giữ 1 ngày. IS 2019–23: +3.990 / PF 1,39 / 201 lệnh; OOS 2024–26: **+6.107 / PF 1,98 / DD 1.387 / 126 lệnh**. Theo năm: 2019 +676, 2020 +1.141, 2021 +994, 2022 +285, 2023 +895, 2024 +11, 2025 +1.955, 2026 +4.141.
- Cùng họ "mua Nikkei khi giảm" với IBS JP225 (tương quan 0,36) → nếu chạy thì chọn 1 trong 2. Cần EA đọc 2 symbol; chưa viết.

## 5. Những gì đã kiểm và kết luận
- **Mã mới (Exness)**: bạc (spread trung vị ~21 bp/ngày — phí rất nặng), bạch kim, dầu WTI/Brent, BTC, USTEC, US30, DE30, JP225, EURJPY, GBPJPY, DXY. Ngoài JP225 và hiệu ứng thứ Hai, không mã nào cho hệ vượt mua-giữ ổn định ở OOS.
- **Chu kỳ / bước sóng**: phổ của giá là "nhiễu đỏ"; chu kỳ trội ~84 ngày ở mọi mã chỉ là giới hạn cửa sổ 252/3, không phải chu kỳ thật. Chu kỳ trội IS và OOS không trùng. Bộ lọc pha chu kỳ: 30/63 bộ OOS dương (≈ ngẫu nhiên).
- **Tự tương quan / tỉ số phương sai**: chỉ số Mỹ có ACF lag-1 âm cả IS (−0,15) và OOS (−0,11), VR20 OOS < 1 ở hầu hết mã → hồi quy ngắn hạn là có thật — chính là nền của IBS (đã khai thác).
- **Liên thị trường**: 240 cặp lead-lag D1, 16 cặp cùng dấu và |t|>2 cả IS lẫn OOS — gần như toàn bộ là chỉ số với nhau, đích nhiều nhất là JP225 (US500/US30/DE30/USTEC/bạc/BTC hôm nay tăng → JP225 hôm sau giảm), tức vẫn là hồi quy ngắn hạn của cổ phiếu toàn cầu. Lead-lag H1 không giữ được sang OOS. Vàng không có lead-lag ổn định với DXY/USDJPY/bạc/dầu. Cặp vàng/bạc hồi quy: OOS lỗ.
- **Bộ lọc chế độ cho 2 hệ IBS đang chạy** (biến động, ADX, VIX, Hurst/VR, dollar, COT, tỉ lệ vàng/bạc, thứ, FOMC): không bộ nào vừa tăng Sharpe IS vừa tăng lãi OOS. COT < 50% giảm DD IBS vàng (547 → 471) nhưng mất 1.564 lãi. **Giữ nguyên 2 hệ IBS**.
- **FOMC**: mua/bán ngày FOMC hoặc trước FOMC: không ổn định (17/42 dương).
- **ML**: walk-forward theo năm, embargo 7 ngày, ngưỡng cố định 0,55/0,45: độ chính xác OOS 47–55%; giai đoạn WF 2021–23 lỗ ở 8/13 mã → loại.

## 6. Còn chưa khai thác (nếu muốn đào tiếp)
- Dữ liệu CPI/NFP chính xác (trang lịch BLS chặn tải tự động) — mới làm FOMC.
- Order-flow (CME/COMEX) cho mã mới: bạc (SI), dầu (CL), Nikkei (NKD), DAX (FDAX) — đây là nguồn lãi của sổ 12 hệ, khả năng cao nhất có edge mới; cần nguồn MBO tương ứng.
- Cấu trúc kỳ hạn VIX (VIX/VIX3M), lợi suất trái phiếu, funding/OI của BTC — chưa có nguồn miễn phí ổn định trong phiên này.
- Intraday mean reversion M5–M15 trên chỉ số (chưa làm vì phí Exness Standard cao so với biên độ).
- VN-Index: Exness không có; cần dữ liệu riêng.

## 7. Đề xuất (chưa triển khai, không đụng VPS)
- Nếu Anh duyệt: chạy demo 2–3 tháng, **lot nhỏ**, trong cùng terminal demo Exness:
  1. `BRAIN_DOW` trên US500m (H1, `InpThu=1; InpGioVao=0; InpPhutVao=5; InpGioGiu=24; InpDanhNghia=10000; InpMagic=20261230; InpDemoOnly=true`).
  2. `BRAIN_IBS_R6b` trên JP225m D1 (`InpIbsMax=0.20; InpDungMA200=true; InpMaPeriod=50; InpMaxHold=3; InpExitMode=1; InpDanhNghia=10000; InpMagic=20261231; InpDemoOnly=true`) — cần kiểm JP225m có trên tài khoản demo.
- Magic 20261230/20261231 chưa trùng với 2026112901..99, 20261214, 20261219, 20261220, 20261221, 20261222.

## File
- `mo_rong/code/`: build.py (dựng D1/H1, khớp mid 19:00 NY), lib.py, fam_daily.py (14 họ), timing.py, overnight.py, cycles.py, cross.py, regime.py, ml.py, extdata.py (VIX CBOE, COT CFTC, FOMC Fed), deep.py, portfit.py, select_rank.py.
- `mo_rong/ket_qua/`: selected.csv (bảng xếp hạng đầy đủ 587 dòng), portfit.csv, regime_*.csv, overnight.csv, cycles_stats.csv, leadlag_*.csv, pairs.csv, ml.csv, hour_strat.csv, fomc_dates.csv.
- `mo_rong/mt5/`: BRAIN_DOW.mq5, mt5_model4_exness.txt (11 lần chạy Model 4).
- Máy nhà: tester `D:\cuoi_tuan\mt5_ex` (custom `JP225m_EX` mới nhập 09/2025–11/2026), báo cáo `X_mon_*`, `X_dow*_us500`, `X_jpIBS_*`; tick JP225 ở `E:\exness_ticks`.
