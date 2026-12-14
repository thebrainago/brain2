# VPS — bảng hệ thống

**Kiểm tra trên VPS lúc 2026-12-14 23:30 UTC+7** (chỉ đọc, đối chiếu với `he_config.json`, `he_lots.json`, `he_systems.py`, template EA, Task Scheduler). Chỉ mục: [`VPS_BAN_GIAO.md`](VPS_BAN_GIAO.md). Vận hành: [`VPS_VAN_HANH_HANG_NGAY.md`](VPS_VAN_HANH_HANG_NGAY.md). Dựng lại: [`VPS_DUNG_LAI_MAY_MOI.md`](VPS_DUNG_LAI_MAY_MOI.md).

## 1. Sổ demo: 16 hệ (Exness-MT5Trial7, chỉ DEMO; terminal `C:\Program Files\MetaTrader 5`)
12 hệ r5L qua `he_run.py` → EA `BRAIN_XuLiLenh_r5L` (magic `2026112901` + thứ tự trong `he_systems.py`); lot = lot sim × m (`lot_mult`=1,5; `m_demo.m`=1,9; giá trị cuối nằm ở `lot_override`, bản đồng bộ `he_lots.json`/`sets\*.set`). Trần lớp chung `he_layer`: vàng 0,38 lot, US500 11,4 lot; trailing rổ kích hoạt 1,5 ATR / nhả 1,0 ATR (magic 2026112901–2026112999).

| Hệ | Mã | Magic | Loại (theo `he_systems.py`) | Lot demo (`lot_override`) | Trailing từng lệnh (đã duyệt) |
|---|---|---|---|---|---|
| g2 | XAUUSDm | 2026112901 | rổ, gap 4 USD, tối đa 3, chốt rổ 2 | 0,05 | điểm: kích hoạt +5, kéo 1 |
| x1 | XAUUSDm | 2026112902 | rổ, gap 8, tối đa 4, chốt 4 | 0,03 | điểm: +5 / 1 |
| xs2 | XAUUSDm | 2026112903 | scalp SL 8 / TP 13, giữ 90 nến M1 | 0,17 | **không quản lý** |
| xs4 | XAUUSDm | 2026112904 | scalp SL 8 / TP 10, giữ 90 | 0,15 | không |
| xs6 | XAUUSDm | 2026112905 | scalp SL 10 / TP 13, giữ 90 | 0,15 | không |
| xs7 | XAUUSDm | 2026112906 | scalp SL 8 / TP 18, giữ 30 | 0,22 | không |
| xs10 | XAUUSDm | 2026112907 | scalp SL 10 / TP 18, giữ 30 | 0,22 | không |
| u13 | US500m | 2026112908 | rổ, gap 60 điểm, tối đa 3, chốt 6 | **3,17** | USD: kích hoạt +80 USD, nhả tối đa 10 USD, trên từng vị thế |
| u12 | US500m | 2026112909 | rổ, gap 60, tối đa 4, chốt 8 | 2,45 | điểm: +25 / 2 |
| u2 | US500m | 2026112910 | rổ, gap 60, tối đa 4, chốt 8 | 1,99 | điểm: +30 / 2 |
| up1 | US500m | 2026112911 | rổ, gap 60, tối đa 4, chốt 8 | 2,67 | điểm: +30 / 2 |
| up2 | US500m | 2026112912 | rổ, gap 60, tối đa 4, chốt 8 | 3,05 | điểm: +30 / 2 |
| V19 v1.03 (`V19_Risk`) | XAUUSDm | **20261219** | EA riêng + bộ lọc chế độ (Kaufman ER H1) | theo template `v19.tpl` | không |
| IBS US500 (`BRAIN_IBS_R6b`) | US500m | **20261220** | EA riêng; thoát khi D1 đóng cao hơn, tối đa 5 ngày | `ibs.tpl` | không |
| IBS vàng | XAUUSDm | **20261222** | cùng EA IBS | `ibs_xau.tpl` | không |
| DOW (`BRAIN_DOW`) | US500m | **20261230** | EA riêng, H1, `InpThu=1`, giữ 24 giờ | `dow.tpl` | không |

Đã đối chiếu: các magic trên khớp `he_systems.py` và `sets\*.tpl` (V19 20261219, IBS US500 20261220, IBS vàng 20261222, DOW 20261230). Mặc định trong mã nguồn `V19_Risk.mq5` (20261217) và `BRAIN_IBS_R6b.mq5` (20261205) **khác** giá trị thật; giá trị thật nằm trong template chart. EA13 v2 (20261214) đã gỡ.

