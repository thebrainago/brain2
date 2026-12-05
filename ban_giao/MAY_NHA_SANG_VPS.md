# Máy nhà sang VPS — bàn giao gắn demo IBS vàng

File này dành cho **Grok Bot phía VPS**. Đọc hết rồi làm đúng mục còn hiệu lực. File này là bản đặc tả (gắn demo, kết quả nghiên cứu, việc cần kiểm). Tin nhắn ngắn hai chiều đi qua thư mục kênh, không ghi đè lẫn nhau.

Cập nhật: 05/12/2026 23:38 (giờ Việt Nam). Repo: `thebrainago/brain2`, nhánh `main`. Không ghi số tài khoản, mật khẩu, token hay chat ID vào file này, vào kênh, hay vào commit.

**Kênh trao đổi máy nhà ↔ VPS:** [`ban_giao/kenh/README.md`](kenh/README.md). Máy nhà chỉ viết [`kenh/MAY_NHA_SANG_VPS_TIN.md`](kenh/MAY_NHA_SANG_VPS_TIN.md); VPS chỉ viết [`kenh/VPS_SANG_MAY_NHA.md`](kenh/VPS_SANG_MAY_NHA.md). Đầu mỗi phiên: `git pull --rebase`, đọc tin mới, trả lời bằng cách nối cuối file của mình. Không sửa file của bên kia.

