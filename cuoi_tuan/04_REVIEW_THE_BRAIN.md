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

---

## 8. Kiểm MT5 cho IBS R6 (cập nhật 05/12/2026, giờ Việt Nam)

Mã nguồn: `cuoi_tuan/ea_ibs_r6/BRAIN_IBS_R6.mq5` (cùng `README.md`). Chạy trên máy nhà, slot tester portable `E:\mt5_tester\p6` (server XMGlobal-MT5 10, tài khoản demo, tester không giao dịch tài khoản). Không chạy trên VPS, không chạm `E:\brain2_grok`.

**Cấu hình:** `US500Cash#` (bản Ultra Low, có đủ lịch sử M1 từ 08/08/2011), D1, 01/01/2016–09/10/2026 (10,77 năm), Model=4 (tick thật chỉ chiếm 11%, phần còn lại tester sinh từ M1), vốn 10.000 USD, đòn bẩy 30, danh nghĩa cố định 10.000 USD mỗi lệnh, không lãi kép. Spread lấy theo lịch sử của tester, swap theo bảng swap XM. Chạy mỗi cấu hình **một lần**, không quét tham số.

| | Không lọc MA200 | Lọc đóng cửa > SMA200 |
|---|---:|---:|
| Số lệnh (chỉ mua) | 271 | 220 |
| Tỉ lệ thắng | 68,27% (185/271) | 69,55% (153/220) |
| Lãi trước swap | +9.651,72 USD | +6.434,63 USD |
| Swap | −5.274,22 USD | −4.230,54 USD |
| Hoa hồng | 0 | 0 |
| **Lãi ròng** | **+4.377,50 USD** | **+2.204,09 USD** |
| Profit Factor | 1,27 | 1,21 |
| Lãi ròng mỗi lệnh | 16,15 USD (≈16 bps) | 10,02 USD (≈10 bps) |
| Lãi / năm (đơn, trên 10.000 USD) | 4,06% | 2,05% |
| CAGR (lãi kép từ 10.000 USD) | 3,43% | 1,87% |
| Max DD equity | 3.880,49 USD = 37,99% | 2.160,88 USD = 21,16% |
| Max DD số dư | 34,91% | 17,80% |
| Lãi ròng / DD equity | 1,13 | 1,02 |
| Giữ trung bình | 95 giờ | 96 giờ |
| Lệnh lãi / lỗ trung bình | +112,19 / −190,43 | +83,96 / −158,83 |
| Lỗ lớn nhất một lệnh | −1.811,15 | −765,99 |

Lãi ròng theo năm (đã trừ swap, USD):

| Năm | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (đến 09/10) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Không MA200 | −32 | −1 | −2.616 | +1.381 | +2.081 | +1.610 | −678 | +575 | +641 | +942 | +475 |
| Có MA200 | −32 | −1 | −1.585 | +1.075 | +190 | +1.610 | −694 | +45 | +641 | +616 | +338 |

Chia hai nửa (đã trừ swap): không MA200 có 2016–2020 +813 USD (112 lệnh) và 2021–2026 +3.564 USD (159 lệnh); có MA200 có 2016–2020 −353 USD (95 lệnh) và 2021–2026 +2.557 USD (125 lệnh).

### Đọc kết quả

1. **R6 có lợi thế thô, nhưng swap ăn hơn một nửa.** Trước swap, mỗi lệnh khoảng +35,6 USD (≈36 bps), gần số đoạn "phát hiện" ở vòng 29 (34,96 bps với US500) và thấp hơn nhiều số holdout 56,23 bps. Swap trung bình −19,5 USD mỗi lệnh (giữ gần 4 ngày) làm lãi ròng chỉ còn 16 bps. PF 2,49 của mô phỏng holdout **không lặp lại** trên MT5 có swap: PF 1,27.
2. **Không lọc MA200 lãi hơn, lọc MA200 chịu DD nhẹ hơn.** MA200 loại bỏ phần lớn các lệnh bắt đáy sau cú rơi mạnh. Nó giảm lỗ 2018 (−2.616 xuống −1.585) nhưng cũng bỏ mất cú hồi 2020 (+2.081 xuống +190). Tỉ lệ lãi ròng trên DD gần như bằng nhau (1,13 và 1,02), PF thấp hơn (1,27 và 1,21). Không đủ bằng chứng để bật MA200 mặc định.
3. **Cả hai đều dưới ngưỡng "lãi/năm ÷ DD ≥ 0,125".** Không lọc MA200: 4,06% ÷ 37,99% = 0,107; lọc MA200: 2,05% ÷ 21,16% = 0,097. Cả hai **dưới 0,125** nên chưa đạt ngưỡng 3 yếu tố của chủ dự án (tăng lot không đổi được tỉ lệ này).
4. **Nửa đầu yếu hơn nửa sau.** 2016–2020 chỉ +813 USD (không MA200) hoặc −353 USD (có MA200), 2021–2026 mới là phần lãi. Một hệ có edge thật không nên phụ thuộc vào nửa sau như vậy; cần thêm dữ liệu.

### Giới hạn

- Tick thật chỉ 11%, còn lại là tick sinh từ M1, đúng như phần lớn các lần chạy cũ của dự án.
- Spread dùng của tài khoản Ultra Low (`#`). Tài khoản Standard có spread lớn hơn khoảng 1,4–1,8 lần theo `so_sanh_san.md`, nên số thực tế Standard sẽ **kém hơn**.
- Lệnh vào ở tick đầu tiên giao dịch được trong ngày (US500Cash# đóng cửa lúc 00:00 giờ server), không phải đúng giá đóng cửa như mô phỏng Python, nên chênh lệch với mô phỏng một phần do giá vào.
- **US100 chưa chạy**: `US100Cash#` trên máy nhà chỉ có lịch sử 2026, chưa đủ cho kiểm 2016–2026.
- Chỉ một cửa sổ, một bộ tham số, mỗi cấu hình chạy một lần. Kết quả này **không** thay thế cổng placebo và Holm.

### Kết luận cập nhật

R6 trên US500 **không đủ để đưa vào demo/live nguyên bản**: lãi ròng 4,06%/năm, DD 38%, swap ăn 55% lãi thô. Hai hướng đáng thử tiếp, mỗi hướng đăng ký trước một ô: (a) thoát sớm hơn hoặc giữ ngắn hơn để giảm swap (giữ trung bình 4 ngày là đắt); (b) đo lại với chi phí giữ qua đêm thấp hơn (ví dụ hợp đồng tương lai thay vì CFD), vì lợi thế thô khoảng 36 bps mỗi lệnh có thật trên mẫu này nhưng bị swap ăn hơn một nửa. Hướng (b) mới là ý tưởng, chưa đo.
