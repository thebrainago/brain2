# 01 – Lịch sử phiên chat và quyết định (UTC+7)

Nguồn: nhật ký bàn giao cũ `C:\GrokWork\HANDOFF_XAU-System.md`, tên các thư mục backup trên máy nhà (`C:\GrokWork\backup_YYYYMMDD_*`), tài liệu nghiên cứu trên box và phiên chat 29/11. Ngày nào không rõ giờ thì chỉ ghi ngày.

## Người dùng
- Anh Vanh (Phạm Việt Anh). Giao tiếp tiếng Việt, đọc trên điện thoại → trả lời ngắn, rõ.
- Muốn bot tự làm tối đa; chỉ hỏi khi cần duyệt (tin live mới, xoá dữ liệu lớn, bật live, việc không đảo ngược).
- Không bịa số. Thiếu dữ liệu ghi **KHÔNG CÓ**.

## Dòng thời gian

### 16–18/11/2026 – Giai đoạn Sierra Chart
- 16/11: dựng chartbook `XAU-System-v1` trên Sierra (2x2). Bot điều khiển Sierra qua UI.
- 17/11: ES/NQ live thử nghiệm; engine v1.4 LIVE + shadow v1.3 (shadow cũng gửi Telegram).
- 18/11: orderflow v1.5 (log-only); backtest chartbook + walk-forward; backtest thực thi CFD (spread/trượt); thử FX futures; Brain Seeker 10 ý tưởng.
- 18/11 14:45: cài **FXAURUM Rithmic API** (gateway `ws://127.0.0.1:9001`), probe MBO; 14:54 bật recorder MBO riêng (`XAU-MboRecorder`).
- 18/11 chiều–tối: kéo lịch sử tick về E:, GEX/Max Pain/tường; push thử nghiệm exp1 ("luôn nhé"); backtest phá IB/PD; **zonewatch** (cảnh báo chạm vùng, anh duyệt "Có").

### 19–23/11/2026 – Mở rộng nguồn tín hiệu
- 20/11: quy trình khởi động máy, bố cục màn hình ưu tiên (t87u/t88u); push 24h cho tín hiệu ≥4/5 cùng hướng phá tường; **watchdog** (không bỏ lỡ cú chạy lớn); **XAU-ExtPoller** (đọc t.me/s công khai); shadow forward H6/H3; **XAU-LevelLogger**; chuẩn hoá mẫu tin Telegram v2→v3→v4 (CFD, không ngoặc, tách bias trước phiên + VÀO VÙNG / PHÁ MỨC).
- 20/11 22:10: nâng cấp nguồn tín hiệu (t110u "Làm hết các nâng cấp"), chỉ log/shadow.
- 23/11: nguồn macro (t118u), log-only.

### 24–27/11/2026 – Chuyển dần khỏi Sierra, roll hợp đồng
- 24/11 (theo backup): breakfix, ES/NQ, autoopen Fxaurum, **tg_route**, idxfeed, **gc_roll**, idxopt MT5, brkcap, BTC 24h, **tắt tin NAS100** (mutenq), bỏ cửa sổ hiện.
- 25/11: đăng nhập XM (xmlogin).
- 27/11 18:15: GC roll sang **GCG7** (cutoff 27/11 05:00, theo khối lượng 26/11: GCZ6 3.991 vs GCG7 70.917).

### 27–28/11/2026 – Nghiên cứu hệ giao dịch MT5
- Đêm 27–28/11: lọc hệ SP500 & vàng (bản USD 10k) → nhánh `grok/he-thong-da-loc-2026-11-28`.
- 28/11: kịch bản v2/v3, quy đổi lot, EA `BRAIN_XuLiLenh_r5` → nhánh `grok/scenarios-v3`.
- 28/11 (XSD-20): nghiên cứu FX & CFD khác → **FX không có lợi thế** (tín hiệu thật không hơn placebo: 47 vs 57 vs 49 cấu hình qua OOS).
- 28/11: rà soát mẫu tin (alertreview), alerts v2, sửa giá CFD (cfdfix).

