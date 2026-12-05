# VIỆC 2 — BẢNG SETUP VÀNG (XAU) VÀ SP500: ĐÃ TEST / CHƯA TEST

Lập 05/12/2026 (giờ Việt Nam, UTC+7). Chỉ chép số có sẵn trong repo `brain2` (báo cáo, kết quả backtest), cộng 3 phép đo nhanh mới trên log VPS đọc chỉ-đọc (mục 4). Chỗ nào chưa có kết quả thì ghi **chưa test**; không có số bịa.

Cách đọc nhanh:
- **Giữ** = đã qua kiểm tra, dùng tiếp. **Cần test** = có tín hiệu nhưng mẫu nhỏ hoặc chưa qua MT5 tick / ngoài mẫu. **Bỏ** = đo rồi, không có lợi thế sau phí.
- Số Python (nến OHLC) và số MT5 tick thật **hay lệch rất xa** (vàng hedge H1: Python lãi gấp ~4,5 lần; tay_v2 vàng: Python +15.930 nhưng MT5 −9.994). Ưu tiên số MT5 tick thật.
- Mẫu data order flow chỉ ~3 tháng (GC 71 phiên từ 20/08, ES 59 phiên từ 28/08) và 1 hợp đồng. Mọi con số loại này mới là ứng viên.
- Điểm CFD: 1 lot vàng = 100 USD/điểm; 1 lot US500 = 1 USD/điểm.

## 1. VÀNG (XAU)

### 1a. Setup đã test

| # | Setup | Nguồn (file / hệ) | Data | Kỳ test | Lệnh | Thắng | PF / RR | Max DD | Kết luận |
|---|---|---|---|---|---:|---:|---|---|---|
| V1 | **Set C London GC** (IB break 60′, bắt buộc stacked imbalance, 14:00–20:00 VN) | `xau_engine` / `thebrain-data/BAN_GIAO_QUY_TRINH_BAO_CAO_XAU.md` mục 6 | Order flow GC (engine cũ) | backtest cũ, không ghi kỳ | ~53 | không ghi | ≈ +0,40R sau phí | không ghi | **Giữ** (edge robust duy nhất trong engine). Mẫu nhỏ, cần đo lại trên MBO |
| V2 | Set C phiên Á | như trên | như trên | như trên | không ghi | không ghi | −0,37R | không ghi | **Bỏ** (đã tắt) |
| V3 | Nới IB break / retest mức / trailing | như trên | như trên | như trên | không ghi | không ghi | âm / không robust | — | **Bỏ** |
| V4 | CME FX (6E/6J/6B/6A/6C) order flow | như trên | — | — | — | — | không có edge | — | **Bỏ** |
| V5 | VANG_HedgeEMA H1 (đảo 2 ATR×1,5, lot 0,08) | `vang/ea/VANG_HedgeEMA.mq5`, `vang/bao_cao/MT5_DOI_CHIEU.md` mục 6 | MT5 tick thật 100%, GOLD.i, vốn 10.000 USD | 01/09/2025–12/10/2026 | 467 | 70,02% | PF 1,13 | 45,09% | **Giữ** (ứng viên). +13.051,52 USD. Số Python cao hơn ~4,5 lần: không tin số Python |
| V6 | VANG_HedgeEMA M15 (lot 0,16) | như trên | như trên | như trên | 1.497 | 66,40% | PF 0,97 | 100,10% | **Bỏ** (vỡ vốn, −10.004,64) |
| V7 | VANG_LuoiPhuc H1 (gỡ ×1,3, 2 bậc, lot 0,02) | `vang/ea/VANG_LuoiPhuc.mq5` | MT5 tick thật | như V5 | 819 | 74,36% | PF 1,08 | 26,93% | **Giữ** (lãi nhỏ +2.511,40; CAGR 22,33%) |
| V8 | VANG_LuoiPhuc H1 (nhân lot rổ ×1,5, lot 0,03) | như trên | như trên | như trên | 823 | 74,36% | PF 1,05 | 47,62% | **Cần test** (+2.837,23; DD gần gấp đôi V7, lãi chỉ hơn 13%) |
| V9 | tay_v2 vàng, mặc định (L0 0,01, K4, maxL 20, đóng lỗ 30%, ADX, delta15) | `phong_cach_tay/`, `vang/TRANG_THAI.md` | Python M1, XM; rồi MT5 p4 tick | Python Jun–Nov 2026: +15.930 USD / DD 31,08% / stress 11/11. MT5 tick 01/09/2025–27/11/2026 | 10.557 (MT5) | không ghi | PF 0,21 (MT5) | 99,94% (MT5) | **Bỏ** bản mặc định: MT5 −9.994,02, hết tiền 05/02/2026. Cả Python dài cũng cháy (−10.012,57) |
| V10 | tay_v2 vàng + `short_cap 0,04` + cooldown 20.000 nến | như V9 | Python | Jun–Nov: +9.959,63 / DD 21,74% / stress 15/15. Dài 2025.09–2026.11: +2.359,88 / DD 66,24% | không ghi | không ghi | không ghi | 21,74% (ngắn) / 66,24% (dài) | **Cần test**: OOS dài −1.543,99, spread×2 dài DD 93,34% (chưa đạt), chưa chạy lại MT5 |
| V11 | tay_HYB_AG vàng | `phong_cach_tay/bao_cao/` | Python + XM export | 2026 | không ghi | không ghi | — | 72,33% | **Bỏ** (−2.240,13; IS −4.071 / OOS +1.830; cháy gap 10/20%) |
| V12 | HYB+AG baseline (cổng nhồi/DCA/hedge) sang vàng | `vang/bao_cao/GIAI_DOAN_B_HYB.md` | Python M1 XM | Jun–Nov 2026 | không ghi | không ghi | không ghi | 57,62% | **Bỏ**: lãi +78,82 nhưng IS −1.925, spread×2 −751, DSR 0,00, cháy 2022 H1 (−18.154), stress 10/11 |
| V13 | HYB+AG + tín hiệu data (data_S_plus) | như V12 | như trên | như trên | — | — | — | 57,64% | **Bỏ** (−4.148; làm xấu hơn baseline) |
| V14 | Luật ưu tiên big30 > delta15 > mức, cắm vào HYB+AG | `sp500/UU_TIEN_HYB_SCALP.md` | GC tick | 2026 | không ghi | không ghi | không ghi | không ghi | **Bỏ** hiện tại: chỉ cộng mua +309,5, p 0,09, DSR 0,36, spread×2 vẫn âm |
| V15 | ORB London đơn giản (14:00–20:00 VN, SL 2 ATR / TP 4 ATR) | `vang/bao_cao/ORDERFLOW.md` | GC 1m Fxaurum | 20/08–27/11/2026 | 261 | 32,57% | PF 0,88 | 57,87% | **Bỏ** (−40,65% cả đoạn) |
| V16 | ORB London + chỉ vào khi sweep 5′ cùng chiều | như trên | như trên | như trên | 13 | 23,08% | PF 0,55 | 18,98% | **Bỏ** (mẫu 13, âm) |
| V17 | Donchian 20 + EMA55, H1, SL 2 ATR / TP 4 ATR (quét 4.148 tổ hợp) | `vang/bao_cao/QUET_TIN_HIEU.md` | XM GOLD.i H1, Python OHLC | 02/01/2014–12/10/2026 | 2.526 | 42,00% | PF 1,26 | 23,87% | **Cần test MT5 tick**. CAGR 83,35% (có swap 79,20% / DD 27,05%) do lãi kép 2%/lệnh. Các năm 2019–2024 lãi năm chỉ 0,12–13%. Mua giữ cùng kỳ: 10,07% / DD 28,76% |
| V18 | Fractal H1, SL 2 ATR / TP 4 ATR | như V17 | như V17 | như V17 | 3.371 | 42,27% | PF 1,36 | 31,14% | **Cần test MT5 tick** (CAGR 91,44% Python; cùng cảnh báo V17) |
| V19 | Donchian 55 H1, SL 1,5 / TP 3 ATR | như V17 | như V17 | như V17 | 2.011 | 43,96% | PF 1,40 | 36,36% | **Cần test MT5 tick** |
| V20 | RSI / Bollinger / z-score / SMA 50-200 / EMA 21-55 / Ichimoku (nhóm hồi quy và xu hướng chậm) | như V17 | như V17 | như V17 | 50–860 | 36–48% | PF 1,08–1,97 | 7–58% | **Bỏ** (phần lớn không đạt CAGR > 10%): vd. EMA 21-55 6,37%/58,27%, RSI 30-70 H4 5,72%/11,77% |
| V21 | Big trade cụm ≥50 hđ trong 60 giây (`cum50_60s`) | `vang/bao_cao/GIAI_DOAN_A.md` | GC 1m + bigTrades | 20/08–27/11/2026 | 290 | 50,3% (15′) | PF 1,10 (15′), 1,11 (60′) | không ghi | **Cần test** (+9.283 USD/15′ trên 1 lot, chưa có phép p) |
| V22 | VWAP từ chối | như V21 | như V21 | như V21 | 721 | 50,2% | PF 1,04 (15′) / 0,96 (60′) | không ghi | **Bỏ** (60′ âm) |
| V23 | Đảo sweep vol ≥5 (`sw_dao_v5`) | như V21 | flowRecs, chỉ 19–27/11 | 19–27/11/2026 | 6.473 | 50,5% | PF 1,01 / 1,03 | không ghi | **Bỏ** (sát 1,0 sau phí) |
| V24 | `ab_v8`, quét 1m, iceberg, cụm ≥20, `rule_diem_ge2` | như V21 | như V21 | như V21 | — | — | PF < 1 (ab_v8 chỉ 5′: 1,06) | — | **Bỏ** |

