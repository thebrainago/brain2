# Kiến thức hệ thống giao dịch (tóm tắt từ he_systems.py, he_config.json, README he_2911, template EA, mã EA và tài liệu bàn giao brain2)
Cập nhật 26/12/2026. Nguồn sự thật khi có mâu thuẫn: he_config.json và template trong he_2911\sets trên VPS.

## 1. Tổng quan
- Sổ demo chạy 16 hệ: 12 hệ order-flow "r5L" (g2, x1, xs2, xs4, xs6, xs7, xs10 trên vàng; u13, u12, u2, up1, up2 trên US500) do he_run.py sinh tín hiệu, cộng 4 EA riêng: V19 (vàng), IBS US500, IBS vàng, DOW (US500).
- 12 hệ r5L dùng ĐẶC TRƯNG ORDER FLOW TỪ TICK FUTURES: GC (COMEX) cho vàng, ES (CME) cho US500, lấy từ TickDb của Fxaurum/Rithmic (bù bằng file scid live của gc_feed/es_feed). Giá vào lệnh là nến M1 CFD của terminal demo.
- V19, IBS US500, IBS vàng, DOW là EA chạy thẳng trên MT5, chỉ dùng nến CFD (H1/D1), KHÔNG cần tick futures.
- Tín hiệu quyết định khi nến M1 đóng, vào ở đầu nến kế tiếp. Mỗi hệ chỉ có 1 rổ/1 lệnh tại một thời điểm. Hệ giỏ nghỉ 30 phút sau khi đóng rổ (cooldown). Bỏ tín hiệu trễ quá 150 giây. Cần dữ liệu futures khởi động ≥ 1440 phút.
- fut_ok: có ít nhất 5 phút có dữ liệu futures trong 30 phút gần nhất.
- Nếu tick futures cuối cũ hơn 600 giây so với cuối nến (fut_max_age_s = 600) thì 12 hệ r5L KHÔNG vào lệnh mới (lý do "futures_cu"). Khi mất hẳn dữ liệu tick futures, 12 hệ r5L dừng vào lệnh; V19, IBS US500, IBS vàng, DOW vẫn giao dịch bình thường vì chỉ dùng nến CFD.
- Lớp chung he_layer: trần tổng lot các hệ trên một symbol: vàng 0,38 lot, US500 11,4 lot; trailing chung theo symbol kích hoạt 1,5 ATR, nhả 1,0 ATR.
- Giờ: chỉ số giờ trong bộ lọc phiên là giờ UTC. Giờ Việt Nam (VN) = UTC + 7. Giờ server Exness = GMT+0 (UTC).

## 2. Hai kiểu quản lý của 12 hệ r5L
- GIỎ (basket): không có SL. Nếu giá đi ngược thì nhồi thêm lệnh cùng chiều theo bước giá (gap), bước giãn dần ×1,4, lot đều, tối đa maxN tầng. Chốt cả rổ khi giá trung bình có lãi btp (theo giá: USD với vàng, điểm với US500). Khoá cuối tuần: từ 19:00 UTC thứ Sáu (02:00 sáng thứ Bảy giờ VN) và trước ngày lễ.
- SCALP: 1 lệnh, có SL và TP cố định theo giá (USD vàng), thoát theo thời gian sau "hold" nến M1 nếu chưa chạm SL/TP. Không nhồi.

## 3. Bộ lọc chung
- ADX: "gt20" = chỉ vào khi ADX (H1) > 20; "none" = không lọc ADX.
- Phiên (giờ UTC): all = cả ngày; ldny = 07:00–20:00 UTC (14:00–03:00 VN); ny = 13:00–20:00 UTC (20:00–03:00 VN).
- Lọc tin: bỏ tín hiệu quanh giờ tin mạnh.
- Hệ ghép (pair): tín hiệu chỉ có khi một thành phần xuất hiện và thành phần kia đã xuất hiện CÙNG CHIỀU trong 30 nến gần nhất (và không có tín hiệu ngược chiều của thành phần kia trong 30 nến đó).

## 4. Từng hệ

