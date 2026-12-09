# CATALOG – Hiệu ứng thị trường CÓ LÝ THUYẾT (không phải mẫu dò mù)

> Ngày soạn: 09/12/2026 (giờ VN, UTC+7). Soạn cho anh Việt Anh – CFD Exness/XM: XAUUSD, US500, USDJPY, EURUSD, GBPUSD, USDCAD (không ETF).
> Tệp đi kèm: `catalog.csv` (cùng nội dung dạng bảng, mở bằng Excel). Chưa chạy backtest nào – đây là bước 1 (gom lý thuyết + nguồn). Không có bí mật/số tài khoản trong file.

## 0. Tóm tắt 10 dòng

- Em gom **28 hiệu ứng** có cơ chế (dòng lệnh, giờ fix, giao ca phiên, tái cân bằng quỹ, lịch/mùa vụ, sự kiện ngân hàng trung ương). Mỗi hiệu ứng có giờ VN, luật test, dữ liệu cần, độ mạnh bằng chứng và link nguồn.
- Điểm xếp hạng = **cơ chế (1–5) × bằng chứng hiện tại (1–5) × hợp phí CFD (1–5)**, tối đa 125. Bằng chứng tính theo **còn sống sau công bố hay không**, không theo bài gốc.
- **Nhóm nên test trước (8):** E13, E03, E07, E08, E01, E10, E04, E22 (E22 chọn thêm để có 1 hiệu ứng vàng, dù xếp hạng 11). Ba giả thuyết của anh (E05, E20, E24) test thêm vì anh hỏi.
- **Cảnh báo chung:** hầu hết hiệu ứng nổi tiếng đã suy giảm sau công bố (Gotobi mất từ 2023; pre-FOMC giảm từ 44.5 bp xuống 9.2 bp sau 2015; động lượng nửa giờ cuối thua sau phí 2014–2026). Nhiều hiệu ứng chỉ 1–10 bp, nhỏ hơn hoặc ngang spread CFD.
- 3 giả thuyết của anh: **E20 (vàng 12:30)** – giờ SGE đúng nhưng SGE đang đóng cửa lúc 12:00 VN và chưa có nguồn cho luật 'đánh ngược'; **E24 (CAD tháng 7–8)** – chỉ đúng nửa (tháng 7 CAD mạnh nhẹ, tháng 8 CAD yếu); **E05 (JPY sau London)** – có hỗ trợ thống kê nhỏ (JPY là ngoại lệ yếu đi sau fix London, ~1.2 bp/ngày) nhưng 'Á rút' không có nguồn.

## 1. Cách đọc – quy đổi giờ sang Việt Nam (UTC+7, không DST)

Công thức: **VN = ET + 12 (mùa đông Mỹ, EST) hoặc ET + 11 (giờ hè Mỹ, EDT)**; **VN = London + 7 (GMT) hoặc + 6 (BST)**; **VN = CET + 6 hoặc CEST + 5**; **VN = JST − 2**; **VN = Bắc Kinh − 1**.

Hiện tại (09/12/2026) Mỹ đang EST, Anh GMT. Mùa đông gần nhất kết thúc: Mỹ chuyển giờ hè **14/03/2027**, Anh chuyển **28/03/2027** (BST), Mỹ về EST **01/11/2026**, Anh về GMT **25/10/2026** (đã qua). Hai tuần 14–28/03 (và tuần 25/10–01/11) London–New York lệch 4 giờ thay vì 5: **mọi hiệu ứng buộc vào cả hai thị trường (fix London + giờ NY) phải gắn nhãn tuần lệch DST**. Nhật và Trung Quốc không có DST.

| Mốc | Giờ gốc | VN – mùa đông (EST/GMT/CET) | VN – mùa hè (EDT/BST/CEST) |
|---|---|---|---|
| Fix Tokyo TTM | 9:55 JST | 07:55 | 07:55 |
| SGE phiên sáng / nghỉ / chiều / đêm | 9:00–11:30 / 11:30–13:30 / 13:30–15:30 / 20:00–02:30 BJT | 08:00–10:30 / 10:30–12:30 / 12:30–14:30 / 19:00–01:30 | như cột trái |
| SGE benchmark AM / PM | 10:15 / 14:15 BJT | 09:15 / 13:15 | như cột trái |
| LBMA/IBA auction AM / PM | 10:30 / 15:00 London | 17:30 / 22:00 | 16:30 / 21:00 |
| Fix ECB | 14:15 CET | 20:15 | 19:15 |
| Fix WM/Reuters London | 16:00 London | 23:00 | 22:00 |
| NFP/CPI Mỹ | 8:30 ET | 20:30 | 19:30 |
| FOMC công bố | 14:00 ET | 02:00 (hôm sau) | 01:00 (hôm sau) |
| Mở cửa/Đóng cửa cash Mỹ | 9:30 / 16:00 ET | 21:30 / 04:00 | 20:30 / 03:00 |
| Overnight drift (E09) | 2:00–3:00 ET | 14:00–15:00 | 13:00–14:00 |
| Nửa giờ cuối (E11) | 15:30–16:00 ET | 03:30–04:00 | 02:30–03:00 |
| Rollover FX/vàng | 17:00 ET | 05:00 | 04:00 |

Giờ server MT5 của Exness/XM khác nhau – **phải xác nhận offset trong terminal** trước khi cắt dữ liệu theo giờ.

## 2. Phí CFD, swap, rollover – áp dụng cho MỌI hiệu ứng

- Hiệu ứng ngắn (1–5 phút) gần như bị spread + trượt giá ăn hết (E02: +1.64 bp/ngày trước phí → −0.74 bp sau phí; E04: âm sau phí đầy đủ, chỉ dương nếu giảm 50% spread).
- **Rollover ~04:00–05:00 VN (17:00 ET)**: spread nở. brain2 ghi nhận spread giãn 5–9 lần lúc đổi ngày và có cổng chặn hệ 'ăn khe giá đổi ngày' (`BO_TIEU_CHI_MOI.md`). Cửa sổ E05, E19, E10 đi qua giờ này.
- **Swap**: giữ qua đêm trả/nhận swap, **thứ Tư ×3** (brain2 cũng ghi 'ngày ×3'; Liquidity Hunters dùng giả định 1.5 bp/đêm cho vàng, tự nêu là giả định). Phải đo swap thật từng cặp trên Exness/XM (brain2 đã có `mt5tools/do_phi_san.py`).
- **Carry value-date** (E19): lợi nhuận spot qua 17:00 ET một phần chỉ là carry, đã có trong swap CFD → không phải alpha.
- **Suy giảm sau công bố**: học thuật US thường nêu hiệu ứng nhỏ đi sau công bố; ở đây mỗi mục có ghi số theo giai đoạn nếu tìm được.

## 3. Bảng xếp hạng (cơ chế × bằng chứng × hợp phí)

| Hạng | ID | Hiệu ứng | Công cụ | Bằng chứng | M | E | C | Điểm | Nhóm |
|---|---|---|---|---|---|---|---|---|---|
| 1 | E13 | Bán cổ phiếu do tái cân bằng danh mục cuối tháng/quý (quỹ 60/40) | US500 | trung bình (mới, 1 bài) | 4 | 3 | 4 | 48 | **TEST TRƯỚC** |
| 2 | E03 | Fix London 16:00 cuối tháng – dòng hedge của quỹ cổ phiếu quốc tế | EURUSD, GBPUSD, USDJPY, USDCAD | trung bình | 5 | 3 | 3 | 45 | **TEST TRƯỚC** |
| 3 | E07 | Pre-FOMC drift – chứng khoán Mỹ tăng 24h trước công bố FOMC | US500 (XAUUSD không có hiệu ứng) | trung bình – ĐÃ SUY GIẢM | 3 | 3 | 4 | 36 | **TEST TRƯỚC** |
| 4 | E08 | Turn-of-the-month – chứng khoán tăng quanh giao tháng | US500 | trung bình–mạnh trong lịch sử, đã dịch chuyển | 3 | 3 | 4 | 36 | **TEST TRƯỚC** |
| 5 | E01 | Gotobi – USDJPY tăng dần về giờ fix Tokyo 9:55 | USDJPY | trung bình – ĐÃ SUY GIẢM | 5 | 2 | 3 | 30 | **TEST TRƯỚC** |
| 6 | E10 | Overnight vs intraday – lợi nhuận chủ yếu nằm ở close→open | US500 (vàng: xem E18) | trung bình | 3 | 3 | 3 | 27 | **TEST TRƯỚC** |
| 7 | E04 | Chữ V của USD quanh 3 mốc fix (Tokyo – ECB – London) | EURUSD, GBPUSD, USDJPY, USDCAD | trung bình – nhỏ sau phí | 4 | 3 | 2 | 24 | **TEST TRƯỚC** |
| 8 | E06 | Tiền tệ yếu đi trong giờ giao dịch của chính nó (EUR/USD, GBP/USD) | EURUSD, GBPUSD | trung bình – đã suy giảm | 4 | 3 | 2 | 24 | dự phòng |
| 9 | E09 | Overnight drift – S&P500 futures tăng 2:00–3:00 ET (giờ mở cửa châu Âu) | US500 | mạnh (học thuật) – nhỏ so với phí | 3 | 4 | 2 | 24 | dự phòng |
| 10 | E11 | Động lượng nửa giờ cuối – gamma của dealer quyền chọn và ETF đòn bẩy | US500 | yếu–trung bình | 4 | 2 | 3 | 24 | dự phòng |
| 11 | E22 | Vàng: mùa vụ theo tháng (đám cưới/lễ Ấn Độ, Tết Trung Quốc, mua phòng hộ) | XAUUSD | yếu–trung bình, mâu thuẫn tháng | 3 | 2 | 4 | 24 | **TEST TRƯỚC** |
| 12 | E24 | USDCAD: mùa vụ tháng 7–8 (CAD mạnh cuối tháng 7 rồi yếu) | USDCAD | yếu | 3 | 2 | 4 | 24 | **giả thuyết của anh – test** |
| 13 | E15 | Halloween / 'Sell in May' – nắm giữ tháng 11–4 | US500 | trung bình (đa quốc gia) – có tranh cãi | 2 | 3 | 3 | 18 | dự phòng |
| 14 | E12 | Quyền chọn đáo hạn (OPEX): ghim giá về strike, tuần đáo hạn | US500 | yếu (cho chỉ số) | 4 | 2 | 2 | 16 | dự phòng |
| 15 | E25 | Cuối năm tài khóa Nhật (tháng 3): hồi hương vốn → JPY mạnh | USDJPY | yếu (bị bác) | 4 | 1 | 4 | 16 | loại/ghi nhận |
| 16 | E02 | Đảo chiều ngay sau fix Tokyo (07:55 VN) – mọi ngày | USDJPY | trung bình (thống kê) – KHÔNG ăn được sau phí | 5 | 3 | 1 | 15 | dự phòng |
| 17 | E14 | Hiệu ứng trước ngày lễ (pre-holiday) của chứng khoán Mỹ | US500 | yếu (đã biến mất) | 3 | 1 | 4 | 12 | loại/ghi nhận |
| 18 | E18 | Vàng: lợi nhuận phiên Á/qua đêm cao hơn phiên Mỹ | XAUUSD | yếu–trung bình, mâu thuẫn | 3 | 2 | 2 | 12 | dự phòng |
| 19 | E19 | Vàng: trôi tăng sau mở cửa lại 17:00 ET (chủ yếu là carry value-date) | XAUUSD | yếu (một nguồn blog) | 5 | 2 | 1 | 10 | loại/ghi nhận |
| 20 | E20 | Vàng: giao ca phiên Thượng Hải 12:30 VN (giả thuyết của anh) | XAUUSD | yếu (chưa có bằng chứng) | 3 | 1 | 3 | 9 | **giả thuyết của anh – test** |
| 21 | E05 | USDJPY tăng sau fix London → đóng cửa New York (JPY ngoại lệ) | USDJPY | yếu | 2 | 2 | 2 | 8 | **giả thuyết của anh – test** |
| 22 | E16 | Santa Claus rally (5 ngày cuối tháng 12 + 2 ngày đầu tháng 1) | US500 | yếu | 2 | 1 | 4 | 8 | loại/ghi nhận |
| 23 | E17 | Hiệu ứng Thứ Hai / cuối tuần | US500 | yếu (đã biến mất ở cổ phiếu vốn hóa lớn) | 2 | 1 | 4 | 8 | loại/ghi nhận |
| 24 | E21 | Vàng: giá fix LBMA AM/PM (auction IBA) | XAUUSD | yếu | 4 | 1 | 2 | 8 | loại/ghi nhận |
| 25 | E23 | Tết Trung Quốc – phí bảo hiểm giá vàng Thượng Hải | XAUUSD (chỉ gián tiếp) | trung bình (cho premium) – không áp dụng cho giá CFD | 4 | 2 | 1 | 8 | loại/ghi nhận |
| 26 | E27 | Vàng: giữ vàng trước FOMC/CPI/NFP (pre-announcement) | XAUUSD | yếu (bị bác) | 2 | 1 | 3 | 6 | loại/ghi nhận |