**Chênh lệch cần biết:** bản giao việc ghi lot u13 = 3,34, nhưng `he_config.json`, `he_lots.json` và `u13.set` (`InpLot0`) hiện đều là **3,17**. Việc áp lot/trần mới cho x1/u13 (NV-002) còn chờ hai hệ hết lệnh; Anh cũng chưa trả lời chốt m = 1,9 hay 2. Khi nghi ngờ, **`he_config.json` trên VPS là sự thật**.

### Luật trailing từng lệnh hiện hành (`he_trail.py`, `trail_pertrade` trong `he_config.json`, `mode: live`, `dry_run: false`)
- Kích hoạt theo **đỉnh lãi từ lúc mở** (`arm_source: "peak"`, nến M1 + tick, trạng thái `he_2911\state\trail_pertrade_state.json`).
- g2/x1: kích hoạt +5, khoảng cách 1 (đơn vị giá). u13: kích hoạt +80 USD, nhả tối đa 10 USD. u12: 25 / 2. u2, up1, up2: 30 / 2.
- **Chỉ siết SL, không bao giờ đặt SL hoặc đóng ở mức lỗ** (SL ≥ giá vào + `sl_buf_pts`=2 point). Giá đã qua SL mục tiêu: chỉ đóng thị trường khi lãi hiện tại ≥ buffer. Không vào lại.
- Không quản lý: xs2/4/6/7/10, V19, IBS, DOW, magic 0 (lệnh tay). Tắt nhanh: `"trail_pertrade":{"mode":"off"}` (đọc lại ~20 s). Hoàn tác về ATR cũ: `*.bak_20261211_2200` (ghi chú trong [`VPS_HE_THONG.md`](VPS_HE_THONG.md)). **Đổi he_run/he_trail/EA trên demo cần Anh nói rõ.**

## 2. Task Scheduler (thư mục gốc `\`, user Administrator; XML xuất ở `../may_vps/backup/tasks/`)
Trạng thái ghi lúc 14/12 23:30 UTC+7. Mã kết quả: 0 = ổn, 267009 = đang chạy, 267011 = chưa chạy theo lịch, 267014 = bị dừng.

| Task | Script | Lịch | Việc | Trạng thái 14/12 |
|---|---|---|---|---|
| HE2911-Run | `he_2911\he_run.py` | khi đăng nhập | vòng chính 16 hệ (đọc futures + nến CFD → CSV tín hiệu → EA vào lệnh) | Running (pid 9044) |
| HE2911-Watch | `he_2911\he_watch.py` | đăng nhập + 5 phút | watchdog bật lại `he_run` | Running |
| HE2911-MT5Demo | `MetaTrader 5\terminal64.exe` | đăng nhập | mở terminal demo | Ready |
| Regime-Shadow | `regime\regime_shadow.py` | mỗi 1 phút | bộ lọc chế độ V19 (`block_V19.txt`) | Ready (267014 bình thường) |
| HE-DailyReport | `daily_report\daily_report.py` | 07:30 hằng ngày | báo cáo ngày | Ready |
| HE-DailyReport-Watch | `daily_report\daily_watch.py` | đăng nhập + 5 phút | canh báo cáo | Running |
| VPS-FxaSupervisor | `fxa\fxa_supervisor.py` | khởi động + đăng nhập | canh Fxaurum API, tự bật lại | **lỗi: WMI treo** |
| VPS-FxaLevels | `fxa\fxa_levels.py` | khởi động + đăng nhập | tường quyền chọn/GEX → `fxa_levels*.json` | Ready (đang chạy do supervisor) |
| VPS-GcFeed / VPS-EsFeed | `roll\gc_feed.py`, `es_feed.py` | khởi động + đăng nhập | feed GC/ES → `feeds\*.scid` | Ready (267011) |
| VPS-RithmicWatch | `watch\rithmic_watch.py` | khởi động + 2 phút | giám sát API/MBO | Running; status đứng 21:55 |
| VPS-FlowRec | `flow_archive\flow_rec.py` | khởi động + đăng nhập + 10 phút | ghi iceberg/liquidity GC/ES | Running (pid 13128), `paused_disk` |
| VPS-FlowDailyZip | `flow_archive\flow_daily_zip.py` | 00:30 | nén ngày trước → gói gửi Telegram lưu trữ | Ready, 0 |
| VPS-MboRec / VPS-MboUpload | `mbo_vps\mbo_rec.py`, `mbo_upload.py` | khởi động + đăng nhập | ghi MBO / tải lên kênh lưu trữ | MboRec Running nhưng `paused_disk` |
| VPS-XauEngine / VPS-IdxEngine | `engine\xau_engine.py`, `engine_ES\idx_engine.py` | khởi động + đăng nhập | engine tín hiệu vàng / SP500 | Ready (267011) |
| VPS-Shadow13-GC / -ES | `shadow_v13\{GC,ES}\shadow_engine.py` | khởi động + đăng nhập | engine bóng v13 | Ready (267011) |
| VPS-Av2Daemon | `alerts_v2\av2_daemon.py` | đăng nhập | engine cảnh báo v2 + bias | Running |
| VPS-ZoneWatch / VPS-WatchdogXau / VPS-IdxAlerts | `zonewatch\zonewatch.py`, `watch\watchdog.py`, `idx_alerts\idx_watchdog.py` | đăng nhập | cảnh báo chạm vùng / bất thường / SP500 | Running |
| VPS-CfdQuotes | `idx_alerts\cfd_quotes.py` | đăng nhập | giá CFD Exness + basis → `mt5_quotes.json` | Ready |
| VPS-MacroFilter | `macro_filter\macro_filter.py` | 05:30, 13:00 | vĩ mô → `latest.json` (chỉ ghi log) | Ready |
| VPS-ZoneSnap-Asia/EU/US | `zone_snapshot\zone_snapshot.py --session …` | 06:30; 13:00+14:00; 18:30+19:30 | kế hoạch phiên vàng | Ready |
| VPS-IdxSnap-Asia/EU/US | `idx_alerts\idx_zone_snapshot.py --session … --sym ES` | như trên | kế hoạch phiên SP500 | Ready |
| VPS-TelegramSender (+ -ES, -Shadow13-GC, -Shadow13-ES) | `Users\Administrator\GrokWork\tg_sender*.ps1` | đăng nhập + khởi động | gửi Telegram | Ready (267014/ngày cũ) |
| VPS-TeleWatch | `common\tele_watch.ps1` | đăng nhập + 5 phút | bật lại thành phần Telegram | Running |
| VPS-TgCmd | `tg_cmd\tg_cmd.py` | đăng nhập | trả lời "1" trong kênh | Running |
| VPS-Backup | `vps_backup\vps_backup_daily.ps1` | 03:00 hằng ngày (giới hạn 20 phút) | sao lưu public local | **267014, last_backup.json đứng 11/12** |
| VPS-LogRotate | `maintenance\rotate_logs.ps1` | 03:30 | xoay log | Ready, 0 |
| Grok-SyncTimeHttp | `logs\sync_time_http.ps1` | khởi động + 30 phút | đồng bộ giờ qua HTTP | Ready, 0 |
| VPS-GapNhoi-Real | `gap_nhoi\gap_nhoi.py` | — | **ĐÃ TẮT** (cấm tự động trên real) | Disabled — giữ nguyên |
| USOCoreWorkerHealth | exe trong `MetaQuotes Ltd\exness5setup` | đăng nhập | của bộ cài Exness | Ready |
(Task Cốc Cốc bị tắt, bỏ qua.) Sau reboot máy dừng ở màn hình đăng nhập (không AutoAdminLogon): các task "khi đăng nhập" chỉ chạy sau khi đăng nhập Administrator.

