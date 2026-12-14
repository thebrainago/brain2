# VPS — dựng lại trên máy mới (hoặc phục hồi sau sự cố)

**Soạn 2026-12-14 23:50 UTC+7** từ kiểm kê trực tiếp trên `WIN-2A331NBQ5CQ`. Bổ sung cho [`../may_vps/backup/RESTORE.md`](../may_vps/backup/RESTORE.md) (tài liệu sao lưu gốc, vẫn đúng). Chỉ mục: [`VPS_BAN_GIAO.md`](VPS_BAN_GIAO.md). Bảng hệ thống: [`VPS_BANG_HE_THONG.md`](VPS_BANG_HE_THONG.md). Vận hành: [`VPS_VAN_HANH_HANG_NGAY.md`](VPS_VAN_HANH_HANG_NGAY.md).

Nguyên tắc: **không có bí mật nào trong repo**. Mọi bí mật dựng lại từ nơi cất (mục 9). Chỉ dựng **DEMO**; tài khoản real chỉ cài terminal để xem, không gắn EA, không chạy gì tự động.

## 0. Yêu cầu máy
- Windows 10/11 hoặc Server, 4 GB RAM (tối thiểu), **ổ C: ≥ 60 GB** (máy cũ 29,9 GB đã gần đầy: feed, TickDb, flow archive tăng liên tục), múi giờ **SE Asia Standard Time (UTC+7)**, user `Administrator`, đăng nhập bằng tay sau mỗi lần khởi động (không AutoAdminLogon). Đủ RAM trống ≥ 300 MB khi chạy; **không** chạy Strategy Tester trên VPS 4 GB.
- Giữ nguyên đường dẫn `C:\GrokWork` và `C:\Users\Administrator\GrokWork` (script gắn cứng đường dẫn).

## 1. Thứ tự dựng (làm lần lượt, tick từng bước)
1. **Cài Python 3.12.10 (64-bit)** vào `C:\Program Files\Python312` (tích "Add to PATH" tùy ý; task gọi đường dẫn đầy đủ `C:\Program Files\Python312\pythonw.exe`).
2. **Cài gói Python** (phiên bản đã chạy ổn ở `../may_vps/backup/requirements.txt`):
   ```powershell
   & 'C:\Program Files\Python312\python.exe' -m pip install -r requirements.txt
   # metatrader5==5.0.6231 numpy==2.5.5 pandas==3.1.2 pip_system_certs==5.3 python-dateutil==4.0.0 tzdata==2026.6 websockets==17.4
   ```
3. **Cài MetaTrader 5 (Exness)** vào **`C:\Program Files\MetaTrader 5`** (đường dẫn exe bắt buộc: `C:\Program Files\MetaTrader 5\terminal64.exe`) — terminal **demo**. Đăng nhập tài khoản demo Exness (server `Exness-MT5Trial7`; login/mật khẩu nằm ở nơi cất mục 9). Mọi script phải **ghim đúng terminal này và kiểm `login == demo_login`** trong `he_config.json`.
   - Terminal real (chỉ xem): cài riêng **`C:\Program Files\MetaTrader 5 EXNESS`**, đăng nhập tài khoản real bằng tay; **không** gắn EA.
   - XM Global MT5: tùy chọn, chỉ cho backtest/đo phí.
4. **Chép `C:\GrokWork` từ bản sao lưu**
   - Bản **đầy đủ có bí mật** (Google Drive, thư mục `VPS_backup`, zip theo ngày — tạo bởi `pack_full.ps1`): giải nén ra `C:\GrokWork\vps_backup\full_staging`.
   - Hoặc bản **public** từ git: clone `https://github.com/thebrainago/brain2`, dùng `may_vps\backup` (không có token/chat ID/login; phải điền lại bước 7).
