# 16 — Order-flow mở rộng, CPI/NFP, VIX/VVIX, lợi suất, funding BTC

Cập nhật: 2026-12-05 23:55 (UTC+7). Nghiên cứu, **không triển khai**. Mã + kết quả: [`orderflow_mo_rong/`](orderflow_mo_rong/).

## 0. Giới hạn: chỉ mã có trên tài khoản CENT

Theo Exness Help Center (trang "Standard Cent account", cập nhật 27/11/2026), cent có: FX (26 cặp), **XAUUSDc, XAGUSDc, USOILc, UKOILc, USTECc, US30c, US500c, BTCUSDc, ETHUSDc** (BTC/ETH và dầu chỉ trên MT5).
**Không có trên cent:** JP225, DE30 (DAX), XPT, DXY. Vì vậy **bỏ Nikkei/JP225 và DAX**. Ứng viên IBS JP225 ở file 15 cũng bị loại.
Bằng chứng tại chỗ trên máy nhà: repo chỉ thấy FX `...c`, XAUUSDc, US500c. Đã nhờ VPS liệt kê mã cent thật (tin MN-002 trên kênh).

## 1. Chi phí Exness thật (từ VPS, commit 9a6db0cf) đã áp vào mọi backtest mới

- Spread: dùng spread M1 thật (≈0,20 USD vàng, 0,40 điểm US500, khớp số đo).
- Swap long: vàng ≈1,29 bp/đêm (T4 ×3); US500 ≈2,15 bp/đêm (T6 ×3); swap short = 0.
- USTEC/US30 chưa đo: **giả định** giống US500.
- Stress chính mỗi lệnh vào: +0,30 USD vàng / +0,5 điểm US500 (USTEC +1,8, US30 +3). Kịch bản đuôi: 1 USD / 2 điểm.
- Hàm: `lib.pnl_exness`.

**Kiểm lại IBS US500 (IBS<0,2) với swap thật, OOS 2024–11/2026:**

| Giữ | IS 2016–2023 | OOS | OOS + stress | OOS đuôi | 06–11/2026 |
|---|---|---|---|---|---|
| 3 ngày | +6.575, PF 1,71 | +1.919, PF 1,55, DD 1.348 | +1.841 | +1.606 | −63 |
| 5 ngày | +7.053, PF 1,83 | +1.820, PF 1,51, DD 1.348 | +1.742 | +1.507 | −105 |

- Swap thật chỉ trừ khoảng 250 USD trên IS 8 năm.
- h3 và h5 gần như ngang nhau, không có lý do mạnh để đổi.
- IBS vàng i25-h3-MA50 với swap thật: OOS +3.557, PF 2,56, DD 551. Bản h5: +2.911, DD 939. **Giữ h3.**

## 2. Order-flow CME/COMEX → CFD Exness

**Dữ liệu tại chỗ** (Sierra .scid → m1 + footprint), chỉ lấy đoạn hợp đồng đã đủ thanh khoản:

| Hợp đồng | Từ ngày | CFD |
|---|---|---|
| SIZ6 | 25/08 | XAGUSDm |
| CLF7 | 21/09 | USOILm |
| MNQZ6 | 12/09 | USTECm |
| GCZ6 (để kiểm chứng) | 27/08 | XAUUSDm |

- Tất cả kéo đến 20/11/2026.
- **Không có dữ liệu NKD/FDAX.**
- Chia mỗi chuỗi làm đôi: nửa đầu là IS, nửa sau là OOS (OOS chỉ khoảng 1–1,5 tháng).
- Lưới: 122 tín hiệu (delta z, lệnh lớn g1/g2, imbalance, fz, absorption) × 8 lọc (4 phiên × ADX>20) × 7 cách quản lý (scalp, giỏ DCA không SL). Khoảng 6.800 cấu hình mỗi tài sản.
- Khớp lệnh ở nến M1 kế tiếp, có spread thật. Mỗi tầng 10k USD danh nghĩa.

**Kiểm chứng trên vàng:**
- Bản chép 3 họ r5L chỉ lặp lại được 1/3: imb_fade_30_2 có lọc ADX>20, giỏ: IS +826 / OOS +807.
- dz_fade_15_2 ldn: +1.363 / −1.365. g1_fade_30_2 scalp: +125 / −221.
- → Engine mới chỉ là xấp xỉ r5L, kết quả mang tính định hướng.

| Tài sản | % cấu hình OOS>0 | Top-20 IS → OOS>0 | Top-5 IS vượt placebo ≥95% |
|---|---|---|---|
| Vàng (đối chứng) | 40% | 15% | 1/5 |
| Bạc | 27% | 50% | 2/5: imb_fade_60_2 ldny giỏ (OOS +2.309); dz_fade_5_2.5 ldn giỏ (OOS +2.021) |
| Dầu | 43% | 35% | 2/5 (cùng một tín hiệu g2_mom_30_2.5 giỏ, OOS +2.107 / +2.235) |
| NQ→USTEC | 57% | 50% | 1/5: absorb_fade_5 ny giỏ (OOS +819) |

