# 07 – Vĩ mô, bộ lọc biến động, DCA/TP (29/11/2026 tối, UTC+7)

LOG-ONLY: chưa chặn lệnh, chưa cộng/trừ điểm /5, chưa tạo loại cảnh báo mới. Repo public — không ghi mật khẩu hay token.

## 1. HB QuantFlow (t215u–t216u) — không mua
- Trang https://hbquantflow.com : bảng tổng hợp vĩ mô (lịch tin, COT, dòng tiền, tin theo chủ đề), **không có GEX / options / order flow**, không biểu đồ riêng vàng hay SPX, không API, không dùng thử.
- Đã tạo tài khoản miễn phí `thebrainago` (email thebrainago@gmail.com). Login lưu trong vault Grok Bot, **không đưa mật khẩu lên git/chat**. Gói miễn phí khóa hết mục, chỉ xem thử trang tổng quan.
- Giá: Starter 3 USD/tháng hoặc 29 USD/năm; Premium 39 USD/tháng hoặc 99 USD/năm (BIDV/PayPal).
- Domain mới (~6 tháng, Hostinger), không công bố pháp nhân, YouTube ~93 người theo dõi, không có nhật ký lệnh kiểm chứng được. Điều khoản nói không khuyến nghị mua bán nhưng Trading Room đưa lệnh BUY/SELL. COT vàng của họ lấy miễn phí từ CFTC được.
- **Kết luận đã chốt với anh: không mua.** COT FX không dùng vì đã bỏ FX.

## 2. Các nguồn miễn phí đã rà (t217u)
Đáng xem (chỉ bộ lọc ngày/tuần, không bấm scalp): FRED (lợi suất thực, USD, GVZ, VIX, DGS2, có lịch sử), COT Tradingster/CFTC, lượng nắm giữ GLD, Myfxbook XAUUSD (không có lịch sử → chỉ forward-test), CME FedWatch, VIX Central, SqueezeMetrics DIX/GEX, Forex Factory lịch tin.
Không đáng trả tiền: EdgeFinder, TradingEconomics, các trang kiểu HB.

## 3. Backtest hướng (t218u)
Mã và báo cáo: trên box `/workspace/macro_bt/` (`src/run_backtest.py`, `results/REPORT.md`). Bản sao: `grok_handoff/macro_bt_REPORT.md`.
- IS 2010–2019, OOS 2020–27/11/2026. Có độ trễ công bố. Yahoo GC=F / ^GSPC, FRED, CBOE VIX/VIX3M, CFTC Socrata, GLD archive, DIX.csv.
- **Bỏ:** theo quỹ COT vàng (OOS 1 ngày −5,61 bp, 0/7 năm dương — gây lỗ). GLD 3 phiên ngược chiều có ý nghĩa. Lợi suất thực, USD, breakeven: không cạnh ngày. DIX/GEX không phải tín hiệu hướng 1 ngày (GEX âm chỉ là cờ biên độ).
- **Giữ yếu:** vàng DGS2 5 phiên giảm → mua (OOS p=0,080, thắng 51,20% < tỷ lệ ngày tăng 54,26%). Chỉ dùng bỏ lệnh ngược khi /5 đã yếu, **không cộng điểm**.
- **Giữ tuần SPX:** DIX>0,45 và VIX contango (lãi ~0,11–0,15%/5 ngày, p<0,04). Điểm tuần = clip(DIX + kỳ hạn VIX, −2, +2). ±2 mới chặn lệnh ngược tuần, không cộng vào /5 ngày.
- **Bộ lọc biến động chắc (p≈0):** GVZ≥25 → biên độ vàng hôm sau ~2,92% vs 1,49%. VIX≥20, VIX đảo kỳ hạn, hoặc GEX âm → biên độ SPX gấp 2–2,5 lần.
- Điểm tại 27/11: vàng +1 (DGS2 giảm); SPX ngày 0.

