# 03 – Hệ giao dịch đã chốt (29/11/2026)

Nguồn: trang bản chốt https://cursor.com/canvas/store-6d2e954a-c6cd-474b-b156-2f4f0a4f489b/102dca02-904d-4d80-b7ae-6c920d9846b7 và nghiên cứu `/workspace/bt_3m/v3` (nhánh `grok/scenarios-v3`). **Trạng thái: nghiên cứu đã kiểm MT5, CHƯA live, chưa bật AutoTrading.**

## Tham số chốt
- Vốn: **100 USD = 10.000 cent**, hai tài khoản **Exness Standard Cent** tách riêng (vàng / SP500).
- Lot vàng: tối thiểu 0,01 lot cent (1 lot cent = 1 oz). Lot SPX: đơn vị 0,10; sách Cân bằng dùng 0,70–1,11 lot/hệ.
- Hợp đồng **US500c: KHÔNG CÓ thông số chính thức**. Giả định 1 lot cent = 0,01 USD/điểm; nếu khác, mọi số SPX phải tính lại.
- Cửa sổ kiểm: A (trong mẫu) 01/06–19/08/2026; B (ngoài mẫu) 20/08–27/11/2026.
- Test: MT5 100% tick thật trên CFD XM, scale tuyến tính sang lot cent. Chưa chạy lại Tester trên server Exness Cent.
- EA: `BRAIN_XuLiLenh_r5` (đọc CSV điểm vào). Giỏ: nhồi khi giá đi ngược, **không SL**, chốt cả giỏ theo TP giá; thứ Sáu từ 21:00 giờ server khoá hedge (W), không đóng sạch. Scalp: SL/TP/hold cố định, không nhồi.

## Sách khuyên dùng: **Cân bằng**
| Sách | Hệ và lot cent | Lãi 6 tháng | DD tối đa | Gap 5% | A / B (USD) |
|---|---|---|---|---|---|
| **Vàng · Cân bằng** | g2 0,02; x1 0,01; xs2 0,06; xs4 0,05; xs6 0,05; xs7 0,08; xs10 0,08 | +129,62 USD (+12.962 cent) | 8,10 USD | 50% vốn | +59 / +70 |
| Vàng · An toàn | g2 0,01; xs2 0,03; xs4 0,03; xs6 0,02; xs7 0,05; xs10 0,05 | +62,18 USD | 5,15 USD | 29% | +28 / +34 |
| Vàng · Đánh tay | xs1–xs10, 0,01–0,04 | +78,18 USD | 3,79 USD | 30% | +36 / +42 |
| Vàng · Mạnh tay (KHÔNG dùng) | lot lớn hơn | +210,25 USD | 14,84 USD | 96% | +97 / +113 |
| **SPX · Cân bằng** | u13 1,11; u12 0,86; u2 0,70; up1 0,94; up2 1,07 | +82,29 USD (+8.229 cent) | 9,49 USD | 50% | +33 / +49 |
| SPX · An toàn | u13 0,69; u12 0,53; u2 0,40; up1 0,57; up2 0,67 | +50,26 USD | 5,52 USD | 30% | +20 / +30 |
| SPX · Mạnh tay (KHÔNG dùng) | lot ~2 | +168,45 USD | 18,88 USD | 100% | +69 / +99 |

Cả hai sách Cân bằng: 6/6 tháng dương. Spread ×2: DD vàng 16%, SPX 13%. Tỷ lệ thắng gộp: KHÔNG CÓ (giỏ không SL không chấm bằng winrate).

## Từng hệ vàng (@ 0,01 lot cent)
| Hệ | Vào lệnh | SL/TP/hold | Lãi 6T | DD |
|---|---|---|---|---|
| g2 giỏ | Phá London opening range theo EMA55; ADX>20 | Giỏ 4/3/2, không SL | +7,99 USD | 2,25 |
| x1 giỏ | Fade sweep 15' \|z\|>1,8; ADX>20; London/NY | Giỏ 8/4/4 | +15,79 USD (PF 6,61, 461 lệnh) | 7,30 |
| xs2 | Cá mập 60' + hồi EMA, NY, thuận | SL 8 · TP 13 · 90 nến | +3,67 (PF 1,80) | 0,85 |
| xs4 | Imbalance 15' \|z\|>3 → fade; ADX>20 | 8/10/90 | +3,24 | 0,88 |
| xs6 | Cá mập 60' \|z\|>3 → thuận, NY (mẫu nhỏ) | 10/13/90 | +3,38 | 0,87 |
| xs7 | Phá đỉnh/đáy ngày thất bại, NY (mẫu nhỏ) | 8/18/30 | +1,96 | 0,54 |
| xs10 | Sweep fade + cá mập, ADX>20 | 10/18/30 | +3,38 | 0,76 |
| xs1, xs3, xs5, xs8, xs9 | Chỉ trong sách Đánh tay (xem trang bản chốt) | | | |

## Từng hệ SPX (@ 0,10 lot cent)
| Hệ | Vào lệnh | Giỏ | Lãi 6T | DD |
|---|---|---|---|---|
| u13 | Imbalance 15' \|z\|>2 → thuận; ADX>20 | 60/3/6 + W | +1,87 | 0,33 |
| u12 | Phá mốc tròn 50 điểm + dòng lệnh, NY | 60/4/8 + W | +1,68 | 0,40 |
| u2 | Fade absorption 5', NY | 60/4/8 + W | +1,64 (PF 2,75) | 1,12 |
| up1 | Cặp fade sweep 1,8 và 1,5 | 60/4/8 + W | +2,12 | 0,44 |
| up2 | Momentum delta 5' + phá mốc 50, NY | 60/4/8 + W | +1,46 | 0,38 |
Không có scalp US500 nào qua lọc. Tín hiệu cần tick futures ES/GC từ gateway; MT5 một mình không tạo được tín hiệu.

