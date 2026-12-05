# Review The Brain — VIX, IBS và v6

Ngày viết: 05/12/2026, giờ Việt Nam (UTC+7).  
Mọi số liệu lấy từ file đã có trong repo hoặc trên box. Không bịa số. Chưa đo thì ghi rõ là chưa đo.

**Kết luận ngắn:** The Brain là lab nghiên cứu, giữ tách khỏi bộ 12 hệ đang chạy live — không đề xuất khóa cùng chiều với bộ đó. Biến thể IBS đáng làm tiếp là **R6** (mua khi IBS < 0,2, thoát khi giá đóng cửa vượt đỉnh hôm trước). Luật **v6** giữ một ngày đã trượt hiệu chuẩn và trượt Holm khi họ phép thử lớn. **VIX không dùng làm bộ lọc vào/ra**.

---

## 1. The Brain là gì, code nằm ở đâu

The Brain là hệ điều hành phòng lab: quét nguồn, rút cơ chế, mô phỏng Python, rồi kết luận cuối bằng MT5 tester. Kiến trúc 8 vai (SCOUT, EXTRACTOR, REVERSER, SURVEYOR, MAPPER, JUDGE, OPTIMIZER, CODER) và bảng công việc SQLite nằm trong `THE_BRAIN.md`, `bo_nao.py`, `nhan/`. Mục đích do chủ dự án ghi trong `CHI_THI_CHU_DU_AN.md`: tìm và kết hợp các cách quản trị lệnh (DCA, gồng, gỡ, hedge), không đánh đơn hệ.

Nó **không** phải cuốn 12 hệ đang chạy trên tài khoản demo/real. Giữ tách. Không khóa cùng chiều với bộ live.

File chính liên quan review này:

| Việc | Nơi trong repo / box |
|---|---|
| Luật v6 (mốc hiệu chuẩn) | `_hieu_chuan_v6.py`, `reports/HIEU_CHUAN_V6.json` |
| Ngữ pháp IBS, ví dụ lọc biến động ATR | `nhan/ngu_phap.py` (`ibs`, mẫu `ibs_day_khi_bien_dong_cao`) |
| Vòng đăng ký / Holm IBS và v6 | `reports/vong11_fx_vi_mo.json`, `reports/vong12.json`, `reports/vong15.json`, `reports/vong15_tien_dang_ky.md` |
| IBS R6 / R7 (vòng 29) | `reports/vong29_x.json`, `reports/vong29_x_nguon.md`, `tai_lieu/BANG_HO_CHIEN_LUOC.md` |
| Phí sàn cho IBS giữ 1 ngày | `reports/so_sanh_san.md`, `so_sanh_san.py` |
| VIX thấp làm cửa giữ US500 | `reports/vong11_tien_dang_ky.md`, `reports/vong11_fx_vi_mo.json` |
| VIX trong báo Telegram (không phải cổng vào lệnh đã chứng minh) | `may_vps/tele_vps/GrokWork/macro_filter/macro_filter.py` |
| Lọc ngày theo VIX (nghiên cứu pathways) | `reports/AI_PATHWAYS_SETUP.md` mục 17 |
| EA demo IBS (luật v6, giữ 1 ngày) | `ea_demo/BRAIN_IBS_Demo.mq5`, `ea_demo/INSTALL_DEMO.md` |
| Suy giảm theo thập kỷ của Daily_IBS | `tai_lieu/SP500_TONG_KET.md` |

---

## 2. Bộ lọc VIX — làm gì, số liệu, kết luận

Hai cách dùng đã được đo:

**2.1. VIX_THAP_US500** (đăng ký vòng 11): giữ US500 khi VIX đóng cửa phiên trước thấp hơn trung vị 252 phiên của chính nó.

Nguồn: `reports/vong11_fx_vi_mo.json`, chuỗi 03/01/1950–09/10/2026, 385 lệnh, thời gian nằm trong lệnh 25,4% số ngày.

| Đoạn | CAGR | Max DD | Sharpe |
|---|---:|---:|---:|
| Toàn kỳ (phí ×1) | 0,223% | 54,26% | 0,067 |
| 30% cuối | 1,82% | 33,56% | 0,25 |
| Trước công bố | **−0,379%** | 48,04% | −0,053 |
| Sau công bố | 1,761% | 26,64% | 0,245 |

p = 0,279; p Holm (họ 21 rồi 29) = 1,0; **không sống**. Đoạn trước công bố lỗ là dấu hiệu yếu: luật không có lợi thế ổn định trước khi được viết ra.