**Không xếp hạng (bộ lọc nền, bắt buộc dùng):** E26 (ngày tin NFP/CPI), E28 (biến động theo phiên).
Cách chọn top 8: lấy 7 hiệu ứng đầu theo điểm không trùng (E13, E03, E07, E08, E01, E10, E04) + E22 để có một hiệu ứng vàng. E06, E09, E11 (cùng 24 điểm) để dự phòng vì phí ăn nhiều hơn hoặc đã mất theo replicate.

## 4. Nhóm nên test trước – tóm tắt mỗi hiệu ứng

- **E13 – Bán cổ phiếu do tái cân bằng danh mục cuối tháng/quý (quỹ 60/40)** (US500). *Cơ chế:* Quỹ hưu trí/danh mục cân bằng phải bán cổ phiếu khi cổ phiếu tăng hơn trái phiếu so với tỷ trọng mục tiêu (60/40) vào các ngày cuối tháng/quý. *Giờ VN:* Ngày giao dịch cuối tháng và cuối quý (cuối tháng 3/6/9/12). *Bằng chứng:* trung bình (mới, 1 bài).
- **E03 – Fix London 16:00 cuối tháng – dòng hedge của quỹ cổ phiếu quốc tế** (EURUSD, GBPUSD, USDJPY, USDCAD). *Cơ chế:* Quỹ đầu tư cổ phiếu quốc tế hedge ngoại tệ một lần/tháng, đúng lúc fix WM/Reuters 4pm London cuối tháng. *Giờ VN:* Ngày làm việc CUỐI tháng, 15:00→16:00 London = 22:00→23:00 VN (giờ mùa đông GMT) hoặc 21:00→22:00 VN (giờ hè BST). *Bằng chứng:* trung bình.
- **E07 – Pre-FOMC drift – chứng khoán Mỹ tăng 24h trước công bố FOMC** (US500 (XAUUSD không có hiệu ứng)). *Cơ chế:* Chưa có lời giải theo lý thuyết định giá chuẩn. *Giờ VN:* FOMC công bố 14:00 ET ngày họp = 02:00 VN hôm sau (EST) / 01:00 VN (EDT). *Bằng chứng:* trung bình – ĐÃ SUY GIẢM.
- **E08 – Turn-of-the-month – chứng khoán tăng quanh giao tháng** (US500). *Cơ chế:* Dòng tiền chuẩn hóa theo tháng: lương, quỹ hưu trí/401k nạp tiền, thanh toán đồng loạt đầu tháng (Ogden 1990). *Giờ VN:* Từ đóng cửa ngày giao dịch thứ 2 từ cuối tháng (hoặc ngày −1) đến đóng cửa ngày +3. *Bằng chứng:* trung bình–mạnh trong lịch sử, đã dịch chuyển.
- **E01 – Gotobi – USDJPY tăng dần về giờ fix Tokyo 9:55** (USDJPY). *Cơ chế:* Ngày 5/10/15/20/25/30 doanh nghiệp nhập khẩu Nhật trả tiền bằng USD, cần mua USD theo tỷ giá TTM (chốt 9:55 JST). *Giờ VN:* Fix 9:55 JST = 07:55 VN (Nhật không có DST nên giờ VN cố định). *Bằng chứng:* trung bình – ĐÃ SUY GIẢM.
- **E10 – Overnight vs intraday – lợi nhuận chủ yếu nằm ở close→open** (US500 (vàng: xem E18)). *Cơ chế:* Hai nhóm nhà đầu tư giao dịch ở hai thời điểm khác nhau (Lou–Polk–Skouras: 'tug of war' – nhà đầu tư cá nhân/ngắn hạn trong ngày, tổ chức qua đêm); mỗi phần có động lượng riêng và đảo chiều ở phần kia. *Giờ VN:* Từ đóng cửa cash Mỹ 16:00 ET (03:00/04:00 VN) đến mở cửa 9:30 ET (20:30 VN EDT / 21:30 VN EST). *Bằng chứng:* trung bình.
- **E04 – Chữ V của USD quanh 3 mốc fix (Tokyo – ECB – London)** (EURUSD, GBPUSD, USDJPY, USDCAD). *Cơ chế:* Có cầu USD vô điều kiện tại các fix (khách mua USD theo giá fix). *Giờ VN:* Tokyo 9:55 JST = 07:55 VN. *Bằng chứng:* trung bình – nhỏ sau phí.
- **E22 – Vàng: mùa vụ theo tháng (đám cưới/lễ Ấn Độ, Tết Trung Quốc, mua phòng hộ)** (XAUUSD). *Cơ chế:* Cầu vàng vật chất mùa cưới/lễ hội Ấn Độ (Diwali…) và trước Tết Trung Quốc; phòng hộ trước biến động cổ phiếu tháng 9–10 (Halloween effect). *Giờ VN:* Hiệu ứng theo tháng: không phụ thuộc giờ; quy đổi giờ chỉ cần cho giá đóng cửa D1 (17:00 ET = 05:00/04:00 VN). *Bằng chứng:* yếu–trung bình, mâu thuẫn tháng.

Ba giả thuyết của anh: **E05** (USDJPY tăng sau fix London → đóng cửa New York (JPY ngoại lệ)); **E20** (Vàng: giao ca phiên Thượng Hải 12:30 VN (giả thuyết của anh)); **E24** (USDCAD: mùa vụ tháng 7–8 (CAD mạnh cuối tháng 7 rồi yếu)).

## 5. Ba giả thuyết của anh – đánh giá thẳng

**E05 – USDJPY: 'JPY yếu sau phiên London vì châu Á rút' → có hỗ trợ nhỏ, cơ chế chưa có nguồn.**
- Krohn–Mueller–Whelan (Bank of Canada SWP 2021-48, đăng Journal of Finance), 1999–2019: mọi đồng tiền G9 tăng so với USD sau fix London 16:00, trừ yên: yên **yếu đi 2.92%/năm (t=−3.03)**. Quy ra khoảng 1.2 bp/ngày (phép tính của em) – dưới spread.
- Bài này giải thích bằng cầu USD tại fix và dealer, không phải 'Á rút'. Ý 'so sức mạnh với DXY' của anh là kiểm tra hợp lý: khi USD chung mạnh sau fix, JPY yếu thêm hay không.
- Breedon–Ranaldo cho kết quả nhỏ và không ra lãi sau phí cho USDJPY. Hai bài lệch nhẹ về hướng trong giờ Á.
- Kết luận: **yếu đến trung bình** về hiệu ứng, chưa đủ cơ chế. Test rẻ, đáng làm cho đầy đủ.

**E24 – CAD tháng 7–8 → chỉ đúng nửa.**
- Lý do hay được nêu: mùa lái xe hè đẩy dầu/xăng tăng, CAD lên đỉnh cuối tháng 7 rồi yếu đến cuối tháng 9 (MRCI/Barchart: 14/15 năm – nguồn nhà bán dữ liệu).
- Số liệu USDCAD 22 năm (Market Pulse Hub): tháng 7 −0.54% (CAD mạnh, nhưng chỉ 13/22 năm), tháng 8 **+0.36%** (CAD yếu, 14/22 năm). Nghĩa là CAD mạnh tháng 7, yếu tháng 8 – không phải tăng cả hai. 5 năm gần nhất tháng 7 +0.48% (đảo dấu).
- Bank of Canada: giá hàng hóa dự báo CAD tốt theo ngày, yếu theo tháng/quý; em không tìm thấy nghiên cứu học thuật về mùa vụ tháng của CAD. **Bằng chứng yếu.**

**E20 – Vàng đánh ngược nến 12:00 VN lúc 12:30 → giờ SGE đúng, luật chưa có nguồn.**
- SGE (tài liệu chính thức): phiên chiều 13:30–15:30 giờ Bắc Kinh = **12:30–14:30 VN** ✔. Nhưng phiên sáng 9:00–11:30 BJT = 08:00–10:30 VN, nghỉ trưa 10:30–12:30 VN: **lúc 12:00 VN SGE đóng cửa**, nên 'phiên Á chốt lời lúc 12h' không khớp với SGE (có thể khớp sàn khác – em chưa có nguồn).
- Không tìm thấy bài nào cho thấy nến đi ngược xu hướng sáng thì đảo lúc phiên chiều SGE mở. Liquidity Hunters (M1 2022–2026): nửa giờ đầu phiên không dự báo gì (t từ −0.15 đến 1.44).
- Kết luận: **yếu / chưa có bằng chứng**. Vẫn test được như sự kiện 'giao ca' với đối chứng giờ khác – và anh quan sát thị trường thật nên có thể có thông tin ngoài tài liệu.

## 6. Chi tiết từng hiệu ứng (theo thứ tự hạng, rồi bộ lọc)

