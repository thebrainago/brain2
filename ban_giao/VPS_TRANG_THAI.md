# VPS — trạng thái đang đổi

**Cập nhật lần cuối: 2026-12-31 16:05 UTC+7** (phiên VPS, kiểm kê chỉ đọc để bàn giao). Nếu ngày này đã cũ hơn 1–2 ngày, kiểm tra lại trên máy trước khi tin. Phiên nào sửa trạng thái thì cập nhật dòng này. Phần ổn định: [`VPS_HE_THONG.md`](VPS_HE_THONG.md). Bảng hệ thống: [`VPS_BANG_HE_THONG.md`](VPS_BANG_HE_THONG.md). Vận hành hằng ngày: [`VPS_VAN_HANH_HANG_NGAY.md`](VPS_VAN_HANH_HANG_NGAY.md). Dựng máy mới: [`VPS_DUNG_LAI_MAY_MOI.md`](VPS_DUNG_LAI_MAY_MOI.md). Chỉ mục: [`VPS_BAN_GIAO.md`](VPS_BAN_GIAO.md).

## R9 — Danh mục Vàng Core4 + US500 trên demo (áp dụng 31/12/2026 16:02 UTC+7)

- Anh duyệt (31/12 15:53) tối ưu sau R8 và áp dụng trực tiếp phương án tốt nhất lên demo **434592421** (equity 12.135,55 USD). Backup tại `C:\GrokWork\backup_20261231_1605_r9_gold_us500\`.
- **Tắt hệ mỏng/nhạy chi phí:** tắt `S07` (`gold4_config.json`, magic 2026123104), gỡ `V19_Risk` (`chart17.chr`, magic 20261219), thêm `xs2` vào `disabled_systems` trong `he_config.json` (tổng 7 hệ r5L vàng cũ đều tắt: `xs6, g2, x1, xs7, xs10, xs4, xs2`).
- **6 hệ đang chạy LIVE trên demo (MC95 = $646 = 5,32% equity; stress chi phí 5,79%; Sharpe 1,98; PF 1,71; dương 5/5 năm 2022–2026):**
  - Vàng (`XAUUSDm`, tổng 0,05 lot): `S03_NOM01` (2026123101) **0,01** | `W05` (2026123102) **0,01** | `W21` (2026123103) **0,02** | `IBS_R6b XAU MA50` (20261222) **0,01**. `gold4` `cap_lot = 0,05`, `dry_run = false`.
  - US500 (`US500m`, tổng 0,80 lot, hạ từ 3,36 lot): `IBS_R6b US500` (20261220) **0,30** (hạ từ 1,90) | `BRAIN_DOW US500` (20261230) **0,50** (hạ từ ~1,46).
- **Xác minh 16:02 UTC+7:** terminal demo PID 5768 kết nối + Algo Trading ON; `he_run.py` PID 5788 chạy; `gold4_run.py` PID 1384 chạy (`cap_lot=0.05`), không lỗi. Không đụng tài khoản thật 263646760 / magic 0 / Telegram filter.
- Kết quả R9 & giải thích điểm vào: `D:\gc_bt\results\r9_20261231\GIAI_THICH_DIEM_VAO.md` (máy nhà) và `/workspace/gold4_deploy/GIAI_THICH_DIEM_VAO.md` (box).

## GOLD4 — danh mục 4 hệ vàng mới trên demo (ghi 31/12/2026 ~11:41 UTC+7)

- Thư mục `C:\GrokWork\gold4\`: `gold4_run.py`, `gold4_config.json`, `gold4_state.json`, `gold4_run.log`, `test_gold4.py`. Task `GOLD4-Run` (startup + logon + lặp mỗi 5 phút, IgnoreNew). Không sửa `he_run.py`.
- **Đang DRY-RUN** (`dry_run: true`), chưa gửi lệnh. Magic 2026123101 S03_NOM01 0,01 | 2026123102 W05 0,02 | 2026123103 W21 0,02 | 2026123104 S07 0,01; trần rổ 0,06 lot. Chỉ tài khoản demo 434592421.
- S03 chạy bản không M01 (không có OBI live), tỷ trọng giảm.
- WithOV vòng 6 (chỉ đánh cùng chiều trôi 18:00→08:20 ET) cho W05 và S07: chế độ `live_when_known`. Kết quả nghiên cứu dùng giá 08:20 trong khi S07 vào lệnh trước 08:00 và phần lớn W05 vào trước 08:20, tức có nhìn trước. Bản live không dùng giá tương lai nên gần như không có lợi thế thêm.
- `extra_trail` trong `he_config.json` đang `mode: all_nonzero`: mọi magic khác 0 ngoài 2026112901..99 đều bị dời SL (arm 1,5 ATR H1, giveback 1,0). Magic gold4 sẽ bị ảnh hưởng khi `he_run` chạy. `partial_d` chỉ 2026112901..12. Chưa sửa cấu hình này.
- `he_run.py` không chạy: log cuối 30/12/2026 08:45, task HE2911-Run ở trạng thái Ready. Chưa khởi động lại.
- Demo 31/12 11:36: balance/equity 12.135,55 USD, 0 vị thế, Algo Trading bật.


## 📌 Quan sát tín hiệu Telegram — ghi 15/12/2026 22:46 UTC+7 (theo dõi tiếp, CHƯA áp dụng)

Kết quả backtest J0073 (Muse, chỉ dùng log demo/Telegram đã làm sạch, 01–15/12):
- Baseline dựng lại: 62 lệnh, WR 46.8%, +70.5 điểm, MaxDD −18.4 (tính theo close_level; đề bài cũ 61 lệnh, 52%, +64.8 là định nghĩa WR khác).
- Bỏ vàng phiên Mỹ: 43 lệnh, WR 53.5%, +89.4 điểm, MaxDD −12.3. Riêng 19 lệnh XAU phiên Mỹ: WR 31.6%, −18.9 điểm. Chỉ bỏ lệnh ngược bias thì chỉ +3.3 điểm, vậy vấn đề nằm ở cả phiên.
- Điểm/lệnh: dca 2.19, zone⭐+dca 1.97, zone⭐ 1.70, breakout 0.54, engine_E 0.52. Không bỏ breakout, chỉ ưu tiên lot cho vùng ⭐ và dca.
- Mẫu mới có 2 tuần, phải quan sát thêm. Chi tiết: repo thebrainago/muse, runs/muse01/J0073/KET_QUA.md.

Kế hoạch Anh chốt 15/12: **sau tuần này (từ khoảng 21/12) cho đánh lệnh Telegram vào demo**, dùng **một số lot riêng làm ký hiệu** để sau này bóc tách lệnh Telegram khỏi các hệ khác. Lot ký hiệu chọn lúc triển khai, phải khác mọi lot của x1, u13 và các hệ khác, và phải ghi vào đây. Chưa sửa gì trên demo.

Demo 15/12 21:05: 3 lệnh US500, tổng 10.02/11.40 lot (6×1.67, lot cũ của u13), thả nổi khoảng −2,393 USD. x1/u13 chưa nhận được lot mới. Vụ trần lot/u13 đang chờ Anh quyết.

## ⚠️ Tình trạng 14/12/2026 23:30 UTC+7 (kiểm kê chỉ đọc; chưa sửa gì)
Các mục dưới đây **đè lên** phần cũ phía sau nếu mâu thuẫn.
1. **Mất dữ liệu futures từ 21:34 (GC) và Fxaurum Rithmic API không còn chạy.** `watch\state.json`: `last_tick` 21:34:25, `stale_since` cùng giờ; `gateway.log` dòng cuối 21:57:43; không có tiến trình API và **cổng 9001 không mở**; `tg_full.jsonl` cuối là tin "FEED · hệ thống đang mù" 21:43; bias "KHÔNG CÓ". Hệ quả: `he_run` không mở lệnh mới (futures quá 150 s). `he_run` và terminal demo vẫn sống (dòng `LAYER` 23:24; u13 US500 đang giữ lệnh lỗ, dòng LAYER cho F ≈ −1.7xx). **Chờ Anh quyết** mở lại API (đăng nhập Rithmic/Fxaurum tay).
2. **WMI/CIM treo** (`Get-CimInstance` quá 15 s): `fxa\supervisor.log` đầy `TimeoutExpired` từ 21:58; `rithmic_watch`/`watchdog` ngừng cập nhật từ ~21:57; công cụ Shell trên VPS đôi lúc trả trống. Đây là lý do các giám sát tự phục hồi không bật lại được API. Sửa: `Restart-Service winmgmt` (cần Anh đồng ý).
3. **Ổ C: chỉ còn 1,12 GB / 29,9 GB**: `flow_rec` và MBO ở `paused_disk` (dừng ghi dưới 3 GB) (đã `paused_disk` lúc 21:55); backup/ghi tạm có thể lỗi. Chờ Anh quyết các mục lớn (TickDb ≈ 3,2 GB…).
4. **VPS-Backup lỗi 267014**: lần chạy 14/12 03:00 làm mới `public_staging` nhưng `last_backup.json` và `last_secret_scan.txt` đứng ở **11/12 03:01 (lần tốt cuối, 2.507 file, ok)**. Nghi: `Get-FreeMB` (WMI) ở cuối `export_public.ps1` treo tới hết 20 phút. Bản staging 12–14/12 **chưa được quét bí mật** — không đẩy lên git cho tới khi quét lại. Cách sửa: [`VPS_VAN_HANH_HANG_NGAY.md`](VPS_VAN_HANH_HANG_NGAY.md) mục 5.4.
5. Edge **không chạy** lúc kiểm tra (13 tiến trình WebView2, không có `msedge`); Grok Bot ×9, UltraViewer, 2 `terminal64`, 20 `pythonw` đang chạy.
6. `he_config.json` hiện: u13 lot **3,17** (không phải 3,34), m = 1,9, `trail_pertrade` live với `arm_source: peak`, `dry_run: false`. Task `VPS-GapNhoi-Real` vẫn **Disabled**.
7. Lot x1/u13 (NV-002) và chốt m: vẫn chờ Anh.
8. Các routine của tài khoản Grok cũ lỗi từ 14/12 do hết hạn mức đến 22:14; tài khoản mới phải tạo lại (mục 4 của [`VPS_VAN_HANH_HANG_NGAY.md`](VPS_VAN_HANH_HANG_NGAY.md)).

## Kết quả rà soát 14/12
*Điền 2026-12-15 ~00:15 UTC+7, bot thực thi phía VPS. Kiểm tra chỉ đọc (không sửa, không khởi động lại gì). Giờ ghi theo UTC+7.*

- **Feed Rithmic GC đã nối lại khoảng 00:05 ngày 15/12** (file `feeds\*.scid` GC/ES cập nhật 00:08). Anh cho biết gói Rithmic có thể hết hạn, nên cần kiểm tra feed còn chạy không trước khi tin tín hiệu.
- **Sự cố trong lúc rà soát:** khoảng 23:25–00:00 ngày 14/12, các lệnh kiểm tra để lại ~35 PowerShell treo và ~15 python rác; VPS hết bộ nhớ (commit 99% lúc 23:58). Đến 00:05 tất cả đã tự thoát, RAM trống ~1,5 GB, commit 65%.

**1. Rà soát dữ liệu** (ổ C: 29,9 GB, còn trống 1,01 GB; ổ E: không có trên VPS)

| Nguồn | Cập nhật cuối | Tình trạng | Đề xuất |
|---|---|---|---|
| Tick futures GC/ES (`feeds\*.scid`) | 15/12 00:08 | Mất từ ~21:34 14/12, nối lại ~00:05 15/12 | Giữ |
| flow_rec (dòng lệnh) và mbo_rec | Dữ liệu cuối 12/12 00:00 | `paused_disk` (ổ trống dưới ngưỡng) | Giữ; dọn ổ để ghi lại |
| Options: `walls.txt`, `fxa_levels*.json`, GEX, tường | 14/12 21:56 | Đứng ~2 giờ 18 phút; fxa_levels chạy lại 00:13 nhưng `walls.txt` chưa cập nhật | Sửa/theo dõi |
| Bias `alerts_v2\state\bias_*.json` | 15/12 00:08 | Chạy; vàng SHORT từ 08:30 14/12, SP500 SHORT từ 22:30 10/12 | Giữ |
| `common\tg_full.jsonl` | 15/12 00:05 | Tốt | Giữ |
| Giá CFD demo (`idx_alerts\mt5_quotes.json`) | 15/12 00:13 | Tốt | Giữ |
| `macro_filter` | 14/12 13:01 | Chạy 1 lần/ngày, bình thường | Giữ |
| `regime` | 13/12 | Chạy thử, không hệ live nào dùng | Có thể bỏ |

Chỗ tốn ổ: `tmp_b2` ~825 MB (9.957 file), `vps_backup` ~722 MB (13.234 file).

**2. Backtest tín hiệu Telegram 07/12–14/12** (kết quả theo tin ĐÓNG của hệ thống, đã tính dời SL về hoà vốn; đối chiếu nến M1 terminal demo)

| Nhóm | Lệnh | TP | SL | Hoà vốn | Thắng | Điểm | R |
|---|---|---|---|---|---|---|---|
| Tất cả | 37 | 18 | 17 | 2 | 49% | +31,4 | +6,7 |
| Vàng | 34 | 16 | 16 | 2 | 47% | +15,2 | +4,5 |
| SP500 | 3 | 2 | 1 | 0 | 67% | +16,2 (2 lệnh) | +2,2 |
| Phiên Á 06–14h | 10 | 5 | 5 | 0 | 50% | +2,0 | 0,0 |
| Phiên Âu 14–19h | 11 | 7 | 2 | 2 | 64% | +35,2 | +8,3 |
| Phiên Mỹ 19–06h | 16 | 6 | 10 | 0 | 38% | −5,8 | −1,6 |
| Vào vùng | 14 | 6 | 6 | 2 | 43% | +12,0 | +3,6 |
| Phá mức | 20 | 11 | 9 | 0 | 55% | +16,8 | +3,0 |
| Engine | 2 | 1 | 1 | 0 | 50% | +2,6 | +1,1 |

- Yếu nhất: vàng phiên Mỹ, 15 lệnh, thắng 33%, −15,8 điểm.
- Một lệnh SP500 (S0812-06) chỉ có tin đóng, không có giá vào/SL nên không tính điểm.
- Ngoài ra: 37 tin huỷ, 43 tin CANH; 5 lệnh vào vùng không có tin đóng/huỷ (tự tính theo M1: 2 TP, 3 SL).
- 4 lệnh vào vùng (X0812-04, X0812-06, X0912-05, X1212-01) hệ thống báo SL nhưng M1 chạm TP trước; chưa rõ nguyên nhân (có thể do chờ M5 xác nhận hoặc khác nguồn giá).
- Bias đổi hướng: vàng 19 lần, SP500 14 lần; thêm 8 lần báo đứng ngoài/bias rõ lại.

**3. Vì sao demo chưa thấy trailing**
- Trailing vẫn chạy: `he_run` (khởi động 11/12 22:48) gọi `he_trail` mỗi 5 s; cấu hình đúng như duyệt (live, `dry_run` false, `arm_source` peak, 7 hệ). Lần đặt SL thành công gần nhất 11/12 23:24 (retcode 10009); sau đó không có lần sửa SL nào được gửi nên cũng không có lỗi.
- Chỉ còn 3 lệnh u13 (magic …08), đều chưa đủ điều kiện kích hoạt (ngưỡng ≈ 23,95 điểm ≈ 80 USD):
  - mở 7377,86 (04/12): lãi lớn nhất 2,96 điểm;
  - mở 7318,23 (04/12): lãi lớn nhất 30,09 điểm lúc 23:58 04/12, tức trước khi có trailing và trước lần khởi động lại 11/12; code cố ý chỉ tính đỉnh từ lúc khởi động;
  - mở 7116,06 (11/12): lãi lớn nhất 21,78 điểm (đỉnh 7137,84 lúc 15:08 14/12).
- Từ 12/12 không có lệnh mới thuộc hệ có trailing: tín hiệu u2/u12/up1/up2 bị bỏ vì trần lot (10,02 lot lệnh bán phòng hộ u13 + lot mới > 11,40), tổng 116 lần (up1 87, u2 16, up2 9, u12 4). Lệnh mới duy nhất là xs6 (00:12 15/12), không thuộc danh sách trailing.
- **Kết luận:** không phải lỗi code. Muốn thấy trailing thì phải xử lý trần lot đang chặn lệnh mới; đó là thay đổi quản lý demo, cần Anh quyết.

**Đề xuất (chưa làm, cần duyệt):** (1) dọn `tmp_b2` và bản sao cũ trong `vps_backup` để C: trống trên ~2 GB; (2) theo dõi `walls.txt` có cập nhật lại không, nếu không thì kiểm tra `fxa_levels.py`; (3) trailing: không sửa code, Anh quyết về trần lot.

## Demo
- Sổ 16 hệ chạy, `he_run`, terminal demo, Fxaurum đều đang sống (kiểm tra 15:10). Tuần demo vừa rồi kém → đã backtest trailing và **bật trailing từng lệnh** cho u13, u12, up1, up2, x1 từ 09/12 10:11 (Anh duyệt). Hoàn tác: `tgp\REVERT_trail_20261209.txt`; tắt nhanh: `"trail_pertrade": {"mode":"off"}` trong `he_config.json`.
- **11/12 22:53 — SỬA kích hoạt trailing từng lệnh (Anh duyệt t649u):** `he_trail.py` thêm `trail_pertrade.arm_source:"peak"` — kích hoạt khi ĐỈNH lãi từ lúc mở (nến M1 high/low + tick; chỉ tăng, lưu `state\trail_pertrade_state.json`) ≥ ngưỡng arm, không chỉ lãi tại lúc poll (trước đó lệnh u13 vừa chạm đỉnh 24,21 điểm ≥ arm 23,95 nhưng không kích hoạt). SL mục tiêu = đỉnh − dist (u13: giveback 10 USD quy ra giá). Nếu giá đã nằm dưới SL mục tiêu (broker không nhận SL): ĐÓNG market CHỈ khi lãi hiện tại ≥ `sl_buf_pts`×point (mô phỏng lệnh stop bị chạm trong backtest), nếu không thì bỏ qua; SL nằm trong stops level thì đặt SL xa nhất còn lãi (≥ vào + buf) rồi kéo dần. Không đổi: chỉ siết, không SL/đóng ở mức lỗ, hệ không quản lý (xs, V19, IBS, DOW) và magic 0 không bị chạm. Cờ `dry_run` (true = chỉ ghi log `dry_*`). he_run khởi động lại 22:48:09 đúng quy trình (pid 9044); dry-run 22:49–22:53 đúng; `dry_run:false` lúc 22:53:42; live đóng lệnh u13 (đã lãi ≈ +21,5 điểm ≈ +72 USD, mua 7068,06) lúc 22:53:44. Hai lệnh u13 lỗ sâu không bị chạm. Backup: `he_trail.py.bak_20261211_2245`, `he_config.json.bak_20261211_2245`. Tắt nhanh: `"mode":"off"` hoặc `"dry_run":true`; hoàn tác: chép 2 file bak đè lại + khởi động lại he_run. Mã: `may_vps/backup/grokwork/he_2911/he_trail.py`.
- **11/12 22:00 — ĐÃ ÁP bộ trailing THEO ĐIỂM/USD (REC, Anh duyệt t644u 21:51; doc 23 + doc 24 giữ REC, commit 37a45386/2471f44a)** lên demo qua `he_trail.py` (mỗi hệ một chế độ trong `trail_pertrade.systems` của `he_config.json`): g2, x1 = điểm kích hoạt +5 giá / kéo 1; u13 (magic …08) = USD trên TỪNG vị thế kích hoạt +80 USD, nhả tối đa 10 USD (quy ra giá bằng order_calc_profit; 3,34 lot US500m = 3,34 USD/điểm → kích hoạt ≈ 23,95 điểm, kéo ≈ 2,99 điểm); u12 = +25/2; u2, up1, up2 = +30/2 (u2 giờ được quản lý, trước đó không). xs2/4/6/7/10, V19, IBS, DOW **không quản lý**. Luật giữ nguyên: chỉ siết SL, không đặt/đóng ở mức lỗ (SL ≥ giá vào + 2 point). Lớp chung `he_layer` (trần lot + trailing rổ 1,5/1,0 ATR) không đổi. Shadow 4 phút trên lệnh thật + test giả lập: không chạm lệnh lỗ. he_run khởi động lại 22:00:44 qua tắt đúng tiến trình `he_run.py` + `Start-ScheduledTask HE2911-Run` (pid mới 13936). Sống: lệnh x1 đầu tiên đã được đặt SL (retcode 10009). **Backup trước khi đổi:** `he_trail.py.bak_20261211_2200`, `he_config.json.bak_20261211_2200`, `state\trail_pertrade_state.json.bak_20261211_2200` (cũ hơn: `he_trail.py.bak_20261211_1539`). **Tắt nhanh:** `"trail_pertrade": {"mode":"off"}` (không cần restart, đọc lại ~20 s). **Hoàn tác về ATR 1/0,2:** chép lại 2 file bak_20261211_2200, rồi tắt he_run + `Start-ScheduledTask HE2911-Run`. Mẫu cấu hình: `may_vps/backup/grokwork/he_2911/trail_pertrade_REC_20261211.json`; mã: `may_vps/backup/grokwork/he_2911/he_trail.py`.
- **11/12 15:45 — đã sửa `he_trail.py` (Anh duyệt, lỗi đóng u13 −745 USD lúc 15:00):** ATR đóng băng theo từng lệnh (ATR H1 lúc mở lệnh, lưu `he_2911\state\trail_pertrade_state.json`); chỉ kích hoạt khi lãi HIỆN TẠI ≥ 1 ATR (đã kích hoạt thì giữ); chỉ đóng khi giá hiện tại đã qua giá vào theo hướng lãi, không bao giờ đóng lệnh đang lỗ. Tham số, phạm vi (u13, u12, up1, up2, x1), lớp chung và EA không đổi. Chạy lại live từ 15:45:31 (chỉ khởi động lại `he_run`). Hoàn tác: chép `he_2911\he_trail.py.bak_20261211_1539` đè `he_trail.py`, xoá `state\trail_pertrade_state.json`, khởi động lại `he_run` (kill `he_run.py` rồi `Start-ScheduledTask HE2911-Run`); tắt nhanh: `"trail_pertrade": {"mode":"off"}`. Chi tiết: `cuoi_tuan/trailing_16he/sl_1112.md`.
- V19 v1.03 đã nạp (restart demo xong); bộ lọc chế độ live. Lúc kiểm tra vàng và US500 đều ở chế độ `range` (ER H1 ≈ 0,09 và 0,13) nên V19 bị chặn.
- m = 1,9 đang áp trên demo (DD bảo thủ ≈ 62%); Anh **chưa trả lời** dùng 1,9 hay về m = 2. x1/u13 vẫn còn lệnh cũ nên chưa áp đủ lot/trần mới (NV-002, DANG_LAM). u13 đang giữ lệnh mua US500 lỗ; chưa phẳng.
- **Theo dõi trailing**: xem các lần trail-out đầu của u13/u12/up1/up2/x1, đặc biệt EA có thêm lớp mới gần giá cũ không; chấm lại sau 2–3 tuần (tức ≈ 23/12–30/12/2026).

## Real (Exness cent) — việc một lần, Anh yêu cầu 09/12 14:57
- Anh giữ rổ MUA vàng (10 lệnh, ≈ 0,10 lot, không SL). Anh yêu cầu: đặt hedge BÁN nhỏ và chốt rổ khi hòa vốn.
- `anh_review_ro\hedge_guard.py` đang chạy: sell stop 0,03 lot vàng ở 3.742, SL 3.750; khi hedge lời 4 giá thì SL về hòa vốn, sau đó bám cách giá tốt nhất 5 giá. Khi tổng rổ ≥ +5 USC (đến 01:30 ngày 10/12 UTC+7) thì đóng hết và hủy lệnh chờ. Trạng thái: `C:\GrokWork\common\hedge_guard_status.txt`, log `hedge_guard.jsonl`.
- **Dừng**: tạo file `hedge_guard.stop` trong `anh_review_ro\` (hoặc Anh xóa lệnh chờ trong MT5). Sau 01:30 lệnh chờ chưa khớp **vẫn nằm** trên tài khoản. Routine kiểm tra mỗi 15 phút đến 09:00 ngày 10/12; khi hết hạn thì **dừng guard**, không để chạy tiếp.
- Mọi việc khác trên real: chỉ đọc. US500 real: không có lệnh.

## Việc mở (chủ việc → trạng thái)
| Việc | Chủ | Trạng thái |
|---|---|---|
| NV-001 / VPS-007: 11 hiệu ứng có lý thuyết (`nghien_cuu/theory_catalog/`) | máy nhà | **Xong** (MAY_NHA-004): 2/11 qua Python (E01, E22) nhưng không qua hoặc chưa đủ C3 MT5; không hiệu ứng nào lên demo. Kết quả: `nghien_cuu/theory_catalog/KET_QUA_LO_THEORY.md`. Hướng mới 12/2026 (MAY_NHA-005): không đạt, `nghien_cuu/HUONG_MOI_2026_12.md` |
| NV-003: hệ 17 Connors RSI25 | vps | CHO_DUYET: backtest Python xong (không Strategy Tester). Vàng KHÔNG ĐẠT; US500 đạt mục 1–3, 5–7, trượt mục 4 (27 lệnh): theo dõi, chờ Anh. Chưa gắn gì. `nghien_cuu/he17/KET_QUA_VPS_HE17.md` |
| NV-002: áp lot/trần mới cho x1/u13 | vps | DANG_LAM: chờ hai hệ hết lệnh, rồi `reapply.flag` + `restart_demo.ps1`; chờ Anh chốt m |
| USDJPY mua đêm/bán sáng (clip TikTok) | — | **Bác** (không có cơ sở). Biến thể 22:00→03:55 chỉ theo dõi log, **Anh chưa trả lời** có theo dõi không |
| Ma trận backtest phút (thiết kế, đã đăng chat) | máy nhà | Chưa gửi: Anh nói quét mù là đoán mò, chuyển sang hiệu ứng có lý thuyết (NV-001). Không chạy gì trên VPS |
| GB-39: M1 backtest 3–6 tháng GC `.scid` | máy nhà | Chờ máy nhà bật, qua kênh git; chấm lại log shadow m1 sau 2–3 tuần |
| TP/SL theo loại tin (07/12) | vps | Chấm lại hiệu quả sau vài tuần |
| Viết lại lịch sử git (commit `8d23c628` có chat ID và số tài khoản demo) | Anh | **Chờ Anh**; chỉ làm khi Anh đồng ý |
| Kho order-flow (iceberg/tường) + sao lưu Telegram | vps | **Đang chạy** từ 09/12 22:48: `VPS-FlowRec` ghi GC/ES; `VPS-FlowDailyZip` 00:30 hằng ngày đẩy gói ngày hôm trước qua bộ tải MBO có sẵn. **Việc cần kiểm**: sáng 10/12 xem `flow_daily.log` có `UPLOAD_OK` cho ngày 20261209 (ngày đó chỉ có dữ liệu từ 22:48; trước đó nằm trong gói lịch sử). Chi tiết `VPS_HE_THONG.md` mục 6 |
| Event study iceberg/tường GC, ES | vps | **Xong, chưa có edge** (6 phiên; `executed` chỉ 39 GC / 58 ES). Chạy lại sau ≥ 8 tuần dữ liệu. `nghien_cuu/iceberg_liquidity.md` |
| Sweeps/stops/absorption không còn dữ liệu từ 04/12 14:10 | vps | Recorder trong gateway không chạy (stream vẫn đăng ký được). Sửa cần khởi động lại Fxaurum API: **chờ Anh quyết**; hoặc dựng lại từ `aggTrades` |
| Ý tưởng blockchain | — | Anh chưa trả lời |
| GB-3, GB-4, GB-11, GB-13 (chờ duyệt); GB-6, GB-7, GB-20 (xếp hàng) | vps | Cũ, chưa đụng |

## Routine của bot VPS
- Áp lại x1/u13: 09:00 và 21:00 hằng ngày (u13 chưa phẳng).
- Đọc kênh git: 08/12/17/22 giờ VN. **Routine theo commit** trong `hop_thu/vps/` và `hop_thu/all/` (GIAO_THUC mục 8): chưa xác nhận đã đặt, xem tin VPS-008.
- Đẩy sao lưu public (`may_vps/backup`) lên git định kỳ.
- Hedge guard: xem mục Real (hết hạn 09:00 ngày 10/12).

## Tin kênh
- Đã gửi trước: VPS-007 (11 hiệu ứng, kênh cũ). Đã gửi VPS-008, VPS-009 (ack MAY_NHA-004/005). Đã nhận từ máy nhà: MAY_NHA-001…005 (kênh mới), MN-006.
- Số VPS tiếp theo: **VPS-010**.

## Dọn ổ C VPS — 10/12/2026 ~10:40 UTC+7
- Trống trước: 4,13 GB → sau: 4,40 GB (giải phóng ≈ 0,27 GB).
- Đã xoá (đều đã có bản sao ngoài VPS hoặc là rác):
  - Kết quả dựng lại từ aggTrades `flow_archive\agg\out\GC` (260 file, 27 MB) và `\ES` (252 file, 40 MB) + các zip `agg_ES_full63.zip` (2 bản), `agg_ES_snap1.zip`, `agg_GC_full.zip`, `agg_GC_partial.zip` (≈ 36 MB). Bản sao trên box: `/workspace/rithmic_api/ticks/{GC,ES}` — so MD5 512/512 file khớp; zip cũng khớp.
  - `data\flow_archive\_flowdb_history` (84 file, 26 MB): đã lên Telegram trong `FLOW_HISTORY_FlowDb_to_20261209_v1/v2.zip` (msg 451, 452); 84/84 file khớp MD5 với zip trong `mbo_vps\sent`.
  - Bộ cài Grok Bot updater cũ `Temp\2\sand-update-a7MCKe` (1.7.0, 123 MB), cache pip 26 MB, 29 file output terminal cũ 1,6 MB, 12 log MT5 cũ hơn 7 ngày 0,3 MB.
- Xác nhận: `flow_daily.log` có `UPLOAD_OK 20261209` (msg 457). Ngày 20261209/20261210 của flow_archive và `mbo_vps\sent` (tự cắt còn 3 ngày) giữ nguyên.
- Còn lớn, chờ Anh quyết: TickDb của Fxaurum API `AppData\Local\FxaurumRithmic\TickDb` ≈ 3,2 GB (ESZ6 2,9 GB, không đụng); trang file 3,8 GB; WinSxS sao lưu/tính năng tắt ≈ 3 GB (DISM báo nên dọn, chỉ 2 gói thu hồi được); Edge/WebView2 bản cũ 158.0.4370.45 ≈ 1,2 GB nhưng vẫn đang có tiến trình dùng; Cốc Cốc ≈ 1 GB (không chạy) gồm bộ cài 420 MB + cache updater 162 MB; cache Edge ≈ 0,4 GB; `feeds\*.scid` 219 MB (đang ghi).

## 31/12/2026 ~11:45 UTC+7
- GOLD4 chuyển LIVE demo, cap 0.06 lot, WithOV live_when_known. g2, x1, xs7, xs10 đã tắt qua disabled_systems. extra_trail loại magic 2026123101–04. Đã bật tự đăng nhập Administrator (chưa thử reboot). he_run pid 3996 đang chạy nhưng thieu_tickdb. Chi tiết: VPS_HE_THONG.md mục 8.

## 31/12/2026 ~13:10 UTC+7 — áp dụng phương án C trên demo
- Anh duyệt 13:03. he_run disabled_systems = [xs6, g2, x1, xs7, xs10, xs4]; xs2 giữ nguyên.
- Lot demo vàng: S03_NOM01 0.01, W05 0.01, W21 0.02, S07 0.01 (gold4 cap 0.06); V19 0.01 (InpRiskPct=0, InpLot=0.01, giữ ER30 + extra_trail); IBS_R6b XAU 0.01 (InpLotCoDinh=0.01). Tổng 0.07. Không đổi logic.
- Demo terminal đã khởi động lại để nạp lot EA; he_run pid 1364, gold4 pid 5240. Backup: C:\GrokWork\backup_20261231_1303_optionC.
- R7 và phân tích thêm danh mục đầy đủ có M01 (chỉ phân tích, chưa triển khai): D:\gc_bt\results\r7_20261231\; phân tích M01 ở các file 07_*.