**2.2. Lọc ngày theo VIX / biến động** (`reports/AI_PATHWAYS_SETUP.md`, mục 17): 408 hệ, 9 thước đo biến động trên NQ/ES trong ngày. Kết luận đã ghi: không thước đo nào còn ích sau khi tính trượt giá; phí lớn khoảng **11 lần** lợi ích của bộ lọc tốt nhất. Việc bị **loại** là dùng VIX để quyết định vào/ra. Việc được **giữ**: ngày biến động mạnh thì TP phải ≥ SL; giảm khối lượng ngày vol cao làm dao động giảm **42%**.

`macro_filter.py` lấy VIX, VIX3M, GVZ để viết nhận định Telegram (VIX cao/thấp, đảo kỳ hạn). Đó không phải cổng vào lệnh đã qua cổng thống kê.

**Kết luận VIX:** không dùng VIX làm bộ lọc vào hay ra. Nếu cần giảm rủi ro ngày biến động cao, chỉ giảm size và siết tỉ lệ TP/SL — đúng việc đã đo được, không thêm cổng VIX mới.

---

## 3. IBS và v6 — hai luật thoát khác nhau, đừng gộp

IBS (Internal Bar Strength) = (đóng − thấp) / (cao − thấp) của nến ngày. Ý tưởng: đóng cửa nằm ở 20% dưới của biên độ ngày (IBS < 0,2) thì mua, kỳ vọng hồi phiên sau.

Có **hai luật thoát** đã đo, kết quả trái chiều:

### 3.1. v6 — mua IBS < 0,2, giữ đúng 1 ngày (hoặc giữ tiếp nếu hôm sau vẫn IBS < 0,2)

Đây là mốc hiệu chuẩn của chính dự án, không phải giả thuyết mới (`_hieu_chuan_v6.py`). EA `BRAIN_IBS_Demo` cũng đúng luật này.

**Hiệu chuẩn** (`reports/HIEU_CHUAN_V6.json`): tất cả bậc đều **FAIL**.

| Mã | Thời gian | Sharpe hệ / mua-giữ | CAGR hệ / mua-giữ | Phơi nhiễm | Trượt cổng |
|---|---|---:|---:|---:|---|
| XM_US500CASH | 08/08/2011–03/09/2026 | 0,52 / 0,384 | 5,113% / 6,931% | 17,04% | alpha, placebo, đăng ký trước |
| US500CASH | 08/08/2011–28/07/2026 | 0,525 / 0,377 | 5,169% / 6,788% | 16,96% | giống trên |
| SP500 (cash phiên) | 30/12/1927–21/07/2026 | −0,011 / 0,020 | −0,073% / 0,377% | 10,52% | thua mua-giữ (lãi, Sharpe, Calmar), alpha, placebo, đăng ký trước |
| YH_NASDAQ | 05/02/1971–11/08/2026 | 0,032 / 0,209 | 0,359% / 4,343% | 16,58% | thua mua-giữ và các cổng trên |
| Danh mục SP500+NDX | 05/02/1971–21/07/2026 | 0,038 / 0,186 | 0,332% / 3,189% | — | thua mua-giữ và các cổng trên |

Trên CFD ngắn (từ 2011), Sharpe hệ cao hơn mua-giữ vì chỉ nằm trong lệnh khoảng 17% thời gian, nhưng CAGR thấp hơn mua-giữ và không qua placebo / alpha. Trên chuỗi dài, hệ thua mua-giữ.

**Vòng 12** (họ Holm chỉ 29 phép, `reports/vong12.json`), luật `V6_IBS_DANH_MUC` (một nửa vốn ^GSPC, một nửa ^NDX, 02/01/1990–09/10/2026): CAGR 5,14%, max DD 44,65%, Sharpe 0,513, p = 0,00093, p Holm 29 = 0,024, khi đó **sống**. 30% cuối: CAGR 8,705%, DD 13,2%. Sau công bố: CAGR 8,042%, DD 13,68%.

**Vòng 15** (họ Holm đã tăng lên **4.347**, `reports/vong15.json`): cả hai đều **không sống**.

| Hệ | z | p | p Holm | Max DD | Sống? |
|---|---:|---:|---:|---:|---|
| IBS_SPX | 3,58 | 1,69×10⁻⁴ | 0,73 | 37,54% | không |
| V6_IBS | 3,49 | 2,41×10⁻⁴ | 1,0 | 44,65% | không |