### Vàng (XAU)
| Hệ | Tín hiệu | Logic | Lọc ADX | Phiên | Kiểu | Quản lý |
|---|---|---|---|---|---|---|
| g2 | lnor_break_trend | Giá đóng cửa phá đỉnh/đáy vùng mở cửa London (08:00–08:30 giờ London) theo hướng xu hướng EMA55 H1: phá lên khi giá trên EMA55 → mua; phá xuống khi giá dưới EMA55 → bán | ADX > 20 | cả ngày | giỏ | bước 4 USD, tối đa 3 tầng, chốt rổ 2 USD |
| x1 | sw_fade_15_1.8 | Sweep = lệnh cùng chiều trong cùng mili-giây quét ≥ 3 bước giá. Khi z-score khối lượng sweep ròng 15 phút vượt 1,8 thì ĐÁNH NGƯỢC chiều sweep (fade) | ADX > 20 | ldny (14:00–03:00 VN) | giỏ | bước 8, tối đa 4 tầng, chốt rổ 4 |
| xs2 | ghép big3_mom_60_2.0 + emapull (W=30) | big3 = delta của lệnh lớn cấp 3 (GC ≥ 25 hợp đồng, ES ≥ 100); z-score 60 phút vượt 2,0 thì ĐI THEO chiều lệnh lớn. emapull = hồi về EMA20 M5 rồi đóng cửa lại qua EMA20 theo hướng dốc EMA55. Cần cả hai cùng chiều trong 30 nến | không | ny (20:00–03:00 VN) | scalp | SL 8, TP 13, giữ tối đa 90 nến M1 |
| xs4 | imb15z_fade3.0 | Mất cân bằng footprint (imbalance) z-score 15 phút vượt 3,0 thì ĐÁNH NGƯỢC | ADX > 20 | cả ngày | scalp | SL 8, TP 10, giữ 90 |
| xs6 | g3_60z_mom3.0 | Delta lệnh lớn cấp 3 (g3) z-score 60 phút vượt 3,0 thì ĐI THEO chiều lệnh lớn | không | ny (20:00–03:00 VN) | scalp | SL 10, TP 13, giữ 90 |
| xs7 | day_ext_fail | Phá đỉnh/đáy trong ngày nhưng thất bại: giá vượt đỉnh ngày rồi đóng cửa lại dưới đỉnh và delta 15 phút âm → bán; thủng đáy ngày rồi đóng lại trên đáy và delta 15 phút dương → mua | ADX > 20 | ny (20:00–03:00 VN) | scalp | SL 8, TP 18, giữ 30 |
| xs10 | ghép v3:sw_fade_15_1.8 + v3:big3_mom_60_2.0 | Sweep fade 15 phút ngưỡng 1,8 kết hợp lệnh lớn cấp 3 đi theo (60 phút, ngưỡng 2,0), cùng chiều trong 30 nến | ADX > 20 | cả ngày | scalp | SL 10, TP 18, giữ 30 |

- xs6 hiện ĐÃ TẮT từ 24/12/2026 (Anh duyệt): nằm trong disabled_systems = ["xs6"], không vào lệnh mới.
- xs10 bị CHẶN VÀO LỆNH MỚI trong các giờ UTC 21, 22, 23 = 04:00–06:59 giờ VN (entry_block_utc_hours). Từ 07:00 VN xs10 vào lệnh lại bình thường. Log ghi "CHAN GIO".

### SP500 (US500)
| Hệ | Tín hiệu | Logic | Lọc ADX | Phiên | Kiểu | Quản lý |
|---|---|---|---|---|---|---|
| u13 | imb15z_mom2.0 | Imbalance footprint z-score 15 phút vượt 2,0 thì ĐI THEO | ADX > 20 | cả ngày | giỏ | bước 60 điểm, tối đa 3 tầng, chốt rổ 6 điểm |
| u12 | rnd_break_50 | Giá đóng cửa phá qua mốc tròn 50 điểm (ví dụ 6900, 6950) kèm delta 15 phút xác nhận (|d15z| > 0,5) → đi theo hướng phá | không | ny | giỏ | bước 60, tối đa 4, chốt 8 |
| u2 | absorb_fade_5_1.5_1.0 | Hấp thụ: delta 5 phút cực đoan (|z| > 1,5) nhưng giá gần như không đi (biến động < 1,0 ATR) và khối lượng cao hơn trung bình → đánh NGƯỢC chiều delta | không | ny | giỏ | bước 60, tối đa 4, chốt 8 |
| up1 | ghép v3:sw_fade_15_1.8 + v3:sw_fade_15_1.5 | Hai mức sweep fade 15 phút (ngưỡng 1,8 và 1,5) cùng chiều trong 30 nến | không | cả ngày | giỏ | bước 60, tối đa 4, chốt 8 |
| up2 | ghép v3:dz_mom_5_1.5 + n2:rnd_break_50 | Delta 5 phút z-score vượt 1,5 đi theo, kết hợp phá mốc tròn 50 điểm, cùng chiều trong 30 nến | không | ny | giỏ | bước 60, tối đa 4, chốt 8 |