### E13 – Bán cổ phiếu do tái cân bằng danh mục cuối tháng/quý (quỹ 60/40) ⭐ TEST TRƯỚC
- **Công cụ:** US500
- **Cơ chế:** Quỹ hưu trí/danh mục cân bằng phải bán cổ phiếu khi cổ phiếu tăng hơn trái phiếu so với tỷ trọng mục tiêu (60/40) vào các ngày cuối tháng/quý. Cơ chế mang tính máy móc, có thể ước lượng trước.
- **Giờ (VN, UTC+7):** Ngày giao dịch cuối tháng và cuối quý (cuối tháng 3/6/9/12). Dự báo lợi nhuận NGÀY GIAO DỊCH KẾ TIẾP: cash Mỹ 20:30–03:00 VN (EDT) / 21:30–04:00 VN (EST).
- **Luật test (vào/ra/lọc):** Tín hiệu 'calendar rebalancing' = mức vượt tỷ trọng của cổ phiếu so với 60/40 sau lợi nhuận tháng/quý; khi tín hiệu cao → short US500 (hoặc né long) vào ngày cuối kỳ, đóng sau 1–2 ngày. Đối chứng: cùng ngày khi tín hiệu thấp.
- **Dữ liệu cần:** D1 US500 + D1 trái phiếu (US10Y/TY futures) để dựng tín hiệu
- **Độ mạnh bằng chứng:** trung bình (mới, 1 bài)
- **Số liệu:** Harvey et al. 'The Unintended Consequences of Rebalancing' (NBER w33554, 2025, sửa 01/2026): 1σ tín hiệu tăng ⇒ lợi nhuận cổ phiếu ngày kế tiếp thấp hơn ~16–17 bp, đảo chiều trong 2 tuần. Ngược lại: bài blog L&G thử với ước tính dòng tiền của Goldman: không thấy quan hệ rõ ràng giữa dòng bán cuối tháng và S&P500.
- **Nguồn:** https://www.nber.org/papers/w33554 ; https://am.landg.us.com/insights/insights-blog/a-rebuttal-of-rebalancing-downsides/
- **Lưu ý (phí/swap/rollover/suy giảm):** Bài mới, chưa có tái lập độc lập nhiều; tín hiệu phụ thuộc cách dựng 60/40 (cần xác định trước, không tinh chỉnh). E13 (bán cuối kỳ) và E08 (mua quanh giao tháng) có thể ngược chiều nhau trong cùng vài ngày: phải kiểm riêng và đừng cộng gộp.
- **Điểm:** cơ chế 4 × bằng chứng 3 × hợp phí 4 = 48 (hạng 1) · Đã đọc: đọc qua tóm tắt tìm kiếm; chưa mở toàn văn

### E03 – Fix London 16:00 cuối tháng – dòng hedge của quỹ cổ phiếu quốc tế ⭐ TEST TRƯỚC
- **Công cụ:** EURUSD, GBPUSD, USDJPY, USDCAD
- **Cơ chế:** Quỹ đầu tư cổ phiếu quốc tế hedge ngoại tệ một lần/tháng, đúng lúc fix WM/Reuters 4pm London cuối tháng. Nếu cổ phiếu nước đó tăng hơn các nước khác trong tháng, quỹ phải bán thêm đồng tiền đó để giữ tỷ lệ hedge → đồng tiền yếu đi trước fix, rồi hoàn lại sau.
- **Giờ (VN, UTC+7):** Ngày làm việc CUỐI tháng, 15:00→16:00 London = 22:00→23:00 VN (giờ mùa đông GMT) hoặc 21:00→22:00 VN (giờ hè BST). Fix chính xác 16:00 London (cửa sổ 5 phút từ 2015). Phần đảo chiều: đến trưa hôm sau (London).
- **Luật test (vào/ra/lọc):** Tính hiệu số lợi nhuận cổ phiếu (S&P500 vs châu Âu/Anh/Nhật…) từ ngày 1 đến ngày áp chót của tháng. Nếu US500 vượt trội → bán USD (long EURUSD/GBPUSD, short USDJPY) từ 15:00 London, đóng trước 16:00 hoặc ngay sau fix; phiên bản 2: vào ngược chiều sau fix để ăn đảo chiều.
- **Dữ liệu cần:** M5/M1 FX major + D1 chỉ số cổ phiếu (S&P500, Stoxx, FTSE, Nikkei) để tính tín hiệu
- **Độ mạnh bằng chứng:** trung bình
- **Số liệu:** Melvin–Prins (2004–2012, 8–10 nước): hệ số −0.0142 → cổ phiếu tăng 10% thì tiền tệ giảm 14 bp trong giờ trước fix; 72% biến động trước fix được hoàn lại trước trưa hôm sau. Evans (21 cặp, 2004–2013): biến động trước fix bất thường, hệ số tương quan trước/sau fix âm, đặc biệt cuối tháng; ±15 bp trong 15:45–16:00.
- **Nguồn:** https://www.sciencedirect.com/science/article/abs/pii/S1386418114000779 ; https://www.sciencedirect.com/science/article/abs/pii/S0378426617302327 ; http://open-familyoffice.com/strategies/fx-month-end-equity-hedge.html
- **Lưu ý (phí/swap/rollover/suy giảm):** Chỉ ~12 quan sát/năm. Theo khuyến nghị của FSB, từ 2015 cửa sổ tính fix được kéo lên 5 phút (nguồn tổng hợp OreStudio) nên hiệu ứng có thể nhỏ đi; phải chia 2004–2014 / 2015+. Biên độ ~14 bp so với spread EURUSD vài phần mười pip: khả thi hơn các hiệu ứng M1. Giờ trùng 22:00–23:00 VN là lúc spread thường bình thường, nhưng rollover 04:00–05:00 VN thì không.
- **Điểm:** cơ chế 5 × bằng chứng 3 × hợp phí 3 = 45 (hạng 2) · Đã đọc: đọc trực tiếp phần tóm tắt/abstract; chưa đọc toàn văn

### E07 – Pre-FOMC drift – chứng khoán Mỹ tăng 24h trước công bố FOMC ⭐ TEST TRƯỚC
- **Công cụ:** US500 (XAUUSD không có hiệu ứng)
- **Cơ chế:** Chưa có lời giải theo lý thuyết định giá chuẩn. Giả thuyết: phần bù cho sự bất định tích tụ trước sự kiện lớn rồi được giải tỏa (Hu–Pan–Wang–Zhu); mạnh hơn khi VIX cao, đường cong lãi suất phẳng.
- **Giờ (VN, UTC+7):** FOMC công bố 14:00 ET ngày họp = 02:00 VN hôm sau (EST) / 01:00 VN (EDT). Cửa sổ: từ 24 giờ trước = 02:00 VN (EST) / 01:00 VN (EDT) ngày họp → ngay trước giờ công bố. Chỉ các cuộc họp theo lịch (8 lần/năm).
- **Luật test (vào/ra/lọc):** Long US500 24h trước công bố, đóng ngay trước giờ công bố (không giữ qua tin). Lọc: VIX cao, có họp báo. Đối chứng: 24h ngẫu nhiên không có FOMC.
- **Dữ liệu cần:** M5/M1 US500 + lịch FOMC (2000–nay)
- **Độ mạnh bằng chứng:** trung bình – ĐÃ SUY GIẢM
- **Số liệu:** Lucca–Moench (NY Fed SR 512): từ 1994, S&P500 tăng trung bình 49 bp trong 24h trước FOMC, Sharpe >1.1, ~80% lợi nhuận vượt trội cả năm; không có ở trái phiếu. Kurov–Wolfe–Gilbert: giảm từ ~44.5 bp (2011–2015) xuống 9.2 bp (2016–2019) với họp có họp báo; không có ở họp không họp báo. Pre-ECB: Euro Stoxx 50 +27 bp, tập trung 2010–2015. Vàng: không có hiệu ứng (xem E27).
- **Nguồn:** https://www.newyorkfed.org/research/staff_reports/sr512.html ; https://pmc.ncbi.nlm.nih.gov/articles/PMC7525326/ ; https://www.nber.org/papers/w25817 ; https://doi.org/10.5445/ir/1000117609
- **Lưu ý (phí/swap/rollover/suy giảm):** Chỉ ~8 quan sát/năm → cần nhiều năm. Thấy rõ suy giảm sau 2015. Giữ qua đêm VN: có swap + spread cuối phiên Mỹ. Không giữ qua công bố: độ trượt khi tin ra rất lớn.
- **Điểm:** cơ chế 3 × bằng chứng 3 × hợp phí 4 = 36 (hạng 3) · Đã đọc: đọc trực tiếp (abstract/PDF NY Fed); Kurov qua tóm tắt

### E08 – Turn-of-the-month – chứng khoán tăng quanh giao tháng ⭐ TEST TRƯỚC
- **Công cụ:** US500
- **Cơ chế:** Dòng tiền chuẩn hóa theo tháng: lương, quỹ hưu trí/401k nạp tiền, thanh toán đồng loạt đầu tháng (Ogden 1990). McConnell–Xu: không giải thích được bằng áp lực mua cuối tháng đo bằng khối lượng/dòng vốn quỹ → vẫn còn là 'câu đố'.
- **Giờ (VN, UTC+7):** Từ đóng cửa ngày giao dịch thứ 2 từ cuối tháng (hoặc ngày −1) đến đóng cửa ngày +3. Đóng cửa cash Mỹ 16:00 ET = 04:00 VN (EST) / 03:00 VN (EDT) ngày hôm sau. Dữ liệu CFD US500 giao dịch gần 24h nên cần định nghĩa 'ngày' theo giờ NY.
- **Luật test (vào/ra/lọc):** Long US500 từ close ngày −2 đến close ngày +3 (hoặc −1→+3 theo Lakonishok–Smidt). So sánh với 4 ngày liên tiếp ngẫu nhiên và với phần còn lại của tháng (ROM). Chia theo thập kỷ.
- **Dữ liệu cần:** D1 (hoặc H1 gắn giờ NY) US500 từ 1990+ (mở rộng bằng S&P500 index)
- **Độ mạnh bằng chứng:** trung bình–mạnh trong lịch sử, đã dịch chuyển
- **Số liệu:** Lakonishok–Smidt (DJIA 1897–1986): 4 ngày TOM = +0.473% vs +0.349% cả tháng (phần còn lại của tháng âm). McConnell–Xu: 1926–2005 TOM giải thích gần hết thặng dư cổ phiếu; có ở 31/35 nước. Bài SPY 2001–2011: hiệu ứng truyền thống −1→+4 không còn, chuyển sang −4→+2.
- **Nguồn:** https://business.purdue.edu/faculty/mcconnell/publications/Equity-Returns-at-the-Turn-of-the-Month.pdf ; https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.1990.tb02435.x ; https://doi.org/10.19030/jber.v11i6.7888
- **Lưu ý (phí/swap/rollover/suy giảm):** Giữ 4–5 ngày: swap CFD chỉ vài ngày nên nhẹ. Hiệu ứng đã 'đi sớm' → không chọn cửa sổ tốt nhất theo dữ liệu (data-mining); phải đăng ký trước cửa sổ. 12 lần/năm: ~25 quan sát/2 năm; cần ≥10 năm.
- **Điểm:** cơ chế 3 × bằng chứng 3 × hợp phí 4 = 36 (hạng 4) · Đã đọc: đọc trực tiếp (McConnell–Xu, Ogden abstract, SPY abstract)