## Hệ tín hiệu Telegram (đang live, tách khỏi sách giao dịch)
| Hệ | Luật chính | Trạng thái |
|---|---|---|
| Zonewatch + watchdog XAU | ≥2 nhóm nguồn độc lập (OPT, PRF, FLOW, EXT); vào vùng/phá mức chờ M5 đóng xác nhận; ≤10 tin/ngày, nghỉ 10' | Live (v2) |
| Idx alerts US500 | Như trên cho chỉ số, giá CFD MT5; thêm dòng "📐 Phá IB" (tham khảo, không tính điểm) | Live; NAS100/BTC tắt |
| Bias v2 | VWAP + POC + 2 nến M5 đóng cùng chiều, giữ ≥30', nghỉ 60', đứng ngoài khi đảo liên tục. Ngược bias: lot ×0,25–0,5; trung tính: nửa size | Live |
| Engine bộ C/E | 1 lệnh, SL/TP theo R, hoà vốn ở +1R, DCA tối đa 1 lần. ≥3 nhóm gồm FLOW = Mạnh (×1,0); ≥2 gồm FLOW = TB (×0,7); còn lại Yếu (×0,5) | Live |
| Sysentry xs1–xs10 | Điểm vào đúng hệ v3, SL/TP cố định, nhãn cùng/ngược bias | **Preview; bật live cần anh duyệt** |
Backtest 6 tháng cho tin ⭐/phá mức: KHÔNG CÓ (thiếu lịch sử tường/options).

## Luật dịch nguồn bổ sung (ext_rules, 29/11)
- gc_signals "big limit": theo hướng giá 15' trước tin, giữ 1–2h, không bắt đảo chiều (n=231, +3,78 pt/120', p=0,003).
- akorderflow "Big aggressive": theo bên chủ động, trọng số thấp, chỉ xác nhận (n=66, +3,42 pt, p=0,018).
- Iceberg / lệnh chờ lớn: không gán bias. Fast move, Signal #N, tường firmtape / WyckFlow GLD: tắt.
- Gamma firmtape: âm → ưu tiên breakout (biên độ 2h 46,4 vs 31,8 pt, p=0,002); dương → ưu tiên hồi.
- Unusual volume chỉ báo khi |delta| ≥ 150. zerogex, AurumGamma, squawkflow: chỉ log.
- Cần ≥2 họ độc lập (họ GLD = WyckFlow/FlowTradePro/FlashAlpha tính là 1).

## Nguồn GEX dự phòng trong báo cáo "1"
- DS GEX (miễn phí) dùng làm dự phòng / đối chiếu FlashAlpha. Mức GC đổi sang giá CFD như bình thường. ApexVol, Barchart: chỉ đối chiếu, không tính điểm.
- Snapshot DS GEX lúc đóng cửa thứ Sáu 27/11/2026:
  - GC: Net GEX +41,26M; Gamma Flip 3656,58; Gamma Gravity 3676,40; biên dự kiến 3619,81–3743,69.
  - SPX: Net GEX +641,75M; Gamma Flip 7289,06; Gamma Gravity 7280,44; biên dự kiến 7233,01–7356,53.

## Lệnh đầu cơ của anh (ngoài hệ)
- Anh tự đánh vàng theo bias MUA (kỳ vọng sóng cuối năm/Tết, TP 3.900), DCA lặp vòng. Đây là quyết định riêng, không phải tín hiệu hệ; bot hỗ trợ vùng mua (Put Wall/quét đáy), mốc DCA, báo chạm Call Wall để chốt bớt và báo khi data đảo sang bán.

## Mẫu tin (bắt buộc)
- Giá luôn là **giá CFD** (MT5), không dùng giá futures để vào lệnh; không có basis thật → ghi "KHÔNG CÓ giá CFD".
- Không ngoặc đơn, không chú thích kỹ thuật; **MUA / BÁN** tiếng Việt.
- Dòng phá IB: `📐 Phá IB lên lúc HH:MM · IB lo–hi · nghiêng MUA · tham khảo, không tính điểm`; phá xuống thêm "phá xuống yếu hơn"; phá cả 2 phía → "không nghiêng". IB = 9:30–10:30 ET, phá = nến 1' đóng ngoài IB trong 10:30–16:00 ET.

## Bộ lọc vĩ mô / biến động / DCA trong báo cáo "1" (29/11 tối, LOG-ONLY)
Chi tiết đầy đủ: `07_vi_mo_va_dca.md`. Task `XAU-MacroFilter` ghi `E:\GrokWork\macro_filter\latest.json` và `FOR_REPORT_1.txt`.
- Dòng thông tin (tham khảo, không tính điểm, không chặn lệnh): vàng theo lãi suất 2 năm 5 phiên lag +1; SPX tuần = clip(DIX + kỳ hạn VIX, −2, +2); cờ GVZ≥25, VIX≥20, VIX đảo kỳ hạn, GEX âm.
- Kèm bảng DCA/TP đã duyệt: tối đa 5 tầng, một dừng chung. Vàng: GVZ<15 bước 11 TP 16 dừng trừ 53; GVZ 15–25 bước 19 TP 29 dừng trừ 96; GVZ≥25 dùng 0,5×ATR14 và 0,5×EDR sống (khung ~41–58 / 62–87 / 207–292). US500: thấp 23/34/115, vừa 30/45/150, cao 38/57/190 điểm.
- Ẩn dòng: `C:\GrokWork\macro_filter\MACRO_OFF`. Rollback dòng DCA: `powershell -File C:\GrokWork\macro_filter\rollback_macro_filter.ps1`.