### EA riêng (không cần tick futures)
- V19 (V19_Risk v1.03, vàng, H1): phá kênh Donchian 55 — mua khi nến H1 vừa đóng cao hơn đỉnh 55 nến trước, bán khi thấp hơn đáy 55 nến trước. Lọc EMA H1 tắt. Lọc xu hướng D1: mua chỉ khi đóng cửa D1 hôm trước trên EMA200 D1, bán chỉ khi dưới. SL 1,5 ATR, TP 3 ATR (ATR14 H1). 1 vị thế một lúc. Có bộ lọc chế độ: Kaufman ER trên H1 24 nến, ER ≥ 0,30 là có xu hướng; khi vàng đi ngang file block_V19.txt = 1 và EA bỏ qua tín hiệu (file thiếu hoặc cũ hơn 7 phút thì cho phép). Lot theo % rủi ro; ngày 24/12/2026 Anh duyệt hạ InpRiskPct 1,9 → 1,0, nhưng file template v19.tpl hiện ghi InpRiskPct = 2.0 (sửa lúc 23:07 ngày 24/12) — chưa xác minh giá trị đang chạy trên chart.
- IBS US500 (BRAIN_IBS_R6b, D1, chỉ mua): IBS = (đóng cửa − thấp nhất) / (cao nhất − thấp nhất) của nến D1 vừa đóng. Mua khi IBS < 0,2, không dùng lọc MA200. Thoát khi nến D1 đóng cửa cao hơn đóng cửa ngày trước đó (nến tăng đầu tiên), hoặc giữ tối đa 5 ngày. Không SL. Chịu swap mua.
- IBS vàng (cùng EA, D1, chỉ mua): mua khi IBS < 0,25 và đóng cửa trên SMA50; thoát khi đóng cửa cao hơn đóng cửa ngày trước, hoặc giữ tối đa 3 ngày. Không SL.
- DOW (BRAIN_DOW, US500, H1, chỉ mua): mua vào thứ Hai (InpThu = 1) từ 00:05 giờ server (= 07:05 sáng thứ Hai giờ VN), giữ 24 giờ rồi đóng. Không SL/TP.

## 5. Trailing từng lệnh (he_trail.py, trail_pertrade, mode live) — theo he_config.json hiện tại
- Chỉ áp dụng cho 7 hệ giỏ: g2, x1, u13, u12, u2, up1, up2. KHÔNG quản lý xs2, xs4, xs6, xs7, xs10, V19, IBS, DOW và lệnh tay.
- Kích hoạt theo đỉnh lãi kể từ lúc mở lệnh (arm_source = peak).
- Vàng g2, x1: kích hoạt khi lãi +5 (đơn vị giá USD), khoảng cách kéo 1.
- US500 u13, u12, u2, up1, up2: kích hoạt khi lãi +15 điểm, khoảng cách kéo 2 điểm (arm 15 / dist 2).
- Chỉ siết SL, không bao giờ đặt SL hoặc đóng ở mức lỗ. Không vào lại sau khi bị trailing đóng.
- (Tài liệu bàn giao ngày 14/12 ghi số cũ khác cho US500 như u13 +80 USD, u12 25/2, u2/up1/up2 30/2; số hiện hành là 15/2 theo he_config.json.)

## 6. Backtest 6 tháng
- Giai đoạn 31/05–27/11/2026: lãi ròng (net) 38.697,7; sụt giảm tối đa (DD) 1.184,5; profit factor (PF) 2,74. Đây là số trong mẫu, không phải dự báo.

## 7. Luật phân tích cho Anh
- Chỉ vàng và SP500 CFD; báo giá theo giá CFD Exness.
- Trả lời ngắn, tiếng Việt, có vùng giá CFD và hành động cụ thể.
- Phân tích vàng phải có tường quyền chọn mua/bán, GEX quy đổi sang giá CFD bằng basis hiện tại, và order flow.
- Ưu tiên ít lệnh, winrate cao, R:R tốt.
- Thay đổi he_run, he_trail, trần lot, EA hoặc mã demo phải có Anh đồng ý rõ ràng. Anh đã bác phương án arm 17 (không muốn lãi ròng tăng ít mà DD giữ nguyên).
