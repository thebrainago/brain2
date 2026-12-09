# Iceberg và tường thanh khoản (GC, ES): lịch sử dữ liệu và event study
Ngày 09/12/2026 (UTC+7), phiên VPS. Nguồn: API Fxaurum Rithmic (gateway cục bộ). Chỉ đọc, không đặt lệnh. **Kết luận ngắn: chưa tìm thấy edge; mẫu mới có 6 phiên nên chưa bác bỏ được.** Dữ liệu thô không đưa lên git (repo công khai); sao lưu nằm ở kênh lưu trữ riêng tư (xem `ban_giao/VPS_HE_THONG.md` mục 6).

## 1. Lịch sử có gì
| Loại | API có replay/lịch sử? | Thực tế trên VPS |
|---|---|---|
| Iceberg (`@iceberg`, `flowRecs.ice`) và Liquidity (`@liquidity`, `flowRecs.lq`) | **Không.** Dựa MBO (sổ lệnh từng lệnh), Rithmic không cấp lịch sử depth-by-order; chỉ có phần gateway đã tự ghi lúc MBO chạy | FlowDb từ **02/12/2026 10:41** (GC) và **10:42** (ES) tới nay. Hỏi 20/11: rỗng |
| Sweeps, Stops, Absorption (`flowRecs.sw/cs/ab`) | Doc: dựa `@trade` nên "robust", gateway ghi liên tục, absorption backfill từ tick | **Thực tế gần như trống**: GC chỉ có 2 cửa sổ (30/11 23:36 → 01/12 00:16: 2.133 sweep, 52 cascade, 2.163 absorption; 04/12 14:04 → 14:10: 305 sweep, 4 cascade, 336 absorption). ES, NQ: không có. Từ 04/12 14:10 tới nay: 0 |
| Nến `klines` | Có (máy chủ lịch sử Rithmic) | 1m GC thử được tới ít nhất 01/09/2026; 1d từ 02/01/2026 (235 nến) |
| Tick `aggTrades` / `bigTrades` | Có, doc ghi ≈ 90 ngày; thử được 12/11 và 20/11 (GC) | Có thể dựng lại sweep/absorption (event theo lệnh aggressor) từ đây cho vài tháng. **Chưa làm** |
| `rawTicks` | Chỉ trả mẫu đầu/cuối, không tải hàng loạt | — |

Kho cục bộ (`%LocalAppData%\FxaurumRithmic`, đo 09/12 23:00):
- **FlowDb**: 74 file, 191,5 MB. Ice+liquidity GC và ES các phiên 02, 03, 04, 07, 08, 09/12 (tên file là ngày phiên; 05–06/12 là cuối tuần). NQ chỉ 02–04/12, rất ít. Sweeps/stops/absorption cũ: GCG7 11/30 (sweeps ≈ 85 KB, absorption ≈ 159 KB, stops 2 KB) và 04/12 (12 KB / 25 KB / 0); ES, NQ ≈ 0.
- **TickDb**: 39 file, 392,6 MB, từ 30/11 tới nay (GC ≈ 2,6–6 MB/ngày, ES ≈ 31–53 MB/ngày, có order id).
- **BarDb**: 13 file, 4 MB (nến 1m, 1d).
- **mbo_vps** (sổ lệnh đầy đủ, ghi bằng `mbo_rec.py`): từ **02/12 10h** tới nay, đã đẩy 425 file ≈ 1,0 GB lên kênh lưu trữ Telegram; còn 152 file ≈ 332 MB ở `mbo_vps\sent` (xóa sau 3–7 ngày). Khoảng trống: 03/12 20:02 → 04/12 14:02 (Rithmic login lỗi), 07/12 07:59 → 08:31 (login lỗi sau khi API khởi động lại); khoảng đầu ghi ở `C:\GrokWork\common\data_gaps.json`.
- Đã sao lưu một lần toàn bộ FlowDb cũ + bản trích csv (lên kênh lưu trữ, 2 file zip).

## 2. Event study
**Dữ liệu đưa vào** (trích từ FlowDb + nến 1m): GC iceberg 11.450 (dùng được 11.336), liquidity 156.113 (45 `executed`, còn lại `pulled`); ES iceberg 10.604, liquidity 384.537 (84 `executed`). Khoảng 02/12 10:41 → 09/12 22:42, **6 phiên**.