### E01 – Gotobi – USDJPY tăng dần về giờ fix Tokyo 9:55 ⭐ TEST TRƯỚC
- **Công cụ:** USDJPY
- **Cơ chế:** Ngày 5/10/15/20/25/30 doanh nghiệp nhập khẩu Nhật trả tiền bằng USD, cần mua USD theo tỷ giá TTM (chốt 9:55 JST). Ngân hàng biết trước lệnh nên mua USD sớm để cover → áp lực tăng lên USDJPY trước 9:55. Bất đối xứng vì nhà xuất khẩu không có thói quen trả theo ngày này.
- **Giờ (VN, UTC+7):** Fix 9:55 JST = 07:55 VN (Nhật không có DST nên giờ VN cố định). Cửa sổ nghiên cứu: từ ~03:00 JST (01:00 VN) đến 07:55 VN. Ngày nghỉ lễ Nhật: dời về ngày làm việc trước đó; paper bỏ thứ Hai.
- **Luật test (vào/ra/lọc):** Long USDJPY lúc 01:00 VN ngày Gotobi (T3–T6), đóng 07:55 VN. Đối chứng: các ngày không phải Gotobi cùng thứ trong tuần (hoán vị nhãn trong cùng tháng, như bài Zenn). Chạy riêng 2003–2017 / 2018–2022 / 2023+.
- **Dữ liệu cần:** M1 (bid+ask) USDJPY, lịch ngày lễ Nhật
- **Độ mạnh bằng chứng:** trung bình – ĐÃ SUY GIẢM
- **Số liệu:** Bessho et al. xác nhận trên 2018–2020. Zenn (JST 3:00→10:00): 2008–2017 chênh +6.64 bp (t=4.42); 2018–2020 +4.98 bp (t=2.89); 2021–2022 +1.22 bp (t=0.64); 2023-01→2026-06 −0.14 bp (t=−0.07); sau phí −2.74 bp. Urban Flux: nửa 'trước fix' gần như biến mất từ 2022–2025.
- **Nguồn:** https://arxiv.org/pdf/2301.13204 ; https://www.jstage.jst.go.jp/article/jafee/19/0/19_57/_html/-char/en ; https://zenn.dev/taichii/articles/5b89606d642114 ; https://apex-predator-x.com/archive-pub03-gotobi.html
- **Lưu ý (phí/swap/rollover/suy giảm):** Hiệu ứng nổi tiếng nên bị 'ăn' sau công bố: dữ liệu 2023+ cho thấy gần như chết. Cửa sổ 6h dài nên spread ít quan trọng nhưng swap qua đêm nếu vào trước 05:00 VN. Mẫu nhỏ (~6 ngày/tháng). Nên coi đây là bài kiểm chứng 'có còn sống không' hơn là hệ để chạy.
- **Điểm:** cơ chế 5 × bằng chứng 2 × hợp phí 3 = 30 (hạng 5) · Đã đọc: đọc trực tiếp (arXiv, Zenn, Urban Flux)

### E10 – Overnight vs intraday – lợi nhuận chủ yếu nằm ở close→open ⭐ TEST TRƯỚC
- **Công cụ:** US500 (vàng: xem E18)
- **Cơ chế:** Hai nhóm nhà đầu tư giao dịch ở hai thời điểm khác nhau (Lou–Polk–Skouras: 'tug of war' – nhà đầu tư cá nhân/ngắn hạn trong ngày, tổ chức qua đêm); mỗi phần có động lượng riêng và đảo chiều ở phần kia.
- **Giờ (VN, UTC+7):** Từ đóng cửa cash Mỹ 16:00 ET (03:00/04:00 VN) đến mở cửa 9:30 ET (20:30 VN EDT / 21:30 VN EST).
- **Luật test (vào/ra/lọc):** Long US500 qua đêm (close→open), flat trong phiên cash. So với buy&hold và với 'long chỉ trong phiên cash'. Đo bằng US500 CFD có phí swap thật.
- **Dữ liệu cần:** M5 US500 + giờ cash NY; cần swap thật
- **Độ mạnh bằng chứng:** trung bình
- **Số liệu:** Cliff–Cooper–Gulen (1993–2006): lợi nhuận dương từ close→open, ≈0 hoặc âm từ open→close, trên S&P500, ETF, futures (theo tóm tắt). Lou–Polk–Skouras (2019): overnight và intraday đều có momentum riêng và đảo chiều ở phần kia.
- **Nguồn:** https://www.semanticscholar.org/paper/Return-Differences-between-Trading-and-Non-Trading-Cooper-Cliff/ab1a9d1acad38e602fdd2c11a3ee815d8bd6c690 ; https://personal.lse.ac.uk/polk/research/TugOfWar.pdf
- **Lưu ý (phí/swap/rollover/suy giảm):** Giữ ~17 giờ mỗi đêm, hai lượt vào/ra mỗi ngày: phí + swap ăn nhiều. Phần overnight của CFD chứa nhiều thời gian Á/Âu nên 'qua đêm' ở đây ≠ phiên NY; chạy lại theo từng giai đoạn vì nguồn là 1993–2006.
- **Điểm:** cơ chế 3 × bằng chứng 3 × hợp phí 3 = 27 (hạng 6) · Đã đọc: đọc qua tóm tắt tìm kiếm; chưa mở bài gốc

### E04 – Chữ V của USD quanh 3 mốc fix (Tokyo – ECB – London) ⭐ TEST TRƯỚC
- **Công cụ:** EURUSD, GBPUSD, USDJPY, USDCAD
- **Cơ chế:** Có cầu USD vô điều kiện tại các fix (khách mua USD theo giá fix). Dealer bị hạn chế vốn nên pre-hedge: mua USD trước fix, rồi bán lại sau fix → USD tăng trước, giảm sau (đảo chiều).
- **Giờ (VN, UTC+7):** Tokyo 9:55 JST = 07:55 VN. ECB 14:15 CET = 20:15 VN (mùa đông CET) / 19:15 VN (CEST). London 16:00 = 23:00 VN (GMT) / 22:00 VN (BST). Hướng: USD tăng trước fix (EURUSD/GBPUSD giảm, USDJPY/USDCAD tăng), USD giảm sau fix.
- **Luật test (vào/ra/lọc):** Phiên bản đơn giản: ngược USD trong 1–3 giờ trước fix, đóng/đảo sau fix. Chạy từng fix riêng cho từng cặp. Lọc theo VIX cao (paper: tác động mạnh hơn khi VIX cao).
- **Dữ liệu cần:** M5 các cặp FX, VIX D1
- **Độ mạnh bằng chứng:** trung bình – nhỏ sau phí
- **Số liệu:** Krohn–Mueller–Whelan (BoC SWP 2021-48; Journal of Finance), G9, 1999–2019: ~2.5 bp/ngày mỗi bên; sau phí đầy đủ lợi nhuận âm, chỉ dương nếu giảm 50% spread (EUR 2.65%/năm, GBP 0.51%, JPY 2.73%). Bảng I: giai đoạn 2014–19 yếu hơn nhiều (post-Tokyo +2.08%/năm so với +6.3–7.0% các giai đoạn trước).
- **Nguồn:** https://www.bankofcanada.ca/wp-content/uploads/2021/10/swp2021-48.pdf ; https://doi.org/10.1111/jofi.13306
- **Lưu ý (phí/swap/rollover/suy giảm):** Vòng quay nhiều → phí quyết định. Hiệu ứng suy yếu 2014–19. Dùng làm bộ lọc hướng (không vào mua USD ngay trước fix) có ích hơn dùng làm hệ riêng.
- **Điểm:** cơ chế 4 × bằng chứng 3 × hợp phí 2 = 24 (hạng 7) · Đã đọc: đọc trực tiếp (toàn văn BoC)

### E06 – Tiền tệ yếu đi trong giờ giao dịch của chính nó (EUR/USD, GBP/USD)
- **Công cụ:** EURUSD, GBPUSD
- **Cơ chế:** Ngân hàng và quỹ có xu hướng là bên MUA ngoại tệ trong giờ địa phương của họ (EUR yếu trong phiên Âu, USD yếu trong phiên Mỹ). Doanh nghiệp không có kiểu này.
- **Giờ (VN, UTC+7):** Phiên Âu ≈ giờ mở cửa châu Âu → giờ mở Mỹ; phiên Mỹ ≈ từ lúc Mỹ mở đến đóng. Cắt giờ chính xác theo bài gốc (SNB WP 2011-4 mục 2) rồi quy đổi: London 07:00–16:00 = 14:00–23:00 VN (GMT) / 13:00–22:00 (BST); NY 08:00–17:00 ET = 20:00–05:00 VN (EST) / 19:00–04:00 (EDT). [Cần xác nhận đúng cắt giờ bằng cách đọc bài.]
- **Luật test (vào/ra/lọc):** Bán EURUSD trong phiên Âu, mua trong phiên Mỹ (và ngược cho GBPUSD tương tự). Kiểm riêng từng năm.
- **Dữ liệu cần:** M5/M1 EURUSD, GBPUSD
- **Độ mạnh bằng chứng:** trung bình – đã suy giảm
- **Số liệu:** Breedon–Ranaldo 1997–2007 (EBS, giá thật): EUR/USD Sharpe 1.3 (bán sáng) và 0.9 (mua chiều) sau phí; các cặp khác không có lãi sau phí. Bài CICF: 2007–2014 long-short EUR 6.60%/năm sau phí. Kiểm chứng 2010–2026 (blog Nhật, nguồn yếu): chênh +0.92 pip/lệnh nhưng −0.26 pip sau phí thật, mất hẳn sau 2020.
- **Nguồn:** https://www.snb.ch/public/asset/en/www-snb-ch/publications/research/working-papers/2011/working_paper_2011_04/publications0_en/working_paper_2011_04.n.pdf ; https://onlinelibrary.wiley.com/doi/10.1111/jmcb.12032 ; https://www.cicfconf.org/sites/default/files/paper_67.pdf ; https://note.com/icekingkling/n/n5e6315c990fc
- **Lưu ý (phí/swap/rollover/suy giảm):** Spread EBS (liên ngân hàng) hẹp hơn nhiều spread CFD lẻ; hiệu ứng ~0.1% hàng năm hóa. Swap qua đêm nếu giữ qua 04:00–05:00 VN.
- **Điểm:** cơ chế 4 × bằng chứng 3 × hợp phí 2 = 24 (hạng 8) · Đã đọc: đọc trực tiếp (SNB WP)

### E09 – Overnight drift – S&P500 futures tăng 2:00–3:00 ET (giờ mở cửa châu Âu)
- **Công cụ:** US500
- **Cơ chế:** Mất cân bằng lệnh sau đóng cửa Mỹ được giải quyết khi châu Âu mở cửa (thanh khoản quay lại); mạnh hơn sau phiên bán tháo trong ngày.
- **Giờ (VN, UTC+7):** 2:00–3:00 ET = 14:00–15:00 VN (EST) / 13:00–14:00 VN (EDT). Cố định theo giờ NY.
- **Luật test (vào/ra/lọc):** Long US500 lúc 2:00 ET, đóng 3:00 ET. Điều kiện phụ: ngày hôm trước giảm mạnh → hiệu ứng mạnh hơn.
- **Dữ liệu cần:** M1/M5 US500 (cần nến theo giờ NY)
- **Độ mạnh bằng chứng:** mạnh (học thuật) – nhỏ so với phí
- **Số liệu:** NY Fed SR 917 (Boyarchenko–Larsen–Whelan): 1998–2020, 3.7%/năm (1.48 bp/ngày), dương 20/23 năm, ý nghĩa 17/23 năm, vượt kiểm định nhiều giả thuyết.
- **Nguồn:** https://www.newyorkfed.org/research/staff_reports/sr917 ; https://libertystreeteconomics.newyorkfed.org/2021/05/the-overnight-drift-in-us-equity-returns/
- **Lưu ý (phí/swap/rollover/suy giảm):** 1.5 bp/giờ có thể thấp hơn spread US500 CFD → phải đo spread thực của Exness theo giờ. Là futures, CFD có thể khác. Chưa có dữ liệu sau 2020 trong bài.
- **Điểm:** cơ chế 3 × bằng chứng 4 × hợp phí 2 = 24 (hạng 9) · Đã đọc: đọc qua tóm tắt tìm kiếm