5. **Chạy khôi phục tự động** (chạy lại nhiều lần an toàn; không đặt lệnh, không reboot):
   ```powershell
   # từ bản đầy đủ
   cd C:\GrokWork\vps_backup\full_staging
   powershell -ExecutionPolicy Bypass -File .\restore.ps1 -FromFull -InstallPythonPackages -WhatIf   # xem trước
   powershell -ExecutionPolicy Bypass -File .\restore.ps1 -FromFull -InstallPythonPackages
   # từ bản public
   cd <clone>\may_vps\backup
   powershell -ExecutionPolicy Bypass -File .\restore.ps1 -InstallPythonPackages
   ```
   Script tạo thư mục, chép script/cấu hình/EA/profile, và **đăng ký lại task từ XML**. Lưu ý: `restore.ps1` đo RAM bằng `Get-CimInstance`; nếu WMI treo thì sửa dòng đó sang `Get-Counter`.
6. **Đăng ký task Scheduler** (nếu cần làm tay hoặc làm lại từng cái): XML đã xuất đầy đủ ở [`../may_vps/backup/tasks/`](../may_vps/backup/tasks/) (42 file, **không có bí mật**: chỉ lệnh, lịch, user). Lệnh mẫu cho một task:
   ```powershell
   $x = Get-Content .\tasks\HE2911-Run.xml -Raw
   Register-ScheduledTask -TaskName 'HE2911-Run' -Xml $x -User 'Administrator' -Force
   ```
   Làm theo thứ tự: (1) `HE2911-MT5Demo`; (2) Fxaurum/Rithmic + `VPS-FxaSupervisor`, `VPS-FxaLevels`, `VPS-GcFeed`, `VPS-EsFeed`, `VPS-RithmicWatch`, `VPS-FlowRec`, `VPS-MboRec`, `VPS-MboUpload`, `VPS-FlowDailyZip`; (3) engine: `VPS-XauEngine`, `VPS-IdxEngine`, `VPS-Shadow13-GC/ES`, `VPS-Av2Daemon`, `VPS-ZoneWatch`, `VPS-WatchdogXau`, `VPS-IdxAlerts`, `VPS-CfdQuotes`, `VPS-MacroFilter`, `Regime-Shadow`; (4) Telegram: `VPS-TelegramSender*`, `VPS-TgCmd`, `VPS-TeleWatch`, `VPS-ZoneSnap-*`, `VPS-IdxSnap-*`; (5) `HE2911-Run`, `HE2911-Watch`, `HE-DailyReport(+Watch)`; (6) `VPS-Backup` (`install_backup_task.ps1`), `VPS-LogRotate`, `Grok-SyncTimeHttp`. **Không** đăng ký `VPS-GapNhoi-Real` (đã tắt có chủ đích), không đăng ký task Edge/Cốc Cốc. Bước (5) chỉ chạy sau khi feed (2) và MT5 demo (1) đã sống. Danh sách lịch đầy đủ: [`VPS_BANG_HE_THONG.md`](VPS_BANG_HE_THONG.md) mục 2.
7. **Điền lại bí mật** (nếu khôi phục từ bản public): `C:\GrokWork\secrets\tg_config.json` và `C:\Users\Administrator\GrokWork\tg_config.json` (token bot, chat id), `C:\GrokWork\common\tg_routes.json` (các chat id), `demo_login` trong `he_2911\he_config.json`. Xem mục 9 để biết lấy ở đâu. **Không** dán chúng vào git hay chat.
8. **Gắn EA trên demo:** mở MT5 demo, biên dịch nếu cần `MQL5\Experts\he2911\BRAIN_XuLiLenh_r5L.mq5` (và `cuoi_tuan\V19_Risk`, `BRAIN_IBS_R6b`, `BRAIN_DOW`), nạp profile **Default** (đủ 12 hệ r5L + các EA riêng theo template trong `he_2911\sets\*.tpl`), bật AutoTrading. Launcher `he_2911\HE2911_Launcher` tự từ chối nếu tài khoản không phải demo. **Cần Anh đồng ý** trước khi bật giao dịch tự động trên máy mới.
9. **Telegram:** xem mục 6. **Fxaurum/Rithmic:** xem mục 7. Hai việc này cần Anh (mật khẩu, bot token).