### 1b. Luật order flow GC kiểm theo bảng P1 (71 phiên GC 20/08–26/11/2026, phí vòng 0,30 điểm, vào mở nến CFD kế, ra sau 60′)

Nguồn: `sp500/P1_QUY_TAC_DATA.md` (c). 106 phép thử, kỳ vọng ~5 phép "có ý nghĩa" do may. ĐẠT = TB 60′ > 0, cả hai nửa > 0, p cùng chiều < 0,05, n ≥ 20.

| Luật | Lệnh | TB 60′ (điểm) | Thắng | PF | Nửa 1 / nửa 2 | p cùng chiều | Kết luận |
|---|---:|---:|---:|---:|---|---:|---|
| big30_theo (cụm mua/bán lớn 30′ vượt P95, theo chiều) | 506 | +1,59 | 52,6% | 1,33 | +0,04 / +2,98 | 0,000 | **Ngoài mẫu 30/11–04/12 KHÔNG xác nhận** (n37, −1,49, PF 0,80; mục 9b). Hạ về **chưa đủ bằng chứng** |
| big30_theo + delta15_theo | 387 | +2,01 | 52,1% | 1,42 | +0,58 / +3,17 | 0,000 | **Ngoài mẫu KHÔNG xác nhận** (n29, −1,05, PF 0,86; mục 9b) |
| big30_theo + vwap_cat_theo | 58 | +6,93 | 65,5% | 2,72 | +3,30 / +10,19 | 0,000 | **Cần test** (n nhỏ) |
| big30_theo khi POC đang ngược chiều | 34 | +7,91 | 62,5% | 6,05 | +7,96 / +7,85 | 0,000 | **Cần test** (n nhỏ) |
| big30_theo khi VWAP đang ngược chiều | 54 | +6,53 | 67,3% | 3,11 | +2,30 / +9,89 | 0,000 | **Cần test** |
| delta15_theo + vah_val_fade | 125 | +2,97 | 58,4% | 1,85 | +3,54 / +1,52 | 0,000 | **Ngoài mẫu: chỉ 4 lệnh (−5,29), không kết luận được** (mục 9b) |
| delta15_theo + vwap_cat_theo | 241 | +1,45 | 51,9% | 1,30 | +1,34 / +1,57 | 0,025 | **Cần test** |
| flow_ab_theo (absorption Fxaurum) | 99 | +2,62 | 53,5% | 1,57 | chỉ 1 tuần | 0,035 | **Cần test** (chưa có nửa 1) |
| oi_cum_cham_bat (chạm cụm OI lớn) | 21 | +3,54 | 66,7% | 1,98 | chỉ nửa 2 | 0,130 | **Cần test** (n 21, chưa đạt) |
| big30_nguoc (đảo chiều big30) | 506 | −2,19 | — | 0,68 | −0,64 / −3,58 | 1,000 | **Bỏ** (ngược lại với big30_theo là âm: nhất quán) |
| delta15_theo đơn | 1.281 | +0,13 | — | 1,03 | −0,04 / +0,32 | 0,145 | **Bỏ** đơn lẻ |
| cvd_phan_ky (phân kỳ CVD) | 2.455 | −0,20 | — | 0,96 | −0,29 / −0,11 | 0,270 | **Bỏ** |
| hap_thu (hấp thụ) | 691 | −0,79 | — | 0,83 | −0,34 / −1,27 | 0,895 | **Bỏ** |

