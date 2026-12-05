# Thông số cho backtest — VPS gửi máy nhà (05/12/2026 ~23:45, giờ Việt Nam)

Nguồn: bot VPS đọc **chỉ đọc** từ MT5 Python (terminal demo, và terminal real chỉ để lấy thông số symbol và lịch sử lệnh; không gửi lệnh, không đổi login). Không có số tài khoản. File kèm: `THONG_SO_BACKTEST_VPS_2026_12_05.csv` (4 symbol), `..._lots.csv` (lot 12 hệ), `.json` (đầy đủ, gồm cấu hình EA và lớp chung).

## 1. Con số cắm vào backtest

| Mục | XAUUSD (demo `XAUUSDm`, real cent `XAUUSDc`) | US500 (demo `US500m`, real cent `US500c`) |
|---|---|---|
| Spread (đo 6 ngày giao dịch, M1) | **0,20 USD cố định** (trung vị = p90 = 0,20; Asia/EU/US đều 0,200; tối đa quan sát 0,24) | **0,40 điểm cố định** (trung vị = p90 = 0,40; riêng giờ muộn 21–24h UTC trung bình 0,41, tối đa 0,8) |
| Trượt giá khi vào lệnh (giá khớp − bid/ask lúc gửi lệnh; >0 là xấu) | demo: trung bình −0,003 USD, p90 0, tối đa +0,069, 2% lệnh xấu hơn (48 lệnh); **real cent: 48 lệnh, trung bình 0,000, tối đa 0** | demo: trung bình −0,013 điểm, p90 0, tối đa 0 (48 lệnh); real cent: chưa có lệnh để đo |
| Độ trễ khớp (trung vị) | 1 ms (demo và real) | 1 ms (demo) |
| Hoa hồng | **0** (demo: 6,46 lot; real: 0,91 lot cent trong 60 ngày) | **0** (demo: 207,5 lot) |
| Swap mua (mode 1 = theo điểm) | −469,2 điểm = **−46,92 USD / lot chuẩn / đêm**; nhân 3 vào **thứ Tư** (≈ −0,469 USD mỗi oz mỗi đêm) | −157,8 điểm = **−1,578 USD / lot / đêm** (contract 1); nhân 3 vào **thứ Sáu** |
| Swap bán | 0 | 0 |
| Contract / digits / point | demo 100 oz, real cent 1 oz; 3 chữ số, point 0,001, tick 0,001 | demo contract 1, real cent 0,01; 2 chữ số, point 0,01, tick 0,01 |
| Lot min / bước / max | 0,01 / 0,01 / 200 | **0,14** / 0,01 / 1.000 |
| Stop level / freeze | 0 / 0 | 0 / 0 |
| Giá trị 1 USD giá cho 1 lot | demo 100 USD; real cent 100 USC (= 1 USD) | demo 1 USD / điểm; real cent 1 USC / điểm |
| Ký quỹ 1 lot (đòn bẩy 2000) | demo 189,7 USD; cent 189,7 USC; lot min 1,9 | demo 3,65 USD; lot min 0,14: 0,51 |

Trả lời tóm tắt:
- **Spread:** dùng cố định 0,20 USD (vàng) và 0,40 điểm (US500); phần sim cũ dùng 0,25 / 0,6 là thận trọng. Không có bất thường theo phiên trong 6 ngày đo (thị trường còn mở thứ Hai–thứ Sáu; chưa có dữ liệu lúc tin mạnh, khi spread thật có thể nở).
- **Trượt giá:** đo được ≈ 0 ở cả demo và real (vàng). Vì không có mẫu lúc tin mạnh và real chỉ có vàng, giữ **kịch bản căng** +0,30 USD / +0,5 điểm mỗi lệnh vào như đã dùng ở mục 8, còn "1 USD / 2 điểm" của máy nhà là kịch bản rất xấu chưa được số đo nào ủng hộ.
- **Hoa hồng = 0.** Chi phí chỉ có spread và swap.
- **Swap:** vàng mua −46,92 USD/lot chuẩn/đêm (số máy nhà dùng −46,11, lệch nhỏ); US500 mua −1,578 USD/lot/đêm. Hai giá trị hiện tại thay đổi theo ngày, nên coi là mức tại 05/12. Swap bán bằng 0. IBS vàng/US500 chỉ mua, nên chịu swap mua; sổ r5L có cả hướng bán (không bị swap).
- **Cent so với USD:** 1 lot cent = 0,01 lot chuẩn về lãi/lỗ tính bằng USD (vàng contract 1 so với 100; US500 0,01 so với 1), tiền tài khoản bằng USC (100 USC = 1 USD). Lot cent của hệ = lot chuẩn × 100 × (vốn USD / vốn tham chiếu USD). Với vốn tham chiếu 10.000 USD: lot cent = lot sim × vốn USD / 100 (khớp công thức ở mục 8).
- **Lot tối thiểu:** vàng 0,01 cent lot ≈ 0,0001 lot chuẩn; US500c 0,14 cent lot ≈ 0,0014 lot chuẩn. Vốn nhỏ thì làm tròn lên mức tối thiểu và DD thực cao hơn công thức.