### E11 – Động lượng nửa giờ cuối – gamma của dealer quyền chọn và ETF đòn bẩy
- **Công cụ:** US500
- **Cơ chế:** (1) Dealer quyền chọn đang 'short gamma' phải mua khi giá lên, bán khi giá xuống để hedge → khuếch đại xu hướng trong ngày vào cuối phiên (Baltussen et al.). (2) ETF đòn bẩy phải tái cân bằng cùng chiều giá cuối phiên (Cheng–Madhavan).
- **Giờ (VN, UTC+7):** 15:30–16:00 ET = 03:30–04:00 VN (EST) / 02:30–03:00 VN (EDT).
- **Luật test (vào/ra/lọc):** Dấu của lợi nhuận từ close hôm trước đến 15:30 ET (cả phần 'rest of day', không chỉ nửa giờ đầu) → vào cùng chiều lúc 15:30, đóng 16:00; chỉ khi ngày thuộc loại short-gamma (proxy: VIX cao/giá phá biên).
- **Dữ liệu cần:** M5 US500; VIX; (gamma thật cần dữ liệu quyền chọn – không có)
- **Độ mạnh bằng chứng:** yếu–trung bình
- **Số liệu:** Gao–Han–Li–Zhou (JFE 2018, 1993–2013): lợi nhuận nửa giờ đầu dự báo nửa giờ cuối, R²≈1.6%. Baltussen et al. (JFE 2021): phần còn lại trong ngày mạnh hơn; chỉ khi dealer short gamma. Replicate 2026: 2014–2026 lỗ sau phí, SPY gần như đảo chiều. Vàng: không có (Liquidity Hunters t từ −0.15 đến 1.44). Ivanov–Lenkey: độ lớn ETF đòn bẩy bị tranh cãi.
- **Nguồn:** https://doi.org/10.1016/j.jfineco.2018.05.009 ; https://doi.org/10.1016/j.jfineco.2021.04.029 ; https://deadsignalslab.substack.com/p/replication-intraday-momentum-eight ; https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1539120 ; https://doi.org/10.1016/j.finmar.2018.09.001
- **Lưu ý (phí/swap/rollover/suy giảm):** Hiệu ứng nhỏ, đã mất sau 2014 theo replicate. Cửa sổ 30 phút lúc 03:00–04:00 VN, spread cuối phiên Mỹ thường rộng dần trước rollover. Không có dữ liệu gamma thật trên CFD.
- **Điểm:** cơ chế 4 × bằng chứng 2 × hợp phí 3 = 24 (hạng 10) · Đã đọc: đọc qua tóm tắt tìm kiếm

### E22 – Vàng: mùa vụ theo tháng (đám cưới/lễ Ấn Độ, Tết Trung Quốc, mua phòng hộ) ⭐ TEST TRƯỚC
- **Công cụ:** XAUUSD
- **Cơ chế:** Cầu vàng vật chất mùa cưới/lễ hội Ấn Độ (Diwali…) và trước Tết Trung Quốc; phòng hộ trước biến động cổ phiếu tháng 9–10 (Halloween effect). Ngày lễ trượt theo âm lịch → hiệu ứng mờ.
- **Giờ (VN, UTC+7):** Hiệu ứng theo tháng: không phụ thuộc giờ; quy đổi giờ chỉ cần cho giá đóng cửa D1 (17:00 ET = 05:00/04:00 VN).
- **Luật test (vào/ra/lọc):** Long vàng ở các tháng được bài viết nêu (Baur: 9 và 11; WGC: 8 và 1), flat các tháng khác; đăng ký trước, chỉ test các tháng đã nêu, không quét 12 tháng. Chia 1975–1999 / 2000–2012 / 2013–nay.
- **Dữ liệu cần:** D1 XAUUSD (dài càng tốt, từ 1971 bằng giá London)
- **Độ mạnh bằng chứng:** yếu–trung bình, mâu thuẫn tháng
- **Số liệu:** Baur (2013), 1980–2010: lợi nhuận dương có ý nghĩa chỉ ở tháng 9 và 11 ('autumn effect'), bền sau kiểm soát rủi ro. WGC (2023): 20 năm gần nhất tháng 8 tốt (lợi suất trái phiếu thấp theo mùa, tâm lý người tiêu dùng, phòng hộ biến động tháng 9, tích trữ ở Ấn/Trung); nghiên cứu thập niên gần đây: tháng 1 và 8 mạnh.
- **Nguồn:** https://www.sciencedirect.com/science/article/abs/pii/S0275531912000323 ; https://www.gold.org/goldhub/research/gold-market-commentary-july-2023
- **Lưu ý (phí/swap/rollover/suy giảm):** Hai nguồn nêu tháng khác nhau → dấu hiệu data-mining theo giai đoạn. 1 quan sát/tháng/năm: ~40–50 điểm dữ liệu. Giữ cả tháng → swap long vàng. Đô la, lãi thực thường lấn át yếu tố mùa vụ.
- **Điểm:** cơ chế 3 × bằng chứng 2 × hợp phí 4 = 24 (hạng 11) · Đã đọc: đọc trực tiếp (WGC snippet); Baur qua abstract

### E24 – USDCAD: mùa vụ tháng 7–8 (CAD mạnh cuối tháng 7 rồi yếu) 🔎 giả thuyết của anh
- **Công cụ:** USDCAD
- **Cơ chế:** Giả thuyết nguồn MRCI/Barchart: mùa lái xe hè đẩy nhu cầu xăng và dầu thô tăng → CAD (tiền hàng hóa) lên đỉnh cuối tháng 7; sau Labor Day nhu cầu giảm, nhà máy lọc dầu bảo trì → CAD giảm đến cuối tháng 9. Cơ chế có lý nhưng gián tiếp (dầu → CAD).
- **Giờ (VN, UTC+7):** Hiệu ứng theo tháng; quy đổi giờ chỉ cần cho giá đóng cửa D1 (17:00 ET = 05:00 VN EST / 04:00 VN EDT).
- **Luật test (vào/ra/lọc):** Pha 1: short USDCAD từ ~1/7 đến ~31/7. Pha 2: long USDCAD từ ~1/8 đến ~25/9. Đăng ký ngày cố định trước, đếm từng năm (có bao nhiêu năm đúng), chia 2004–2013 / 2014–2025. Tự kiểm tra với dầu WTI cùng thời điểm để biết có thật là kênh dầu.
- **Dữ liệu cần:** D1 USDCAD (≥20 năm), D1 WTI
- **Độ mạnh bằng chứng:** yếu
- **Số liệu:** MRCI (Barchart 2023): CAD đỉnh cuối tháng 7 → giảm đến cuối tháng 9 xảy ra 14/15 năm (nguồn nhà bán dữ liệu, không kiểm được). Market Pulse Hub (22 năm 2004–2025): USDCAD tháng 7 trung bình −0.54% (chỉ 9/22 năm tăng → CAD mạnh trong tháng 7 ~59% số năm), tháng 8 +0.36% (14/22 tăng). Nghĩa là: tháng 7 CAD tăng nhẹ, nhưng tháng 8 CAD YẾU, không phải 'CAD tăng tháng 7–8'. 5 năm gần nhất: tháng 7 +0.48% (đảo dấu). Bank of Canada: giá hàng hóa dự báo CAD chủ yếu theo ngày, yếu theo tháng/quý; không có nghiên cứu BoC về mùa vụ tháng.
- **Nguồn:** https://www.barchart.com/story/news/18340936/could-weaker-seasonal-demand-for-crude-oil-create-a-seasonal-high-for-the-canadian-dollar ; https://marketpulse-hub.com/forex/seasonality/usd-cad/ ; https://www.bankofcanada.ca/2016/03/staff-analytical-note-2016-2/ ; https://www.oilsandsmagazine.com/market-insights/seasonality-impacts-on-oil-prices-and-canadian-crude-differentials
- **Lưu ý (phí/swap/rollover/suy giảm):** Nguồn số liệu là web tổng hợp không phải học thuật. USDCAD hay chịu tác động USD chung và quyết định lãi suất BoC/Fed – mùa vụ dễ bị lấn át. Swap khi giữ cả tháng (USDCAD carry phụ thuộc chênh lệch lãi suất).
- **Điểm:** cơ chế 3 × bằng chứng 2 × hợp phí 4 = 24 (hạng 12) · Đã đọc: đọc trực tiếp (Barchart, Market Pulse Hub)

### E15 – Halloween / 'Sell in May' – nắm giữ tháng 11–4
- **Công cụ:** US500
- **Cơ chế:** Chưa có lời giải được chấp nhận (kỳ nghỉ hè giảm khẩu vị rủi ro/thanh khoản? chu kỳ báo cáo?). Cơ chế yếu.
- **Giờ (VN, UTC+7):** Mua đầu tháng 11, bán cuối tháng 4 (quy đổi giờ: tại đóng cửa phiên NY cuối tháng).
- **Luật test (vào/ra/lọc):** Long US500 từ 1/11 đến 30/4, flat từ 1/5 đến 31/10. So với buy&hold, tính swap thật 6 tháng.
- **Dữ liệu cần:** D1 US500 (dài càng tốt)
- **Độ mạnh bằng chứng:** trung bình (đa quốc gia) – có tranh cãi
- **Số liệu:** Bouman–Jacobsen (AER 2002): tháng 11–4 cao hơn tháng 5–10 ở 36/37 thị trường, 20 nước ý nghĩa 10%, 10 nước ý nghĩa 1%. Maberly–Pierce: ở Mỹ do 2 ngoại lệ (10/1987, 8/1998), bỏ ra thì mất ý nghĩa; bài khác cho rằng vẫn ý nghĩa nhẹ.
- **Nguồn:** https://doi.org/10.1257/000282802762024683 ; https://econjwatch.org/158 ; https://econjwatch.org/448
- **Lưu ý (phí/swap/rollover/suy giảm):** Mẫu ~1 quan sát/năm → ít bằng chứng thật dù 'nhiều nước'. Swap giữ 6 tháng. Phù hợp làm bộ lọc xu hướng thấp tần suất hơn là hệ độc lập.
- **Điểm:** cơ chế 2 × bằng chứng 3 × hợp phí 3 = 18 (hạng 13) · Đã đọc: đọc qua tóm tắt tìm kiếm

