# Việc 3: tiến độ và bước tiếp theo (06/12/2026, giờ Việt Nam)

## Đã xong
- Tối ưu tổ hợp 12 hệ, stress lot: đề xuất u2 ×0,5, lot sách ×1 cho cent (xem `03_TOI_UU_VA_EA13.md` mục A).
- EA13 v1 (`ea13/EA13_TayAnh.mq5`) và v2 (`ea13/EA13_v2.mq5`, mặc định lọc D1 EMA200). Compile 0 lỗi.
- Test tick thật 09/2025–11/2026: v2 +4.543,24 / PF 1,27 / DD 17,4%, v1 +1.665,77 / PF 1,07 / DD 19,2%.
- Kiểm tra bền: 13 bản lân cận đều PF ≥ 1,14, 9/13 DD dưới 25%; theo quý 4/6 lãi, Q2 và Q3/2026 lỗ; chưa có dữ liệu Exness (mục D).

## Chưa làm
1. Test trên dữ liệu Exness thật (`XAUUSDm`/`XAUUSDc`): cần terminal Exness có lịch sử trên máy nhà, hoặc tải tick Exness về `E:\mt5_tester\p4`. VPS không dùng để test.
2. ~~Quét trần lot, cắt rổ, walk-forward~~: xong 05/12, xem `06_QUAN_LY_LENH_VA_ENTRY.md` mục 2. Trần ≥ 0,05 không tác dụng; mức cắt không ổn định, giữ 5%.
3. ~~u2 ×0,5 cùng lớp chung~~: xong 05/12. Lớp chung **đã chạy trên demo từ 02/12** (`he_layer.py` trong he_run + trần trong EA r5L), không cần EA mới. pl_sim có lỗi giữ đỉnh trailing; sửa xong thì lớp chung cho DD 1.549 (không phải 1.390), gộp u2 ×0,5 thì kém hơn. Xem `portfolio_layer/README.md`.
5. V17–V19 MT5 tick: xong 05/12 (mục 3). Chỉ V19 Donchian55 còn đáng theo dõi (PF 1,32 tick, 1,14 trên 7 năm). Việc còn lại: V19 rủi ro %, lọc EMA200, ghép vào 12 hệ.
4. Bộ lọc cho đoạn giá đi ngang (ADX hoặc khoảng cách giá–EMA55 tối thiểu).

## Cách chạy test trên máy nhà
Tester `E:\mt5_tester\p4` (một test một lúc, báo trước nếu worker khác dùng). EA đã biên dịch vào `E:\mt5_tester\p4\MQL5\Experts\cuoi_tuan\`. Kịch bản chạy `D:\cuoi_tuan\ea13\runtest.ps1 -Name tên -Exp EA13_v2 -From 2025.09.01 -To 2026.11.25 -Inputs "InpDirEma=55;...;" -Model 4 -Sym GOLD.i#`. **Luôn đặt đủ input**, vì tester nhớ input của lần trước. D1 = 16408, H1 = 16385. Model 1 chạy khoảng 13 giây cho 15 tháng, Model 4 (tick thật) khoảng 5 phút. Chỉ tin số Model 4.

## Triển khai 05/12/2026 (Anh duyệt "làm abc": a = EA13 v2 lên demo trần 0,10; c = u2 ×0,5)
**Trạng thái: u2 ×0,5 đã áp dụng; EA13 v2 đã gắn lên demo lúc 13:26 ngày 05/12/2026 (giờ Việt Nam).**

### c) u2 ×0,5 — đã áp dụng, có hiệu lực ngay
- Sách 12 hệ chạy trên VPS, terminal demo Exness (`C:\Program Files\MetaTrader 5`, symbol `XAUUSDm`/`US500m`), bộ sinh tín hiệu `C:\GrokWork\he_2911\he_run.py`. Lot của từng hệ do `he_run.py` ghi vào cột lot của CSV vào lệnh, đọc lại `he_lots.json` mỗi vòng nên đổi lot không cần khởi động lại EA.
- u2: **2,10 → 1,05** lot (`he_lots.json` `lots.u2`, `he_config.json` `lot_override.u2`; template `u2.tpl`/`u2.set` InpLot0 cũng 1,05). Log `he_run.log` ghi "LOTS ... u2: 1.05". Lệnh u2 đang mở (nếu có) giữ nguyên, chỉ rổ mới dùng 1,05.
- Hoàn lại: chép `*.bak_20261205_1325` đè lên 4 file (`he_lots.json`, `he_config.json`, `sets\u2.set`, `MQL5\Files\he2911\u2.tpl`), hoặc sửa tay u2 về 2,1 ở `he_lots.json` + `he_config.json`.

