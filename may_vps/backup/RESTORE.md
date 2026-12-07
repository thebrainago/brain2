# Khôi phục VPS WIN-2A331NBQ5CQ

Tài liệu này để dựng lại hệ thống sau khi đăng nhập lại, khởi động lại, hoặc chuyển máy mới — **không mất cấu hình**. Script `restore.ps1` chạy lặp lại được (idempotent). Script **không** đặt lệnh, **không** đóng terminal đang mở, **không** khởi động lại máy.

Máy gốc: `WIN-2A331NBQ5CQ`, user `Administrator`, múi giờ SE Asia Standard Time (UTC+7, giờ Việt Nam).

## Có hai bản sao lưu

1. **Bản public (không bí mật)** — repo GitHub `thebrainago/brain2`, thư mục `may_vps/backup/`. Không chứa token Telegram, chat ID, mật khẩu, license. Dùng được để dựng lại script, task và EA; phải điền lại các giá trị bí mật bằng tay.
2. **Bản đầy đủ (có bí mật)** — file zip ngày tháng trong Google Drive, thư mục `VPS_backup` (riêng). Có `tg_config.json`, `tg_routes.json` (chat ID), `he_config.json` / `he_lots.json` (login demo), `license.key` Rithmic (nếu có), và cấu hình Fxaurum/Rithmic nhỏ. **Không** đưa zip này lên repo public.

Trên VPS, bản public được làm mới mỗi ngày lúc **03:00** (giờ Việt Nam) vào `C:\GrokWork\vps_backup\public_staging\`, kèm file trạng thái `C:\GrokWork\vps_backup\status\last_backup.json`. Task: `VPS-Backup`.

## Cài sẵn trên máy gốc (cần có lại nếu máy mới)

- Python 3.12 tại `C:\Program Files\Python312\python.exe` (gói: xem `requirements.txt`)
- MetaTrader 5 — **demo** hệ 29/11: `C:\Program Files\MetaTrader 5` (hash dữ liệu `D0E8209F77C8CF37AD8BF550E51FF075`)
- MetaTrader 5 EXNESS — tài khoản thật: `C:\Program Files\MetaTrader 5 EXNESS` (hash `53785E099C927DB68A545C249CDBCE06`)
- XM Global MT5: `C:\Program Files\XM Global MT5` (hash `BB16F565FAAA6B23A20C26C49416FF05`)
- Grok Bot: `C:\Program Files\Grok Bot`
- Fxaurum Platform (AppData Local), FxaurumRithmicApi (`Desktop\FxaurumRithmicApi_v1.13.5.exe`, ~124 MB — không nằm trong zip)
- UniKey (Startup)

**AutoAdminLogon không bật.** Sau reboot máy dừng ở màn hình đăng nhập Administrator. Phải đăng nhập tay thì các task `AtLogOn` mới chạy (engine, Telegram, HE2911, MT5 demo).

## Khôi phục nhanh

Mở PowerShell **trong phiên đăng nhập Administrator**:

```powershell
# Từ bản đầy đủ (giải nén zip Drive ra, ví dụ):
cd C:\GrokWork\vps_backup\full_staging
powershell -ExecutionPolicy Bypass -File .\restore.ps1 -FromFull -InstallPythonPackages

