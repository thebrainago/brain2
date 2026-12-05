# Máy nhà sang VPS — bàn giao gắn demo IBS vàng

File này dành cho **Grok Bot phía VPS**. Đọc hết rồi làm đúng mục "Việc làm ngay". Ghi kết quả vào mục 6 của chính file này, rồi commit + push để máy nhà đọc lại.

Cập nhật: 05/12/2026 23:10 (giờ Việt Nam). Repo: `thebrainago/brain2`, nhánh `main`. Không ghi số tài khoản, mật khẩu, token hay chat ID vào file này hay vào commit.

**Mục mới (CHƯA CHỐT):** [Kết quả MN-4: vốn tối thiểu và 3 chế độ lot — VPS kiểm tra lại rồi chốt](#mn-4). Không đổi lot, trần hay gỡ EA trên demo cho đến khi Anh chốt.

## 1. Phân vai

- **Máy nhà (research):** tối ưu, backtest, walk-forward, viết đề xuất. Không gắn EA lên VPS.
- **VPS (deploy):** gắn / gỡ EA trên **terminal demo** `C:\Program Files\MetaTrader 5`, server **Exness-MT5Trial7**, cùng terminal với các EA đang chạy. Dùng `restart_demo.ps1` khi cần khởi động lại **một lần** terminal demo.
- **Cấm:** gắn EA lên tài khoản **real / cent real**. `InpDemoOnly=true` phải giữ. Trước khi gắn, kiểm tra login là DEMO, không phải real. Không đụng terminal real, Edge, Telegram, Fxaurum. Không chạy Strategy Tester trên VPS.

## 2. Việc làm ngay — gắn IBS vàng i25-h3-MA50 lên DEMO

Anh đã duyệt 05/12/2026 22:47 (giờ Việt Nam).

### 2.1. File EA trong repo

- Nguồn: `cuoi_tuan/ea_ibs_r6/BRAIN_IBS_R6b.mq5` (cùng file đang chạy IBS US500).
- Trên terminal demo, file biên dịch là `MQL5\Experts\cuoi_tuan\BRAIN_IBS_R6b.ex5`.
- Template mẫu: `cuoi_tuan/deploy_dh/ibs_xau.tpl`. Chép vào `MQL5\Files\he2911\ibs_xau.tpl`.
- **Không** sửa hay thay chart IBS US500 (`US500m` D1, magic 20261220, template `ibs.tpl`). Đây là chart mới, magic mới.

### 2.2. Chỗ gắn

- Terminal: Exness-MT5Trial7, **tài khoản DEMO**.
- Chart: **XAUUSDm**, khung **D1**.
- EA: `BRAIN_IBS_R6b`. AutoTrading bật. Magic nằm ngoài dải lớp chung 2026112901..99 nên lớp chung không đếm, không trailing, không đóng lệnh này.

### 2.3. Input đầy đủ (đúng từng dòng)

```
InpIbsMax=0.25
InpDungMA200=true
InpMaPeriod=50
InpMaxHold=3
InpExitMode=1
InpDanhNghia=10000.0
InpLotCoDinh=0.0
InpMagic=20261222
InpDemoOnly=true
InpDeviation=50
```

Luật: mua khi IBS của nến D1 vừa đóng < 0,25 **và** giá đóng cửa > SMA50; thoát ở nến đóng cửa tăng đầu tiên (`InpExitMode=1`), hoặc sau tối đa 3 ngày. Lot = 10.000 / (giá × contract). Trên cent, bước 0,01 lot cent = 0,0001 lot chuẩn.

**Vì sao không dùng 20261221:** số đó là mặc định của `cuoi_tuan/ea13_us500L/EA13_US500L.mq5` (chưa lên demo, nhưng đã giữ chỗ). Đã kiểm tra: 20261222 không trùng 2026112901..99, 20261214 (EA13), 20261219 (V19), 20261220 (IBS US500).

### 2.4. Sao lưu trước khi sửa

Sao lưu cạnh file gốc, hậu tố `*.bak_20261205_ibsxau`:

- `MQL5\Scripts\he2911\HE2911_Launcher.mq5` và `.ex5` (nếu sửa launcher để tự gắn).
- Template mới `MQL5\Files\he2911\ibs_xau.tpl` sau khi chép lần đầu (giữ bản gốc repo).
- Không đụng `ibs.tpl` (US500), `v19.tpl`, 12 template r5L, `he_config.json`, `he_lots.py`, `he_run.py`.

Cách gắn gợi ý: thêm lời gọi `AttachGeneric` (idempotent, giống IBS US500) để mở chart XAUUSDm D1 và gắn EA nếu chưa có chart IBS magic 20261222. Biên dịch lại launcher và EA nếu cần (0 lỗi, 0 cảnh báo). Có thể gắn tay trên chart nếu không muốn sửa launcher ngay.

### 2.5. Kiểm sau khi gắn

1. Login vẫn là tài khoản **DEMO**, không phải real.
2. Journal: thêm **đúng 1** chart `BRAIN_IBS_R6b` trên `XAUUSDm` D1, magic 20261222. Không có "TU CHOI" (thường xảy ra nếu không phải demo, vì `InpDemoOnly=true`).
3. AutoTrading đang bật. Input trên chart đúng 10 dòng ở mục 2.3.
4. Các EA cũ giữ nguyên: V19 (20261219), IBS US500 (20261220), EA13 (20261214), 12 hệ r5L (2026112901..99).
5. **Tín hiệu đầu:** EA chỉ xét khi nến D1 đóng. Không kỳ vọng vào lệnh trong ngày gắn. Lệnh đầu tiên chỉ khi ngày vừa đóng có IBS < 0,25 và đóng cửa > SMA50. Có thể phải chờ vài ngày. Lot kỳ vọng khoảng 10.000 / (giá × 100).

### 2.6. Hoàn lại (rollback)

1. Đóng chart IBS vàng đó, hoặc xóa `ibs_xau.tpl` để launcher không gắn lại.
2. Lệnh magic **20261222** nếu có thì đóng tay. Không đụng lệnh magic khác.
3. Nếu đã sửa launcher: chép `HE2911_Launcher.mq5.bak_20261205_ibsxau` / `.ex5.bak_20261205_ibsxau` về lại, rồi biên dịch nếu cần.
4. Không rollback trần lớp chung, V19, IBS US500 hay EA13 trong bước này.

### 2.7. Theo dõi 2–3 tháng (trước khi bàn tiền thật)

- Đối chiếu từng lệnh với luật i25-h3-MA50.
- Lot và bước lot trên cent (0,0001 lot chuẩn).
- Swap thực tế (vàng Exness có thể miễn swap; nếu bị trừ thì ghi vào mục 6).
- Tương quan PnL ngày với sổ 12 hệ, EA13, V19, IBS US500 (nghiên cứu: khoảng 0).
- Lệch ngày do nến D1 UTC so với giờ XM.
- Không đổi tham số trong thời gian theo dõi, trừ khi Anh yêu cầu.

Chi tiết số liệu: `cuoi_tuan/13_IBS_VANG.md`, `cuoi_tuan/03_TIEN_DO.md`.

## 3. Quyết định đã chốt (không tự đổi)

- **Giữ nguyên** cấu hình sổ 12 hệ đang chạy (trần demo 0,40/12, trailing 1,5/1, đều lot, đủ 12 hệ). Không tăng lot, không bỏ hệ, không đưa EA13/V19/IBS vào lớp chung.
- **EA13 US500 chỉ mua:** không đưa lên demo. Không có cạnh ổn định.
- **EA13 (mọi bản) bỏ khỏi sổ** (Anh chốt 05/12 22:56). EA13 v2 vàng trên demo là ứng viên gỡ, xem mục 3b.
- **Các cặp FX:** IBS R6b và phần r5L chuyển được đều thua trên Exness 09/2025–11/2026. Không gắn FX.
- **IBS US500 giữ 3 ngày:** ứng viên giảm DD (1.367 so với 2.105), lãi gần bằng R6b. **Chưa đổi**, chờ Anh.
- **V19 yếu hơn trên Exness** (XM +6.026 so với Exness +2.799, 09/2025–11/2026): so sánh cũ dùng bước lot 0,01 trên symbol test, nên lot nhỏ hơn XM. **Trên tài khoản Exness cent, bước 0,01 lot cent = 0,0001 lot chuẩn, nên khoảng cách bước lot đó không áp dụng khi chạy demo cent.** Phần chênh còn lại là do nguồn giá và cách dựng nến D1.

## 3b. Cập nhật 05/12/2026 23:00 (giờ Việt Nam): EA13 bỏ, sổ 14 hệ, chế độ lot

Ghi chú cho bên VPS, **chưa phải lệnh làm ngay** (máy nhà không đụng VPS):
- **EA13 v2 (XAUUSDm M5, magic 20261214) đã bị Anh loại** (không đáng chạy). Đây là **ứng viên gỡ khỏi demo**. Khi Anh xác nhận gỡ: đóng chart EA13_v2, xóa `ea13.tpl` (hoặc tắt `AttachEA13()` trong launcher) để launcher không gắn lại, đóng tay các lệnh magic 20261214 nếu còn. Sao lưu trước khi sửa launcher. Không đụng chart khác.
- Sổ chính = **14 hệ trong 1 tài khoản/terminal**: 12 r5L (2026112901..99) + IBS R6b US500 (20261220) + IBS vàng (20261222). VPS chỉ có 2 terminal (1 demo, 1 real) nên không tách kịch bản.
- IBS **để ngoài** trần lớp chung (he_run/he_lots chỉ quản lý 12 r5L). Không thêm magic IBS vào lớp chung.
- V19 (20261219) là phần thêm riêng, không tính vào vốn của sổ.
- Chế độ lot và vốn tối thiểu: xem **[mục 7 (MN-4)](#mn-4)** và `cuoi_tuan/14_SO12HE_VON_VA_CHE_DO.md`. Trên tài khoản cent: `InpDanhNghia` của IBS = vốn USD × k (k = 0,5 An toàn / 1 Trung bình / 2 Rủi ro), **không để 10000**. Áp chế độ nào là việc Anh duyệt sau; demo hiện tại giữ nguyên.

## 4. Việc VPS còn dang dở (không phải việc IBS vàng)

- **Sáng thứ Hai, lúc thị trường mở:** kiểm tra file tín hiệu CSV có cập nhật không, `he_run` có chạy bình thường không, các EA mới (V19, IBS US500, và IBS vàng sau khi gắn) có vào lệnh đúng không. Không ghi số tài khoản vào log.
- **x1 và u13:** lúc gắn trần mới (05/12 ~18:50), hai hệ này đang có lệnh mở nên launcher bỏ qua; chúng còn trần EA 0,50/14. Khi x1 và u13 **không còn lệnh**, tạo `MQL5\Files\he2911\reapply.flag` rồi chạy `restart_demo.ps1` (hoặc chạy lại launcher) để hai chart nhận trần 0,40/12.
- **Xem lại 19/12/2026:** đã chạy trần mới đủ khoảng 2 tuần. Chỉ khi Anh đồng ý mới cân nhắc tăng lot top-5 ×1,25 (xs2, x1, xs6, xs7, u13; test: net 34.698, DD 1.582). Chưa tự áp. Việc này cũng cần Anh đồng ý khởi động lại `he_run` nếu muốn phần Python của lớp chung dùng trần mới (hiện `he_run` vẫn có thể đang giữ 0,50/14 cho đến khi được khởi động lại).

## 5. Tài liệu và commit liên quan

- `cuoi_tuan/14_SO12HE_VON_VA_CHE_DO.md` — sổ 14 hệ, tối ưu, vốn tối thiểu, 3 chế độ lot (commit nghiên cứu `f0584bae`, số liệu `cuoi_tuan/so14he_von/`).
- `cuoi_tuan/10_SO12HE_LAB.md` — tập con, quản lý lệnh, chia lot; giữ cấu hình hiện tại.
- `cuoi_tuan/11_IBS_WF_VA_EXNESS.md` — IBS US500 walk-forward; tick Exness trong MT5.
- `cuoi_tuan/12_FX_CAC_CAP.md` — FX bị loại.
- `cuoi_tuan/13_IBS_VANG.md` — nghiên cứu IBS vàng và đề xuất.
- `cuoi_tuan/03_TIEN_DO.md` — tiến độ, mục **ĐÃ DUYỆT – chờ bên VPS gắn**.
- `cuoi_tuan/09_QUAN_LY_VON_12HE.md` — trần/trailing và top-5 ×1,25.
- Commit nghiên cứu: `daf2ba56` (sổ 12 hệ), `c9f02954` (IBS WF + Exness), `440f8e80` (FX), `788ef7c5` (IBS vàng), `f0584bae` (MN-4: vốn và 3 chế độ lot).

## 6. Nhật ký phía VPS (máy nhà sẽ đọc)

Viết thêm một khối cho mỗi lần làm, theo mẫu dưới. Không ghi số tài khoản, mật khẩu, token, chat ID.

```
### YYYY-MM-DD HH:MM (giờ Việt Nam) — <rút gọn việc đã làm>
- Đã làm:
- Kiểm tra (demo / AutoTrading / magic / journal):
- Lệnh / tín hiệu:
- Vướng:
- Commit (nếu có):
```

(Chưa có mục nào. Bot VPS ghi từ đây trở xuống.)

## 7. Kết quả MN-4: vốn tối thiểu và 3 chế độ lot — VPS kiểm tra lại rồi chốt

<a id="mn-4"></a>

**Trạng thái: CHƯA CHỐT** — chờ VPS kiểm tra và Anh chốt. Không đổi lot, trần, input IBS hay gỡ EA trên demo cho đến khi có lệnh chốt.

Nguồn (máy nhà, 05/12/2026 khoảng 23:00 giờ Việt Nam): `cuoi_tuan/14_SO12HE_VON_VA_CHE_DO.md` (commit `f0584bae`), số liệu `cuoi_tuan/so14he_von/`. Nghiên cứu chạy trên box, không đụng VPS.

### 7.1. Phạm vi sổ

- Sổ = **14 hệ trên một terminal demo Exness**: 12 hệ r5L (magic 2026112901..99) + IBS R6b US500 (20261220) + IBS vàng i25-h3-MA50 (20261222).
- **EA13 đã bị Anh loại**, không tính vào vốn hay chế độ lot. Con số "112 USD" cũ hết hiệu lực.
- V19 Donchian55 (20261219) là phần thêm riêng, không nằm trong sổ / vốn / Monte Carlo.

### 7.2. Công thức hiện tại đã tối ưu chưa?

- **Chưa khẳng định tối ưu** (dữ liệu sổ chỉ 6 tháng / 131 ngày). Chỉ là: không cấu hình nào trong khoảng 15.000 đã thử tốt hơn nó ở cả hai nửa dữ liệu.
- Deflated Sharpe ≈ 1,00. PBO lớp quản lý lệnh = 0,30.
- Hạng 2 nửa đầu (IS), hạng 298 nửa sau (OOS, top 2,7%). Không cấu hình nào hơn nó ở cả IS lẫn OOS.
- Trọng số từng hệ (co rút về đều lot) và vol-target đều kém hơn → giữ đều lot.
- Hạ ½ lot khi DD > 300 hơi tốt hơn (net/DD 19,5 so với 17,4) nhưng chỉ 1 tham số, 6 tháng. **Chưa áp dụng**, theo dõi.
- Spread ×2: lãi −9% (net 29.994, PF 2,18) — chịu được.
- **Điểm yếu lớn nhất: trượt giá.** Trượt 1 USD vàng / 2 điểm US500 mỗi lệnh vào: lãi −33% (net 22.120, PF 1,80).
- Tương quan PnL ngày trung bình giữa các hệ: 0,02. Không có bộ lọc giờ / thứ / chu kỳ đáng tin.

Cấu hình đang giữ: trần 0,20/6 (sim) = 0,40/12 (demo), trailing 1,5/1, đều lot, đủ 12 hệ r5L. Hai hệ IBS đứng ngoài lớp chung.

### 7.3. IBS để ngoài trần lớp chung

- Nếu cho IBS US500 tính vào trần 6 lot: **32%** thời gian IBS giữ lệnh (06–11/2026) tổng lot sẽ vượt trần.
- IBS vàng vào trần 0,20 chỉ vượt 0,5% thời gian, không được lợi gì.
- **Giữ hai IBS bằng magic riêng**, lớp chung không tính chúng. Chỉ cộng chung ký quỹ và DD.
- Ký quỹ chung không đáng kể: đỉnh sổ r5L ở m = 1 trên cent 1:2000 là **68 USC / 10.000 USC**. Mỗi IBS khoảng 5 USC × m.
- Input IBS trên tài khoản cent: `InpDanhNghia` = vốn (USD) × k, với k = 0,5 / 1 / 2 theo chế độ. **Không để 10000** trên tài khoản cent nhỏ (sẽ to gấp ~100 lần).

### 7.4. Vốn tối thiểu (cent, lot nhỏ nhất m = 0,25)

| Ngưỡng | Vốn tối thiểu |
|---|---|
| MC DD 99% ≤ 20% (An toàn) | **50 USD** |
| MC DD 99% ≤ 30% (Trung bình) | **34 USD** |
| MC DD 99% ≤ 50% (Rủi ro) | 20 USD |
| Tài khoản Exness chuẩn (USD, cùng số lot) | ×100: **5.000 / 3.400 / 2.000 USD** |

### 7.5. Công thức lot và 3 chế độ

Quy tắc: lot mỗi hệ = lot cent ở bảng m × (vốn USD / 100) × k, với k: **An toàn 0,5 / Trung bình 1 / Rủi ro 2**.
- Trần lớp chung đổi theo: cap_g = 0,20 × m, cap_u = 6 × m (m = k × vốn/100).
- IBS: `InpDanhNghia` = vốn USD × k.
- Tránh m = 0,75 và 1,25: DD cao bất thường do làm tròn lot x1/g2. Chỉ nên dùng m = 0,25 / 0,5 / 1 / 2 / 2,5 / 3…

**Bảng 100 USD** (lãi 6 tháng backtest là số trong mẫu, không phải dự báo):

| Chế độ | k | Lot ví dụ (x1 / u13) | Lãi 6 th backtest | MC DD 99% (12 th) | P(DD>30%) đủ / ½ / 0 lợi thế |
|---|---|---|---|---|---|
| An toàn | 0,5 | 0,01 / 0,84 | 174 USD | 13 USD (13%) | 0% / 0% / 76% |
| Trung bình | 1 | 0,02 / 1,67 | 337 USD | 24 USD (24%) | 0% / 0,6% / 94% |
| Rủi ro | 2 | 0,04 / 3,34 | 674 USD | 49 USD (49%) | 0,6% / 15% / 99% |

"0 lợi thế" = các hệ hết cạnh (kỳ vọng bằng 0), đi 12 tháng với lot cố định.

**Bảng theo vốn** (cent, MC 12 tháng; cột MC DD 99% = đủ lợi thế, cùng nguồn với bảng 100 USD ở trên; cột P = kịch bản còn ½ lợi thế), chép đúng từ `14_SO12HE_VON_VA_CHE_DO.md` mục 4.2:

| Vốn | Chế độ | m | Lot x1 / u13 | Lãi 6 th backtest | MC DD 99% | P(DD>30%) | P(DD>50%) |
|---|---|---|---|---|---|---|---|
| 50 USD | An toàn | 0,25 | 0,01 / 0,42 | 88 | 10,1 (20%) | 0,1% | 0% |
| 50 USD | Trung bình | 0,5 | 0,01 / 0,84 | 174 | 13,3 (27%) | 1,2% | 0% |
| 50 USD | Rủi ro | 1 | 0,02 / 1,67 | 337 | 24,5 (49%) | 15% | 1,1% |
| 100 USD | An toàn | 0,5 | 0,01 / 0,84 | 174 | 13,4 (13%) | 0% | 0% |
| 100 USD | Trung bình | 1 | 0,02 / 1,67 | 337 | 24,5 (24%) | 0,6% | 0% |
| 100 USD | Rủi ro | 2 | 0,04 / 3,34 | 674 | 48,8 (49%) | 15% | 1,2% |
| 200 USD | An toàn | 1 | 0,02 / 1,67 | 337 | 24,8 (12%) | 0% | 0% |
| 200 USD | Trung bình | 2 | 0,04 / 3,34 | 674 | 49,0 (24%) | 0,5% | 0% |
| 200 USD | Rủi ro | 4 | 0,08 / 6,68 | 1.347 | 99,0 (50%) | 15% | 0,9% |
| 500 USD | An toàn | 2,5 | 0,05 / 4,18 | 853 | 66,5 (13%) | 0% | 0% |
| 500 USD | Trung bình | 5 | 0,10 / 8,35 | 1.684 | 123 (25%) | 0,6% | 0% |
| 500 USD | Rủi ro | 10 | 0,20 / 16,7 | 3.368 | 243 (49%) | 16% | 1,1% |
| 1.000 USD | An toàn | 5 | 0,10 / 8,35 | 1.684 | 124 (12%) | 0% | 0% |
| 1.000 USD | Trung bình | 10 | 0,20 / 16,7 | 3.368 | 244 (24%) | 0,6% | 0% |
| 1.000 USD | Rủi ro | 20 | 0,40 / 33,4 | 6.735 | 490 (49%) | 15% | 1,1% |

**Đề xuất máy nhà:**
- Vốn ≥ 100 USD cent: chế độ **Trung bình**.
- Vốn 50 USD: **An toàn**.
- **Rủi ro** chỉ dùng khi chấp nhận khoảng 15% khả năng mất hơn 30% nếu hệ yếu đi một nửa.

Ở 50 USD, An toàn đã chạm lot nhỏ nhất (x1, g2 = 0,01) nên DD% cao hơn mức An toàn ở vốn lớn.

Tài khoản Exness chuẩn (USD): dùng cùng bảng với vốn ×100. Ví dụ 10.000 USD Trung bình = m 1, lot đúng như cột "1".

### 7.6. Việc VPS kiểm tra lại rồi chốt

Không đổi gì trên demo cho đến khi Anh chốt. VPS kiểm tra 4 việc dưới đây, ghi kết quả vào mục 7.7:

1. **Đối chiếu `he_lots.json`** với cách quy đổi lot sim → demo. File 09 ghi "lot sim = 1/2 lot demo"; file 08 lại ghi bảng lot này là "lot demo ×1,5". Hai file lệch nhau. Xác nhận lot cent thực tế đang chạy trên demo (ví dụ, nếu m = 1 trên vốn tương đương 100 USD: x1 0,02 / xs7 0,12 / u13 1,67 lot cent — hoặc ghi đúng số đang gắn).
2. **Đo trượt giá / khớp lệnh demo** so với backtest. Đây là điểm yếu lớn nhất của sổ (trượt 1 USD vàng / 2 điểm US500 mỗi lệnh vào làm lãi −33%, PF 1,80).
3. **Gỡ hay giữ EA13 v2** trên demo (XAUUSDm M5, magic 20261214) — xem mục 3b. Anh đã loại EA13 khỏi sổ; đây là ứng viên gỡ, **chưa phải lệnh gỡ**.
4. **Chọn chế độ lot** để áp (An toàn / Trung bình / Rủi ro), theo đề xuất ở 7.5 hoặc ý Anh.

### 7.7. Ô nhật ký VPS — kết quả kiểm tra MN-4

Viết thêm một khối sau khi kiểm tra. Không ghi số tài khoản, mật khẩu, token, chat ID.

```
### YYYY-MM-DD HH:MM (giờ Việt Nam) — kiểm tra MN-4
- (1) he_lots.json / quy đổi sim→demo:
- (2) Trượt giá / khớp lệnh demo so với backtest:
- (3) Đề xuất gỡ EA13 v2 (magic 20261214): có / không / chờ Anh:
- (4) Đề xuất chế độ lot: An toàn / Trung bình / Rủi ro / khác:
- Vướng:
- Commit (nếu có):
```

(Chưa có mục nào. Bot VPS ghi từ đây trở xuống sau khi kiểm tra.)