Ở 1–5 phút mọi luật trên âm sau phí (biến động 1′ chỉ cỡ 1,7–1,8 điểm). Lợi thế chỉ hiện ở 30–60 phút.

## 2. SP500 (CFD US500; ES làm nguồn order flow)

### 2a. Setup đã test

| # | Setup | Nguồn | Data | Kỳ test | Lệnh | Thắng | PF / RR | Max DD | Kết luận |
|---|---|---|---|---|---:|---:|---|---|---|
| S1 | **IBS < 0,1 + SMA200, giữ 3 ngày, mua 15:50 NY**, đòn bẩy 5 | `sp500/ea/SP500_Lich.mq5` (CheDo=4), `sp500/BAO_CAO_2026-11-27.md` mục 5 | MT5 XM US500Cash, model 4/2 | 03/2017–26/11/2026 | 133 | không ghi | không ghi | 40,8% (số dư) | **Giữ**. CAGR 17,6%/năm, swap đã trừ −20.790 USD. Lân cận (ngưỡng 0,05–0,2, giữ 3–5 ngày) vẫn đạt; giữ 1–2 ngày không đạt. Tick thật 01/08/2025–26/11/2026: +42,9% (15 lệnh, DD 15,3%); 21/07/2025–26/11/2026: L5 +63,7%, DD 18,8% |
| S2 | IBS (model 2 giá mở nến, L5) | `sp500/TRANG_THAI.md` | MT5 XM | 2017–2026 | 134 | không ghi | không ghi | 52,7% (thả nổi) | **Giữ** (+43.974,69 USD / 10.000) nhưng DD thả nổi cao |
| S3 | TOM (mua ngày giao dịch cuối tháng, bán ngày thứ 3, đã sửa lịch NYSE), L5 | như trên | MT5 XM model 2 | 2017–2026 | 112 | không ghi | không ghi | 65,9% (thả nổi) | **Cần test**: +1.516,61 USD / 10.000 (yếu). Tick thật 08/2025–11/2026: +25,4% / DD 7,5% chỉ 12 lệnh |
| S4 | TOM + IBS 0,1 | `sp500/BAO_CAO_2026-11-27.md` 5a | MT5 tick thật | 01/08/2025–26/11/2026 | 27 | không ghi | không ghi | 15,3% | **Cần test** (+78,4%, chỉ 16 tháng, 27 lệnh) |
| S5 | Bắt đáy trong ngày (Open − 0,75 ATR, TP về Open) | như trên | Python HistData M5 (L15); MT5 tick (48 bộ) | 2017–2026 (Python); 08/2025–11/2026 (MT5) | 294 (Python) | không ghi | không ghi | 57,7% (Python L15) | **Bỏ**: Python 41,9%/năm nhưng MT5 tốt nhất chỉ +3,7%/năm DD 26,1% (34 lệnh); k=0,75 không SL: −43,2% |
| S6 | Qua đêm thứ Hai | như S4 | MT5 tick | như S4 | 64 | không ghi | không ghi | 36,2% | **Bỏ** (−27,4%) |
| S7 | swing_rsi2_L5 (lịch WF) | `sp500/TRANG_THAI.md` | MT5 XM, M1 OHLC (số TẠM) | 01/2020–11/2026 | 69 | không ghi | không ghi | 56,2% | **Cần test lại**: CAGR 15,5%. Lỗi phiên Python lệch 5 giờ, cần chạy lại bằng `du_lieu_utc.py` |
| S8 | RSI2 (walk-forward theo họ, L5) | `BAO_CAO_2026-11-27.md` mục 4 | Python HistData | WF 2020–2026 | không ghi | không ghi | không ghi | 62,6% | **Cần test** (26,1%/năm Python; chưa qua MT5) |
| S9 | Xoay vòng MA200; ORB / Judas / Sweep+FVG / CHoCH | `BAO_CAO_2026-11-27.md` mục 2 | CFD XM | 2026 | — | — | — | — | **Bỏ**. MA200 chỉ 4,6%/năm sau phí XM; ORB tick chưa chạy được (Dukascopy 429) |
| S10 | HYB+AG baseline US500 (nhồi/DCA/hedge) | `sp500/HE_XU_LY_LENH.md`, `vang/TRANG_THAI.md` | Python M1 XM | 01/06–26/11/2026 | không ghi | không ghi | không ghi | maxDD 575,97 USD | **Giữ** (lõi). +1.501,90 USD, spread×2 +1.461,06, stress 11/11. Mọi biến thể thêm tín hiệu data đều kém gốc (−71 đến −501) |
| S11 | tay_v2 US500 mặc định (`p1_union_es`) | `phong_cach_tay/`, `sp500/LOC_NGU_CANH_DANH_MUC.md` | Python M1 XM + ES | Jun–Nov 2026 | không ghi | không ghi | không ghi | 1,77% | **HẠ XUỐNG: CHƯA XÁC NHẬN trên MT5 tick (xem mục 9a)** — bản không lọc MT5 −322,88 / PF 0,39 trên cùng kỳ. Số Python: +657,83 USD, IS +148,21 / OOS +509,62. tay_v2 không lọc: +1.712,59 / DD 2,54% / sống 11/11. Bản ×1,5/×0,5: +920,39 / DD 1,81% / DSR 0,993 / stress 4/4. Bản lọc `p1_union_es` không chạy được trên MT5 (cần delta ES) |
| S12 | Danh mục HYB US500 + tay US500 + lệnh phụ | `sp500/STRESS_CHUNG_VON.md` | Python | Jun–Nov 2026 | không ghi | không ghi | không ghi | 4,59% | **Cần test MT5; thành phần tay_v2 US500 đã trượt MT5 (mục 9a)** nên coi số này là chặn trên phi thực tế: +3.119,31 USD, stress 11/11 trên vốn 10k (tệ nhất 45,22%) |
| S13 | Lệnh phụ 60′ US500 (union) | `LOC_NGU_CANH_DANH_MUC.md` | Python | Jun–Nov 2026 | không ghi | không ghi | không ghi | 1,49% | **Cần test** (+697,02, p 0,00 nhưng DSR 0,58) |
| S14 | tay_HYB_AG US500 | `phong_cach_tay/bao_cao/` | Python | 2026 | không ghi | không ghi | không ghi | 8,75% | **Bỏ** (−450,88; sống 10/11, gãy grind −35%) |
| S15 | Thêm filter order flow vào HYB+AG (chặn vào/DCA khi flow giảm) | `sp500/P1_QUY_TAC_DATA.md` giai đoạn B | ES tick 59 phiên | 01/06–26/11/2026 | — | — | — | — | **Bỏ**: big30 −48,47; delta15 −26,09; tổng hợp −23,32 (p 0,60–0,80). Bản 25 phiên (+97,61, p 0,02) không giữ được khi đủ 59 phiên |
| S16 | Thêm POC/VAH/VAL phiên trước vào vùng | như trên | như trên | như trên | — | — | — | 723,45–1.709,49 | **Bỏ** (DD xấu hơn baseline 575,97) |
| S17 | big30 hướng 30′ đầu phiên → giá 10:00–16:00 | `BAO_CAO_2026-11-27.md` mục 1 | ES 42 phiên | 21/09–25/11/2026 | — | — | rho 0,05 | — | **Bỏ** (p 0,75) |