# Hoặc từ bản public (clone repo brain2):
cd <repo>\may_vps\backup
powershell -ExecutionPolicy Bypass -File .\restore.ps1 -InstallPythonPackages
```

Thêm `-WhatIf` để xem sẽ làm gì, không ghi file. Chạy lại script lần nữa vẫn an toàn (task đăng ký `-Force`, thư mục tạo `-Force`).

`restore.ps1` sẽ:

- Tạo `C:\GrokWork` và `C:\Users\Administrator\GrokWork`
- Copy script, config, state, EA, profile chart demo, `Common\Files\he2911`
- Cài gói Python nếu chỉ `-InstallPythonPackages`
- Đăng ký lại toàn bộ scheduled task hệ thống từ XML (bỏ qua Edge Update, Cốc Cốc)
- Báo những chỗ phải làm tay

## Việc phải làm tay (script không làm được)

1. **Đăng nhập Windows** Administrator (bắt buộc sau reboot).
2. Cài phần mềm còn thiếu (Python 3.12, ba bản MT5, Grok Bot, Fxaurum, Rithmic API).
3. **Đăng nhập MT5:**
   - Demo Exness trên `C:\Program Files\MetaTrader 5` (hệ 29/11, EA `BRAIN_XuLiLenh_r5L`).
   - Tài khoản **thật** trên `C:\Program Files\MetaTrader 5 EXNESS`. Chỉ đọc. **Không** đặt / đóng / sửa lệnh thật.
   - XM Global nếu vẫn dùng.
4. **Đăng nhập Fxaurum Platform và Rithmic API.** Bản đầy đủ chỉ có file cấu hình nhỏ + `license.key`; phiên đăng nhập và TickDb không sao lưu (quá nặng).
5. Nếu khôi phục từ bản **public**: điền lại
   - `C:\GrokWork\secrets\tg_config.json` và `C:\Users\Administrator\GrokWork\tg_config.json` (`bot_token`, `chat_id`)
   - `C:\GrokWork\common\tg_routes.json` (các `chat_id`)
   - `demo_login` trong `C:\GrokWork\he_2911\he_config.json` nếu bị che
6. Mở MT5 demo, compile EA nếu cần, gắn `MQL5\Experts\he2911\BRAIN_XuLiLenh_r5L` lên chart, nạp profile **Default** (đủ 12 hệ).
7. Mở Grok Bot, Edge nếu engine cần. Bật các task watchdog/engine khi RAM trống ≥ 300 MB. **Không** chạy Strategy Tester trên VPS 4 GB.
8. Windows Defender realtime đã tắt trên máy gốc để lấy RAM. Có thể tắt lại sau khi ổn định; không bắt buộc trên máy mới.

## Task Scheduler được khôi phục

Nhóm chính (không gồm Edge/Cốc Cốc):

- `HE2911-Run`, `HE2911-Watch`, `HE2911-MT5Demo` (chỉ mở bản demo)
- `HE-DailyReport` (07:30), `HE-DailyReport-Watch` (5 phút)
- `VPS-XauEngine`, `VPS-IdxEngine`, `VPS-GcFeed`, `VPS-EsFeed`
- `VPS-FxaLevels`, `VPS-FxaSupervisor`
- `VPS-Shadow13-GC`, `VPS-Shadow13-ES`
- `VPS-Av2Daemon`, `VPS-ZoneWatch`, `VPS-IdxAlerts`, `VPS-CfdQuotes`, `VPS-WatchdogXau`
- `VPS-TelegramSender`, `VPS-TelegramSender-ES`, `VPS-TelegramSender-Shadow13-GC`, `VPS-TelegramSender-Shadow13-ES`
- `VPS-TeleWatch`, `VPS-TgCmd`, `VPS-MacroFilter`
- `VPS-ZoneSnap-Asia/EU/US` (06:30 / 14:00 / 19:30), `VPS-IdxSnap-Asia/EU/US`
- `Grok-SyncTimeHttp`
- `VPS-Backup` (03:00 mỗi ngày — bản public local)

## Sao lưu hằng ngày

- Task `VPS-Backup` chạy `C:\GrokWork\vps_backup\vps_backup_daily.ps1` lúc 03:00 giờ Việt Nam, ưu tiên thấp. Nếu RAM trống < 300 MB thì bỏ qua và ghi lý do vào `status\last_backup.json`.
- Task này **không** tự đẩy lên GitHub hay Google Drive (VPS không giữ token git/Drive).
- Nên có thêm một routine phía Grok Bot (máy box) khoảng 03:15: kiểm tra VPS còn sống, đọc `last_backup.json`, kéo `public_staging` sang box, commit vào `may_vps/backup` nếu có thay đổi, và khi cần thì kéo zip đầy đủ lên Drive `VPS_backup`. Routine này **chưa tạo** — chỉ là gợi ý.

## Không nằm trong bản sao lưu

- Dữ liệu tick `C:\GrokWork\feeds\*.scid` (khoảng 25 MB, tự tải lại khi feed chạy)
- TickDb / BarDb / FlowDb của FxaurumRithmic (khoảng 54 MB)
- Runtime / WebView2 của RithmicUI Local (khoảng 26 MB)
- AppData của Grok Bot (`sand-secrets.json` và cache) — đăng nhập lại Grok Bot trên máy nếu cần
- File `FxaurumRithmicApi_v1.13.5.exe` trên Desktop (124 MB)
- Lịch sử giá / tester / bases của MT5
- Mật khẩu đăng nhập Windows (AutoAdminLogon không dùng)
- Lệnh đang mở trên tài khoản thật (không đụng)

## Kiểm tra sau khi khôi phục

- `Get-ScheduledTask HE2911-*,HE-DailyReport*,VPS-* | Format-Table TaskName,State`
- Demo 29/11 có EA trên chart, lot đúng (gấp 1,5 so với bản 29/11)
- Tin Telegram: kế hoạch phiên, lệnh “1”, đổi bias — thử gõ `1` trên kênh
- RAM trống ≥ 300 MB; không mở Strategy Tester
- Tài khoản thật: chỉ xác nhận còn đăng nhập, không gửi lệnh

## Loại trừ khỏi bản public (từ 2026-12-07)

Để repo GitHub không chứa bí mật, bản public **không** gồm: `BAN_GIAO_PRIVATE.md`, nhật ký gửi Telegram (`tg_sends.jsonl`, `tg_full.jsonl`, `tg_final.jsonl`, `tg_blocked.jsonl`), thư mục `logs` / `logs_trimmed` / `feeds` / `mbo_vps\sent` / dữ liệu tick nén, file `.zip` / `.gz`. Cột `chat_id` trong CSV được che; số tài khoản MT5 và email trong bản copy public được thay bằng `__REDACTED__`. File đầy đủ vẫn nằm ở zip Google Drive (riêng).