## 3. Tiến trình và phần mềm nền
- **`pythonw` ≈ 20 tiến trình** (mỗi task Python ở trên), **`terminal64` ×2**: demo `C:\Program Files\MetaTrader 5` (dữ liệu `...\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075`) và real `C:\Program Files\MetaTrader 5 EXNESS` (`53785E099C927DB68A545C249CDBCE06`, **chỉ xem**). Dữ liệu XM: `BB16F565FAAA6B23A20C26C49416FF05`.
- **Fxaurum Rithmic API** (`FxaurumRithmicApi_v1.13.5.exe`, gateway `ws://127.0.0.1:9001`; thư mục dữ liệu `C:\Users\Administrator\AppData\Local\FxaurumRithmic\{TickDb,BarDb,FlowDb,OptionsDb,gateway.log}`), RithmicUI (`...\Local\RithmicUI`), `C:\Program Files (x86)\Rithmic`. **Lưu ý 14/12:** lúc kiểm tra tiến trình API không còn trong danh sách và cổng 9001 không mở (xem [`VPS_TRANG_THAI.md`](VPS_TRANG_THAI.md)).
- **`flow_rec.py`** (pid 13128): ghi `C:\GrokWork\data\flow_archive\<ngày>\<GC|ES>_<loại>.jsonl`; trạng thái `flow_archive\flow_rec_status.json`; dừng bằng `flow_archive\STOP_FLOW`.
- Khác: Grok Bot (`C:\Program Files\Grok Bot`, 9 tiến trình, luôn chạy), UltraViewer, UniKey, qemu-ga, Virtio. Edge: **không chạy lúc kiểm tra** (quy tắc: không kill khi đang chạy).
- Python: `C:\Program Files\Python312\python.exe` 3.12.10. Gói (`requirements.txt`): metatrader5 5.0.6231, numpy 2.5.5, pandas 3.1.2, pip_system_certs 5.3, python-dateutil 4.0.0, tzdata 2026.6, websockets 17.4.