## 2. Cấu hình chủ chốt (giá trị nằm trong `he_2911\he_config.json`; có mẫu public trong `../may_vps/backup/grokwork/he_2911/`)
`mode: live`, `symbols {XAU: XAUUSDm, US500: US500m}`, `gc_contracts`/`es_contracts` (hợp đồng GC/ES đang giao dịch, **đổi khi roll**), `poll_s: 10`, `stale_s: 150`, `lot_mult: 1,5`, `m_demo.m: 1,9`, `lot_override` (lot cuối từng hệ), `layer` (trần 0,38 vàng / 11,4 US500), `trail_pertrade` (mục trailing trong [`VPS_BANG_HE_THONG.md`](VPS_BANG_HE_THONG.md)). Mẫu trailing: `../may_vps/backup/grokwork/he_2911/trail_pertrade_REC_20261211.json`.

## 3. Việc phải làm tay (script không làm được)
Đăng nhập Windows Administrator · đăng nhập MT5 demo (và real nếu muốn xem) · đăng nhập Fxaurum Platform + Rithmic · đặt Grok Bot (xem mục 8) · bật Defender realtime tùy ý (máy cũ tắt để lấy RAM).

## 4. Dữ liệu KHÔNG có trong bản sao lưu (phải tải/ghi lại hoặc chấp nhận mất)
`TickDb/BarDb/FlowDb` của FxaurumRithmic (nặng, ghi lại dần), `feeds\*.scid`, `data\flow_archive` (đã gửi lên kênh Telegram lưu trữ theo ngày/gói; cách khôi phục: [`VPS_HE_THONG.md`](VPS_HE_THONG.md) mục 6), file `FxaurumRithmicApi_v1.13.5.exe` (124 MB, nằm Desktop), lịch sử giá MT5, AppData của Grok Bot, lệnh đang mở trên real.

## 5. Dựng lại chỉ số máy (để so sánh)
- Python 3.12.10; ≈ 20 tiến trình `pythonw`; 2 `terminal64` (demo + real). Tên máy mới không quan trọng.
- Thư mục dữ liệu MT5 demo hiện có hash `D0E8209F77C8CF37AD8BF550E51FF075`; **máy mới sẽ có hash khác** — sửa mọi đường dẫn `...\Terminal\<hash>\` trong script (`grep` hash cũ trong `C:\GrokWork`) hoặc để `restore.ps1` sinh lại (`mt5_demo/terminals.tsv`).

## 6. Telegram (con trỏ)
- Hai kênh: **the brain-xau** (vàng), **the brain-sp500** (SP500) + một kênh lưu trữ riêng (MBO/flow). Bot Telegram tạo bởi Anh qua BotFather.
- **Nơi cất bí mật:** token bot + chat ID nằm trong 3 file trên VPS (mục 1.7) **và** bản đầy đủ trong zip Drive `VPS_backup`; Anh còn token ở BotFather của chính Anh. Chat ID lấy bằng cách nhắn bot rồi `getUpdates` — chỉ làm khi Anh đồng ý và không in ra chat.
- Kiểm sau khi dựng: **không gửi tin thử**. Chờ tin kế hoạch phiên thật (06:30 / 14:00 / 19:30) hoặc Anh gõ "1" trong kênh. Xem `common\tele_watch.log` và `tg_full.jsonl`.

## 7. Rithmic / Fxaurum (con trỏ)
- Cần: gói Fxaurum Platform (`...\AppData\Local\Fxaurum\platform`), `FxaurumRithmicApi_v1.13.5.exe`, Rithmic (`C:\Program Files (x86)\Rithmic`, RithmicUI). Giấy phép `license.key` (trong `FxaurumRithmic\`) và tài khoản Rithmic: **bản đầy đủ chỉ giữ file cấu hình nhỏ + license**; mật khẩu Rithmic do **Anh nhập tay**.
- Phục vụ gateway `ws://127.0.0.1:9001`; kiểm: `netstat -ano | findstr :9001` thấy LISTENING, `gateway.log` ghi mỗi phút, `watch\state.json` có `last_tick` mới.
- **Không đọc/in** `E:\api.txt`, file `.dat`, `license.key`, bí mật RithmicUI. Chi phí Rithmic ≈ 350.000đ/tháng.
- Lịch sử API và các hạn chế đã biết (recorder sweeps/stops/absorption hỏng từ 04/12): [`../nghien_cuu/iceberg_liquidity.md`](../nghien_cuu/iceberg_liquidity.md).