### 29/11/2026 – Chốt khung
- **Vốn và lot (anh định chính):** vốn **100 USD = 10.000 cent** (Exness Standard Cent), hai tài khoản tách vàng / SP500. Lot cơ sở vàng 0,01, SPX 0,10. Anh: "Lot đó là lot tối ưu cho hệ thống, tôi sẽ tự linh hoạt".
- **Chỉ số khác bỏ:** chỉ số chỉ có trên XM Micro, lot tối thiểu 0,1 (1 lot = 1 đơn vị chỉ số) → US30/GER40 quá đắt cho vốn này. Exness cent chỉ dùng vàng + SP500.
- **FX:** đã kiểm cả Rithmic 6E/6B/6A/6C/6J → không lợi thế. USDCAD fade lệnh lớn chỉ là ứng viên giấy, yếu.
- **Kênh Telegram mới:** the brain-xau (vàng) và the brain-sp500 (SP500); tin system ở chat cũ. Tin test do anh yêu cầu gửi 09:19:41 và 09:19:57. NAS100 và BTC tắt.
- **Nguồn bổ sung (src_eval):** kiểm định từng kênh Telegram → triển khai `ext_rules.py` (09:50).
- **Sierra:** anh quyết định bỏ (t192u–t196u). Chuyển luồng ES/NQ sang feed gateway (es_feed/nq_feed, XAU-NqFeed). Kiểm chứng công cụ chỉ Sierra có (of_tools_eval) → chỉ **ES phá IB** qua; không có gì cho vàng.
- **t197u "Duyệt hết"**: (1) dòng "phá IB" trong tin SP500 (tham khảo, không tính điểm) – xong 10:53; (2) bật ghi DOM/heatmap Fxaurum – xong; (3) sao lưu tick Sierra sang `E:\GrokWork\sierra_archive_20261129` (40 file, 12,24GB, khớp đủ) – xong 11:07.
- **t198u:** dọn máy, chuyển nguồn điện High performance → **Balanced** (vẫn không ngủ/ngủ đông/tắt ổ khi cắm điện).
- **t199u "có platform rồi vẫn cần MBO sao?"** → Platform ghi đủ MBO từng lệnh → **tắt recorder MBO riêng**. Danh sách ghi Platform: COMEX.GCG7, CME.ESZ6, CME.ESH7. Thứ tự lưu **E → D → C**.
- **t200u–t201u:** xoá dữ liệu MT5 cũ (mt5_demo_dl, mt5_tester p3/p5, cache p4/p6), luu_tru_brain2, Research SP500\lab, mt5_runs. **Giữ D:\Riot Games (LoL)**. Pagefile D: 48GB → 4–16GB (cần khởi động lại).
- **t202u:** khung hệ thống tạm chốt; viết bộ tài liệu này.
- **t203u:** anh hỏi "Platform đã ok rồi đúng không, không cần ATAS / Sierra / Bookmap / Deepchart nữa?" → **Đúng: Fxaurum Platform đủ dùng**, không cần ATAS, Sierra, Bookmap hay Deepchart. **Ngoại lệ: CL** vẫn chỉ có dữ liệu từ Sierra → phải làm `cl_feed` (lấy CL từ gateway) **trước khi hủy Sierra**. Lưu tài liệu trên máy nhà để AI máy nhà đọc được.