**Phương pháp.** Vào ở mở nến 1m kế tiếp sau thời điểm sự kiện (iceberg: `lastMs`; tường: lúc tường kết thúc `t1`). Hướng = phía của iceberg/tường (iceberg mua ở bid hoặc tường bid → mua). Đo lợi nhuận hướng sau 15 và 30 phút (điểm giá, chưa trừ phí/trượt), và TP/SL đối xứng (GC 3/3, 5/5 giá; ES 2/2, 4/4 điểm; cả hai chạm cùng nến = thua). Vì các sự kiện dày và trùng cửa sổ, thống kê dựa trên:
- **chênh lệch phía** (lợi nhuận *mua-hướng* của sự kiện phía mua trừ phía bán): triệt xu hướng chung của tuần; khoảng tin cậy 95% bằng bootstrap theo **giờ** (110 cụm cho GC, 108 cho ES);
- TP/SL sau khi lọc trùng (giữ sự kiện đầu mỗi 10 phút mỗi phía), p một phía so với 50%.

### GC (điểm giá; 1 tick = 0,1)
| Tập | N | Hướng 15' | Hướng 30' | Chênh phía 15' [95% CI] | TP/SL 3/3 thắng (n) , p |
|---|---|---|---|---|---|
| iceberg tất cả | 11.336 | −0,13 | −0,32 | −0,18 [−0,7; 0,3] | 51,1% (949), 0,26 |
| iceberg hidden ≥ 5 | 2.152 | −0,43 | −0,18 | −1,04 [−2,7; 0,4] | 50,9% (589), 0,34 |
| iceberg hidden ≥ 10 | 668 | −0,50 | −0,27 | −1,08 [−3,2; 1,2] | 52,2% (297), 0,24 |
| iceberg refresh ≥ 5 | 1.279 | −0,39 | −0,00 | −1,00 [−2,8; 0,7] | 51,7% (453), 0,26 |
| tường (tất cả; 99,97% là `pulled`) | 153.570 | +0,12 | +0,35 | +0,33 [−0,5; 1,2] | 49,4% (898), 0,64 |
| tường peak ≥ p99 (34 lot) | 1.598 | +2,20 | +0,98 | +3,97 [−2,1; 9,2] | 46,5% (346), 0,91 |
| tường cancelled ≥ p99 | 1.917 | −0,99 | −1,89 | −1,69 [−2,9; −0,1] | 47,8% (416), 0,82 |
| tường **`executed`** | 39 | −0,20 | +2,32 | −1,71 [−5,1; 5,3] | 66,7% (**9**), 0,25 |

### ES (điểm; 1 tick = 0,25)
| Tập | N | Hướng 15' | Hướng 30' | Chênh phía 15' [95% CI] | TP/SL 2/2 thắng (n), p |
|---|---|---|---|---|---|
| iceberg tất cả | 10.214 | +0,02 | −0,03 | +0,12 [−1,4; 1,7] | 44,9% (666), 1,00 |
| iceberg hidden ≥ 10 | 2.316 | −0,18 | −0,02 | −0,30 [−2,1; 1,3] | 45,8% (419), 0,96 |
| iceberg hidden ≥ 25 | 796 | +0,07 | +0,17 | +0,01 [−3,1; 2,8] | 44,5% (245), 0,96 |
| iceberg refresh ≥ 5 | 1.232 | −0,15 | +0,20 | −0,32 [−3,3; 2,1] | 45,5% (341), 0,96 |
| tường (tất cả; 99,98% là `pulled`) | 380.156 | −0,58 | −0,63 | −1,22 [−2,8; 0,1] | 45,0% (780), 1,00 |
| tường peak ≥ p99 (65 lot) | 3.695 | −1,63 | −2,34 | −3,21 [−6,2; −0,9] | 45,0% (300), 0,96 |
| tường cancelled ≥ p99 | 3.975 | −1,47 | −2,24 | −2,84 [−5,4; −0,8] | 45,3% (329), 0,96 |
| tường **`executed`** | 58 | +3,41 | +4,14 | +11,29 [3,0; 31,6] | 58,8% (**17**), 0,31 |

(Số liệu đầy đủ: `iceberg_liquidity_code/results*.csv`; mã: `event_study*.py`.)