- Chuyển nguyên 3 họ r5L cố định sang bạc/dầu/NQ: 7/9 lỗ OOS.
- **Kết luận:**
  - Không có ứng viên. Có 6/20 ô vượt placebo, so với kỳ vọng ngẫu nhiên khoảng 1/20, nên có dấu hiệu.
  - Nhưng OOS quá ngắn, và giỏ không SL.
  - Triển khai còn cần feed SI/CL/MNQ trực tiếp, nghĩa là phải sửa VPS.
  - → Đưa vào danh sách theo dõi, thu thêm dữ liệu forward.

## 3. Ngày ra CPI/NFP (lịch BLS 2016–11/2026)

- 632 phép thử: 12 mã × 2 tin × 26 quy tắc (trôi trước tin, đà/đảo chiều 1/5/15 phút sau 08:30 ET giữ 15 phút–16:00, giữ cả phiên).
- IS khoảng 94 lần ra tin, OOS khoảng 33 lần.
- Chỉ 1 quy tắc có t>2 trên IS: vàng mua trước CPI, +1.254. OOS −263.
- Spread lúc ra tin làm mọi quy tắc trên bạc lỗ nặng.
- **Không có gì.**

## 4. VIX/VVIX, lợi suất UST, funding BTC

- 1.094 phép thử, không quy tắc nào qua Holm.
- Tỉ lệ nền: 70% quy tắc dương trên IS cũng dương trên OOS (chỉ số có xu hướng tăng).

**Họ "sợ hãi cao → mua chỉ số"** (VIX/VIX3M ≥ phân vị 80/90% IS, hoặc VVIX ≥ phân vị 90/80%; giữ 1/3/5/10 ngày):
- 56/56 cấu hình dương OOS, 52/56 dương IS, trên cả US500/USTEC/US30/DE30/JP225.
- Đây là họ duy nhất bền.
- Proxy chỉ dùng giá (biến động 5 ngày, drawdown 20 ngày) yếu hơn nhiều trên IS → cần dữ liệu VVIX thật.

**Ứng viên (có trên cent):** USTEC, VVIX ≥ 120,77 (phân vị 90% của 2016–2023) → mua ngày hôm sau, giữ 1 ngày.

| | IS 2016–2023 | OOS 2024–11/2026 (có stress) |
|---|---|---|
| USTEC | +5.246, PF 3,42, 47 lệnh | +3.931, PF 21,0, 22 lệnh, DD 425 |
| US500 | +3.131, PF 2,95 | +2.906, PF 13,9, DD 380 |

- 44% lãi OOS của USTEC đến từ tháng 4/2025.
- **MT5 Exness tick thật, US500m_EX 09/2025–11/2026:** +905, PF 16,57, 10 lệnh, DD 452 (4,2%). Python cùng cửa sổ: +1.026.
- Chưa có USTEC trong tester.
- **Ghép vào sổ 14 hệ (USTEC):**
  - 06–11/2026: +609, DD 266. Tương quan với sổ 0,11, với IBS US500 0,39. DD sổ giữ nguyên 1.152.
  - 2024–11/2026, ghép với 2 hệ IBS: tương quan 0,58 với IBS US500. DD ghép giữ nguyên 1.349.
- **EA:** `BRAIN_VVIX.mq5`, symbol USTECm (sau này USTECc), khung H1. Input: `InpNguong=120.77, InpNgayGiu=1, InpGioVao=0, InpPhutVao=5, InpTuoiToiDa=4, InpDanhNghia=10000, InpMagic=20261232` (đã kiểm tra chưa trùng), `InpDemoOnly=true`.
- **Chặn triển khai:** EA cần file `brain_vvix.csv` (CBOE VVIX_History.csv) cập nhật mỗi ngày sau 16:15 ET trên VPS. Đây là việc sửa VPS, chưa làm, chờ Anh chốt.

**Danh sách theo dõi (mẫu nhỏ):**
- BTC: mua khi tổng funding 7 ngày (Binance) ở 10% thấp nhất. IS +11.931 (23 lệnh), OOS +2.581 (9 lệnh).
- USDJPY: mua 5 ngày khi lợi suất 10 năm tăng 20 ngày ở 10% cao nhất. OOS +1.017 (11 lệnh), vượt mua-giữ +885.

## 5. Chưa làm / cảnh báo

- Chưa làm: scalp chỉ số M5–M15; MT5 trên USTEC; feed VVIX.
- Kiểm định nhiều phép thử: tổng cộng khoảng 29.000 cấu hình order-flow + 632 + 1.094. Không quy tắc nào qua Holm.
- OOS order-flow quá ngắn (1–1,5 tháng).