- **Chiều 29/11:** máy nhà tắt lúc 12:27 theo yêu cầu anh (t204u).
- **Quan điểm vàng của anh (t206u–t208u, quyết định riêng của anh, không phải tín hiệu hệ):** kỳ vọng sóng hồi cuối năm / Tết cho toàn thị trường → bias MUA vàng, đánh đầu cơ, TP 3.900, chờ giá hồi rồi DCA mua liên tục, chốt rổ rồi lặp lại. Bot khuyên: giới hạn số lớp DCA (vd. tối đa 4), giãn cách cố định, đặt trước mức lỗ tổng sẽ dừng, chốt từng phần ở các Call Wall, đứng ngoài khi data đảo sang bán.
- **t205u / t213u – data đã gần trần trader cá nhân:** thứ còn thiếu là bằng chứng chạy thật (forward-test cent 4–8 tuần, chi phí thật Exness, quản trị rủi ro danh mục), không phải thêm data.
- **t209u–t210u – đánh giá nền tảng:** Sóc Việt / SocSwift (cộng đồng + phần mềm GEX cổ phiếu/SPX 0DTE, không có data vàng; quảng cáo winrate không kiểm chứng được) và Dan Steel (DS GEX, Dan Steel Trading, DS Scalper; chủ yếu SPX/NQ 0DTE, không xuất được lịch sử tín hiệu) → **không đáng mua**.
- **t211u–t212u:** rà ~13 nguồn GEX tương tự. Đáng thử nếu trả phí: MenthorQ (GEX tính trực tiếp từ options futures GC/ES), quantedOptions (GEX SPX theo phút, có lịch sử), Gexbot (API lịch sử SPX/ES). **Anh chọn chỉ dùng nguồn MIỄN PHÍ.** Đã mở tài khoản DS GEX miễn phí làm nguồn dự phòng (login lưu trong vault Grok).


- **Chiều–tối 29/11 (máy nhà đã bật lại):** đồng bộ HANDOFF; health check sau reboot. Rithmic Market Data từ chối login lúc 16:09 (rp=13, “Please contact the FCM/IB”) — chỉ thử một lần rồi dừng; anh cần kiểm tra tài khoản/gói Fxaurum.
- **t215u–t216u HB QuantFlow:** đã tạo tài khoản miễn phí `thebrainago`, không mua (free khóa hết; không GEX/order flow; xem `07_vi_mo_va_dca.md`).
- **t217u–t218u:** rà nguồn vĩ mô miễn phí rồi backtest (`/workspace/macro_bt`). COT theo quỹ vàng **gây lỗ** OOS — bỏ. Giữ yếu: DGS2 5 phiên cho vàng; DIX>0,45 + VIX contango cho SPX tuần. Chắc nhất: bộ lọc biến động GVZ/VIX/GEX.
- **t219u–t220u:** gắn XAU-MacroFilter log-only (05:30 và 13:00 giờ VN). Backtest DCA/TP theo biến động thắng khoảng cách cố định; anh duyệt bảng và lưu vào báo cáo “1” / `latest.json`. Chưa chặn lệnh, chưa gắn vào engine.

## Những lần anh sửa / định chính quan trọng
| Chủ đề | Định chính |
|---|---|
| Vốn | 100 USD = 10.000 cent, không phải 10.000 USD như các bản 28/11 |
| Lot | Vàng 0,01 lot cent tối thiểu; SPX 0,10; lot sách là "tối ưu", anh tự linh hoạt |
| Sàn | Exness cent chỉ vàng + SP500; chỉ số khác trên XM Micro quá đắt → bỏ |
| FX | Không đưa FX vào sổ |
| Sierra | Bỏ; Platform thay thế. CL cần cl_feed trước khi hủy |
| MBO | Không cần recorder riêng khi Platform đã ghi |
| Nguồn data trả phí | Chỉ dùng nguồn miễn phí (DS GEX, ApexVol, Barchart); không mua MenthorQ/quantedOptions/Gexbot; không mua HB QuantFlow |
| COT vàng | Không đi theo quỹ (OOS lỗ). Fade cực đoan chỉ theo dõi, chưa chấm điểm |
| DCA đầu cơ vàng | Giãn cách theo chế độ biến động (bảng trong `07_vi_mo_va_dca.md`), tối đa 5 tầng, một dừng chung |
| Giá trong tin | Luôn là giá CFD (MT5), không ngoặc, MUA/BÁN tiếng Việt |