### E12 – Quyền chọn đáo hạn (OPEX): ghim giá về strike, tuần đáo hạn
- **Công cụ:** US500
- **Cơ chế:** Market maker delta-hedge khiến giá cổ phiếu dính vào strike khi đáo hạn (Ni–Pearson–Poteshman); tuần OPEX có lệch lợi nhuận nhỏ (tăng trước hạn, giảm sau).
- **Giờ (VN, UTC+7):** Thứ Sáu tuần thứ 3 hàng tháng (giờ cash NY 20:30/21:30 VN → 03:00/04:00 VN). Cần lịch OPEX.
- **Luật test (vào/ra/lọc):** Chưa có luật vào lệnh rõ ràng cho chỉ số CFD; thử: so sánh lợi nhuận tuần OPEX và ngày OPEX theo phần còn lại của tháng; hiệu ứng 'dính' strike tròn 50/100 điểm trong 1–2 giờ cuối ngày OPEX.
- **Dữ liệu cần:** M5 US500 + lịch OPEX; open interest (không có trên CFD)
- **Độ mạnh bằng chứng:** yếu (cho chỉ số)
- **Số liệu:** Ni–Pearson–Poteshman: giá đóng cửa cổ phiếu dính strike, lệch ≥16.5 bp mỗi ngày đáo hạn (cổ phiếu đơn lẻ). CXO: S&P500 tuần OPEX hơi dương trước/âm sau nhưng biến động ngày lấn át. Stivers–Sun: S&P100 lợi nhuận cao hơn trong tuần OPEX.
- **Nguồn:** https://papers.ssrn.com/sol3/papers.cfm?abstract_id=519044 ; https://www.cxoadvisory.com/calendar-effects/trading-around-option-expiration-days/ ; https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1571786
- **Lưu ý (phí/swap/rollover/suy giảm):** Bằng chứng chủ yếu từ cổ phiếu đơn lẻ, không phải chỉ số. Cần dữ liệu OI/strike mà CFD không có.
- **Điểm:** cơ chế 4 × bằng chứng 2 × hợp phí 2 = 16 (hạng 14) · Đã đọc: đọc qua tóm tắt tìm kiếm

### E25 – Cuối năm tài khóa Nhật (tháng 3): hồi hương vốn → JPY mạnh
- **Công cụ:** USDJPY
- **Cơ chế:** Doanh nghiệp/quỹ Nhật bán tài sản nước ngoài, quy đổi về yên trước khi khép sổ 31/3 → mua JPY. Cơ chế có lý nhưng bằng chứng không ủng hộ.
- **Giờ (VN, UTC+7):** Tháng 3, nhất là tuần cuối; giờ Tokyo 9:00–15:00 JST = 07:00–13:00 VN.
- **Luật test (vào/ra/lọc):** Short USDJPY trong tuần cuối tháng 3 – KHÔNG khuyến nghị.
- **Dữ liệu cần:** D1 USDJPY
- **Độ mạnh bằng chứng:** yếu (bị bác)
- **Số liệu:** Nghiên cứu cho thấy bán tài sản Mỹ của Nhật cao hơn theo mùa tháng 2–3 nhưng dòng ròng và carry không có ý nghĩa thống kê. USDJPY tăng trong 50% các tháng 3 (10 năm); tăng 58% trong tuần cuối năm tài khóa kể từ 2000; phân rã mùa vụ cho thấy tháng 3 nghiêng về JPY yếu.
- **Nguồn:** https://www.rosewoodtrading.com/uploads/5/8/0/2/58027535/atrad43.pdf ; https://fxmag.com/forex/jpy-no-fiscal-year-end-effect-as-tariff-news-drives-usdjpy-higher ; https://www.moneyshow.com/articles/tradingidea-19132/
- **Lưu ý (phí/swap/rollover/suy giảm):** Chỉ để ghi nhận 'đã kiểm tra, không có'.
- **Điểm:** cơ chế 4 × bằng chứng 1 × hợp phí 4 = 16 (hạng 15) · Đã đọc: đọc qua tóm tắt tìm kiếm

### E02 – Đảo chiều ngay sau fix Tokyo (07:55 VN) – mọi ngày
- **Công cụ:** USDJPY
- **Cơ chế:** Ngân hàng gom lệnh khách, mua USD ở thị trường liên ngân hàng đúng 9:55 rồi công bố TTM lúc 10:00. Sau khi lệnh khớp xong, áp lực mua biến mất → giá hoàn lại. Ito–Yamada: ngân hàng còn định giá fix hơi cao hơn thị trường.
- **Giờ (VN, UTC+7):** 07:55–08:00 VN (5 phút sau fix JST). Không DST.
- **Luật test (vào/ra/lọc):** Mua 07:50, đổi sang bán 07:55, đóng 08:00 (quy tắc của Ito–Yamada); hoặc chỉ nửa sau (bán 07:55→08:00).
- **Dữ liệu cần:** M1 là tối thiểu, tốt nhất tick/S10
- **Độ mạnh bằng chứng:** trung bình (thống kê) – KHÔNG ăn được sau phí
- **Số liệu:** Ito–Yamada: long 5 phút trước + short 5 phút sau fix = 1.8 bp trung bình (dữ liệu EBS, theo tóm tắt NBER/Columbia), chỉ nhỉnh hơn bid-ask; Urban Flux nêu mẫu 1999–2013, 4,111 ngày. Urban Flux 2017–2026 (Dukascopy M1, giữa giá): +1.64 bp/ngày (t=9.6), nhưng sau phí 2 lượt −0.74 bp/ngày.
- **Nguồn:** https://www.nber.org/papers/w22820 ; https://doi.org/10.1016/j.jinteco.2017.09.005 ; https://apex-predator-x.com/archive-pub03-gotobi.html
- **Lưu ý (phí/swap/rollover/suy giảm):** Cửa sổ 5 phút: spread + trượt giá CFD ăn hết. Giờ 07:55 VN trùng vùng spread rộng buổi sáng Á. Dùng như BỘ LỌC: đừng vào lệnh mua USDJPY ngay trước 07:55, đừng đuổi giá sau 08:00.
- **Điểm:** cơ chế 5 × bằng chứng 3 × hợp phí 1 = 15 (hạng 16) · Đã đọc: đọc qua tóm tắt tìm kiếm + Urban Flux

### E14 – Hiệu ứng trước ngày lễ (pre-holiday) của chứng khoán Mỹ
- **Công cụ:** US500
- **Cơ chế:** Tâm lý lạc quan trước kỳ nghỉ, thanh khoản mỏng, vị thế đóng trước nghỉ (Ariel 1990). Cơ chế không chắc.
- **Giờ (VN, UTC+7):** Phiên cash Mỹ trước ngày lễ NYSE (lịch NYSE).
- **Luật test (vào/ra/lọc):** Long US500 close ngày trước → close ngày lễ trước đó, so với ngày thường.
- **Dữ liệu cần:** D1 US500 + lịch NYSE
- **Độ mạnh bằng chứng:** yếu (đã biến mất)
- **Số liệu:** Ariel (1963–1982): lợi nhuận trước lễ gấp 9–14 lần ngày thường. S&P500 mạnh đến 1987 rồi giảm mạnh. 1990–2025: +0.10% vs +0.04% ngày thường, không có ý nghĩa thống kê.
- **Nguồn:** https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.1990.tb03731.x ; https://doi.org/10.1080/0960310042000293164 ; https://www.simianx.ai/stories/stock-market-holidays-2027-nyse-nasdaq-closed-dates
- **Lưu ý (phí/swap/rollover/suy giảm):** Chỉ ~9 ngày/năm; không ý nghĩa gần đây → không ưu tiên.
- **Điểm:** cơ chế 3 × bằng chứng 1 × hợp phí 4 = 12 (hạng 17) · Đã đọc: đọc qua tóm tắt tìm kiếm

### E18 – Vàng: lợi nhuận phiên Á/qua đêm cao hơn phiên Mỹ
- **Công cụ:** XAUUSD
- **Cơ chế:** Cầu vật chất châu Á (Trung Quốc, Ấn Độ) và 'tug of war' giữa nhóm nhà đầu tư giao dịch giờ Á và giờ Mỹ; mua vàng thật có xu hướng giờ Á.
- **Giờ (VN, UTC+7):** Phiên Á (17:00→03:00 ET) = 05:00→15:00 VN (EST) / 04:00→14:00 VN (EDT). Phiên NY sáng (08:20–13:30 ET) = 20:20–01:30 VN (EST).
- **Luật test (vào/ra/lọc):** Long vàng trong phiên Á, flat phiên NY (hoặc short phiên NY). So với buy&hold; có swap thật; chia các năm.
- **Dữ liệu cần:** M1/M5 XAUUSD
- **Độ mạnh bằng chứng:** yếu–trung bình, mâu thuẫn
- **Số liệu:** Blose–Gondhalekar–Kort (J. Econ. & Finance 2018): vàng dương ngoài giờ giao dịch, âm trong giờ giao dịch (COMEX, spot, ETF), vẫn tồn tại sau phí. Liquidity Hunters (Dukascopy M1 2022–10/2026, blog thương mại): Á +4.1 bp (t=2.23), phiên NY KHÔNG thua phiên đêm (+0.8 bp, t=0.34), long đêm 10.0%/năm so với giữ 15.6%; short phiên NY lỗ 4.6%/năm.
- **Nguồn:** https://link.springer.com/article/10.1007/s12197-017-9403-0 ; https://liquidityhunters.cl/en/studies/gold-trading-sessions/
- **Lưu ý (phí/swap/rollover/suy giảm):** 2022–2026 vàng tăng mạnh nên 'dương' lẫn trôi dạt; phải trừ xu hướng chung. Giữ qua đêm → swap long vàng. Nguồn Liquidity Hunters là blog thương mại (chất lượng trung bình).
- **Điểm:** cơ chế 3 × bằng chứng 2 × hợp phí 2 = 12 (hạng 18) · Đã đọc: đọc trực tiếp (Liquidity Hunters); Blose qua tóm tắt

### E19 – Vàng: trôi tăng sau mở cửa lại 17:00 ET (chủ yếu là carry value-date)
- **Công cụ:** XAUUSD
- **Cơ chế:** Lúc 17:00 NY giá spot cuộn ngày giá trị thêm 1 ngày (3 ngày vào thứ Tư) và giá tăng bằng tom-next carry. Cơ chế rõ nhưng CFD đã tính swap bù lại.
- **Giờ (VN, UTC+7):** 16:55–19:00 ET = 04:55–07:00 VN (EST) / 03:55–06:00 VN (EDT). Cùng khoảng rollover của CFD.
- **Luật test (vào/ra/lọc):** Long 16:55 ET → 19:00 ET trừ Chủ nhật/Thứ Tư; so futures GC (không có roll).
- **Dữ liệu cần:** M1 XAUUSD (spot) + GC futures
- **Độ mạnh bằng chứng:** yếu (một nguồn blog)
- **Số liệu:** Liquidity Hunters: 2022–2026 cửa sổ 16:55–19:00 ET +3.3 bp/ngày (t=3.9); 2015–2021 +1.4 đến +2.2 bp. Trên CFD với spread 1 bp + swap giả định 1.5 bp/đêm lợi nhuận chỉ 1.2%/năm (Sharpe 0.26); không swap 5.8%.
- **Nguồn:** https://liquidityhunters.cl/en/studies/gold-trading-sessions/
- **Lưu ý (phí/swap/rollover/suy giảm):** Đây là phí/cuộn carry, KHÔNG phải alpha trên CFD. Trùng 'khe giá lúc đổi ngày' mà brain2 cấm (spread nở 5–9 lần). Loại, nhưng cần nhớ khi đọc kết quả backtest gần giờ rollover.
- **Điểm:** cơ chế 5 × bằng chứng 2 × hợp phí 1 = 10 (hạng 19) · Đã đọc: đọc trực tiếp (Liquidity Hunters)