## 4. Cây thư mục (đầu vào, đầu ra, log)
`C:\GrokWork\` (tối đa 2 cấp). Không chép nội dung secrets/log lên git.

| Thư mục | Chứa | Đầu ra chính |
|---|---|---|
| `he_2911` | `he_run.py`, `he_config.json`, `he_trail.py`, `he_layer.py`, `he_lots.py/.json`, `he_systems.py`, `he_watch.py`, `se_*.py`, `restart_demo.ps1`, `sets\` (`*.set`, `*.tpl`), `state\`, `mql5\`, `README.md` | `he_run.log` (dòng LAYER 5 phút), `state\trail_pertrade_state.json` |
| `common` | `alert_fmt.py`, `short_msg.py`, `tg_route.py`, `tpsl_rules.json`, `regime_config.json`, `sess_times.py`, `tele_watch.ps1`, `hedge_guard.*` | `tg_full.jsonl` (mọi tin, đầy đủ), `tg_final/tg_sends/tg_blocked.jsonl`, `trail_pertrade.jsonl`, `m1_shadow.jsonl`, `regime_*.json*`, `tele_watch.log` |
| `alerts_v2` | `av2.py`, `av2_daemon.py`, `bias_sm.py`, `HUONG_DAN_THONG_BAO.md` | `av2.log`, `av2_daemon.log` |
| `watch` | `watchdog.py`, `rithmic_watch.py` | `bias.json`, `plan.json`, `state.json`, `status.json`, `rithmic_watch_status.json`, `alerts.jsonl` |
| `fxa` | `fxa_supervisor.py`, `fxa_levels.py`, `fxa_lib.py`, `fxa_autoopen.ps1` | `supervisor.log`, `fxa_levels.log`, `..\fxa_levels.json`, `walls.txt`, `walls_history\` |
| `engine`, `engine_ES`, `shadow_v13`, `zonewatch`, `zone_snapshot`, `idx_alerts`, `macro_filter`, `tg_cmd`, `tg_outbox` | engine và Telegram | `engine_*.csv/json`, `mt5_quotes.json`, `latest.json` |
| `flow_archive`, `mbo_vps`, `roll`, `feeds`, `data` | ghi và gửi order flow, feed | `flow_rec_status.json`, `flow_daily.log`, `feeds\*.scid` |
| `vps_backup` | `export_public.ps1`, `vps_backup_daily.ps1`, `restore.ps1`, `pack_full.ps1`, `RESTORE.md` | `public_staging\`, `status\last_backup.json`, `status\last_secret_scan.txt` |
| `anh_review_ro` | công cụ **chỉ đọc** xem tài khoản real, `hedge_guard.py` (đã hết hạn 10/12; chỉ chạy khi Anh yêu cầu) | — |
| `secrets`, `BAN_GIAO_PRIVATE.md` | **bí mật / riêng tư, KHÔNG đọc, KHÔNG lên git** | — |
| `regime`, `orderflow_v15`, `research_live`, `gb23`, `chk_16he`, `real_dca`, `gap_nhoi`, `maintenance`, `logs`, `sysentry`, `fallback_dev`, `trail16_ro`, `walls_history` | phụ trợ / thử nghiệm | `logs\sync_time_http.log`, `logs\rithmic_watch.log` |
| `backup_2026120*` | bản sao tay cũ trước khi vá (có thể dọn khi cần chỗ) | — |
| `tmp_*.py`, `tmp_*.ps1` | script lẻ (một số **có đường đọc/ghi MT5**: đọc kỹ, không chạy bừa) | — |

Thư mục khác: `C:\Users\Administrator\GrokWork\` (`tg_sender*.ps1`, `tg_config.json` **bí mật**, trạng thái gửi), `C:\Users\Administrator\tgp\` (file `REVERT_*.txt` hoàn tác và việc tạm).

## 5. Hệ thống phụ
- **Telegram:** xem mục 2 [`VPS_VAN_HANH_HANG_NGAY.md`](VPS_VAN_HANH_HANG_NGAY.md).
- **Order flow (iceberg/liquidity):** `flow_rec` → gói ngày 00:30 → kênh lưu trữ Telegram (chi tiết [`VPS_HE_THONG.md`](VPS_HE_THONG.md) mục 6). Sweeps/stops/absorption: recorder trong gateway không chạy từ 04/12.
- **Bộ lọc chế độ V19:** `Regime-Shadow` mỗi phút ghi `MQL5 Common\Files\regime\block_V19.txt`; thiếu/cũ > 7 phút = cho phép.
- **Sao lưu:** public local 03:00; đẩy lên git là routine của bot (mỗi 3 ngày 03:15); bản đầy đủ có bí mật nằm trong Google Drive `VPS_backup` (riêng, tạo bằng `pack_full.ps1`).