### 2b. Luật order flow ES theo bảng P1 (59 phiên ES 28/08–25/11/2026, phí vòng 1,00 điểm, 62 phép thử)

| Luật | Lệnh | TB 60′ (điểm) | Thắng | PF | Nửa 1 / nửa 2 | p cùng chiều | Kết luận |
|---|---:|---:|---:|---:|---|---:|---|
| vah_val_pha (giá đóng vượt VAH/VAL phiên trước, đi theo) | 168 | +3,68 | 55,2% | 1,64 | +4,29 / +3,31 | 0,000 | **Cần test** (đơn lẻ vững nhất ES) |
| cvd_phan_ky + delta15_theo | 123 | +5,23 | 52,6% | 1,76 | +2,32 / +6,47 | 0,000 | **Cần test** |
| DIEM_trong_so ≥ 1,0 (điểm ưu tiên có trọng số) | 102 | +4,49 | 54,1% | 1,70 | +6,21 / +3,70 | 0,015 | **Cần test** (trọng số khớp trên nửa 1) |
| big30_theo + cvd_phan_ky | 60 | +5,56 | 60,8% | 1,85 | +8,94 / +4,52 | 0,005 | **Cần test** (n nhỏ) |
| big30_theo khi vah_val_fade đang ngược chiều | 23 | +15,60 | 80,0% | 13,63 | +5,22 / +18,20 | 0,000 | **Cần test** (n 23, đừng tin PF) |
| Luật ưu tiên big30 > delta15 > mức | 504 | +0,98 | 49,5% | 1,13 | +0,43 / +1,25 | 0,040 | **Bỏ** (mỏng sau phí) |
| vah_val_fade (đánh ngược VAH/VAL) | 158 | −5,33 | — | — | — | — | **Bỏ** (âm rõ) |
| vwap2sd_fade | — | âm | — | — | — | — | **Bỏ** |
| hap_thu (hấp thụ) | 71 | +1,05 | 51,5% | 1,24 | +2,30 / −4,23 | 0,245 | **Bỏ** |
| cvd_phan_ky, delta15_theo đơn | 728 / 479 | +0,50 / +0,75 | 48,4% / 46,9% | 1,08 / 1,10 | không đều | 0,020 / 0,040 | **Bỏ** đơn lẻ |

## 3. Hệ đang chạy thật: 12 EA `he_2911` trên demo Exness (log VPS, đọc chỉ-đọc)

Số backtest gốc của 12 hệ ("sách cân bằng") nằm ở máy research `E:\backtests`, **không có trong repo** nên ở đây chỉ ghi kết quả demo thật. Nguồn: `Common\Files\he2911\log_*.csv` (sự kiện `ra` = một deal đóng, đã cộng swap + hoa hồng), giờ server Exness (GMT+0). Một rổ có thể gồm nhiều deal. Kỳ đo: 01/12–04/12/2026, **chỉ 4 ngày**, lot ×1,5 (xem README `he_2911`). Max DD ở đây là DD của đường lãi tích lũy các deal đã đóng, không phải DD thả nổi.

| Hệ | Mã | Deal đóng | Thắng | Tổng (USD) | PF | Max DD (đóng) | Kết luận |
|---|---|---:|---:|---:|---:|---:|---|
| g2 (giỏ vàng) | XAUUSDm | 7 | 100% | +64,80 | — | 0 | **Cần theo dõi** |
| x1 (giỏ vàng) | XAUUSDm | 14 | 78,6% | +206,27 | 4,05 | 66,28 | **Cần theo dõi** |
| xs2 (scalp vàng) | XAUUSDm | 2 | 100% | +263,56 | — | 0 | **Chưa đủ mẫu** |
| xs4 (scalp vàng) | XAUUSDm | 11 | 81,8% | +550,48 | 4,93 | 70,28 | **Cần theo dõi** (hệ vàng tốt nhất 4 ngày) |
| xs6 (scalp vàng) | XAUUSDm | 3 | 0% | −262,40 | 0 | 262,40 | **Cần theo dõi** (3/3 thua) |
| xs7 (scalp vàng) | XAUUSDm | 3 | 100% | +155,22 | — | 0 | **Chưa đủ mẫu** |
| xs10 (scalp vàng) | XAUUSDm | 7 | 42,9% | −317,34 | 0,39 | 391,64 | **Cần theo dõi** (hệ xấu nhất) |
| u2 (giỏ US500) | US500m | 15 | 100% | +219,67 | — | 0 | **Cần theo dõi** |
| u12 (giỏ US500) | US500m | 8 | 100% | +137,35 | — | 0 | **Cần theo dõi** |
| u13 (giỏ US500) | US500m | 9 | 100% | +110,85 | — | 0 | **Cần theo dõi** |
| up1 (giỏ US500) | US500m | 12 | 83,3% | +156,21 | 3,95 | 52,96 | **Cần theo dõi** |
| up2 (giỏ US500) | US500m | 7 | 100% | +158,05 | — | 0 | **Cần theo dõi** |