### E20 – Vàng: giao ca phiên Thượng Hải 12:30 VN (giả thuyết của anh) 🔎 giả thuyết của anh
- **Công cụ:** XAUUSD
- **Cơ chế:** Sàn vàng Thượng Hải (SGE) mở phiên chiều lúc 13:30 giờ Bắc Kinh = 12:30 VN, sau giờ nghỉ trưa 11:30–13:30 BJT (= 10:30–12:30 VN). Lúc 12:30 VN thanh khoản/đặt lệnh Trung Quốc quay lại. LƯU Ý: lúc 12:00 VN SGE đang ĐÓNG CỬA, nên 'phiên Á chốt lời lúc 12h' không khớp với giờ SGE.
- **Giờ (VN, UTC+7):** SGE (đã kiểm theo tài liệu SGE): sáng 09:00–11:30 BJT = 08:00–10:30 VN; nghỉ 10:30–12:30 VN; chiều 13:30–15:30 BJT = 12:30–14:30 VN; đêm 20:00–02:30 BJT = 19:00–01:30 VN. Benchmark SGE: AM 10:15 BJT = 09:15 VN; PM 14:15 BJT = 13:15 VN. Trung Quốc không có DST nên cố định quanh năm.
- **Luật test (vào/ra/lọc):** Sự kiện: nến 12:00 VN (hoặc 11:30–12:30) đi ngược xu hướng phiên sáng (08:00–12:00 VN) → vào ngược lại lúc 12:30, đóng 14:30 hoặc 13:15. Đối chứng BẮT BUỘC: cùng quy tắc tại mọi giờ khác trong ngày (placebo theo giờ) và ngày không có SGE (lễ Trung Quốc).
- **Dữ liệu cần:** M1/M5 XAUUSD, lịch nghỉ SGE
- **Độ mạnh bằng chứng:** yếu (chưa có bằng chứng)
- **Số liệu:** Giờ SGE: xác nhận. Chưa tìm thấy nguồn nào cho thấy 'nến 12:00 VN đi ngược xu hướng sáng thì đảo lúc 12:30'. Liquidity Hunters: nửa giờ đầu phiên không dự báo (t −0.15 đến 1.44).
- **Nguồn:** https://en.sge.com.cn/upload/file/201703/23/8KfmWv2oWNyc1qRG.pdf ; https://en.sge.com.cn/upload/file/201703/23/dQ9nse8KyRy3StIX.pdf ; https://www.bullionstar.com/gold-university/infrastructure-shanghai-gold-exchange ; https://liquidityhunters.cl/en/studies/gold-trading-sessions/
- **Lưu ý (phí/swap/rollover/suy giảm):** Cơ chế 'chuyển ca có thật' nhưng chiều đảo/tiếp diễn chưa có lý thuyết. Thử vì rẻ (một khung giờ, M5) nhưng chú ý nhiều giả thuyết cùng thử → phải chia mẫu và tính FDR. Spread vàng quanh 12:30 VN thường bình thường.
- **Điểm:** cơ chế 3 × bằng chứng 1 × hợp phí 3 = 9 (hạng 20) · Đã đọc: đọc trực tiếp (SGE guide)

### E05 – USDJPY tăng sau fix London → đóng cửa New York (JPY ngoại lệ) 🔎 giả thuyết của anh
- **Công cụ:** USDJPY
- **Cơ chế:** Giả thuyết của anh: JPY yếu đi sau phiên London vì tiền châu Á rút. Bài báo KHÔNG giải thích bằng 'Á rút': họ chỉ ghi nhận JPY là đồng tiền duy nhất giảm sau fix London trong khi mọi đồng khác tăng so với USD. Cơ chế chưa rõ → cơ chế yếu.
- **Giờ (VN, UTC+7):** Từ 16:00 London đến 17:00 NY = 23:00→05:00 VN (mùa đông) / 22:00→04:00 VN (mùa hè). Lưu ý tuần lệch DST Mỹ–Anh (giờ London–NY lệch 4 tiếng thay vì 5).
- **Luật test (vào/ra/lọc):** Long USDJPY từ fix London đến đóng cửa NY. So sánh có điều kiện: chỉ ngày DXY (hoặc rổ USD) tăng sau fix vs ngày DXY giảm — để kiểm tra ý 'so sức mạnh với DXY' của anh. Đối chứng: cùng độ dài cửa sổ ở giờ khác.
- **Dữ liệu cần:** M5 USDJPY + rổ USD (EURUSD, GBPUSD, USDCAD, USDCHF…) tự dựng DXY
- **Độ mạnh bằng chứng:** yếu
- **Số liệu:** Krohn et al. Bảng I (1999–2019): JPY post-London −2.92%/năm, t=−3.03 (JPY yếu đi so với USD). Chia ra ≈ 1.2 bp/ngày (phép tính của em: 2.92%/252) – dưới spread USDJPY. Breedon–Ranaldo (1997–2007): USDJPY trong phiên JPY +0.017 (log hàng năm), không có lãi sau phí. Hai bài mâu thuẫn nhẹ về hướng trong giờ Á.
- **Nguồn:** https://www.bankofcanada.ca/wp-content/uploads/2021/10/swp2021-48.pdf (Bảng I, mục Introduction) ; https://www.snb.ch/public/asset/en/www-snb-ch/publications/research/working-papers/2011/working_paper_2011_04/publications0_en/working_paper_2011_04.n.pdf (Bảng 2)
- **Lưu ý (phí/swap/rollover/suy giảm):** Cửa sổ ~6h qua rollover 04:00–05:00 VN: spread nở, swap USDJPY (long USD rất có thể ăn swap dương, short mất) – phải đo trên Exness. Hiệu ứng ở mức vài bp → khó vượt phí; nhưng test rẻ nên vẫn chạy vì là ý của anh.
- **Điểm:** cơ chế 2 × bằng chứng 2 × hợp phí 2 = 8 (hạng 21) · Đã đọc: đọc trực tiếp (Krohn, Breedon–Ranaldo)

