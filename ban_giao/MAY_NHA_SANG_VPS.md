# Máy nhà sang VPS — bàn giao gắn demo IBS vàng

File này dành cho **Grok Bot phía VPS**. Đọc hết rồi làm đúng mục "Việc làm ngay". Ghi kết quả vào mục 6 của chính file này, rồi commit + push để máy nhà đọc lại.

Cập nhật: 05/12/2026 22:47 (giờ Việt Nam). Repo: `thebrainago/brain2`, nhánh `main`. Không ghi số tài khoản, mật khẩu, token hay chat ID vào file này hay vào commit.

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
- Chế độ lot và vốn tối thiểu: `cuoi_tuan/14_SO12HE_VON_VA_CHE_DO.md`. Trên tài khoản cent: `InpDanhNghia` của IBS = vốn USD × k (k = 0,5 An toàn / 1 Trung bình / 2 Rủi ro), **không để 10000**. Áp chế độ nào là việc Anh duyệt sau; demo hiện tại giữ nguyên.

## 4. Việc VPS còn dang dở (không phải việc IBS vàng)

- **Sáng thứ Hai, lúc thị trường mở:** kiểm tra file tín hiệu CSV có cập nhật không, `he_run` có chạy bình thường không, các EA mới (V19, IBS US500, và IBS vàng sau khi gắn) có vào lệnh đúng không. Không ghi số tài khoản vào log.
- **x1 và u13:** lúc gắn trần mới (05/12 ~18:50), hai hệ này đang có lệnh mở nên launcher bỏ qua; chúng còn trần EA 0,50/14. Khi x1 và u13 **không còn lệnh**, tạo `MQL5\Files\he2911\reapply.flag` rồi chạy `restart_demo.ps1` (hoặc chạy lại launcher) để hai chart nhận trần 0,40/12.
- **Xem lại 19/12/2026:** đã chạy trần mới đủ khoảng 2 tuần. Chỉ khi Anh đồng ý mới cân nhắc tăng lot top-5 ×1,25 (xs2, x1, xs6, xs7, u13; test: net 34.698, DD 1.582). Chưa tự áp. Việc này cũng cần Anh đồng ý khởi động lại `he_run` nếu muốn phần Python của lớp chung dùng trần mới (hiện `he_run` vẫn có thể đang giữ 0,50/14 cho đến khi được khởi động lại).

## 5. Tài liệu và commit liên quan

- `cuoi_tuan/14_SO12HE_VON_VA_CHE_DO.md` — sổ 14 hệ, tối ưu, vốn tối thiểu, 3 chế độ lot.
- `cuoi_tuan/10_SO12HE_LAB.md` — tập con, quản lý lệnh, chia lot; giữ cấu hình hiện tại.
- `cuoi_tuan/11_IBS_WF_VA_EXNESS.md` — IBS US500 walk-forward; tick Exness trong MT5.
- `cuoi_tuan/12_FX_CAC_CAP.md` — FX bị loại.
- `cuoi_tuan/13_IBS_VANG.md` — nghiên cứu IBS vàng và đề xuất.
- `cuoi_tuan/03_TIEN_DO.md` — tiến độ, mục **ĐÃ DUYỆT – chờ bên VPS gắn**.
- `cuoi_tuan/09_QUAN_LY_VON_12HE.md` — trần/trailing và top-5 ×1,25.
- Commit nghiên cứu: `daf2ba56` (sổ 12 hệ), `c9f02954` (IBS WF + Exness), `440f8e80` (FX), `788ef7c5` (IBS vàng).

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