### Đọc kết quả cho thật thà
1. **Iceberg**: trung bình hướng ≈ 0 hoặc hơi âm ở cả GC và ES, khoảng tin cậy chênh phía đều chứa 0, TP/SL thắng 51–52% (GC) và ≈ 45% (ES) với p không có ý nghĩa. **Không có bằng chứng iceberg cho hướng đi.** Nhận xét: tỉ lệ ES ≈ 45% xuất hiện ở *mọi* tập, kể cả "tất cả sự kiện", nên nhiều khả năng một phần do quy tắc "cùng nến chạm cả hai = thua" chứ không phải tín hiệu.
2. **Tường `pulled`** (99,97% số tường): GC lệch dương nhẹ (+0,1 đến +0,5 điểm = 1–5 tick), ES lệch âm (−0,4 đến −0,6), **ngược dấu nhau**; GC nửa đầu tuần +0,3 còn nửa sau ≈ 0, ES âm cả hai nửa. Mọi mức đều dưới phí + trượt. ES peak ≥ p99 có CI chênh phía loại 0 (−3,2 [−6,2; −0,9]), nhưng GC cùng bộ lọc ra +4,0 [−2,1; 9,2]; trong khoảng 40 phép thử có 1–2 cái "có ý nghĩa" là điều chờ đợi do ngẫu nhiên. Không coi là tín hiệu.
3. **`executed` (tường bị ăn) vs `pulled` (rút)**: `executed` quá ít (39 GC, 58 ES; TP/SL chỉ 9 và 17 lệnh sau lọc trùng, 6–10 cụm giờ). ES nhìn đẹp (+3,4 điểm, CI chênh phía dương) nhưng 58 sự kiện trong 10 giờ, 39 phía bán so 19 phía mua: **không kết luận được**. Tốc độ ≈ 6–10 sự kiện `executed` mỗi phiên mỗi mã, cần khoảng 2–3 tháng ghi mới đạt vài trăm.
4. Mẫu thật = **6 phiên, một chế độ thị trường** (vàng đi ngang, ES gamma âm). Số sự kiện lớn nhưng độc lập thực tế chỉ vài trăm cụm giờ. Chưa trừ phí/trượt; không tối ưu tham số (cố tình, để tránh quá khớp).

### Việc tiếp theo (đề xuất)
- Để `flow_rec.py` ghi đủ ≥ 8 tuần rồi chạy lại cùng script (`event_study2.py`, `event_study3.py`).
- Thử kết hợp (iceberg/tường cùng phía với VWAP, mức GEX, hoặc hướng tin) và khung ngắn 1–5 phút thay vì 15–30 phút; đăng ký giả thuyết trước khi chạy.
- Dựng lại sweep/absorption cho ~90 ngày từ `aggTrades` (không cần MBO) để có mẫu lớn ngay.

## 3. Sweeps, Stops, Absorption: vì sao không có dữ liệu
- Doc: 3 stream này chỉ cần `@trade`; gateway chạy `FlowRecorder`/`AbsorptionRecorder` và đẩy mỗi record khi event đóng. Tên đúng: `<EXCH>.<SYM>@sweeps|@stops|@absorption`. Gateway chấp nhận đăng ký (SUBSCRIBE ok, `LIST_SUBSCRIPTIONS` có đủ), `@trade` chảy bình thường (GC ≈ 130, ES ≈ 1.570 lệnh/phút) nhưng **0 record** trong 20+ phút `flow_rec.py` nghe và 60 s thử riêng.
- `flowRecs` trả `cov` (khoảng recorder *có chạy*) rỗng hôm nay, trong khi `icecov`/`lqcov` có (06:00 → 23:05). Tức `FlowRecorder`/`AbsorptionRecorder` **không chạy** trong tiến trình hiện tại (Fxaurum v1.13.5, chạy từ 07/12 08:29). Hai lần nó từng chạy trùng thời điểm sau khi API (đăng nhập lại) khởi động: ≈ 23:36 30/11 và 14:04 04/12 (sau lần mất đăng nhập 14:02), rồi tự ngừng.
- `gateway.log` và `gapdiag.log` không có dòng nào nhắc sweep/stops/absorption/FlowRecorder; không có RPC nào để bật recorder hay đặt ngưỡng; không có file cấu hình để sửa. Không khởi động lại API được (bản này không làm), nên chưa sửa được từ phía client. Nguyên nhân gốc chưa xác định; khả năng cao cần khởi động lại gateway hoặc hỏi nhà cung cấp Fxaurum.
- Đường vòng chưa làm: dựng từ `aggTrades` (mục 1) hoặc từ `@trade` kèm order id đã nằm trong file `mbo_rec` (đã sao lưu lên kênh lưu trữ).
