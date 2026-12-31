# VPS — hệ thống và sự thật ổn định

> **14/12/2026:** bảng hệ thống đầy đủ (magic, lot, trailing, task), cây thư mục và hướng dẫn dựng lại nay nằm ở [`VPS_BANG_HE_THONG.md`](VPS_BANG_HE_THONG.md), [`VPS_DUNG_LAI_MAY_MOI.md`](VPS_DUNG_LAI_MAY_MOI.md) và [`VPS_VAN_HANH_HANG_NGAY.md`](VPS_VAN_HANH_HANG_NGAY.md). Khi mâu thuẫn, ưu tiên ba file đó và `he_config.json` trên VPS (lot u13 hiện 3,17).

Ít đổi. Trạng thái nhanh đổi nằm ở [`VPS_TRANG_THAI.md`](VPS_TRANG_THAI.md). Chỉ mục: [`VPS_BAN_GIAO.md`](VPS_BAN_GIAO.md). Chi tiết hơn (link, không chép): [`../may_vps/he_2911/README.md`](../may_vps/he_2911/README.md) (luồng he_run, bảng lot), [`../may_vps/tele_vps/README.md`](../may_vps/tele_vps/README.md) (Telegram), [`../may_nha/VAN_HANH_MAY_NHA.md`](../may_nha/VAN_HANH_MAY_NHA.md), [`MAY_NHA_SANG_VPS.md`](MAY_NHA_SANG_VPS.md), [`VON_TOI_THIEU_REAL_CENT_16HE.md`](VON_TOI_THIEU_REAL_CENT_16HE.md).

## 1. Sổ demo (Exness-MT5Trial7, chỉ DEMO): 16 hệ
- **12 hệ r5L** chạy qua `he_run.py` (đọc futures GC/ES + nến CFD, ghi CSV tín hiệu, EA `BRAIN_XuLiLenh_r5L` vào lệnh): g2, x1, xs2, xs4, xs6, xs7, xs10 (vàng XAUUSDm) và u13, u12, u2, up1, up2 (US500m). Lot = lot sim × `m` (đang m = 1,9; `lot_override` và `m_demo` trong `he_config.json`). Trần lớp chung `he_layer`: 0,38 vàng / 11,4 US500.
- **4 EA riêng**:
  - **V19 v1.03** (`V19_Risk`, magic 20261219, vàng): bộ lọc chế độ — Kaufman ER trên H1, 24 nến; xu hướng nếu ER ≥ 0,30. Khi vàng đi ngang, `Common\Files\regime\block_V19.txt` = 1 và EA bỏ qua tín hiệu (file thiếu/cũ hơn 7 phút = cho phép). Cấu hình `C:\GrokWork\common\regime_config.json` (mode live; IBS_US500 chỉ theo dõi). Tác nhân: task `Regime-Shadow` (mỗi 1 phút).
  - **IBS vàng** (EA IBS trên XAUUSDm; tên/magic chính xác xem launcher `he2911\HE2911_Launcher` trong terminal demo).
  - **IBS US500** (magic 20261220): vào theo IBS, thoát khi D1 đóng cao hơn, tối đa 5 ngày.
  - **DOW** (`BRAIN_DOW`, US500m H1, magic 20261230, nhập `InpThu=1`, giữ 24 giờ).