Lưu ý: thời gian này giá vàng đi từ ~3.590 lên ~3.820 (xu hướng tăng mạnh), nên các hệ giỏ mua có lợi. 4 ngày chưa đủ để xếp hạng hệ; cần ≥ 4–6 tuần và cả đoạn giảm / đi ngang. Log chỉ có từ khi EA nạp lại 01/12; chưa kiểm tra có bị ghi đè khi nạp lại.

## 4. Ba phép đo nhanh mới (05/12/2026, log VPS đọc chỉ-đọc; không gửi gì, không sửa gì)

### 4a. Tín hiệu engine live vs giá CFD sau 15′ / 60′ (30/11 → 04/12/2026, ~4,4 ngày)

Nguồn: `engine_signals.csv` (XAU 836 tín hiệu; ES 546), giá CFD M1 Exness `cfd_XAU.pkl` / `cfd_US500.pkl`. Mức tính theo chiều tín hiệu, điểm CFD, **chưa trừ phí** (vàng ~0,30; US500 ~1,0), các tín hiệu chồng nhau nên không độc lập. Chỉ ghi nhóm n ≥ 3.

Vàng (giá đi từ ~3.590 lên ~3.820, nên mọi lệnh mua trông tốt, lệnh bán trông xấu):

| Tín hiệu | Cấp | n (60′) | TB 15′ | TB 60′ | Thắng 60′ | Ghi chú |
|---|---|---:|---:|---:|---:|---|
| BIG_TRADE_BUY | medium | 249 | +0,51 | +3,71 | 56% | |
| BIG_TRADE_SELL | medium | 247 | −0,48 | −5,30 | 42% | giá còn **tăng** trung bình +5,30 sau tín hiệu bán → không có thông tin hướng, chỉ là xu hướng |
| BIG_TRADE_BUY | strong | 61 | +1,11 | +3,50 | 66% | |
| BIG_TRADE_SELL | strong | 60 | +0,88 | −0,64 | 50% | giá tăng nhẹ +0,64 sau tín hiệu bán strong |
| SETUP_LONG | medium | 39 | −1,75 | −1,01 | 51% | |
| SETUP_SHORT | medium | 29 | +1,17 | +0,89 | 52% | |
| DELTA_DIV_BULL / BEAR | strong | 33 / 33 | −1,87 / +0,66 | −5,61 / −2,19 | 36% / 36% | âm cả hai |
| IB_BREAK_UP | medium | 5 | +6,52 | +13,90 | 60% | n 5, chưa kết luận |

US500 (ES):

| Tín hiệu | Cấp | n (60′) | TB 15′ | TB 60′ | Thắng 60′ |
|---|---|---:|---:|---:|---:|
| BIG_TRADE_BUY | strong | 39 | +3,08 | +5,14 | 51% |
| BIG_TRADE_SELL | strong | 31 | +1,31 | +1,57 | 65% |
| BIG_TRADE_BUY | medium | 132 | −2,12 | −2,75 | 42% |
| BIG_TRADE_SELL | medium | 147 | +0,03 | +0,47 | 64% |
| SETUP_LONG | medium | 22 | +2,78 | +4,96 | 59% |
| SETUP_SHORT | medium | 19 | +0,72 | −0,20 | 53% |

Kết luận 4a: bản live 4 ngày **không** xác nhận big trade "medium" có hướng (vàng: sau bán giá vẫn tăng; ES: mua medium âm). Chỉ "strong" ở ES có vẻ đúng hướng ở 15′ (mua +3,08, 73% thắng n 41; bán +1,31, 64% n 42), cần tích lũy thêm vài tuần mới đáng tin. Khớp với bảng P1: big30 là ứng viên chứ chưa đạt.

### 4b. Tường GEX (call wall / put wall) vs giá GC kế tiếp

Nguồn: `walls_history` (454 ảnh chụp 10 phút/lần, 01/12 00:13 → 05/12 04:55 UTC+7), tường tính từ `fxa_levels` (đơn vị giá GC). Sự kiện = GC cách tường ≤ 3 hoặc ≤ 6 điểm, giãn cách ≥ 60 phút, đo thay đổi giá sau 60 phút.

- Chạm **call wall**: 5 lần (cả ngưỡng 3 và 6 điểm), cả 5 lần gamma dương. Đánh ngược tường (bán) sau 60′ trung bình **−16,88 điểm, 0/5 thắng**: giá phá qua tường trong đà tăng ~3.600 → ~3.822.
- Chạm **put wall**: 0 lần (giá không xuống tới).
- Kết luận: n = 5 và chỉ một chế độ thị trường (xu hướng tăng) → **chưa test được**. Gợi ý nhẹ: trong xu hướng mạnh, call wall là điểm phá, không phải điểm bán. Cần ≥ 3–4 tuần ảnh chụp và cả giai đoạn đi ngang / giảm.

### 4c. Còn lại chưa chạy (tiết kiệm hạn mức)

- `tg_full.jsonl` (140 KB) và zonewatch log (số lần chạm vùng, giá sau chạm 15′/60′): chưa đo.
- Kho MBO Telegram (ES/GC/NQ theo giờ): chưa tải, chưa test (xem mục 6).

## 5. Chưa test (không có số trong repo, không bịa số)