### E16 – Santa Claus rally (5 ngày cuối tháng 12 + 2 ngày đầu tháng 1)
- **Công cụ:** US500
- **Cơ chế:** Tâm lý lễ hội, khối lượng thấp, quỹ 'tắm trắng' vị thế cuối năm. Cơ chế yếu, nguồn là sách/báo (Stock Trader's Almanac).
- **Giờ (VN, UTC+7):** 7 ngày giao dịch quanh năm mới.
- **Luật test (vào/ra/lọc):** Long US500 close ngày giao dịch −5 cuối năm → close ngày +2 đầu năm.
- **Dữ liệu cần:** D1 US500
- **Độ mạnh bằng chứng:** yếu
- **Số liệu:** Nguồn đại chúng: S&P500 trung bình +1.3% trong 7 ngày từ 1950 (Investopedia/Almanac). Chưa tìm thấy bài học thuật kiểm nghiệm chặt.
- **Nguồn:** https://www.investopedia.com/terms/s/santaclauseffect.asp
- **Lưu ý (phí/swap/rollover/suy giảm):** 1 quan sát/năm → không đủ để kết luận; trùng với E08 (TOM tháng 12/1).
- **Điểm:** cơ chế 2 × bằng chứng 1 × hợp phí 4 = 8 (hạng 22) · Đã đọc: đọc qua tóm tắt tìm kiếm

### E17 – Hiệu ứng Thứ Hai / cuối tuần
- **Công cụ:** US500
- **Cơ chế:** Tin xấu tung ra cuối tuần, tâm lý Thứ Hai; nhưng cơ chế bị bác bỏ sau 1990.
- **Giờ (VN, UTC+7):** Phiên cash Thứ Hai.
- **Luật test (vào/ra/lọc):** Short đầu tuần – KHÔNG khuyến nghị.
- **Dữ liệu cần:** D1 US500
- **Độ mạnh bằng chứng:** yếu (đã biến mất ở cổ phiếu vốn hóa lớn)
- **Số liệu:** Schwert: không có hiệu ứng cuối tuần đáng tin trên S&P composite 1978–2002; phần còn lại chủ yếu ở cổ phiếu nhỏ/trọng số bằng nhau.
- **Nguồn:** https://www.billschwert.com/hbfech15_wp.pdf ; https://www.mdpi.com/2227-7072/4/2/7
- **Lưu ý (phí/swap/rollover/suy giảm):** Chỉ giữ để bác bỏ rõ ràng.
- **Điểm:** cơ chế 2 × bằng chứng 1 × hợp phí 4 = 8 (hạng 23) · Đã đọc: đọc qua tóm tắt tìm kiếm

### E21 – Vàng: giá fix LBMA AM/PM (auction IBA)
- **Công cụ:** XAUUSD
- **Cơ chế:** Auction điện tử IBA lúc 10:30 và 15:00 London tạo giá benchmark; thông tin lệnh tập trung (Caminschi–Heaney: người giao dịch có thông tin kiếm lợi vài phút đầu sau fix PM).
- **Giờ (VN, UTC+7):** AM 10:30 London = 17:30 VN (GMT) / 16:30 VN (BST). PM 15:00 London = 22:00 VN (GMT) / 21:00 VN (BST).
- **Luật test (vào/ra/lọc):** Hành vi quanh fix: thử long/short ±30 phút; kết quả dự kiến không có.
- **Dữ liệu cần:** M1 XAUUSD
- **Độ mạnh bằng chứng:** yếu
- **Số liệu:** Liquidity Hunters 2022–2026: bốn nửa giờ quanh 2 fix đều |t|<1.6, không dịch chuyển bất thường. Caminschi–Heaney: biến động cao và lợi nhuận cho người có thông tin trong vài phút đầu sau fix PM (tick data).
- **Nguồn:** https://www.ice.com/iba/lbma-precious-metals ; https://onlinelibrary.wiley.com/doi/10.1002/fut.21636 ; https://liquidityhunters.cl/en/studies/gold-trading-sessions/
- **Lưu ý (phí/swap/rollover/suy giảm):** Thời gian vài phút → CFD không bắt được; dùng như thông tin lọc biến động.
- **Điểm:** cơ chế 4 × bằng chứng 1 × hợp phí 2 = 8 (hạng 24) · Đã đọc: đọc trực tiếp (LH); Caminschi qua tóm tắt

### E23 – Tết Trung Quốc – phí bảo hiểm giá vàng Thượng Hải
- **Công cụ:** XAUUSD (chỉ gián tiếp)
- **Cơ chế:** Trước Tết, bán lẻ Trung Quốc mua vàng làm quà/đầu tư → giá Thượng Hải cao hơn giá quốc tế (premium), không nhất thiết kéo giá vàng thế giới.
- **Giờ (VN, UTC+7):** Trong 6 tuần trước Tết (lịch âm, ~21/1–21/2). SGE đóng cửa ngày nghỉ Tết.
- **Luật test (vào/ra/lọc):** Chỉ giao dịch được qua chênh lệch Thượng Hải–COMEX – CFD không làm được. Dùng như thông tin: thanh khoản vàng châu Á mỏng khi SGE nghỉ.
- **Dữ liệu cần:** Không áp dụng cho CFD
- **Độ mạnh bằng chứng:** trung bình (cho premium) – không áp dụng cho giá CFD
- **Số liệu:** CME (4134 quan sát hàng ngày 2002–2019): premium trung bình $5.06/oz; tháng 12 $5.71, tháng 1 $7.45, tháng 2 $5.93; hồi quy dummy tháng: 12, 1, 2 và 5 có premium cao hơn, 8–9 thấp hơn. WGC: 6 tuần trước Tết premium cao hơn trung bình năm 65% (2010–2019).
- **Nguồn:** https://www.cmegroup.com/education/articles-and-reports/how-much-does-new-year-buying-drive-the-chinese-gold-price ; https://www.gold.org/goldhub/gold-focus/2020/01/chinese-new-year-and-china-physical-gold-market
- **Lưu ý (phí/swap/rollover/suy giảm):** Premium ≠ giá vàng. Không có bằng chứng cho hướng giá XAUUSD quanh Tết.
- **Điểm:** cơ chế 4 × bằng chứng 2 × hợp phí 1 = 8 (hạng 25) · Đã đọc: đọc trực tiếp (CME)

### E27 – Vàng: giữ vàng trước FOMC/CPI/NFP (pre-announcement)
- **Công cụ:** XAUUSD
- **Cơ chế:** Ý tưởng mở rộng từ pre-FOMC drift sang vàng. Không có lý thuyết rõ ràng; Lucca–Moench không thấy ở trái phiếu.
- **Giờ (VN, UTC+7):** FOMC 14:00 ET = 02:00/01:00 VN; CPI/NFP 08:30 ET = 20:30/19:30 VN.
- **Luật test (vào/ra/lọc):** Long vàng 24h trước tin, đóng ngay trước – bị bác.
- **Dữ liệu cần:** M5 XAUUSD + lịch
- **Độ mạnh bằng chứng:** yếu (bị bác)
- **Số liệu:** Open Family Office: thử GC futures 2024–2026, Sharpe −0.85, −1.2%/năm, bị từ chối; nghiên cứu khác cho thấy không có hiệu ứng ở vàng/bạc quanh FOMC (theo tóm tắt tìm kiếm).
- **Nguồn:** https://open-familyoffice.com/strategies/metals-pre-window-gold.html
- **Lưu ý (phí/swap/rollover/suy giảm):** Ghi nhận bác bỏ.
- **Điểm:** cơ chế 2 × bằng chứng 1 × hợp phí 3 = 6 (hạng 26) · Đã đọc: đọc trực tiếp (Open Family Office)

### E26 – Tin NFP/CPI: nhảy giá tức thời theo bất ngờ, không có drift sau đó
- **Công cụ:** EURUSD, GBPUSD, USDJPY, USDCAD, XAUUSD, US500
- **Cơ chế:** Giá điều chỉnh ngay lập tức theo phần bất ngờ so với kỳ vọng, rồi gần như không dịch chuyển thêm (Andersen et al.). Không phải cơ hội giao dịch bằng CFD vì spread nở, trượt giá.
- **Giờ (VN, UTC+7):** NFP/CPI 08:30 ET = 20:30 VN (EST) / 19:30 VN (EDT). NFP: thứ Sáu đầu tháng.
- **Luật test (vào/ra/lọc):** Dùng làm BỘ LỌC: không vào lệnh trong 30 phút trước/sau; ghi cờ 'ngày tin' cho mọi backtest trong catalog.
- **Dữ liệu cần:** Lịch kinh tế (thời điểm + kỳ vọng) + M1
- **Độ mạnh bằng chứng:** mạnh (nhảy giá) – không dùng như tín hiệu
- **Số liệu:** Andersen–Bollerslev–Diebold–Vega: bất ngờ NFP +1σ làm USD tăng ~0.16% so với DM; phản ứng tập trung ngay lúc công bố. Pre-announcement drift của vàng quanh FOMC/CPI/NFP bị bác (E27).
- **Nguồn:** https://public.econ.duke.edu/~boller/Published_Papers/aer_03.pdf ; https://www.nber.org/papers/w8959
- **Lưu ý (phí/swap/rollover/suy giảm):** Mục đích: đảm bảo kết quả backtest của các hiệu ứng khác không bị 'ngày tin' làm sai lệch.
- **Điểm:** cơ chế 5 × bằng chứng 4 × hợp phí 1 = 20 (bộ lọc, không xếp hạng) · Đã đọc: đọc qua tóm tắt tìm kiếm

### E28 – Mẫu biến động theo phiên (Tokyo, London, giao ca London–NY, mở cửa NY)
- **Công cụ:** tất cả
- **Cơ chế:** Thanh khoản và dòng tin tập trung theo múi giờ: biến động thấp nhất phiên Thái Bình Dương, tăng vọt khi Tokyo mở, tăng dần khi London mở, đạt đỉnh khi London–NY chồng nhau; cổ phiếu có hình chữ U (cao lúc mở và đóng).
- **Giờ (VN, UTC+7):** Chồng London–NY ~12:00–15:00 GMT = 19:00–22:00 VN (dịch ±1 theo DST). Vàng 2025–26: giờ bận nhất bắt đầu 9:00 ET (= 21:00 VN EST / 20:00 VN EDT); Á mở 20:00 ET = 08:00 VN (EST).
- **Luật test (vào/ra/lọc):** Không phải tín hiệu hướng: dùng để (1) chuẩn hóa ATR theo giờ, (2) đặt SL/TP theo giờ, (3) đảm bảo đối chứng 'giờ khác' có biên độ tương đương.
- **Dữ liệu cần:** M1/M5
- **Độ mạnh bằng chứng:** mạnh (biến động) – không có hướng
- **Số liệu:** Andersen–Bollerslev (JF 1998, DM/USD 5 phút): mô tả như mô tả trên. Liquidity Hunters: biên độ trung vị giờ 9:00 ET vàng $21.45 (2025–26) vs $8.70 (2022–24).
- **Nguồn:** https://public.econ.duke.edu/~boller/Published_Papers/jf_98.pdf ; https://liquidityhunters.cl/en/studies/gold-trading-sessions/
- **Lưu ý (phí/swap/rollover/suy giảm):** Bộ lọc nền bắt buộc cho mọi bài test giờ trong catalog.
- **Điểm:** cơ chế 5 × bằng chứng 5 × hợp phí 5 = 125 (bộ lọc, không xếp hạng) · Đã đọc: đọc trực tiếp (LH); Andersen qua tóm tắt

## 7. Đưa qua bộ lọc/cơ chế của brain2 (repo public, chỉ đọc)

Em đã clone `thebrainago/brain2` (chỉ đọc, không commit, không đẩy lên). File liên quan: `KHUNG.md`, `reports/THIET_KE_QUY_TRINH.md`, `BO_TIEU_CHI_MOI.md`, `roles/QUANTLAB.md`.

| Cổng brain2 | Nội dung (theo repo) | Áp vào catalog này |
|---|---|---|
| C0 Seeker | lọc ngôn ngữ + 5 rules | Catalog này **thay** bước nguồn: mỗi hiệu ứng đã có cơ chế + nguồn trước khi test (chống dò mù). |
| C1 Python D1/H4 3 năm, 5 cặp | chống nhìn trước (lookahead), placebo p<0.05, era | Hiệu ứng trong ngày cần **M1/M5 và ≥10 năm** (D1/H4 3 năm không đủ: FOMC chỉ 8 lần/năm, TOM 12 lần/năm). Placebo = cùng luật ở **ngày/giờ đối chứng** (E01: hoán vị nhãn Gotobi trong cùng tháng; E20: cùng luật ở mọi giờ khác). Era = chia 2000s/2010s/2020s (mục H3 của `THIET_KE_QUY_TRINH.md`). |
| C2 Python H1 5 năm | walk-forward, tham số ổn định, ≥30 lệnh | Mỗi hiệu ứng **đăng ký luật cố định trước** (không tinh chỉnh – `QUANTLAB.md`: 'KHÔNG tự tinh chỉnh tham số chiến lược đã đăng ký'). Walk-forward ở đây là: học cửa sổ/tháng ở giai đoạn cũ, chạy nguyên văn ở giai đoạn mới. Mẫu <30 lệnh (E03: 12/năm) phải gộp nhiều năm. |
| C3 MT5 tick | khớp lệnh/trượt giá/swap thật, giữ edge sau phí | Bắt buộc với mọi hiệu ứng <10 bp. Cần **phí thật Exness/XM** (`mt5tools/do_phi_san.py`) – spread theo giờ, giãn rollover, swap ×3 thứ Tư. |
| C4 Demo 4–8 tuần / C5 live | | Chỉ log-only trên demo trước (anh đã quy định: VPS quản lý bot, nghiên cứu chạy máy nhà). |
| Điều kiện 'không ăn khe đảo ngày' | chặn hệ lãi do khe giá lúc đổi ngày | Áp thẳng vào E19, E05, E10 (cửa sổ qua 17:00 ET). |
| Chống overfit | FDR/placebo/walk-forward (QUANTLAB); chế độ `loi_nhuan` của `BO_TIEU_CHI_MOI.md` chỉ chặn 3 điều kiện: phí đo được, không ăn khe đảo ngày, lãi ròng >0; placebo/FDR thành nhãn | **Đề xuất của em (anh quyết):** với hiệu ứng nhỏ 1–20 bp, giữ placebo + chia giai đoạn ở mức **chặn** riêng cho catalog này, và tính FDR trên **số giả thuyết thật sự thử (28)**. |

Mô hình brain2 ghi 'Seasonality: ngày trong tuần, tháng, dịp lễ, phiên giao dịch' ở bộ quy luật cơ (mục H2) – nhưng đo mù theo bản đồ. Catalog này đổi thứ tự: **lý thuyết → luật đăng ký trước → mới đưa vào cổng**. Số bài test giảm từ hàng chục nghìn ô xuống ~20 luật.

## 8. Độ tin cậy nguồn và những gì chưa làm

- Đọc trực tiếp (toàn văn/ trang): Krohn et al. (BoC), Breedon–Ranaldo (SNB), tài liệu SGE, Liquidity Hunters, CME (Tết TQ), Market Pulse Hub, Barchart/MRCI, Bessho et al. (arXiv), Zenn, Urban Flux, WGC (một phần), Open Family Office (một phần).
- Qua tóm tắt tìm kiếm, chưa mở bài gốc: Cliff–Cooper–Gulen, Lou–Polk–Skouras, Gao et al., Baltussen et al., Cheng–Madhavan, Ni–Pearson–Poteshman, Harvey et al. (E13), Kurov et al., Blose et al., Baur, Bouman–Jacobsen, Andersen et al. Các số trích từ phần tóm tắt – cần mở bài gốc trước khi dùng cho quyết định.
- Nguồn chất lượng thấp/blog thương mại: Liquidity Hunters, Urban Flux, Zenn, Market Pulse Hub, Barchart/MRCI, Investopedia, note.com – chỉ dùng như bằng chứng bổ sung, luôn đối chiếu với bài gốc.
- Các ý em tìm nhưng KHÔNG tìm được nguồn đủ tốt nên không đưa vào: phá vỡ biên phiên Á khi London mở; 'Judas swing'; hiệu ứng ngày trong tuần của vàng; ECB pre-drift cho EURUSD; thuế năm tài chính Mỹ/Anh. Không đoán số.
- Chưa làm: backtest, tính spread/swap Exness thật, kiểm tra offset server MT5.

## 9. Việc tiếp theo đề xuất (chờ anh duyệt)

1. Anh chọn bộ test trước (đề xuất 8 hiệu ứng ở mục 4 + 3 giả thuyết của anh).
2. Gửi yêu cầu sang máy nhà qua kênh git (`VPS_SANG_MAY_NHA.md`, theo template trong `ban_giao/kenh/README.md`) – nghiên cứu backtest chạy ở máy nhà, VPS chỉ quản lý bot.
3. Trước khi test: đo spread/swap thật từng cặp trên Exness/XM; xác nhận offset giờ server; đăng ký luật cố định (file riêng) để không tinh chỉnh sau khi thấy kết quả.