`ea_demo/INSTALL_DEMO.md` (cập nhật vòng 15) viết cùng kết luận: hệ của `BRAIN_IBS_Demo` không còn sống (z 3,6, p 1,7×10⁻⁴ → Holm 0,73). Mô phỏng ghi trong file cài: IBS S&P CAGR khoảng 4%, DD khoảng 38% — khớp DD vòng 15.

**Phí sàn, luật giữ 1 ngày** (`reports/so_sanh_san.md`, mô phỏng Python, danh nghĩa cố định 10.000 USD, 02/01/2004–09/10/2026, mốc chia 22/05/2015, XM Standard đã trừ swap và trượt 0,5×spread):

| Mã | Nửa 1: PF / lãi USD / max DD / lệnh | Nửa 2: PF / lãi USD / max DD / lệnh | PF > 1 cả hai nửa? |
|---|---|---|---|
| US500 | 1,568 / +11.861,86 / 13,84% / 568 | 1,21 / +4.727,46 / 14,08% / 552 | có |
| US100 | 1,431 / +10.688,48 / 18,83% / 555 | 1,492 / +12.624,04 / 15,96% / 545 | có |

Đây là thước “PF > 1 hai nửa”, **không** phải cổng Holm. Nửa 2 US500 yếu hơn nửa 1 (PF 1,21 so với 1,57). DD khoảng 14–19% vì lot gắn với danh nghĩa 10.000 USD, khác DD 38–45% của đường vốn kép trong vòng 15 / hiệu chuẩn.

Số cũ cần coi là đã bị cổng sau bác: HANDOFF từng ghi v6 “8,6%/năm, chạy trên XM cent”; `BAO_CAO_2026_09_03` ghi IBS < 0,2 đơn bẩy 4 lần được 20,71%/năm, max DD −49,4% (Python). `vong12_tien_dang_ky.md` cũng ghi bản thử IBS trên CFD ngày 15/08 bị cổng FAIL, và mã EA/.set gốc đã mất khi VPS đầy.

`tai_lieu/SP500_TONG_KET.md` ghi Daily_IBS suy giảm theo thập kỷ = cơ chế đã chết. `DANH_SACH_HE_DAT.md` mục 2.3: IBS < 0,2 trên SPX, tỉ lệ lãi/năm ÷ DD toàn kỳ 0,11 (sát ngưỡng 0,125), từ 2010: 0,45 — chuỗi Yahoo, phí khai báo, cần đo lại trên CFD nếu còn dùng.

### 3.2. R6 — mua IBS < 0,2, thoát khi đóng cửa > đỉnh hôm trước (tối đa 10 ngày)

Nguồn: vòng 29, `reports/vong29_x.json`, họ Holm cộng dồn **13.000**, cắt holdout 15/01/2019, phí khu hồi đã trừ (US500 1,02 bps, US100 1,39 bps). Đây là biến thể IBS **duy nhất còn sống** sau Holm lớn.

| Mã | Phát hiện: lệnh / bps / PF | Holdout: lệnh / bps / PF | p Holm | Sống? |
|---|---|---|---:|---|
| US500 (iGSPC) | 511 / 34,96 / 1,61 | 236 / 56,23 / 2,49 | 0,0033 | có |
| US100 (iNDX) | 512 / 47,79 / 1,64 | 241 / 76,16 / 2,48 | 0,0015 | có |
| DAX | 479 / 7,99 / 1,08 | 211 / 3,02 / 1,04 | 1,0 | không (trượt T2) |
| Vàng GC=F | 502 / 18,79 / 1,28 | 141 / 42,4 / 1,71 | 1,0 | không (qua T1+T2 nhưng Holm không đủ) |
| GBPUSD Yahoo | 441 / 22,85 / 1,64 | 191 / 58,31 / 4,26 | rất nhỏ | **loại** — OHLC Yahoo sai; HistData 2024–26 cùng luật chỉ còn 6,9 bps, PF 1,25 |

Holdout tốt hơn đoạn phát hiện (PF ~2,5 so với ~1,6) là điểm cộng, nhưng đây vẫn là mô phỏng trên giá chỉ số Yahoo, **chưa đo MT5 tick trên CFD XM**. `BRAIN_IBS_Demo` **không** hiện thực R6. `BANG_HO_CHIEN_LUOC.md` ghi rõ: chưa ghép R6 với MA200, RSI2, hay cửa sổ lịch.