| Setup / nguồn | Vì sao chưa | Cách test gợi ý (rẻ → đắt) |
|---|---|---|
| Options walls / GEX / gamma flip làm bộ lọc vùng (OTL, `fxa_levels`, `walls_history`) | Lịch sử chỉ từ 01/12 (454 ảnh); OptionsDb GCZ6 9,59 GB chủ yếu 19–20/11, chưa đọc ra OI / wall; không có dữ liệu quyền chọn ES; OTL không có lịch sử / API | Tiếp tục lưu `walls_history`; sau ≥ 3–4 tuần chạy lại 4b theo chế độ GEX dương / âm; thử dựng GEX từ OptionsDb GCZ6 |
| Big trade **quyền chọn** (OTL: LC/SC/LP/SP) | Không có dữ liệu lịch sử; tài liệu nội bộ ghi "print lớn đơn lẻ trên vàng không có bằng chứng dự báo GC" | Lưu bài OTL theo giờ, test sau 4–6 tuần |
| **MBO order flow** (kho Telegram, ES/GC/NQ theo giờ, ghi từ ~01/12, hổng 03/12 20:02–04/12 14:02) | Chưa tải về máy nhà; chưa có luật nào dựng trên MBO (spoof / iceberg / book imbalance thật) | Tải 1–2 tuần data về máy nhà, dựng book imbalance + absorption thật rồi test như bảng P1; cần hàng chục phiên |
| Combo **tường GEX (bộ lọc vùng) + trigger order flow** (big30 / delta15) | Cả hai nửa đã có riêng lẻ nhưng chưa ghép vì thiếu lịch sử tường | Khi đủ tường, test "big30_theo chỉ khi giá trong ±X điểm của tường" so với big30_theo thường |
| `av2` (alerts v2: nhịp bias 15/30′, 2 lần đọc, nghỉ 60′), `zonewatch` (📍 chạm vùng) | Là hệ cảnh báo, chưa có thống kê chất lượng vùng | Dùng log chạm vùng + giá sau 15/60′ (mục 4c) |
| `macro_filter` (VIX / DIX / GVZ / DGS2) log-only; `shadow_v13` | Chỉ ghi log, chưa so với kết quả | Sau 4–6 tuần log |
| `real_trend` (trailing + mua đuổi + nhồi lùi vàng), `real_dca4`, `real_hedge2` | Không backtest. Chỉ có kết quả thật 1 tuần xu hướng tăng; rổ mua không SL nên rủi ro khi giá đi ngược chưa được đo | Mô phỏng trên M1 CFD qua cả đợt giảm 2022 H1 và gap; so với V9/V10 |
| Fxaurum flowRecs (sweep / iceberg / stop-cascade) với **nửa 1** | Gateway chỉ ghi khi chạy live, mẫu 1 tuần | Chạy tiếp, đo sau ≥ 4 tuần |
| ATAS / Bookmap, đánh giá data Rithmic | Việc 1: chờ Rithmic nối lại thứ 2 | — |
| US500c Exness (mã real), bộ trailing / nhồi cho US500 | Anh chưa trả lời | Chờ Anh |
| Vàng V17–V19 (Donchian / fractal H1) trên MT5 tick | Chỉ có Python OHLC; bài học V5/V9: Python lệch nhiều | Chạy MT5 p4 tick 2025.09 → nay với lot cố định, so Python |
| V10 (short_cap 0,04) trên MT5 tick | Đã nêu "chưa test lại MT5" | Chạy lại MT5 cửa sổ đầy |

## 6. Nguồn học phối hợp (setup nào ghép được với nhau)

Dựa trên số trong mục 1b / 2b / 4; phần "chưa test" là giả thuyết, không phải kết luận.

1. **Big trade 30′ (big30_theo) làm hướng chính, đứng trên mức giá.** Cả vàng và ES đều cho: đi theo big30 ngay cả khi POC / VWAP / VAH-VAL đang ngược (vàng: +6,53 / +7,91 điểm, ES: +15,60 điểm, n nhỏ), còn đảo chiều big30 thì âm (vàng −2,19). Khớp luật ưu tiên big30 > delta15 > mức. Test tiếp: big30 làm **cổng hướng**, mức / tường chỉ làm điểm vào và SL.
2. **delta15 + mức giá.** Vàng: delta15_theo + vah_val_fade +2,97 (hai nửa +3,54 / +1,52), + vwap_cat_theo +1,45. ES: cvd_phan_ky + delta15_theo +5,23. delta15 đơn lẻ gần 0 — chỉ có giá trị khi có mức xác nhận.
3. **Tường GEX / VAH-VAL: dùng để phá, không để fade.** ES: vah_val_pha +3,68 nhưng vah_val_fade −5,33. Vàng: 5/5 lần call wall bị phá trong đà tăng (4b). Giả thuyết: tường là mốc breakout khi gamma dương + xu hướng; fade chỉ khi đi ngang. Chưa test.
4. **Options walls (lọc vùng) + order flow (trigger) + hệ xử lý lệnh.** Quy trình đề xuất: tường chọn vùng → big30 / delta15 cùng chiều xác nhận → vào theo `HE_XU_LY_LENH` (rổ nhỏ, SL cứng ngoài tường, đóng rổ theo ATR). Lý do: V12/V13 cho thấy gắn tín hiệu data vào cổng nhồi / DCA làm xấu hơn baseline; nên dùng data cho **điểm vào**, giữ cổng quản lý rủi ro riêng.
5. **Hệ quản lý rủi ro tách khỏi tín hiệu.** Bài học chung (V9, V12, S10, S12): nhồi / DCA / hedge là phần dễ cháy vốn khi gap hoặc xu hướng một chiều (gap vàng +10/+20% làm DD 92–118%). Trần số lệnh, `short_cap`, đóng lỗ rổ theo % equity và khóa DCA khi ADX ngược cần kiểm trên MT5 trước khi gắn với bất kỳ tín hiệu mới nào.
6. **Chế độ thị trường.** Nhiều kết quả "đẹp" nằm ở đoạn xu hướng tăng 2025–2026 (4 ngày demo, 4b, các hệ giỏ mua). Mọi setup cần được chia theo giai đoạn (tăng / giảm / đi ngang) trước khi nâng lot.
7. **Lịch IBS / TOM (US500) không tương quan với order flow trong ngày.** Là chân độc lập, giữ nhịp vài lệnh mỗi tháng, ghép được với tay_v2 US500 vì khung thời gian khác nhau. Chưa có phép đo tương quan P&L giữa hai hệ.