### a) EA13 v2 v1.01 trên demo, trần 0,10
- `EA13_v2.mq5` v1.01 thêm `InpMaxTotalLots` (mặc định 0,10, tổng lot core + hedge của magic EA, 0 = tắt) và `InpDemoOnly` (true: `OnInit` từ chối nếu tài khoản không phải DEMO). Đã biên dịch trong terminal demo: 0 lỗi 0 cảnh báo, `MQL5\Experts\cuoi_tuan\EA13_v2.ex5`. Test cũ dùng `InpMaxTotalLots=0,25` nếu muốn tái hiện số liệu v2 (mặc định mới 0,10 sẽ cắt sớm hơn).
- Tham số gắn: `XAUUSDm`, khung M5, magic 20261214, `InpLot` 0,01, `InpMaxBuyLots`/`InpMaxSellLots`/`InpMaxTotalLots` 0,10, `InpMaxHedgeLots` 0,08, D1 EMA200 lọc bật; còn lại mặc định. Template `MQL5\Files\he2911\ea13.tpl` (bản sao `he_2911\sets\ea13.set`).
- `HE2911_Launcher` (bản sao `he_2911\mql5\`) đã thêm hàm `AttachEA13()`: mở chart XAUUSDm M5 và gắn EA13_v2 nếu chưa có chart EA13_v2 trên symbol; chạy ở cuối launcher. Bản cũ: `HE2911_Launcher.mq5.bak_20261205_1335` / `.ex5.bak_...`.
- Đã chạy `C:\GrokWork\he_2911\restart_demo.ps1` một lần lúc 13:26 (giờ VN) ngày 05/12/2026. Script chỉ đóng/mở `C:\Program Files\MetaTrader 5` (terminal demo); không đụng terminal Exness real, he_run, Edge, Grok Bot hay Fxaurum API.
- Sau khởi động: terminal demo lên lại, vẫn tài khoản demo, AutoTrading bật. 12 EA r5L nạp lại đủ (launcher: "mo 0, gan lai 0, da co 12, loi 0"). Log `MQL5\Logs` có "HE2911_Launcher: EA13_v2 -> chart ... XAUUSDm M5"; journal: "expert EA13_v2 (XAUUSDm,M5) loaded successfully" đúng một lần. Tham số theo template `ea13.tpl`: magic 20261214, InpLot 0,01, trần buy/sell/total 0,10, lọc D1 EMA200, InpDemoOnly true. he_run vẫn chạy (cùng pid). Lệnh đang mở của u13 và x1 giữ nguyên 5 ticket.
- Hoàn lại EA13: đóng chart EA13_v2 (EA chỉ quản lý lệnh magic 20261214; đóng các lệnh đó bằng tay nếu muốn dừng hẳn), xóa `ea13.tpl` thì launcher không gắn lại.
- EA13 dùng chung symbol `XAUUSDm` với 7 hệ vàng của sách, nhưng khác magic nên lớp trần 0,5 lot của sách không tính EA13; tài khoản hedge nên lệnh độc lập. Tổng vàng tối đa tạm tính: sách 0,5 + EA13 0,10.
- Quy tắc dừng giữ như trên: equity dưới 85% vốn đầu hoặc 2 tuần lỗ liên tiếp thì dừng; tăng trần chỉ sau 2 tuần khớp test.

## Lớp chung + trả u2 về 2,10 (05/12/2026 khoảng 17:50, giờ Việt Nam)
- Lớp chung (trần vàng 0,50 / US500 14 ở lot demo hiện tại, trailing ATR 2/1 theo symbol) đã chạy trên demo từ 02/12. Không viết hay gắn thêm EA nào, không khởi động lại terminal. Chi tiết và phần kiểm so với mô phỏng: `portfolio_layer/README.md`.
- u2: **1,05 → 2,10**, sửa ở `he_config.json` `lot_override.u2`, `he_lots.json` (3 chỗ của u2), `sets\u2.set` và `MQL5\Files\he2911\u2.tpl` InpLot0. `he_run.log` lúc 17:50:29 đã ghi "LOTS ... u2: 2.1". Lot rổ mới do he_run ghi vào CSV nên không cần nạp lại EA.
- Bản sao lưu trước khi sửa (đang ở 1,05): `*.bak_20261205_u2half` cạnh 4 file trên. Bản `*.bak_20261205_1325` (2,10) vẫn giữ nguyên.
- Hoàn lại về u2 ×0,5: chép `*.bak_20261205_u2half` đè lên 4 file, hoặc sửa tay u2 về 1,05 ở `he_lots.json` + `he_config.json`. he_run tự đọc lại ở vòng sau.
- Tắt lớp chung: `he_config.json` → `layer.on=false` (he_run đọc lại cấu hình); trần trong EA r5L thì đặt `InpTranLotVang`/`InpTranLotSpx` = 0 qua template, rồi khởi động lại terminal demo với `reapply.flag`.

## Cách đưa EA13 v2 lên demo nếu qua kiểm tra
Chỉ làm khi Anh đồng ý và demo hết lệnh (GB-14). Không dùng tài khoản real.
1. Biên dịch `EA13_v2.mq5` bằng MetaEditor, đặt vào `MQL5\Experts` của terminal demo.
2. Gắn lên 1 chart `GOLD.i#` (XM demo) hoặc `XAUUSDm` (Exness demo), khung M5. Bật AutoTrading.
3. Input: `InpLot` 0,01; `InpMaxBuyLots` và `InpMaxSellLots` 0,10 lúc đầu (không phải 0,25); `InpMagic` 20261214 (khác 12 EA he_2911 là 20261129xx); giữ `InpUseFilter` true, `InpTrendTF` D1, các input còn lại theo mặc định.
4. Chạy tối thiểu 2 tuần, theo dõi lệnh, DD và log. Dừng nếu equity xuống dưới 85% vốn đầu hoặc có 2 tuần lỗ liên tiếp. Không chạy trên cùng symbol với EA khác của he_2911 nếu chưa tính trần lot chung.
5. Tăng trần lot lên 0,25 chỉ sau khi demo khớp với test (PF > 1,1, DD < 25%).

## EA13 v2 cho SP500 (05/12/2026, kết quả: không đáng chạy demo)
Chi tiết ở `05_EA13_SP500.md`, mã `ea13/EA13_v2_US500.mq5`. Tick thật `US500Cash#` 01/09/2025–25/11/2026: base −2.296 USD, PF 0,87, thắng 72,9%, 1.267 lệnh, DD equity 32,3%. 8/8 biến thể lân cận lỗ (PF 0,84–0,89), 2/6 quý lãi, swap −1.173 (một nửa khoản lỗ). So với EA13 vàng (+4.543, PF 1,27, DD 17,4%) và IBS R6 (PF 1,27, DD 38%): không đủ lợi thế. Việc còn lại nếu muốn: thử bản chỉ mua + đóng trong ngày, hoặc rổ có SL theo ATR (chưa test). Đã dừng ở đây vì kết quả âm rõ ràng.

## Ghép V19 và IBS R6 vào sổ 12 hệ (05/12/2026, kết quả ở `07_GHEP_HE_MOI.md`)
- V19 Donchian55 vàng: thêm `InpD1Ema` và lot theo rủi ro (`qll/V19_Risk.mq5`). Tick thật 15 tháng: rủi ro 1% + D1 EMA200 PF 1,48, DD 11,3%, lãi 6.026; không lọc 7.782 (PF 1,37, DD 12,9%). Ghép vào sổ (ngoài lớp chung): lãi +2,8% đến +8%, DD sổ 1.549 → 1.390–1.426, tương quan ngày ~0,01. Đề xuất demo 1% + D1 EMA200, magic riêng, tối đa 0,10 lot. Chưa triển khai.
- IBS R6 SP500: thoát "đóng cửa > đóng cửa hôm trước" (`ea_ibs_r6/BRAIN_IBS_R6b.mq5`, `InpExitMode=1`) tốt hơn hẳn gốc: giữ 5 ngày PF 1,47, lãi 6.970 (gốc 4.378), swap 30% (gốc 55%), DD 21% (gốc 38%). Ghép vào sổ 6 tháng: không đáng kể (−164 đến +357). Chưa triển khai.
- Việc tiếp: lọc MA200 / ngưỡng IBS / walk-forward cho IBS bản "tăng"; xem mục "Việc còn lại" trong `07_GHEP_HE_MOI.md`.
## Cập nhật 05/12 tối: bộ lọc đi ngang EA13 (xong, không đổi demo)
- `EA13_v2.mq5` v1.02 thêm `InpAdxMin` và `InpEmaDistMin` (mặc định tắt). 8 biến thể + walk-forward 2 biến thể tốt nhất: **không chữa được đoạn 02–06/2026** (vẫn −492 đến −726). ADX làm kém đi. Chỉ khoảng cách ≥ 0,3 ATR là trung tính (PF 1,30, lãi như cũ). Giữ bộ lọc tắt. Chi tiết `06_QUAN_LY_LENH_VA_ENTRY.md` mục 4.
- Vốn tối thiểu Exness cent: EA13 ≈ 84 USD (DD 2.530 USC), tốt nhất sau lọc ≈ 77 USD (khoảng cách ≥ 0,5 ATR). Bộ lọc không đổi kết luận.

## Việc cho tài khoản Grok sau
1. **EA13 riêng cho US500** (Anh yêu cầu): chạy tìm tham số mới từ đầu cho `US500Cash#` (hoặc `US500c` trên Exness), logic dành cho thị trường xu hướng, xét **chỉ mua (long-only)**. Bản port vàng sang SP500 lỗ (−2.296, PF 0,87, nhánh SELL lỗ −1.175, swap −1.173) nên không dùng lại tham số vàng. Gợi ý: chỉ BUY khi trên EMA dài, bước nhồi/trailing theo ATR của US500, cắt rổ theo ATR hoặc % vốn, thử đóng trong ngày để né swap, test Model 4 theo 3 đoạn. Mã nền: `ea13/EA13_v2_US500.mq5`, `05_EA13_SP500.md`.
2. Bộ lọc đi ngang khác cho EA13 vàng (đếm lần cắt EMA55, độ rộng Donchian/ATR, nghỉ sau khi cắt rổ): xem `06_QUAN_LY_LENH_VA_ENTRY.md` mục 4.
3. Test EA13 trên dữ liệu Exness.


## 05/12/2026 — Quản lý vốn 12 hệ (file 09)
- Đã quét chia lot, trần/trailing (100 bộ), dừng equity, tập con, tăng lot. Chọn trên IS, báo OOS: `09_QUAN_LY_VON_12HE.md`, script `quan_ly_von/qlv_sweep.py`.
- Kết quả: trần 0,20/6 + trailing 1,5/1, OOS ND 11,1, DD 1.401, so với lớp đang chạy 9,9 / 1.549. Tập con và chia lot lệch đều overfit.
- Chưa áp lên demo, chờ Anh. Việc còn lại xem cuối file 09.

## Triển khai demo 05/12/2026 ~18:50 (giờ Việt Nam): V19, IBS R6b, lớp chung mới (Anh duyệt "Duyệt hết")
Terminal demo `C:\Program Files\MetaTrader 5` (Exness-MT5Trial7, trade_mode DEMO, không phải tài khoản real) khởi động lại **một lần** bằng `restart_demo.ps1`. Terminal real, Edge, Grok Bot, Fxaurum không đụng. Không Strategy Tester trên VPS, không gửi Telegram.
- **V19_Risk v1.02** (`qll/V19_Risk.mq5`, thêm `InpDemoOnly`, `SetTypeFillingBySymbol`): chart `XAUUSDm` H1, magic 20261219, `InpRiskPct=1.0`, `InpD1Ema=200`, `InpMaxLot=0.10`, SL 1,5 / TP 3 ATR, Donchian 55, `InpEma=0`, `InpDemoOnly=true`. Template `Files\he2911\v19.tpl` (bản mẫu `deploy_dh/v19.tpl`).
- **BRAIN_IBS_R6b v1.02** (`ea_ibs_r6/BRAIN_IBS_R6b.mq5`, thêm `InpDemoOnly`): chart `US500m` D1, magic 20261220, `InpExitMode=1` (thoát khi đóng cửa > đóng cửa hôm trước), `InpMaxHold=5`, `InpIbsMax=0.2`, MA200 tắt, lot cố định `InpLotCoDinh=1.0` (khoảng 7.500 USD danh nghĩa, nhỏ hơn nhiều so với 10.000/giá của test). Template `ibs.tpl`.
- Cả hai magic nằm ngoài dải lớp chung 2026112901..99 nên lớp chung không đếm, không trailing, không đóng chúng. Gắn bằng `HE2911_Launcher` (hàm `AttachGeneric`, idempotent). Biên dịch 0 lỗi, 0 cảnh báo.
- **Lớp chung mới** (khuyến nghị 1 của `09_QUAN_LY_VON_12HE.md`): trần demo vàng 0,40 / US500 12, trailing arm 1,5 ATR / giveback 1 ATR. Sửa `he_config.json` (layer) và thêm `InpTranLotVang=0.40`, `InpTranLotSpx=12.0` vào 12 template r5L và `he_lots.py` (để template sinh lại vẫn giữ). Không áp top-5 ×1,25 (chờ 2 tuần).
- Áp template r5L bằng `reapply.flag`: **10/12** chart nhận trần mới (g2, xs2, xs4, xs6, xs7, xs10, u12, u2, up1, up2). **x1 và u13 đang có lệnh mở nên launcher bỏ qua**, chúng giữ trần EA 0,50/14 cho đến khi hết lệnh. Việc cần làm sau: khi x1 và u13 không còn lệnh, tạo `MQL5\Files\he2911\reapply.flag` rồi chạy `restart_demo.ps1` (hoặc chạy lại script launcher).
- **Chưa có hiệu lực: phần Python của lớp chung.** `he_run.py` chỉ đọc `he_config.json` khi khởi động, nên `cap_block` (không ghi rổ mới) và trailing vẫn dùng 0,50/14 và arm 2 (log `LAYER` 18:52 còn ghi 0,50/14,00) cho đến khi he_run được khởi động lại. Chưa làm vì cần Anh đồng ý khởi động lại he_run.
- Kiểm sau khởi động: login là tài khoản demo (không phải tài khoản real), trade_mode DEMO; journal: V19_Risk x1, BRAIN_IBS_R6b x1, EA13_v2 x1 chart, r5L nạp lại 12 + 10 gắn lại, không có "TU CHOI". 5 ticket u13/x1 giữ nguyên (u13: 3 lệnh US500m, x1: 2 lệnh XAUUSDm). he_run vẫn chạy (cùng pid).
- Hoàn lại (tất cả sao lưu `*.bak_20261205_dh` cạnh file gốc: `he_config.json`, `he_lots.py`, 12 `*.tpl` r5L, `HE2911_Launcher.mq5/.ex5`):
  1. V19/IBS: đóng hai chart đó trong terminal demo (hoặc xóa `v19.tpl`, `ibs.tpl` để launcher không gắn lại). Lệnh magic 20261219 / 20261220 nếu có thì đóng tay.
  2. Lớp chung: chép `.bak_20261205_dh` đè `he_config.json`, `he_lots.py`, 12 template r5L; rồi tạo `reapply.flag` và chạy `restart_demo.ps1`.
  3. Launcher: chép `HE2911_Launcher.mq5.bak_20261205_dh` / `.ex5.bak_20261205_dh` (thư mục `MQL5\Scripts\he2911` của terminal demo) về lại.

## 05/12/2026 tối (giờ Việt Nam) — tài khoản Grok mới, máy nhà + box (việc 4, 5 và sổ 12 hệ)
- **Sổ 12 hệ** (`10_SO12HE_LAB.md`, `so12he_lab/`): 4.095 tập con, 11.100 cấu hình quản lý lệnh, 9 cách chia lot + lãi kép/nhắm biến động, chọn trên IS hoặc walk-forward theo tháng. Không cách nào thắng cấu hình đang chạy (0,20/6, trailing 1,5/1, đều lot, đủ 12 hệ: 32.787 / DD 1.401 / PF 2,34) ở OOS. 0/50 tập con top IS thắng cả 12; dừng ngày −3% làm thật trong sim: 27.151 / DD 1.452 (mất lãi, DD không giảm). **Không đổi gì trên demo.**
- **Ghép EA13 + Donchian55 dưới lớp chung**: trong trần thì mất lãi (31.722 / 1.392); cách demo đang chạy (ngoài lớp) 34.151 / 1.566. V19 ngoài lớp không tăng DD; EA13 tăng DD 165.
- **Việc 4 – EA13 US500 chỉ mua** (`ea13_us500L/`): MT5 tick thật 19 lần, tốt nhất +782 / PF 1,08 / DD 18,6%; sim tick Exness 2022–2026 + walk-forward theo năm không có lợi thế ổn định. Không đưa lên demo.
- **Việc 5 – IBS + MA200 walk-forward theo năm**: lưới 60 bộ đang chạy trên `E:\mt5_tester\p4` (lưu ý: lịch sử XM 2016–2026 chỉ ~12% tick thật). Chưa tổng hợp.
- Dữ liệu: tick Exness công khai (ticks.ex2archive.com) đã tải về box (M1 2022–11/2026) và máy nhà `E:\exness_ticks` (nhị phân 08/2025–11/2026).

## 05/12/2026 khuya (giờ Việt Nam): IBS walk-forward, tick Exness trong MT5 (`11_IBS_WF_VA_EXNESS.md`)
- **IBS R6b**: lưới 60 bộ xong. Baseline (thoát tăng, 5 ngày, IBS 0,20, MA200 tắt) 6.692 / PF 1,44 / DD 2.105, lãi 9/11 năm. MA200 bật làm kém (trung vị 967 so với 3.991). Walk-forward theo năm 2019–2026: chọn lại hằng năm 4.467 so với baseline cố định 8.009. **Giữ nguyên R6b trên demo.** Ứng viên DD thấp: giữ 3 ngày, 6.424 / DD 1.367 (chưa đổi).
- **Tick Exness vào MT5 `mt5_ex`**: chạy được (custom symbol `US500m_EX`, `XAUUSDm_EX`, 100% real ticks, không cần demo Exness). Xác nhận Model 4: EA13 v2 vàng +5.717 / PF 1,44 / DD 15,4%; V19 +2.799 / PF 1,26 / DD 11,6%; IBS R6b +1.187 / PF 1,93 / DD 7,1% (46 lệnh); EA13_US500L −609 (PF 0,93). Swap vàng giả định, chưa phải số Exness.
- Không có thay đổi demo/VPS nào được đề xuất từ các kết quả này.

## 05/12/2026 khuya (giờ Việt Nam): 12 hệ r5L và IBS R6b trên các cặp FX (`12_FX_CAC_CAP.md`)
- Có đủ tick Exness cho EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, USDCHF, NZDUSD từ 2020. IS 2020–08/2025, OOS 09/2025–11/2026, khoảng 10k danh nghĩa mỗi lệnh. Có Monte Carlo (bootstrap, láng giềng, tỉ lệ lưới dương).
- 10/12 hệ r5L cần order-flow tương lai, nên không chuyển sang FX được. g2 và xs7 (bản chỉ dùng giá) âm ở mọi cặp.
- IBS R6b MT5 Model 4 (tick thật): âm cả 7 cặp, từ −39 đến −342, trong khi US500 được +1.187. **Không cặp FX nào thắng baseline. Không đổi gì trên demo.**
- Ghi chú phụ: cùng mã chạy trên vàng thì IBS dương ở OOS (+1.385 / PF 1,61), là ứng viên để thử tiếp.

## 05/12/2026 khuya (giờ Việt Nam): IBS vàng và các hướng phụ (`13_IBS_VANG.md`)
- **Ứng viên IBS vàng i25-h3-MA50**: mua khi IBS < 0,25 và giá trên SMA50; thoát ở nến đóng cửa tăng đầu tiên, hoặc sau tối đa 3 ngày.
  - XM M4 2016–11/2026: +5.497 / PF 1,69 / DD 856, lãi 9/11 năm; OOS 2025–26 +2.703.
  - Exness M4 tick thật 09/2025–11/2026, có swap −46,11: +2.270 / PF 3,77 / DD 7,1%.
  - 8/8 láng giềng trên XM dương. Bootstrap OOS P(lãi) 100%. Vượt phân vị 95% của placebo mua ngẫu nhiên.
  - Tương quan PnL ngày với sổ 12 hệ, EA13, V19 và IBS US500 khoảng 0. Thêm vào danh mục: lãi tăng, DD gần như không đổi.
- **ĐÃ DUYỆT – chờ bên VPS gắn** (Anh duyệt 05/12/2026 22:47 giờ Việt Nam). Repo này chỉ ghi hướng dẫn, **không đụng VPS**. Chi tiết cho bot VPS: `ban_giao/MAY_NHA_SANG_VPS.md`. Gắn thêm `BRAIN_IBS_R6b` trên terminal demo **Exness-MT5Trial7** (cùng terminal với các EA khác), **tài khoản DEMO**, chart **XAUUSDm** khung D1. Không gắn lên tài khoản real.
  - Input đầy đủ: InpIbsMax=0.25; InpDungMA200=true; InpMaPeriod=50; InpMaxHold=3; InpExitMode=1; InpDanhNghia=10000.0; InpLotCoDinh=0.0; InpMagic=20261222; InpDemoOnly=true; InpDeviation=50.
  - Magic **20261222**: đã kiểm tra, không trùng 2026112901..99 (sổ 12 hệ), 20261214 (EA13), 20261219 (V19), 20261220 (IBS US500). Không dùng 20261221 vì đó là mặc định của `EA13_US500L.mq5` (chưa lên demo, nhưng đã giữ chỗ). Magic nằm ngoài dải lớp chung nên lớp chung không đếm, không trailing, không đóng lệnh này.
  - File EA: `cuoi_tuan/ea_ibs_r6/BRAIN_IBS_R6b.mq5` (trên terminal: `Experts\cuoi_tuan\BRAIN_IBS_R6b.ex5`). Template: `cuoi_tuan/deploy_dh/ibs_xau.tpl` → `MQL5\Files\he2911\ibs_xau.tpl`. Không sửa chart IBS US500 (`ibs.tpl`, magic 20261220).
  - Sao lưu / gắn (bên VPS làm): sao lưu `HE2911_Launcher.mq5/.ex5` và template mới thành `*.bak_20261205_ibsxau` trước khi sửa launcher (hàm `AttachGeneric`, idempotent, giống IBS US500). Biên dịch nếu terminal demo chưa có `.ex5` mới. Kiểm sau gắn: login vẫn là demo (không phải real); AutoTrading bật; journal có thêm đúng 1 chart BRAIN_IBS_R6b trên XAUUSDm D1, magic 20261222, không có "TU CHOI"; các EA cũ giữ nguyên. Tín hiệu đầu chỉ sau khi nến D1 đóng đạt điều kiện (IBS < 0,25 và đóng cửa > SMA50), không kỳ vọng vào lệnh ngay trong ngày gắn.
  - Hoàn lại: đóng chart IBS vàng đó (hoặc xóa `ibs_xau.tpl` để launcher không gắn lại). Lệnh magic 20261222 nếu có thì đóng tay. Không đụng các chart/template khác. Nếu đã sửa launcher thì chép bản `.bak_20261205_ibsxau` về lại.
  - Theo dõi 2–3 tháng trên demo trước khi bàn đến tiền thật: đối chiếu lệnh với luật i25-h3-MA50, lot khoảng 10.000 / (giá × 100) (trên cent, bước 0,0001 lot chuẩn), swap thực tế, tương quan với sổ 12 hệ / EA13 / V19 / IBS US500, và lệch ngày do nến D1 UTC.
- IBS US500 giữ 3 ngày: lãi gần bằng R6b, DD thấp hơn khoảng 35%. Có thể cân nhắc, chưa đổi.
- AUDUSD IBS (2016–2026): không có lợi thế, bỏ.
- V19 yếu trên Exness: khoảng một nửa do bước lot (XM 0,001 so với Exness 0,01), phần còn lại do nguồn giá và nến D1. Chưa kết luận.

## 05/12/2026 23:00 (giờ Việt Nam): sổ 14 hệ một tài khoản, vốn tối thiểu, 3 chế độ lot (`14_SO12HE_VON_VA_CHE_DO.md`)
- Anh chốt: **EA13 bỏ** (không tính vào vốn; con số 112 USD hết hiệu lực). Sổ = 12 r5L + IBS R6b US500 + IBS vàng i25-h3-MA50, chạy chung 1 tài khoản/terminal. V19 là phần thêm riêng.
- Tối ưu: không cấu hình nào trong 15.000+ đã thử hơn cấu hình hiện tại ở cả IS lẫn OOS; DSR ≈ 1; PBO quản lý lệnh 0,30. Trọng số co rút, vol-target, tăng lot khi DD đều kém hơn → giữ đều lot, trần 0,20/6 sim, trailing 1,5/1. Điểm yếu: trượt giá (1$/2 điểm mỗi lệnh vào làm lãi −33%, PF 1,80).
- IBS để **ngoài** trần lớp chung (tính vào trần thì 32% thời gian IBS US500 vượt trần 6).
- Vốn tối thiểu cent (lot nhỏ nhất, MC 99%): An toàn 50 USD, Trung bình 34 USD; tài khoản chuẩn ×100. 28 USD cũ tính lại khớp (DD lịch sử, 12 hệ); gộp IBS + MC 99% thì ≈ 49 USD.
- 3 chế độ: lot = bảng m × vốn/100 × k (k = 0,5 / 1 / 2), IBS `InpDanhNghia` = vốn USD × k. Ở 100 USD: MC DD 99% 13% / 24% / 49%.
- Chưa đổi gì trên demo.
- Đã đưa kết quả MN-4 vào bàn giao để VPS kiểm tra lại rồi Anh chốt: `ban_giao/MAY_NHA_SANG_VPS.md` mục 7 (#mn-4). Trạng thái: CHƯA CHỐT, chưa đổi demo.

## 05/12/2026 khuya (giờ Việt Nam): mở rộng nghiên cứu (`15_MO_RONG_NGHIEN_CUU.md`)
- ~4.000 cấu hình, 21 mã Exness, IS đến 2023 / OOS 2024–11/2026, so mua-giữ theo phơi nhiễm, placebo, bootstrap, Holm. **Không ý tưởng nào qua Holm 5% trên 587 phép thử.**
- Ứng viên demo (chưa duyệt, chưa triển khai, không đụng VPS):
  1. Mua US500 ngày thứ Hai (EA mới `mo_rong/mt5/BRAIN_DOW.mq5`, magic đề xuất 20261230). MT5 M4 Exness 09/2025–11/2026: +1.685 / PF 2,50 / DD 2,3%; ngày khác T3–T6: +15 / −173 / −1.114 / −900.
  2. IBS JP225 (`BRAIN_IBS_R6b` i20-h3-MA50, magic đề xuất 20261231). MT5 M4 Exness: +2.228 / PF 2,55 / DD 7,9%; 4/4 biến thể dương. Cần kiểm JP225m có trên demo.
  3. (phụ, chưa MT5) Mua JP225 sau ngày US30 giảm >0,5%: OOS +6.107 / PF 1,98; cùng họ với (2).
- Loại: giữ qua đêm chỉ số Mỹ, gap fill, giờ trong ngày, chu kỳ FFT, ML, bộ lọc chế độ cho 2 hệ IBS, COT, VIX spike, FOMC, cặp vàng/bạc, hệ trên bạc/dầu/BTC/FX.
- Lỗi đã sửa trong sim: khớp ở bid mở cửa sau rollover/mở tuần tạo lãi giả ("thứ Hai FX"); nay khớp mid 19:00 NY + nửa spread thực.
- Đã đưa 2 ứng viên vào bàn giao để VPS kiểm tra rồi Anh chốt: `ban_giao/MAY_NHA_SANG_VPS.md` mục 9 (#mn-5). Trạng thái: CHƯA CHỐT, chưa gắn demo. Kênh tin hai chiều: `ban_giao/kenh/`.

## 2026-12-05 23:55 (UTC+7) — Vòng 2 nghiên cứu (file 16)
- Order-flow SI/CL/MNQ→CFD: không có ứng viên, chỉ đưa vào danh sách theo dõi. Không có dữ liệu NKD/FDAX, và JP225/DE30 không có trên cent nên bỏ.
- CPI/NFP: không có gì.
- VVIX cao → mua USTEC 1 ngày: OOS +3.931, PF 21. MT5 US500 +905 (10 lệnh). Cần feed VVIX trên VPS, chưa triển khai. Magic dự kiến 20261232.
- Chi phí Exness thật (9a6db0cf) đã áp. IBS US500 h3≈h5. IBS vàng giữ h3. Chi tiết: [16_ORDERFLOW_MO_RONG.md](16_ORDERFLOW_MO_RONG.md).

## 05/12/2026 23:52 (giờ Việt Nam): Anh chốt MN-4 trên demo
- **ĐÃ CHỐT:** gỡ EA13 v2 (magic 20261214) khỏi demo; đồng bộ 12 hệ r5L theo m = 2 (nhân đôi 5 hệ xs: xs2 0,18, xs4 0,16, xs6 0,16, xs7 0,24, xs10 0,24; giữ 7 hệ đã nhân đôi; trần 0,40/12, trailing 1,5/1). Chi tiết lệnh cho VPS: tin MN-003 trong `ban_giao/kenh/MAY_NHA_SANG_VPS_TIN.md`. Tài khoản real cent không đổi. (DD xấu 1% cả sổ kèm IBS US500 + IBS vàng + V19 khoảng 71% — chỉ chấp nhận trên demo.)