- Magic: g2…up2 = 2026112901…2026112912 (xem bảng ở `VPS_BANG_HE_THONG.md`); V19 20261219, IBS US500 20261220, IBS vàng 20261222, DOW 20261230 (giá trị trong `he_2911\sets\*.tpl`). Lớp XL_B/XL_S, comment `XL_[BS]#n`. EA13 v2 (20261214) đã gỡ.
- **Trailing từng lệnh — bộ THEO ĐIỂM/USD từ 11/12/2026 22:00** (thay bộ ATR 1/0,2; Anh duyệt t644u, nguồn brain2 `cuoi_tuan/23_QUAN_LY_THEO_DIEM.md`): `trail_pertrade.systems` = {magic: {mode points|usd|atr, ...}}. g2 (…01), x1 (…02): points arm 5 / dist 1 (đơn vị GIÁ); u13 (…08): usd arm 80 / giveback 10 trên từng vị thế; u12 (…09): points 25/2; u2 (…10), up1 (…11), up2 (…12): points 30/2. Magic không có trong `systems` (xs, V19, IBS, DOW) không bị chạm. Bỏ khóa `systems` → quay về kiểu ATR cũ (`magics` + `arm_atr/back_atr`). SL chỉ siết, không đặt/đóng ở mức lỗ (SL ≥ vào + `sl_buf_pts`×point). Tắt nhanh `mode:"off"`; backup `*.bak_20261211_2200`; mẫu `may_vps/backup/grokwork/he_2911/trail_pertrade_REC_20261211.json`.
- (Cũ, đã thay) **Trailing từng lệnh** (`he_trail.py`, bật từ 09/12/2026 10:11 UTC+7, chỉ demo): áp cho x1, u13, u12, up1, up2 (không u2). Khi lệnh lời ≥ 1,0 ATR(H1) thì SL bám cách giá tốt nhất 0,2 ATR; SL chỉ siết, không bao giờ đặt ở mức lỗ, không vào lại. Cấu hình `trail_pertrade` trong `he_config.json` (`off|shadow|live`, đọc lại mỗi ~20 s); log `C:\GrokWork\common\trail_pertrade.jsonl`; hoàn tác: `C:\Users\Administrator\tgp\REVERT_trail_20261209.txt`.
- Hoàn tác khác cùng thư mục `tgp\`: `REVERT_regime_20261208.txt` (bộ lọc V19), `REVERT_m1_20261208.txt` (M1 + delta GC, shadow), `REVERT_tpsl_20261207.txt` (TP/SL theo loại tin). Sao lưu sửa file: hậu tố `.bak_<ngày>_<việc>` cạnh file gốc.
- Khởi động lại **chỉ terminal demo**: `C:\GrokWork\he_2911\restart_demo.ps1` (chỉ khi tài khoản trên terminal là demo, cần lúc không có rổ mở nếu có thể). x1/u13 áp lot mới: tạo `reapply.flag` rồi restart khi hai hệ hết lệnh (xem NV-002).

## 2. Tiến trình và task trên VPS (WIN-2A331NBQ5CQ, Task Scheduler)
| Nhóm | Thành phần | Ghi chú |
|---|---|---|
| Sổ demo | `HE2911-Run`, `HE2911-Watch` (watchdog 5 phút), `HE2911-MT5Demo`, he_run.py | watchdog tự bật lại he_run |
| Dữ liệu futures | `VPS-FxaSupervisor`, `VPS-GcFeed`, `VPS-EsFeed`, `VPS-FxaLevels`, `VPS-MboRec`, `VPS-MboUpload`, `VPS-FlowRec`, `VPS-FlowDailyZip`, `VPS-RithmicWatch` + `FxaurumRithmicApi` | Rithmic qua phần mềm Fxaurum; MBO recorder ghi dữ liệu sổ lệnh; `FlowRec` ghi iceberg/tường thanh khoản (mục 6) |
| Tín hiệu | `VPS-XauEngine`, `VPS-IdxEngine`, `VPS-Shadow13-GC/ES`, `VPS-Av2Daemon`, `VPS-ZoneWatch`, `VPS-WatchdogXau`, `VPS-IdxAlerts`, `VPS-MacroFilter`, `VPS-CfdQuotes` | `Av2Daemon` = engine cảnh báo v2 (`C:\GrokWork\alerts_v2`) |
| Telegram | `VPS-TelegramSender*`, `VPS-TgCmd`, `VPS-TeleWatch`, `VPS-ZoneSnap-Asia/EU/US`, `VPS-IdxSnap-Asia/EU/US` | pipeline có sẵn, không gửi thử |
| Khác | `HE-DailyReport(+Watch)`, `VPS-Backup`, `VPS-LogRotate`, `Regime-Shadow`, `Grok-SyncTimeHttp` | báo cáo ngày, sao lưu public (`may_vps/backup`) |
Terminal MT5: `C:\Program Files\MetaTrader 5` = **demo**; `C:\Program Files\MetaTrader 5 EXNESS` = **real** (chỉ xem). Ngoài ra Edge, Grok Bot (cửa sổ làm việc), Fxaurum luôn chạy: không tắt.

## 3. Đường dẫn chính (VPS)
- `C:\GrokWork\he_2911\`: `he_run.py`, `he_config.json`, `he_trail.py`, `he_layer.py`, `he_lots.py/.json`, `restart_demo.ps1`, `he_run.log`.
- `C:\GrokWork\common\`: `tg_full.jsonl` (mọi tin đã gửi, đầy đủ), `tg_final/tg_sends/tg_blocked.jsonl`, `tpsl_rules.json` (TP/SL theo loại tin; khóa `m1`: off|shadow|live), `regime_*.json*`, `trail_pertrade.jsonl`, `m1_shadow.jsonl`, `short_msg.py` (định dạng tin ngắn), `hedge_guard.*`. Đổi cấu hình ở đây tự có hiệu lực ≤ 30 s, không cần restart (xem các file REVERT).
- `C:\Users\Administrator\tgp\`: file REVERT, thư mục làm việc tạm.
- `C:\GrokWork\anh_review_ro\`: công cụ **chỉ đọc** xem tài khoản real (`ro_review.py`, `ro_mkt.py`) và `hedge_guard.py` (xem mục Real của trạng thái).
- Sao lưu public của VPS: `may_vps/backup/` (script đã loại chat ID, log, feed). Bàn giao riêng tư (có số tài khoản): `D:\BAN_GIAO_PRIVATE.md` trên máy, **không** lên git.

## 4. Telegram
Hai kênh: **the brain-xau** (vàng) và **the brain-sp500** (US500); không ghi ID vào repo. Tin ngắn: vùng giá CFD + hành động (MUA/BÁN/ĐÓNG), có kế hoạch phiên Á / Âu / Mỹ (`ZoneSnap`, `IdxSnap`). Chỉ qua pipeline hiện có; mọi thay đổi định dạng phải có `.bak` và file REVERT.

## 5. Tài khoản real: quy tắc vận hành
Anh tự giao dịch. VPS chỉ **đọc** (`anh_review_ro`) và khuyến nghị. Công cụ tự động trên real chỉ được chạy khi Anh vừa yêu cầu, có giới hạn thời gian và có cách dừng bằng file (ví dụ `hedge_guard.stop`). Không bao giờ gắn EA, không đóng lệnh, không dời SL của lệnh Anh mở nếu Anh chưa bảo.

## 6. Kho order-flow (iceberg, tường thanh khoản) và sao lưu ngoài VPS
Dữ liệu này (iceberg, liquidity wall; sweeps/stops/absorption khi gateway có) là nguyên liệu để backtest và tìm kiểu vào lệnh mới, **không chỉ làm bộ lọc cho 16 hệ**. Repo này công khai: **không đưa dữ liệu thô, ID kênh, ID tin lên git**.
- **Ghi**: task `VPS-FlowRec` chạy `C:\GrokWork\flow_archive\flow_rec.py` (pythonw; mở lúc khởi động/đăng nhập, canh lại mỗi 10 phút, một bản duy nhất). Chỉ đọc từ gateway `ws://127.0.0.1:9001`, nghe `@sweeps @stops @iceberg @absorption @liquidity` cho GC và ES (hợp đồng gần). Ra `C:\GrokWork\data\flow_archive\<YYYYMMDD>\<GC|ES>_<loại>.jsonl` (ngày theo đồng hồ VPS UTC+7), ngày cũ tự nén `.gz`, giữ 120 ngày trên VPS. Mỗi dòng: `{"r": ms_nhận, "s": mã, "k": loại, "d": dữ liệu gateway}`; bản iceberg chưa đóng chỉ giữ `nev` thay cho dòng thời gian `events`. Đệm đĩa: dưới 3 GB trống ở C: thì tạm dừng. Dừng: tạo `C:\GrokWork\flow_archive\STOP_FLOW`. Trạng thái `flow_rec_status.json` (30 s), log `flow_rec.log`. Chạy lại: `schtasks /Run /TN VPS-FlowRec`.
- **Sao lưu ngoài VPS (hằng ngày)**: task `VPS-FlowDailyZip` lúc 00:30 UTC+7 chạy `flow_daily_zip.py`: nén ngày hôm trước thành `FLOW_ARCHIVE_<YYYYMMDD>_v<N>.zip` (mỗi gói ≤ 17 MB, mở được riêng) vào `C:\GrokWork\mbo_vps\data\ready\`. **Dùng lại bộ tải lên có sẵn** `mbo_upload.py` (task `VPS-MboUpload`) gửi im lặng lên kênh Telegram lưu trữ riêng tư (kênh MBO), ghi `index.csv`, rồi chuyển sang `mbo_vps\sent\`. Không đọc/ghi token hay ID kênh. Không chạy bản `mbo_upload.py` thứ hai (cơ chế chống chạy đôi sẽ chặn); `STOP_UP` dừng cả MBO lẫn FLOW.
- **Log thành công/thất bại**: `C:\GrokWork\flow_archive\flow_daily.log` (`queued`, `UPLOAD_OK` kèm số gói, `UPLOAD_PENDING`, `FAIL`); trạng thái `flow_daily_state.json`. Kiểm tra: `findstr "UPLOAD_ FAIL" C:\GrokWork\flow_archive\flow_daily.log`. Gửi lại một ngày: xóa khóa ngày đó trong `flow_daily_state.json` rồi `schtasks /Run /TN VPS-FlowDailyZip`. Nếu bộ tải lên chết, gói chờ trong `data\ready`, job kiểm lại ở lần chạy sau.
- **Khôi phục**: tải mọi gói của ngày từ kênh (`index.csv` ghi tên file và id), giải nén vào một thư mục, giải nén `.gz`.
- **Đã làm một lần (09/12/2026)**: sao lưu FlowDb cũ (iceberg/liquidity 02–09/12, sweeps/stops/absorption 30/11 và 04/12) và bản trích csv lên kênh lưu trữ (2 gói `FLOW_HISTORY_...`).
- **Lưu ý đĩa**: C: còn ≈ 7 GB lúc đặt; theo dõi.
- **Sweeps/stops/absorption hiện không có**: stream đăng ký được nhưng recorder trong gateway (v1.13.5) không chạy từ 04/12 14:10, `flowRecs.cov` rỗng. Chưa sửa được nếu không khởi động lại API. Chi tiết: `nghien_cuu/iceberg_liquidity.md` mục 3.
- Kết quả nghiên cứu và lịch sử API: [`../nghien_cuu/iceberg_liquidity.md`](../nghien_cuu/iceberg_liquidity.md).

## 7. GOLD4 (31/12/2026)

Runner riêng cho 4 hệ vàng mới: S03_NOM01, W05, W21, S07. Magic 2026123101–04. Cài bằng `C:\GrokWork\gold4\install_gold4_task.ps1`. Tắt: `Stop-ScheduledTask GOLD4-Run` rồi dừng tiến trình `gold4_run.py`. Đổi dry-run/live bằng `dry_run` trong `gold4_config.json`, rồi khởi động lại task.

## 8. Cập nhật 31/12/2026 ~11:45 UTC+7
- **GOLD4 LIVE trên demo** (login 434592421): `dry_run=false`, `cap_lot=0.06`, lot S03_NOM01 0.01 / W05 0.02 / W21 0.02 / S07 0.01. WithOV `live_when_known`: trước 08:20 ET không lọc (không dùng giá tương lai), từ 08:20 ET mới áp hướng trôi đêm 18:00→08:20. Bản dry-run cũ: `C:\GrokWork\gold4\gold4_config.json.bak_dryrun`. 0.11 lot KHÔNG đạt ngân sách MC95 5% (equity ~12.136 USD, 5% ≈ 607 USD; MC95 bản live ≈ 91,6 điểm ⇒ tối đa ≈ 0,066 lot).
- **Tắt 4 hệ vàng cũ** (Anh duyệt 11:33): `disabled_systems` trong `he_config.json` = ["xs6", "g2", "x1", "xs7", "xs10"]. Magic: g2 2026112901, x1 2026112902, xs7 2026112906, xs10 2026112907. Lot không đổi. Backup: `he_config.json.bak_20261231_gold4`. Bật lại: bỏ tên khỏi danh sách rồi khởi động lại he_run (chỉ kill `he_run.py`, rồi `Start-ScheduledTask HE2911-Run`).
- **extra_trail** bỏ qua magic gold4: `extra_trail.overrides` = {"2026123101": {"off": true}, ... "2026123104": {"off": true}}. Không sửa code; các magic khác giữ nguyên.
- **Tự đăng nhập sau reboot**: VPS reboot bất ngờ 30/12 12:32; các task chỉ có trigger Logon (HE2911-MT5Demo, HE2911-Run, nhiều task tín hiệu/Telegram) không chạy đến khi có người đăng nhập RDP lúc 11:33 ngày 31/12. Đã bật tự đăng nhập Administrator bằng các khóa Winlogon (`AutoAdminLogon=1`, `DefaultUserName`, `DefaultDomainName`, `DefaultPassword`; mật khẩu KHÔNG ghi ở đây). Sao lưu khóa cũ: `C:\GrokWork\winlogon_backup_20261231.reg`. Chưa thử reboot thật. Grok Bot app tự chạy qua HKCU Run (`--opened-at-login`); terminal demo qua task HE2911-MT5Demo (Logon). Không thêm tự khởi động cho terminal real. GOLD4-Run có trigger Boot + Logon + lặp 5 phút.
- **Lưu ý**: `C:\Users\Administrator\AppData\Local\FxaurumRithmic\TickDb` không tồn tại; `he_run` báo `thieu_tickdb` cho XAU và US500 nên các hệ r5L còn bật không tạo được tín hiệu mới cho đến khi có lại TickDb.