## 7. Tài sản khác đáng thử trên CFD (không ETF)

Chỉ dùng số đã có trong repo (`reports/BANG_TAI_SAN.md`: 159 mã, đo mùa vụ có tính spread thật) và các báo cáo hieu_chuan (G06–G08). Phần "đề xuất" chưa có số.

**Có dữ liệu trong repo (cần test thêm bằng quy trình 7 bước):**
- **US100 (Nasdaq, `YH_NASDAQ`)**: xu hướng (Hurst 0,63), spread ~0,94 bps, mùa vụ M2 / M3 đạt (7–18 bps). Có thể dùng **NQ** đang ghi MBO trên VPS để test order flow giống ES.
- **DAX / GER40 (`YH_DAX`, `XM_GER40CASH`)**: spread 0,95–1,22 bps, mùa vụ M1 / M2 đạt (8–23 bps), biến động lớn (ATR ~1,3%/bar). Chưa có nguồn order flow trong repo.
- **USDJPY, EURUSD, GBPUSD**: mùa vụ đạt sau spread thật (4–10 bps), USDJPY / EURUSD thiên xu hướng (Hurst 0,60). Phù hợp hệ breakout H1/H4 hơn lưới.
- **Lưu ý đã đo:** lưới trên cặp chéo FX (AUDCAD) lỗ −2,9 đến −3,4%/năm (G06, mẫu 2018–2023, độ phủ data 2023 thấp), lưới 5 tài sản không có hệ nào qua cổng (g07), Breakout5 EURUSD lãi +26,8%/năm nhưng DD 95%. Do đó ưu tiên **chỉ số và vàng** hơn FX chéo.

**Đề xuất (chưa có số trong repo):**
- **Dầu WTI (CL)**: Rithmic có CL (có mục roll CLG7 trong ghi chú), nhưng chưa test gì.
- **Bạc (SI) và bạch kim**: tương quan với vàng, chưa có data / số trong repo; thử như bản sao của V1 / big30.
- **US30 (Dow, YM) và Russell (RTY)**: cùng họ ES, test big30 / vah_val_pha cùng quy trình; chưa có số.
Mọi mã mới cần: (1) data tick / MBO từ Rithmic ít nhất vài tuần, (2) quy đổi basis CFD tại từng thời điểm (vàng: +20 đến +61 theo tuần, không dùng số cố định), (3) phí thật Exness / XM, (4) đối chứng ngẫu nhiên như P1.

## 8. Thứ tự việc tiếp theo (cho acc sau)

1. Khi đủ ≥ 4 tuần: chạy lại 4a / 4b trên `engine_signals`, `walls_history`, log demo `he_2911`, tách theo chế độ giá. Các file này nằm trên VPS (đọc chỉ-đọc).
2. Tải MBO từ kho Telegram về máy nhà, dựng luật MBO thật, test theo quy trình P1 (đối chứng 200 lần, hai nửa, phí thật).
3. MT5 tick cho V17–V19 và V10; MT5 tick cho tay_v2 US500 (S11).
4. Ghép "big30 làm hướng + mức làm vị trí vào" trong một engine (EA thứ 13, việc 3), với hệ quản lý rủi ro tách riêng.
5. Cập nhật file này khi có số mới; mục nào chưa có số vẫn giữ "chưa test".

## 9. KẾT QUẢ BỔ SUNG (05/12/2026 ~13:30, giờ Việt Nam): hai khoảng trống quan trọng nhất

### 9a. tay_v2 US500 trên MT5 tick thật (máy nhà, XM, không đụng VPS / tài khoản thật / `E:\brain2_grok`)

- Cách chạy: sao chép slot `E:\mt5_tester\p4` (không kèm Tester / logs) sang bản riêng `D:\cuoi_tuan\mt5_tay` (khác slot của EA13 và IBS R6; **không** dùng p6 vì Bases của p6 là junction tới `E:\brain2_grok\shared_bases`). Strategy Tester model 4 (every tick, real ticks), `US500Cash#`, M1, 01/06/2026–26/11/2026, vốn 10.000 USD, đòn bẩy 1:500, 100% real ticks (13.019.256 tick, 175.746 nến). Mỗi lần chạy khoảng 1 phút. Spread và swap do tester XM tính (swap thật có, hoa hồng 0).
- EA: `VANG_TayV2.ex5` (v1.02, không đổi mã), tham số = mặc định Python US500 (`P_v2("US500")`): L0 0,10, K 5, TP 6,53, khe DCA 8,32, hedge 80 điểm, maxL 20, maxH 10, không bộ lọc rủi ro. Hedge là xấp xỉ (EA dùng hfrac 1,0 × lot chính, Python dùng 5 × 0,10 cố định). Bộ lọc `p1_union_es` (+657,83) cần delta ES nên **không chạy được trên MT5**; chỉ đối chiếu được bản không lọc (Python: +1.712,59 / DD 2,54%).

| Biến thể (MT5 tick, cùng kỳ) | Lãi ròng | PF | DD vốn tối đa | Lệnh | Python cùng cấu hình |
|---|---:|---:|---:|---:|---|
| Mặc định (maxL 20, khe 8,32) | **−322,88** | 0,39 | 577,48 (5,75%) | 1.898 | +1.712,59 / DD 2,54% |
| maxL 10 | −336,05 | 0,37 | 585,45 (5,83%) | 1.882 | +2.023,60 / DD 1,57% |
| khe DCA 4,0 | −313,11 | 0,57 | 727,26 (7,19%) | 2.616 | +2.760,85 / DD 4,09% |
| maxL 10 + khe 4,0 | −721,05 | 0,18 | 1.046,65 (10,42%) | 2.208 | không có |