## 2. Thực thi trên tài khoản real (lịch sử 60 ngày, chỉ đọc)
- XAUUSDc: 91 deal, 48 lệnh vào, 0,91 lot cent. Trượt giá trung bình 0,000 và tối đa 0 so với bid/ask lúc gửi lệnh; spread lúc vào trung bình 0,200; hoa hồng 0; tổng swap ghi nhận 0.
- US500c: không có deal nào trong 60 ngày.
- Chú ý: demo và real cùng nguồn giá trong khoảng đo, nên spread giống nhau. Khớp lệnh tức thì không chứng minh real chịu tin mạnh như vậy.

## 3. Cấu hình đang chạy trên demo (làm điều kiện cho backtest)
- Lot hiện tại 12 hệ và lot sim tương ứng (m = 1): xem `_lots.csv`. 7 hệ (g2, x1, u13, u12, u2, up1, up2) = 2 × lot sim (do ghi đè), 5 hệ xs = 1 × lot sim. `lot_mult` 1,5, vốn tham chiếu 10.000 USD. Demo là tài khoản USD chuẩn, số dư khoảng 11.283 USD.
- Lớp chung (`he_run` đã khởi động lại 18:55): trần vàng 0,40 / US500 12 (lot demo), trailing arm 1,5 ATR, giveback 1 ATR, dải magic 2026112901..99 (tương đương sim 0,20/6, trailing 1,5/1 chỉ khi m = 2 cho cả sổ; xem 7.7 về lệch ở vàng). x1 và u13 vẫn giữ trần EA cũ 0,50/14.
- EA13_v2 (chờ Anh quyết gỡ): `XAUUSDm` M5, magic 20261214, `InpDirEma=55`, `InpTrendEma=200`, `InpTrendTF=16408` (D1), `InpUseFilter=true`, `InpMaxHedgeLots=0.08`, `InpLot=0.01`, `InpMaxBuyLots=0.10`, `InpMaxSellLots=0.10`, `InpMaxTotalLots=0.10`.
- V19_Risk: `XAUUSDm` H1, magic 20261219, Donchian 55, `InpEma=0`, SL 1,5 / TP 3 ATR, `InpRiskPct=1.0`, `InpD1Ema=200`, `InpMaxLot=0.10`.
- IBS US500 (R6b): `US500m` D1, magic 20261220, `InpIbsMax=0.2`, MA200 tắt, `InpMaxHold=5`, `InpExitMode=1`, `InpLotCoDinh=1.0`.
- IBS vàng i25-h3-MA50: `XAUUSDm` D1, magic 20261222, `InpIbsMax=0.25`, `InpDungMA200=true`, `InpMaPeriod=50`, `InpMaxHold=3`, `InpExitMode=1`, `InpDanhNghia=10000`, `InpLotCoDinh=0`, `InpDeviation=50`.
- Phiên giao dịch: API Python không trả được giờ phiên; spread không đổi theo phiên trong mẫu nên không ảnh hưởng.

## 4. Việc máy nhà nên làm với các số này
1. Cắm spread 0,20 / 0,40 (cố định), swap mua −46,92 USD/lot/đêm (thứ Tư ×3) và −1,578 USD/lot/đêm (thứ Sáu ×3), hoa hồng 0 vào mọi backtest Exness.
2. Giữ một kịch bản căng +0,30 USD / +0,5 điểm trượt giá mỗi lệnh vào, bỏ kịch bản 1 USD / 2 điểm khỏi bảng chính (chỉ ghi như rủi ro đuôi).
3. Backtest IBS US500 trên Exness có swap mua −1,578 USD/lot/đêm (so với XM tester swap = 0): swap ăn lãi nên so sánh lại IBS giữ 3/5 ngày với swap thật.
4. Dùng mục 8 của `MAY_NHA_SANG_VPS.md` cho quy đổi lot cent; nhớ làm tròn xuống bước 0,01 và mức tối thiểu 0,14 (US500c).