## 8. Grok Bot trên VPS (cho tài khoản mới)
Grok Bot (`C:\Program Files\Grok Bot`, luôn chạy) là cửa sổ làm việc của bot VPS. Tài khoản mới đăng nhập lại Grok Bot trên máy, rồi: đọc [`VPS_BAN_GIAO.md`](VPS_BAN_GIAO.md), tạo 3 routine (mục 4 của [`VPS_VAN_HANH_HANG_NGAY.md`](VPS_VAN_HANH_HANG_NGAY.md)), cấp lại quyền chạy lệnh trên VPS cho dự án giao dịch (do Anh duyệt trong app). Không kill Grok Bot, Edge, MT5.

## 9. Nơi cất bí mật (chỉ tên chỗ, không có giá trị)
| Thứ | Nằm ở đâu |
|---|---|
| Token bot Telegram, chat ID | `C:\GrokWork\secrets\tg_config.json`, `C:\Users\Administrator\GrokWork\tg_config.json`, `C:\GrokWork\common\tg_routes.json`; BotFather của Anh; zip đầy đủ Drive `VPS_backup` |
| Login/mật khẩu MT5 demo, real | lưu trong từng terminal MT5; sổ riêng `D:\BAN_GIAO_PRIVATE.md` và `C:\GrokWork\BAN_GIAO_PRIVATE.md` (có số tài khoản, không có mật khẩu) |
| `demo_login` | `he_2911\he_config.json` (bản public che bằng `__REDACTED__`) |
| Rithmic/Fxaurum | trong phần mềm + `license.key`; Anh nhập tay |
| Đăng nhập web (Muse, v.v.) | vault Grok Bot |
| GitHub | tài khoản `thebrainago`; bot đẩy qua clone sạch trên box |

## 10. Danh sách kiểm tra sau khi dựng
- [ ] `Get-ScheduledTask | ? TaskName -like 'VPS-*' | ft TaskName,State` — các task nền ở Running/Ready, `VPS-GapNhoi-Real` **Disabled**.
- [ ] `netstat -ano | findstr :9001` LISTENING; `watch\state.json` có tick < 2 phút (giờ giao dịch).
- [ ] `he_run.log` có dòng `LAYER` mới; `he_config.json`: `mode live`, `demo_login` đúng; MT5 demo đã đăng nhập và AutoTrading bật; EA có trên chart; **terminal real không có EA**.
- [ ] `C:\Program Files\MetaTrader 5\terminal64.exe` đúng đường dẫn; mọi script ghim terminal này và kiểm login.
- [ ] `trail_pertrade.mode` đúng ý Anh (`live` đang áp bộ điểm/USD; muốn thận trọng cho máy mới: `shadow`).
- [ ] Telegram: có tin kế hoạch phiên đúng giờ; "1" trả lời; **không** gửi thử.
- [ ] `flow_rec` ghi (`flow_rec_status.json` `state: running`), C: trống ≥ 3 GB.
- [ ] `VPS-Backup` chạy tay một lần và `last_backup.json` `ok: true`, `last_secret_scan.txt` `HIT_COUNT=0`.
- [ ] Routine của bot đã tạo; [`VPS_TRANG_THAI.md`](VPS_TRANG_THAI.md) cập nhật giờ.