- Bản mặc định: thắng 98,74% (1.874 / 1.898), lãi TB 0,11, lỗ TB −22,02, lỗ lớn nhất −73,65. Lệnh đã đóng trước giờ kết thúc: **+118,24 USD** (đã trừ swap −147,90). Phần âm đến từ **rổ mua 6 lệnh vẫn mở khi hết kỳ test** (giá đi từ khoảng 7.840 xuống 7.173): −441,12 USD tại 25/11 23:59. Đúng kiểu rủi ro "thắng nhỏ nhiều lần, một rổ kẹt".
- Spread / swap thật: swap tổng −147,90 USD trên 1.898 deal (Python dùng swap −1,24 / +0,17 mỗi lot-đêm); bản mặc định trên MT5 không có lệnh nào dương đủ để bù rổ kẹt.
- **Verdict: tay_v2 US500 KHÔNG xác nhận trên MT5 tick.** Cả bốn biến thể lỗ trong khi Python lãi. Nguyên nhân khả dĩ: EA không giống Python 1-1 (hedge, thứ tự giá trong nến, bộ lọc ES thiếu), swap thật cao hơn giả định, và kỳ test kết thúc đúng lúc rổ kẹt chưa đóng. Không nâng lot, không đưa vào danh mục thật; cần chạy lại với kỳ test kết thúc khi phẳng và đối chiếu từng rổ giữa Python và MT5 trước khi dùng.
- Phạm vi: chỉ 5,5 tháng, một cấu hình gốc. Chưa test Python-vs-MT5 trên 2022 hay giai đoạn giảm dài.

### 9b. big30 / delta15 ngoài mẫu trên data GC mới (30/11–04/12/2026)

- **Khác kế hoạch:** kho MBO Telegram **không tải** được: file chỉ lấy được bằng bot token trong cấu hình VPS (`tg_config.json`), mà theo luật cứng không được đọc thông tin xác thực. Thay bằng **tick GC đã ghi sẵn trên VPS** (`GCG7.COMEX.scid`, 499.688 bản ghi, từ 30/11 17:46 đến 05/12 04:59 giờ Việt Nam, đủ chiều mua/bán chủ động), tính trực tiếp trên VPS (script đọc chỉ-đọc, vài giây, không ghi file). Đã **loại khoảng hổng 03/12 20:02–04/12 14:02** và mọi cửa sổ 15/30 phút chạm nó.
- Giá vào / ra: nến M1 CFD Exness XAUUSDm (open nến kế, ra sau 60′), phí 0,30 điểm, giãn cách 15′ trong phiên, ngưỡng cố định lấy từ mẫu cũ (`meta_GC.json`: big30 199, delta15 227). Lớn = một bản ghi ≥ 5 hợp đồng. Đối chứng ngẫu nhiên 300 lần cùng giờ.
- **Sai khác so với bản gốc:** nguồn là scid chứ không phải aggTrades Fxaurum (có thể gộp lệnh khác nhau); hợp đồng GCG7 thay vì GCZ6; phiên 30/11 thiếu phần Á; VAH/VAL chỉ tính được cho 2 phiên (02/12, 03/12) nên bài delta15 + vah_val_fade chỉ có 4 lệnh.

| Luật | n (OOS) | Thắng | TB 60′ (điểm sau phí) | PF | Nửa 1 / nửa 2 | p cùng chiều | Mẫu cũ (P1) |
|---|---:|---:|---:|---:|---|---:|---|
| big30_theo | 37 | 40,5% | **−1,49** | 0,80 | +0,07 / −2,96 | 0,567 | n506, +1,59, PF 1,33 |
| delta15_theo | 51 | 41,2% | **−4,56** | 0,52 | −0,96 / −8,03 | 0,910 | n1.281, +0,13, PF 1,03 |
| big30_theo + delta15_theo | 29 | 41,4% | **−1,05** | 0,86 | −1,73 / −0,42 | 0,470 | n387, +2,01, PF 1,42 |
| delta15_theo + vah_val_fade | 4 | 25,0% | −5,29 | 0,02 | — | 0,577 | n125, +2,97, PF 1,85 |
| vah_val_fade (đơn lẻ) | 16 | 50,0% | −3,77 | 0,50 | −3,18 / −4,35 | 0,510 | — |
| big30_nguoc (đối chứng) | 37 | 59,5% | +0,89 | 1,14 | −0,67 / +2,36 | 0,467 | n506, −2,19 |
| delta15_nguoc (đối chứng) | 51 | 58,8% | +3,96 | 1,77 | +0,36 / +7,43 | 0,083 | n1.281, −0,73 |

- **Verdict:** big30 / delta15 và hai tổ hợp **không giữ được ngoài mẫu** trong 4 ngày này (đều lỗ, PF 0,5–0,86). Đảo chiều (delta15_nguoc +3,96, PF 1,77, p 0,083) trông tốt hơn nhưng n 51, p chưa đạt và ngược hẳn mẫu cũ: có thể chỉ là chế độ thị trường tuần này. **Hạ big30 và delta15 từ "cần test" xuống "chưa đủ bằng chứng", không dùng làm cổng vào lệnh.** Mẫu này không đủ để loại hẳn (mẫu ngoài chỉ 5 phiên, n 29–51), cần ≥ 4 tuần MBO / tick mới và chạy lại bằng đúng aggTrades.
- Hệ quả cho mục 6: ý "big30 làm cổng hướng" (mục 6.1) và "delta15 + mức" (6.2) hiện **không còn bằng chứng ngoài mẫu**; chưa nên ghép vào EA13 khi chưa test lại.

### 9c. Việc còn lại sau mục 9

1. Chạy lại 9b khi có thêm ≥ 4 tuần tick / MBO mới, hoặc tải kho MBO về máy nhà **khi Anh cho phép dùng bot token** (hoặc cấp quyền đọc kho Telegram bằng cách khác). Giới hạn: bot chỉ tải được file ≤ 20 MB, trong khi file giờ lên tới ~45 MB.
2. tay_v2 US500: chạy lại MT5 với kỳ test kết thúc khi phẳng; so từng rổ Python vs MT5; thử thêm hedge cố định 0,5 lot như Python. Nếu vẫn lỗ thì bỏ khỏi danh mục S12.
3. Dọn: bản slot riêng `D:\cuoi_tuan\mt5_tay` (~360 MB) có thể xóa khi xong.