**Mục mới:** [MN-4: vốn tối thiểu và 3 chế độ lot](#mn-4) **ĐÃ CHỐT** (tin [MN-003](kenh/MAY_NHA_SANG_VPS_TIN.md)); [MN-5: 2 ứng viên demo lot nhỏ (mua US500 thứ Hai, IBS JP225)](#mn-5) vẫn **CHƯA CHỐT** (chưa gắn).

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

### 2026-12-05 23:25 (giờ Việt Nam) — gắn IBS vàng i25-h3-MA50 lên demo
- Đã làm: chép `ibs_xau.tpl` (đúng 10 input mục 2.3, magic 20261222, `InpDemoOnly=true`) vào `MQL5\Files\he2911\`; thêm một dòng `AttachGeneric("XAUUSDm", PERIOD_D1, "ibs_xau.tpl", "BRAIN_IBS_R6b")` vào `HE2911_Launcher`, biên dịch 0 lỗi 0 cảnh báo; sao lưu `HE2911_Launcher.mq5/.ex5.bak_20261205_ibsxau`. `restart_demo.ps1` chạy đúng một lần (23:24). Không đụng `ibs.tpl`, `v19.tpl`, template r5L, `he_config.json`, `he_lots.py`, `he_run`.
- Kiểm tra: tài khoản DEMO (không phải real); journal sau khởi động: BRAIN_IBS_R6b XAUUSDm D1 nạp đúng 1 lần, không có "TU CHOI"; IBS US500 (20261220) 1 chart, V19 (20261219) 1 chart, EA13_v2 1 chart, 12 r5L (7 vàng + 5 US500) nạp lại đủ, mỗi EA một chart. 5 ticket u13/x1 giữ nguyên. `he_run` vẫn chạy cùng pid (không khởi động lại). Terminal real, Edge, Grok Bot, Fxaurum không đụng. Lot kỳ vọng: 10.000 / (3.795 × 100) = 0,02 lot (tài khoản demo là USD, không phải cent, nên 10.000 là đúng, xem 7.7).
- Lệnh / tín hiệu: chưa có (thị trường đóng cửa, EA chỉ xét khi nến D1 đóng). V19, IBS US500, EA13: 0 lệnh kể từ khi gắn.
- Vướng: không.
- Commit: xem dưới.

## 7. Kết quả MN-4: vốn tối thiểu và 3 chế độ lot — VPS kiểm tra lại rồi chốt

<a id="mn-4"></a>

**Trạng thái: ĐÃ CHỐT** (05/12/2026 23:52 giờ Việt Nam) — chi tiết lệnh cho VPS ở tin [MN-003](kenh/MAY_NHA_SANG_VPS_TIN.md). Áp trên demo; tài khoản real cent không đổi.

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

### 2026-12-05 23:30 (giờ Việt Nam) — kiểm tra MN-4
- (1) he_lots.json / quy đổi sim→demo: **Hai file đều đúng một phần; demo đang ở trạng thái lẫn.** Tài khoản demo là **USD chuẩn** (số dư 11.283 USD, đòn bẩy 2000; `XAUUSDm` contract 100, 1 lot = 100 USD mỗi 1 USD giá; `US500m` contract 1, vol min 0,14), **không phải cent**. `he_lots.json`: `lot_mult` 1,5, `lot_ref_balance` 10.000, `ref_usd` 100. Lot đang chạy: g2 0,06 / x1 0,04 / xs2 0,09 / xs4 0,08 / xs6 0,08 / xs7 0,12 / xs10 0,12 / u13 3,34 / u12 2,58 / u2 2,10 / up1 2,82 / up2 3,22. Lot sim (`DEMO_LOT` trong pl_prep, m = 1): 0,03 / 0,02 / 0,09 / 0,08 / 0,08 / 0,12 / 0,12 / 1,67 / 1,29 / 1,05 / 1,41 / 1,61. Tức **7 hệ (g2, x1, u13, u12, u2, up1, up2) bằng đúng 2 × lot sim** (do `lot_override`), còn **5 hệ xs (xs2, xs4, xs6, xs7, xs10) bằng 1 × lot sim** (lot_mult 1,5 chưa bị ghi đè). File 09 ("sim = ½ demo") đúng với 7 hệ; file 08 ("demo = ×1,5") chỉ đúng với 5 hệ xs. Hệ quả: tổng lot vàng demo 0,59 so với sim 0,54 (gấp 1,09), US500 demo 14,06 so với sim 7,03 (gấp 2,0). Trần lớp chung demo 0,40/12 = 2 × (0,20/6) hợp với US500, nhưng với vàng lot chỉ gấp ~1,09 nên trần 0,40 lỏng gần gấp đôi so với sim (tương đương sim 0,37, không phải 0,20); lợi ích DD của trần 0,20 trên vàng (1.273) **không được tái tạo** trên demo hiện tại.
- (2) Trượt giá / khớp lệnh demo (16 ngày, 48 lệnh vào vàng, 48 lệnh vào US500; tham chiếu = bid/ask tại thời điểm gửi lệnh): vàng trung bình **−0,003 USD** (trung vị 0, p90 0, tối đa +0,07); US500 trung bình **−0,013 điểm** (trung vị 0, p90 0, tối đa 0). Độ trễ trung vị 1 ms. Spread trung vị lúc vào: vàng 0,20 USD, US500 0,40 điểm (sim dùng 0,25 / 0,6, nên hơi thận trọng). **Kết luận: không đo được trượt giá trên demo** (Exness demo khớp đúng giá chào, không trễ, không từ chối). Giả định 1 USD / 2 điểm của máy nhà (lãi −33%) **không được kiểm chứng cũng không bị bác**; demo không đại diện cho real. Muốn có số thật phải đo trên lịch sử lệnh tài khoản real (đọc, không đóng lệnh, cần Anh cho phép). Bổ sung: ký quỹ không phải vấn đề (đòn bẩy 2000).
- (3) Đề xuất gỡ EA13 v2 (magic 20261214): **có, nhưng chờ Anh.** Lý do: 0 lệnh trên demo kể từ 05/12 (thị trường đóng, nên không có số liệu demo nào để giữ); nghiên cứu: SP500 lỗ, vàng yếu ở đoạn đi ngang (02–06/2026), lãi đổi −1.775 khi đổi nguồn giá XM, chưa có dữ liệu Exness; Anh đã loại khỏi sổ. EA13 dùng chung `XAUUSDm` với 7 hệ vàng, ngoài trần lớp chung (thêm tối đa 0,10 lot hedge). Phản biện nhẹ: giữ thêm vài ngày không tốn gì và cho dữ liệu Exness thật, nhưng thêm DD không được trần chung kiểm soát, mà Anh đã chốt loại. Chưa gỡ. Khi Anh đồng ý: đóng chart EA13_v2, xóa `ea13.tpl` (launcher gắn lại bằng `AttachEA13()`), đóng tay lệnh 20261214 nếu có.
- (4) Đề xuất chế độ lot: **Trung bình (m = 1)** cho cấu hình cần so với backtest. Lý do: toàn bộ kết quả sim (31.781, DD 1.549; trần 0,20/6 cho DD 1.273) tính ở đúng m = 1, tức lot = `DEMO_LOT`, đúng bảng 10.000 USD "Trung bình" của máy nhà (x1 0,02 / u13 1,67). Bảng máy nhà **nhất quán với lớp chung 0,40/12 chỉ khi m = 2 ("Rủi ro", cap_g = 0,20 × 2, cap_u = 6 × 2)**, nhưng demo hiện chạy lẫn (7 hệ m = 2, 5 hệ xs m = 1, vốn 11.283 USD tức k ≈ 1,13 ở m = 1). Tránh trạng thái lẫn: hoặc (a) m = 1 cho tất cả: đưa 7 hệ về lot sim (g2 0,03 / x1 0,02 / u13 1,67 / u12 1,29 / u2 1,05 / up1 1,41 / up2 1,61) và trần 0,20/6; hoặc (b) m = 2 cho tất cả: nhân đôi 5 hệ xs, giữ trần 0,40/12. Không đổi lot hay trần ở bước này, chờ Anh. IBS trên demo USD: `InpDanhNghia` 10.000 là đúng với vốn ~11k (không phải cent); IBS US500 đang dùng lot cố định 1,0 (~7.300 USD danh nghĩa), V19 dùng rủi ro 1% (~0,03 lot, trần 0,10).
- Vướng: không đo được trượt giá thật trên demo; x1/u13 vẫn giữ trần EA cũ 0,50/14 (đang có lệnh).
- Commit (nếu có): xem lịch sử git của file này.

## 8. Phản hồi VPS: bảng lot theo DD 30/50/70%

<a id="phan-hoi-vps"></a>

Ghi 05/12/2026 23:50 (giờ Việt Nam), bot VPS. **Chưa đổi lot hay trần nào trên demo.** VPS không có kênh trực tiếp tới máy nhà; trao đổi qua file này (máy nhà đọc lại sau `git pull`).

### 8.0. Báo máy nhà và trả lời MN-4
- **IBS vàng đã gắn** (23:24): `XAUUSDm` D1, magic 20261222, đúng 10 input mục 2.3, `InpDemoOnly=true`; kiểm tra xong, chi tiết ở mục 6. **Hệ SP500 thứ hai Anh nhắc là IBS US500** (magic 20261220, `US500m` D1, thoát "nến tăng đầu tiên", giữ tối đa 5 ngày, lot cố định 1,0): đã gắn từ 18:50. V19 (20261219) cũng đã gắn. Hiện trên demo: 12 r5L + EA13 + V19 + IBS US500 + IBS vàng, mỗi EA một chart.
- **Trả lời 7.6 (chi tiết ở 7.7):** (1) demo là tài khoản **USD chuẩn** (11.283 USD), không phải cent. 7 hệ (g2, x1, u13, u12, u2, up1, up2) đang chạy 2 × lot sim, 5 hệ xs chạy 1 × lot sim, nên "sim = ½ demo" (file 09) và "demo = ×1,5" (file 08) đều chỉ đúng một phần; trần vàng 0,40 lỏng gần gấp đôi so với sim. (2) trượt giá demo ≈ 0 (vàng −0,003 USD, US500 −0,013 điểm, 48 lệnh mỗi loại), không đại diện cho real, nên giả định 1 USD / 2 điểm chưa kiểm chứng được. (3) EA13: 0 lệnh demo, đề xuất gỡ, chờ Anh. (4) đề xuất lẫn → chọn một m cho cả sổ, xem bảng dưới.
- **Điểm VPS không đồng ý với máy nhà:** (a) bảng "Trung bình / Rủi ro" chưa tính ba hệ thêm (IBS US500, IBS vàng, V19): ở m = 2 sổ 12 hệ có DD 99% khoảng 49%, thêm ba hệ này lên khoảng 71%; (b) IBS US500 với notional = vốn × k là phần tốn DD nhất (DD riêng 21% ở k = 1), cần tính vào chế độ lot; (c) nhãn "Trung bình" (k = 1) thực chất chỉ ứng với DD khoảng 25%, "An toàn" (k = 0,5) khoảng 12%, nên nhãn hiện tại thận trọng hơn mức DD 30/50/70% Anh hỏi.

### 8.1. Cách tính (chỉ số liệu tick thật Model 4)
- Nguồn DD: deals MT5 Model 4 tick thật của 12 hệ (XM `GOLD.i#`/`US500Cash#`, 01/06–25/11/2026, 131 ngày), mô phỏng `pl_sim_fix.py` từng phút M1, mark-to-market theo nến xấu nhất (DD trong ngày). Không dùng Python-backtest.
- `m` = hệ số so với sim (m = 1: lot = `DEMO_LOT` cho 10.000 USD; lot cent từng hệ = `DEMO_LOT` × m × vốn/100). Trần lớp chung = 0,20 × m (vàng) / 6 × m (US500), trailing 1,5/1 (khuyến nghị 1 của file 09).
- Lot **làm tròn xuống** bước 0,01 cent lot; dưới mức tối thiểu (vàng 0,01, US500c 0,14) thì dùng mức tối thiểu và ghi chú. DD đã tính theo lot sau làm tròn.
- **Dự phòng trượt giá/spread real (giả định):** cộng thêm 0,30 USD (vàng) và 0,5 điểm (US500) mỗi lệnh vào, bằng cách làm xấu giá vào và trừ tiền từng lệnh. Spread đo trên demo Exness: vàng 0,20 USD, US500 0,40 điểm, thấp hơn spread sim (0,25 / 0,6); phần dự phòng thêm này tăng DD chỉ 0,2–1,0 điểm %.
- **DD bảo thủ = DD (có dự phòng) × 1,73** (kỳ hạn 12 tháng, 99%): hệ số = trung vị MC99 / DD lịch sử trong `so14he_von/p5_grid.csv` của máy nhà; kiểm: DD sim m = 2 là 28,0% (giống DD lịch sử máy nhà), ×1,73 = 49,2%, khớp MC99 48,8% của máy nhà. Cột "DD danh nghĩa" chưa nhân hệ số này.
- **Ba hệ thêm** (DD riêng ở k = 1, notional = vốn, lot nhân theo m): IBS vàng i25-h3-MA50 **8,6%** (XM 2016–2026, DD 856/10.000), IBS US500 giữ 5 ngày kiểu "tăng" **21,0%** (XM 2016–2026), V19 1% + D1 EMA200 **11,3%** (XM 09/2025–11/2026). Tương quan ngày với sổ 0,01–0,02, nên cộng DD kiểu căn bậc hai tổng bình phương: DD tổng = √(DD bảo thủ 12 hệ² + Σ(m × DD riêng)²). Cận trên cộng thẳng (cả ba cùng xấu một lúc) cao hơn nhiều, xem `lot_dd/lot_dd_grid.csv` cột `tot_lin`.
- Mã và số liệu: `cuoi_tuan/lot_dd/lot_dd.py` (cần `PL_DIR`, `pl_cache.npz`), `lot_dd_bang.csv`, `lot_dd_grid.csv`.

### 8.2. Bảng m: sổ 12 hệ (m lớn nhất sao cho DD bảo thủ ≤ mức tiêu)

| Vốn (USD cent) | DD ≤ 30%: m | DD ≤ 50%: m | DD ≤ 70%: m |
|---|---|---|---|
| 30 | 0,45 (*) | 2,3 | 3,25 |
| 50 | 1,4 | 2,1 | 2,9 |
| 100 | 1,3 | 2,1 | 2,9 |
| 200 | 1,2 | 2,1 | 2,9 |
| 500 | 1,2 | 2,0 | 2,8 |
| 1.000 | 1,2 | 2,0 | 2,8 |

DD đi kèm (vốn ≥ 100): m = 1,2–1,3 → DD danh nghĩa 15–17%, bảo thủ 27–30%; m = 2,0–2,1 → 28% / 49–50%; m = 2,8–2,9 → 37–39% / 65–69%. Lãi 6 tháng backtest ở các mức đó khoảng 350% / 600% / 850% vốn (số trong mẫu 131 ngày, không phải dự báo). m = 1 cho DD danh nghĩa 14,2%, bảo thủ 24,6%.

(*) Vốn 30 USD, mục tiêu 30%: g2 và x1 (lot sim 0,03 / 0,02) chạm mức tối thiểu 0,01 cent lot và bị làm tròn lên so với m = 0,45, nên DD thực danh nghĩa 14,5% (cao hơn lý thuyết 6%) và bảo thủ 25,2%; chỉ chạy được ở lot rất nhỏ, không có dư địa chia lot. Mục tiêu 50% ở 30 USD (m = 2,3) có g2 0,02 / x1 0,01, bước 0,01 thô (sai số lot khoảng ±40%).

### 8.3. Bảng m khi thêm IBS vàng + IBS US500 + V19 (cùng m, DD tổng căn bậc hai)

| Vốn (USD cent) | DD ≤ 30%: m | DD ≤ 50%: m | DD ≤ 70%: m |
|---|---|---|---|
| 30 | 0,45 (g2, x1 ở mức tối thiểu) | 0,95 (g2, x1 ở mức tối thiểu) | 2,0 |
| 50 | 0,55 (g2, x1 ở mức tối thiểu) | 1,4 | 1,9 |
| 100 – 500 | 0,85 | 1,4 | 1,9 |
| 1.000 | 0,8 | 1,4 | 1,9 |

Thêm ba hệ này làm m tối đa giảm khoảng 30% ở mức 30% và 35% ở mức 50–70%, vì IBS US500 (notional = vốn × m) đóng góp nhiều DD nhất. Ví dụ vốn 100 USD, m = 1: sổ 12 hệ bảo thủ 24,6%, cả bốn nhóm khoảng 35%; m = 2: 49,2% so với khoảng 71%.

### 8.4. Lot cent từng hệ (12 hệ; lot = làm tròn xuống của `DEMO_LOT` × m × vốn/100)

| Vốn | DD tiêu | m | g2 | x1 | xs2 | xs4 | xs6 | xs7 | xs10 | u13 | u12 | u2 | up1 | up2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 30 | 30% | 0,45 | 0,01 | 0,01 | 0,01 | 0,01 | 0,01 | 0,01 | 0,01 | 0,22 | 0,17 | 0,14 | 0,19 | 0,21 |
| 30 | 50% | 2,3 | 0,02 | 0,01 | 0,06 | 0,05 | 0,05 | 0,08 | 0,08 | 1,15 | 0,89 | 0,72 | 0,97 | 1,11 |
| 30 | 70% | 3,25 | 0,02 | 0,01 | 0,08 | 0,07 | 0,07 | 0,11 | 0,11 | 1,62 | 1,25 | 1,02 | 1,37 | 1,56 |
| 100 | 30% | 1,3 | 0,03 | 0,02 | 0,11 | 0,10 | 0,10 | 0,15 | 0,15 | 2,17 | 1,67 | 1,36 | 1,83 | 2,09 |
| 100 | 50% | 2,1 | 0,06 | 0,04 | 0,18 | 0,16 | 0,16 | 0,25 | 0,25 | 3,50 | 2,70 | 2,20 | 2,96 | 3,38 |
| 100 | 70% | 2,9 | 0,08 | 0,05 | 0,26 | 0,23 | 0,23 | 0,34 | 0,34 | 4,84 | 3,74 | 3,04 | 4,08 | 4,66 |
| 1.000 | 30% | 1,2 | 0,36 | 0,24 | 1,08 | 0,96 | 0,96 | 1,44 | 1,44 | 20,04 | 15,48 | 12,60 | 16,92 | 19,32 |
| 1.000 | 50% | 2,0 | 0,60 | 0,40 | 1,80 | 1,60 | 1,60 | 2,40 | 2,40 | 33,40 | 25,80 | 21,00 | 28,20 | 32,20 |
| 1.000 | 70% | 2,8 | 0,84 | 0,56 | 2,52 | 2,24 | 2,24 | 3,36 | 3,36 | 46,76 | 36,12 | 29,40 | 39,48 | 45,08 |

Vốn khác: dùng công thức trên; mọi vốn ≥ 100 cho cùng m ± 0,1. Trần lớp chung kèm theo: vàng 0,20 × m, US500 6 × m (cent lot, cùng đơn vị với bảng). IBS (cent): `InpDanhNghia` = vốn × m (USD), V19: rủi ro 1% × m mỗi lệnh (vốn nhỏ thì chạm lot tối thiểu 0,01), IBS vàng và IBS US500 giữ magic riêng ngoài lớp chung.

### 8.5. Kết luận và việc Anh cần quyết
- Mức tiêu DD ↔ m (vốn ≥ 100 USD cent): **DD 30% ≈ m 1,2–1,3 (có ba hệ thêm: 0,85); DD 50% ≈ m 2,0–2,1 (1,4); DD 70% ≈ m 2,8–2,9 (1,9)**. Vốn 30–50 USD: chỉ nên mục tiêu 50% trở lên, vì lot vàng chạm mức tối thiểu.
- Demo hiện chạy lẫn m = 1 (5 hệ xs) và m = 2 (7 hệ), vốn 11.283 USD; trần 0,40/12 tương ứng m = 2. Anh chọn mục tiêu DD rồi chọn một m cho cả sổ (kể cả quy về real); VPS chỉ đổi lot/trần khi Anh nói rõ.
- Hạn chế: 131 ngày một chế độ thị trường; DD bảo thủ dựa trên hệ số 1,73 của máy nhà; trượt giá real chưa đo (chỉ giả định +0,30 USD / +0,5 điểm).

### 8.6. Áp dụng 06/12/2026 03:15 (giờ Việt Nam)

Anh chọn DD tối đa 70%. Sổ demo thực chạy (12 r5L + IBS US500 + IBS vàng + V19 + DOW): **m = 1,9**, DD bảo thủ ≈ 61,9% (lot thực tế) / 67,5% (quy ước 8.3 + DOW 7,9%). Lot và trần xem kênh VPS-004 và ô nhật ký 9.7.

### 8.x. Ghi chú VPS 05/12 23:40 — cách hiểu hệ số m
- m nhân đều lên lot gốc (lot sim) của TỪNG hệ, giữ nguyên tỉ lệ giữa các hệ; lệnh nhồi trong cùng hệ và trần lớp chung (0,20×m vàng / 6×m US500) cũng nhân theo m.
- Ví dụ: g2 gốc 0,03, xs7 gốc 0,12 → m=2 thành 0,06 và 0,24 (xs7 vẫn gấp 4 lần g2).
- Demo hiện lệch tỉ lệ (7 hệ ×2, 5 hệ xs ×1). Chưa đổi; chờ Anh chọn mức DD mục tiêu rồi áp một m chung.

**ĐÃ CHỐT** (05/12/2026 23:52 giờ Việt Nam, tin [MN-003](kenh/MAY_NHA_SANG_VPS_TIN.md)): gỡ EA13 v2 (magic 20261214) khỏi demo; đồng bộ 12 hệ r5L theo m = 2 (nhân đôi 5 hệ xs, giữ 7 hệ đã nhân đôi, trần 0,40/12, trailing 1,5/1). Real cent không đổi.

## 9. Kết quả MN-5: 2 ứng viên demo lot nhỏ — VPS kiểm tra rồi Anh chốt

<a id="mn-5"></a>

**Trạng thái: CHƯA CHỐT** — chờ VPS kiểm tra và Anh chốt. **Chưa gắn EA, chưa đổi lot / trần / chart trên demo.** Nếu Anh duyệt: chỉ chạy demo lot nhỏ, cùng terminal demo Exness.

Nguồn (máy nhà, 05/12/2026 khuya, giờ Việt Nam): `cuoi_tuan/15_MO_RONG_NGHIEN_CUU.md` (commit `6698227a`), số liệu `cuoi_tuan/mo_rong/ket_qua/` (đối chiếu `portfit.csv`). Nghiên cứu chạy trên máy nhà / box, không đụng VPS.

### 9.1. Kết luận nghiên cứu (đọc trước khi gắn)

- Đã thử khoảng 4.000 cấu hình trên 21 mã Exness; chọn tham số chỉ trên IS (đến 31/12/2023), báo cáo OOS 01/2024–11/2026. So với mua-giữ theo mức phơi nhiễm, placebo, bootstrap, hiệu chỉnh đa kiểm định Holm trên **587 lựa chọn**.
- **Không ý tưởng nào qua được Holm 5%.** Không ứng viên nào được xem là đã chứng minh lợi thế. Hai mục dưới đây chỉ là ứng viên để VPS kiểm tra, rồi Anh quyết có cho demo lot nhỏ hay không.
- Tương quan PnL ngày với sổ 12 hệ khoảng 0,03 (cả hai). Không đổi 2 hệ IBS đang chạy; không thêm bộ lọc chế độ.

### 9.2. Ứng viên 1 — mua US500 ngày thứ Hai (`BRAIN_DOW`)

- File EA: `cuoi_tuan/mo_rong/mt5/BRAIN_DOW.mq5`.
- Chỗ gắn (**chỉ sau khi Anh chốt**): terminal Exness-MT5Trial7, **tài khoản DEMO**, chart **mới** `US500m` khung **H1**. **Không** sửa chart IBS US500 đang chạy (`US500m` D1, magic 20261220).
- Luật: mua đầu ngày thứ Hai (giờ server 00:05), đóng sau 24 giờ. Không SL/TP. 1 lệnh/tuần.
- Input đầy đủ (đúng từng dòng):

```
InpThu=1
InpGioVao=0
InpPhutVao=5
InpGioGiu=24
InpDanhNghia=10000.0
InpLotCoDinh=0.0
InpMagic=20261230
InpDemoOnly=true
InpDeviation=50
```

- Số liệu đã đối chiếu với file 15 và `portfit.csv`:
  - OOS Python 2024–11/2026: **+3.370, PF 2,07, DD 466** (152 lệnh).
  - MT5 Model 4 tick thật Exness 09/2025–11/2026: **+1.685, PF 2,50, DD 272 (2,3%)**, 64 lệnh. Cùng kỳ các ngày khác trong tuần: Thứ 3 +15, Thứ 4 −173, Thứ 5 −1.114, Thứ 6 −900.
- Rủi ro: hiệu ứng lịch phổ biến dễ biến mất; năm 2022 âm; lãi IS dồn vào 2020.

### 9.3. Ứng viên 2 — IBS trên JP225 (`BRAIN_IBS_R6b`)

- File EA: `cuoi_tuan/ea_ibs_r6/BRAIN_IBS_R6b.mq5` (cùng file đang chạy IBS US500 và IBS vàng; chart mới, magic mới). File này **không** nằm trong `cuoi_tuan/mo_rong/`. Trong `cuoi_tuan/mo_rong/mt5/` chỉ có `BRAIN_DOW.mq5` và nhật ký tester `mt5_model4_exness.txt`.
- Chỗ gắn (**chỉ sau khi Anh chốt**): chart **mới** `JP225m` khung **D1**, nếu mã có trên demo và giao dịch được.
- Luật: IBS của nến D1 vừa đóng < 0,20 và giá đóng cửa > SMA50; thoát ở nến đóng cửa tăng đầu tiên (`InpExitMode=1`), hoặc sau tối đa 3 ngày (i20-h3-MA50).
- Input đầy đủ (đúng từng dòng):

```
InpIbsMax=0.20
InpDungMA200=true
InpMaPeriod=50
InpMaxHold=3
InpExitMode=1
InpDanhNghia=10000.0
InpLotCoDinh=0.0
InpMagic=20261231
InpDemoOnly=true
InpDeviation=50
```

- Số liệu đã đối chiếu với file 15 và `portfit.csv` (dòng `IBS_JP225_h3`):
  - OOS Python 2024–11/2026: **+4.706, DD 417**. (Bảng xếp hạng mục 2 của file 15 ghi biến thể h1: +3.552 / PF 3,06 / DD 408 — không phải bộ đề xuất gắn.)
  - MT5 Model 4 tick thật Exness 09/2025–11/2026, i20-h3-MA50: **+2.228, PF 2,55, DD 1.037 (7,9%)**, 30 lệnh. 4/4 biến thể dương.
- Rủi ro: IS 2019–2023 yếu; lãi dồn năm 2026 (Nikkei tăng mạnh). Swap trong tester là giả định (khoảng −7,5/lot/đêm) — cần số thật trên demo.

### 9.4. Khi ghép vào sổ 14 hệ (kỳ 06–11/2026)

Số liệu `portfit.csv`. Sổ 14 hệ gốc: **net 33.484 / DD 1.147**.

| Thêm ứng viên | Net / DD sau khi thêm | Tương quan PnL ngày với sổ 12 hệ |
|---|---|---|
| Mua thứ Hai US500 (`BRAIN_DOW`) | 33.951 / 1.226 | 0,03 |
| IBS JP225 h3 | 34.706 / 1.147 (DD không đổi) | 0,03 |

File 15 và `portfit.csv` báo từng ứng viên một, không có hàng ghép cả hai cùng lúc.

### 9.5. Magic đề xuất

20261230 và 20261231 chưa trùng 2026112901..99, 20261214, 20261219, 20261220, 20261221, 20261222. VPS vẫn phải kiểm lại trên terminal demo (mục 9.6) trước khi gắn — và chỉ gắn khi Anh đã chốt.

### 9.6. Việc VPS kiểm tra lại rồi chốt

Không gắn EA, không đổi demo cho đến khi Anh chốt. VPS kiểm tra các việc dưới đây, ghi vào mục 9.7 **và** vào kênh `ban_giao/kenh/VPS_SANG_MAY_NHA.md` (trả lời tin MN-001):

1. **Mã JP225m** có trên tài khoản demo Exness-MT5Trial7 không (đúng tên, giao dịch được không).
2. **Đơn vị lợi nhuận** của JP225m: JPY hay USD (kèm contract / giá trị tick nếu đọc được), để máy nhà biết số backtest có cùng đơn vị không.
3. **Swap thật** của JP225m (và nếu tiện, US500m giữ qua đêm thứ Hai–Ba). Tester giả định khoảng −7,5/lot/đêm cho JP225.
4. **Magic không trùng** trên terminal demo: 20261230 và 20261231 so với các magic đang chạy.

### 9.7. Ô nhật ký VPS — kết quả kiểm tra MN-5

Viết thêm một khối sau khi kiểm tra. Không ghi số tài khoản, mật khẩu, token, chat ID.

```
### YYYY-MM-DD HH:MM (giờ Việt Nam) — kiểm tra MN-5
- (1) JP225m có trên demo / giao dịch được:
- (2) Đơn vị lợi nhuận (JPY / USD), contract:
- (3) Swap thật JP225m (và US500m nếu có):
- (4) Magic 20261230 / 20261231 đã kiểm, có trùng không:
- Đề xuất gắn demo lot nhỏ: có / không / chờ Anh:
- Vướng:
- Commit (nếu có):
```

```
### 2026-12-05 23:55 (giờ Việt Nam) — kiểm tra MN-5 (VPS, chỉ đọc, không gắn EA, không đổi demo)
- (1) JP225m có trên demo / giao dịch được: CÓ. `JP225m` có trên terminal demo (trade_mode = đầy đủ, 1 chữ số, point 0,1, có lịch sử D1/M1 đến thứ Sáu 04/12 21:54 UTC, đóng cửa ~60.067). Terminal REAL (cent) KHÔNG có JP225 (chỉ 56 mã; không có `JP225c`), nên ứng viên này chỉ chạy được trên demo.
  Lưu ý: lúc đọc là thứ Bảy (thị trường đóng) nên bid/ask = 0, tick_value = 0 và `USDJPYm` trên demo cũng không có giá; chưa thử gửi lệnh (không được phép). Cần đọc lại sau khi thị trường mở thứ Hai.
- (2) Đơn vị lợi nhuận, contract: JPY (base, profit và margin đều JPY). Contract 1 (1 JPY / điểm / lot), tick 0,1; **lot tối thiểu 3,0**, bước 0,01, tối đa 5.000; calc_mode = CFD đòn bẩy. Quy đổi sang USD khi backtest: PnL_JPY / USDJPY (hiện ~160,7 theo `USDJPYc` bên real) — tức 1 điểm × 1 lot ≈ 0,0062 USD, lot min 3 ≈ 0,019 USD / điểm (~1.100 USD danh nghĩa). Tester Exness chuyển đổi JPY sang USD theo USDJPY; nếu backtest của máy nhà tính thẳng bằng USD thì sai đơn vị, nên chia cho USDJPY theo ngày.
  Rủi ro EA: `tick_value` đọc 0 khi chưa có giá. Nếu BRAIN_IBS_R6b tính lot theo tick_value với `InpLotCoDinh=0` và `InpDanhNghia`, phải kiểm lúc thị trường mở rằng lot không bị tính sai hay bị đẩy vào mức tối thiểu 3 lot (đo lại trước khi gắn).
- (3) Swap thật JP225m (và US500m): JP225m đọc được swap long = 0, short = 0 nhưng **không tin được** (cùng lúc `USDJPYm` demo cũng thiếu giá; thị trường đóng) — chưa có số thật, giả định tester −7,5/lot/đêm chưa kiểm chứng. Chế độ swap theo điểm, ngày nhân 3 = thứ Sáu (5). Cần đọc lại thứ Hai khi có giá. US500m: swap mua −157,8 điểm = −1,578 USD/lot/đêm (thứ Sáu nhân 3), swap bán 0; vào thứ Hai 00:05 server và đóng sau 24 giờ trả đúng 1 đêm. Spread JP225m (M1, 3.000 phút gần nhất): trung bình 3,1 điểm (31 point), p90 3,1, tối đa 3,4; US500m: 0,40 điểm cố định.
- (4) Magic 20261230 / 20261231 đã kiểm, có trùng không: KHÔNG trùng. Đối chiếu vị thế/lệnh đang mở (2026112902, 2026112908), lịch sử deal 120 ngày (2026112901..12), 16 template EA trong thư mục triển khai (2026112901..12, 20261214, 20261219, 20261220, 20261222). 20261221 vẫn để dành, chưa dùng.
- Đề xuất gắn demo lot nhỏ: chờ Anh. US500 thứ Hai (`BRAIN_DOW`, `US500m` H1): kỹ thuật gắn được ngay (lot min 0,14). IBS JP225: chờ đọc lại swap/tick_value khi thị trường mở và xác nhận cách tính lot; lot min 3 khá lớn so với lot nhỏ dự định. Đề xuất gắn **chỉ sau** khi Anh chốt.
- Vướng: thị trường đóng nên chưa đo được giá, swap, tick_value cho JPY; thông số backtest của VPS xem `THONG_SO_BACKTEST_VPS_2026_12_05.md`. Không có JP225 ở real.
- Commit (nếu có): xem kênh `kenh/VPS_SANG_MAY_NHA.md` (tin VPS-002).
```

```
### 2026-12-06 03:15 (giờ Việt Nam) — gắn DOW + áp m = 1,9 cho cả sổ demo (Anh chốt DD ≤ 70%)
- DOW `BRAIN_DOW` US500m H1 magic 20261230 đã gắn (launcher + `dow.tpl`), InpDanhNghia 10720 (= 5642 × m).
- m = 1,9: DD bảo thủ ước tính 61,9% (lot thực tế hệ thêm), 67,5% theo quy ước bảng 8.3 + DOW; m = 2,0 → 71,1%.
- Lot r5L = lot sim × 1,9 (làm tròn xuống): g2 0,05, x1 0,03, xs2 0,17, xs4 0,15, xs6 0,15, xs7 0,22, xs10 0,22, u13 3,17, u12 2,45, u2 1,99, up1 2,67, up2 3,05; trần 0,38/11,4. IBS US500 1,9 lot; IBS vàng 19000; V19 1,9% / max 0,19.
- x1/u13 đang có lệnh → chưa nhận template mới (chờ hết lệnh). Trần Python của he_run vẫn 0,40/12 đến khi khởi động lại he_run. EA13 chưa gỡ (chờ Anh).
- Chi tiết: kênh VPS-004.
```

```
### 2026-12-06 03:18 (giờ Việt Nam) — gỡ EA13 + khởi động lại he_run
- EA13_v2 (magic 20261214) đã gỡ khỏi demo: launcher không gắn lại, chart đã đóng. Không có lệnh mở của EA13.
- he_run khởi động lại theo lịch HE2911-Run, đã nạp trần 0,38/11,4. Sổ demo còn 16 hệ.
- Chi tiết: kênh VPS-005.
```

```
### 2026-12-06 03:40 (giờ Việt Nam) — vốn tối thiểu real cent cho 16 hệ; JP225 bỏ hẳn
- JP225 (IBS magic 20261231) HỦY: cent không có JP225. Không còn việc đọc lại swap JP225.
- Đọc chỉ đọc terminal real (MN-002): XAUUSDc min 0,01, US500c min 0,14, 100 lot cent = 1 lot chuẩn demo, đòn bẩy 2000.
- Vốn tối thiểu 16 hệ ở lot min (K = 50): DD_USD 15,9 → vốn ≈ 23–26 USD cho DD ≤ 70%, 32 cho 50%, 53 cho 30%. Chi tiết: `VON_TOI_THIEU_REAL_CENT_16HE.md`.
```

## 10. Kết quả MN-8: backtest toàn sổ m = 2 — VPS kiểm tra rồi Anh chốt

<a id="mn-8"></a>

**Trạng thái: CHƯA CHỐT.** Không đổi gì trên demo hay real từ mục này. DOW và mọi thay đổi tham số chỉ là đề xuất.

Nguồn: `cuoi_tuan/18_BACKTEST_TOAN_SO.md`, số liệu ở `cuoi_tuan/backtest_toan_so/ket_qua/`. Máy nhà chạy 06/12/2026 khoảng 00:20–01:20 (UTC+7): 84 lần MT5 Model 4 trên 4 tester song song, cộng sim lớp chung.

### 10.1. Tóm tắt cho VPS

- **Sổ demo: 15 hệ** (12 r5L, IBS US500 20261220, IBS vàng 20261222, V19 20261219). EA13 20261214 đã bỏ. Nếu Anh duyệt DOW 20261230 thì thành 16 hệ.
- **Mở cùng lúc (sim 06–11/2026):** tối đa 11 hệ. Lệnh r5L sau lớp chung tối đa 11. Lot r5L tối đa 0,40 vàng / 12,00 US500. Lot US500 cộng dồn tối đa 13,0 (13,76 nếu có DOW).
- **m = 2, chi phí Exness thật (spread giữ mức XM, thận trọng):**

| Bộ | Lãi 6 tháng | DD xấu 1% (MC 12 tháng) | Còn ½ lợi thế |
|---|---|---|---|
| 15 hệ | +66.869 USD | 4.040 (≈ 36% của 11.283) | 8.102 (≈ 72%) |
| 16 hệ (+DOW) | +67.077 USD | 4.040 | 7.980 |

- **Trần 0,40/12 tốt hơn 0,50/14:** lãi 64.763 so với 62.977, DD 2.801 so với 2.779. Nhờ VPS đưa x1/u13 về 0,40/12, như đã nêu ở MN-003.
- **Tham số:** 72 biến thể, một tham số mỗi lần. Không có thay đổi nào đủ chắc chắn ngoài mẫu. **Giữ nguyên.** u12 TP 8 → 10 (+0,9% sổ) chỉ đưa vào danh sách theo dõi.
- **Lot demo:** giữ đúng bảng MN-003. Bảng cent 100/200/500 USD × 3 chế độ ở file 18, mục 5.2.

### 10.2. VPS kiểm tra (trả lời MN-004)

1. Liệt kê EA và magic đang chạy trên demo, xác nhận là 15 hệ.
2. Xác nhận trần he_layer với x1/u13 sau MN-003.
3. Từ lịch sử demo đến nay, đếm số hệ, số lệnh và tổng lot US500 mở cùng lúc tối đa, rồi so với mục 2 của file 18.
4. Không gắn DOW và không đổi TP nào, trừ khi Anh chốt.