R7 (dải biên độ + IBS < 0,3, cùng kiểu thoát) qua T1+T2 ở một số tài sản nhưng p Holm = 1, không sống.

---

## 4. Demo / tài khoản thật

Không tìm thấy file log live `brain2_ibs_log.csv` trên repo hay trên box. `INSTALL_DEMO.md` chỉ dẫn chạy demo để **đo phí thật** (spread/swap), không để kỳ vọng lãi từ luật v6. Hàng chờ cũ từng ghi `BRAIN_IBS_Demo` còn thiếu luật thoát mới. Không có số lãi/lỗ demo hay real của The Brain trong các nguồn đã đọc — không suy ra từ backtest.

---

## 5. Điểm yếu và rủi ro khớp nhiều

1. **Họ phép thử phình to:** v6 “sống” khi họ Holm = 29, chết khi họ = 4.347. Một luật chỉ nên được tin khi còn sống ở họ hiện tại, không lấy kết quả họ nhỏ để gỡ án.
2. **v6 không thắng mua-giữ và trượt placebo** trên hiệu chuẩn, dù Sharpe ngắn hạn có lúc đẹp vì ít thời gian nằm lệnh.
3. **Luật thoát bị đánh đồng:** so_sanh_san và EA demo là giữ 1 ngày; ứng viên Holm 13.000 là R6. Đưa v6 ra demo/live như thể đó là hệ đã qua vòng 29 là sai luật.
4. **Daily_IBS suy giảm theo thập kỷ** đã được ghi nhận. R6 holdout từ 2019 vẫn đẹp, nhưng chưa có kiểm theo thời đại / MT5 CFD.
5. **VIX_THAP lỗ trước công bố** — điển hình luật được viết sau khi xem dữ liệu.
6. **Yahoo FX không dùng được** (bài học GBPUSD). Chỉ tin US500/US100 khi đã đo trên dữ liệu sàn.
7. **EA gốc v6 đã mất**; EA còn lại không khớp R6.
8. Số cũ 8,6%/năm hay 20,71%/năm đòn bẩy 4 lần không còn là bằng chứng sau các cổng sau.

---

## 6. Cải thiện, xếp theo lợi ích / công sức

Không đề xuất khóa cùng chiều với bộ 12 hệ live. The Brain vẫn đứng riêng.

1. **(Cao / vừa)** Viết EA R6 (vào IBS < 0,2, thoát đóng cửa > đỉnh hôm trước, tối đa 10 ngày) rồi chạy **một lần** MT5 tester, tick hoặc tick sinh từ M1, trên US500 và US100 của tài khoản XM, đúng phí sàn. Không quét tham số. Đây là việc mở khóa lớn nhất: biến thể duy nhất còn sống sau Holm 13.000 hiện chưa có số MT5. EA demo hiện tại đừng dùng cho việc này.
2. **(Cao / rẻ)** Đo thêm một lớp regime rẻ đã đề xuất nhưng chưa chạy: R6 chỉ vào khi đóng cửa > MA200, trên cùng dữ liệu Python rồi mới sang MT5 nếu còn sống. Một giả thuyết, đăng ký trước, không tối ưu ngưỡng.
3. **(Vừa / rẻ)** Ghép R6 với cửa sổ lịch đầu/cuối tháng — hai họ duy nhất đã qua Holm — cũng chỉ một ô đăng ký trước. Không chồng thêm RSI2/VIX cùng lúc.

Việc không làm: thêm cổng VIX vào/ra; đưa v6/BRAIN_IBS_Demo vào live; khóa cùng chiều với bộ 12 hệ; tin số Yahoo FX hay số đòn bẩy 4 lần cũ.

---

## 7. Kiểm ngoài mẫu mới trong lần này

Không chạy được cửa sổ mới. Dữ liệu D1 trên box (`/workspace/du_lieu_ngay`, gồm VIX, GSPC, NDX) dừng **09/10/2026**, trùng mốc các phép đo vòng 11–12 và `so_sanh_san`. Máy nhà chưa có thư mục `D:\cuoi_tuan`. Holdout đã có sẵn: nửa 2 từ 22/05/2015 (so_sanh_san), 30% cuối và sau công bố (vòng 12), holdout từ 15/01/2019 (R6). Khi có data sau 09/10/2026, nên đo đúng luật R6 trước, không đo lại v6 như ứng viên chính.