## 4. Task XAU-MacroFilter (t219u, log-only)
- Code: `C:\GrokWork\macro_filter\macro_filter.py` (stdlib, 0 token Grok, không đăng nhập).
- Dữ liệu: `E:\GrokWork\macro_filter\latest.json`, `history.jsonl`, `FOR_REPORT_1.txt` (ưu tiên E→D→C qua `storage_root.py`).
- Lịch: Task `XAU-MacroFilter` 05:30 và 13:00 giờ VN, StartWhenAvailable. Lần chạy kế: 30/11/2026 05:30.
- Công thức: DGS2 lag +1; DIX/GEX lag +1; GVZ/VIX/VIX3M lag 0. Vàng ngày = dấu ngược thay đổi DGS2 5 phiên. SPX tuần = clip(dix_gt_45 + vix_term, −2, +2).
- Dòng thông tin gắn vào **văn bản** trước phiên (`zone_snapshot` vàng, `idx_zone_snapshot` US500 thôi). Không đổi plan.json, không tính điểm, không Telegram thử.
- Ẩn dòng: `C:\GrokWork\macro_filter\MACRO_OFF`. Dừng job: `...\STOP`.
- Rollback dòng DCA: `powershell -File C:\GrokWork\macro_filter\rollback_macro_filter.ps1` (sao lưu `C:\GrokWork\backup_20261129_pre_dcaline`). Gỡ hẳn filter + snapshot: `C:\GrokWork\backup_20261129_pre_macrofilter`.
- Snapshot 29/11 tối (as_of 27/11): vàng +1, SPX tuần −1 (DIX trung tính, VIX đảo kỳ hạn), GVZ 35,8, VIX 26,8, GEX dương.

## 5. Backtest DCA/TP theo biến động (t219u–t220u) — bảng đã duyệt
Mã: `/workspace/macro_dca/src/run_dca_bt.py`. Báo cáo: `/workspace/macro_dca/results/REPORT.md` (bản sao `grok_handoff/macro_dca_REPORT.md`).
- Giá ngày Yahoo GC=F / ^GSPC, **không phải CFD Exness**. Đường đi bi quan Low rồi High; **chưa có M5**. IS chọn lưới, số dưới là OOS 2020–2026 của phương án thắng trên IS.
- Giả lập luôn mua trong sóng tăng 2020–2026 làm lãi tuyệt đối bị thổi — dùng để **so khoảng cách**, không phải edge độc lập.
- Lot PRIMARY theo HANDOFF: 0,01 lot vàng = 0,01 oz; 0,10 lot SPX = 0,001 USD/điểm. Trần lỗ 20 USD hầu như không kích với lot này; stop thật là **sàn giá** (lớp 1 trừ 5×bước, tối đa 5 tầng, một dừng chung). Nếu hợp đồng 1 oz / 0,10 USD mỗi điểm thì nhân USD ×100.
- Vàng OOS: EDR 0,5× L5 TP 1,5× thắng fixed 25/50 (thắng 91,63% vs 78,00%; avg R 0,110 vs 0,049; +203,80 vs +81,68 USD; DD −24,01 vs −41,50; p_stop 8,04% vs 13,38%). ATR 0,5× đứng giữa.
- SPX OOS: EDR 0,5× thắng fixed 20 điểm (+23,64 vs +19,24 USD; DD −1,59 vs −2,21).

Bảng đã duyệt và gắn vào báo cáo "1" / latest.json (đơn vị: USD giá vàng, điểm US500):

| Chế độ | Vàng bước / TP / dừng tổng (trừ lớp 1) | US500 bước / TP / dừng |
|---|---|---|
| Thấp | GVZ<15: 11 / 16 / 53 | VIX<15, contango, GEX≥0: 23 / 34 / 115 |
| Vừa | GVZ 15–25: 19 / 29 / 96 | còn lại: 30 / 45 / 150 |
| Cao | GVZ≥25: sống 0,5×ATR14 và 0,5×EDR (khung ~41–58 / 62–87 / 207–292), tối đa 5 tầng | VIX≥20 hoặc đảo kỳ hạn hoặc GEX âm: 38 / 57 / 190 |

Sau 27/11 vàng và SPX đều chế độ cao. GC đóng 3668,5, ATR14 ~117, GVZ 35,84 → bước khoảng 41–58, TP 62–88, sàn trừ 207–292. Chưa gắn công thức này vào engine sống — chỉ dòng thông tin.

## 6. Việc mở liên quan
- Chưa cho bộ lọc **chặn lệnh thật**; cần log vài tuần rồi anh duyệt.
- Rithmic Market Data từ chối đăng nhập lúc **16:09 29/11** (giờ VN), mã rp=13, "Please contact the FCM/IB". Chỉ thử một lần rồi dừng. **Anh kiểm tra tài khoản/gói dữ liệu Fxaurum–Rithmic**; xong thì đăng nhập lại trong app hoặc bảo bot thử lại (không tự login khi đang lỗi).
