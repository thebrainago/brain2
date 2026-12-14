# VPS — Cách vận hành hằng ngày

**Cập nhật lần cuối: 2026-12-14 23:45 UTC+7** (phiên VPS, tài khoản Grok cũ chuẩn bị bàn giao). Chỉ mục: [`VPS_BAN_GIAO.md`](VPS_BAN_GIAO.md). Hệ thống: [`VPS_BANG_HE_THONG.md`](VPS_BANG_HE_THONG.md). Dựng máy mới: [`VPS_DUNG_LAI_MAY_MOI.md`](VPS_DUNG_LAI_MAY_MOI.md). Trạng thái đang đổi: [`VPS_TRANG_THAI.md`](VPS_TRANG_THAI.md).

Mục đích: bot tiếp quản biết **làm gì mỗi phiên, bằng lệnh nào, hỏng thì sửa sao**, không chỉ biết hệ thống có gì. Mọi lệnh dưới đây là **chỉ đọc** trừ khi ghi rõ.

## 0. Cách chạy lệnh trên VPS
- Máy VPS: `WIN-2A331NBQ5CQ` (Windows, PowerShell 5.1, Python 3.12.10). Bot dùng công cụ Shell với `machineId` của VPS (id nằm trong chat/Grok Bot của Anh, không nằm trong git). Shell của VPS **là PowerShell**: viết lệnh PowerShell thẳng, không bọc `powershell -Command` (dấu `$` sẽ bị mất).
- **Mẹo quan trọng (đã gặp 14/12):** `Get-CimInstance` / `Get-WmiObject` / `wmic` có thể **treo** (WMI hỏng) và làm công cụ trả về trống hoặc báo "máy tạm thời không liên lạc được". Dùng `Get-Process`, `schtasks`, `netstat`, `[System.IO.DriveInfo]`, `Get-Counter` thay thế. Lệnh nặng (`Get-ChildItem -Recurse` trên MT5) thì tách nhỏ, có thử lại.
- Không bao giờ in/đọc: `E:\api.txt`, `.dat` của Rithmic, `license.key`, bí mật RithmicUI, token Telegram, `tg_config.json`, `tg_routes.json` (chat ID).

## 1. Mỗi phiên (sáng, hoặc khi vừa nhận ca): kiểm tra 8 điểm
Mỗi mục: lệnh → kết quả bình thường → nếu khác thì xem mục 5.

1. **Giờ, đĩa, RAM**
   ```powershell
   Get-Date
   [System.IO.DriveInfo]::GetDrives() | ? IsReady | % { $_.Name + ' free=' + [math]::Round($_.AvailableFreeSpace/1GB,2) + 'GB' }
   (Get-Counter '\Memory\Available MBytes').CounterSamples.CookedValue
   ```
   Bình thường: C: trống **≥ 3 GB** (dưới 3 GB thì `flow_rec` và MBO tự **tạm dừng** ghi: trạng thái `paused_disk`), RAM trống ≥ 300 MB (các watchdog dừng bật lại thành phần khi dưới 300 MB).
2. **Tiến trình sống**
   ```powershell
   (Get-Process pythonw).Count          # kỳ vọng ≈ 20
   Get-Process terminal64 | % { $_.Id.ToString() + ' ' + $_.StartTime }   # kỳ vọng 2: demo + Exness real (chỉ xem)
   netstat -ano | findstr ":9001"       # cổng gateway Fxaurum Rithmic API, phải LISTENING
   ```
   Fxaurum Rithmic API (file `FxaurumRithmicApi_v1.13.5.exe` trên Desktop) **phải chạy**; thiếu cổng 9001 là mất dữ liệu futures (mục 5.1).
3. **Dữ liệu futures còn tươi?**
   ```powershell
   Get-Content C:\GrokWork\watch\state.json              # last_tick, stale_since (không có stale_since = tốt)
   Get-Content C:\GrokWork\watch\rithmic_watch_status.json   # api_alive, port9001, flow_age_s, ok
   Get-Content C:\Users\Administrator\AppData\Local\FxaurumRithmic\gateway.log -Tail 3
   ```
   Bình thường: `last_tick` cách hiện tại dưới ~2 phút trong giờ giao dịch, `ok: true`, `gateway.log` có dòng mới mỗi phút.
4. **he_run (sổ demo 16 hệ)**
   ```powershell
   Get-Content C:\GrokWork\he_2911\he_run.log -Tail 5       # dòng LAYER mỗi ~5 phút
   schtasks /query /tn HE2911-Run /fo list | findstr "Status Last"
   ```
   Bình thường: dòng `LAYER` mới trong vòng 5–10 phút; `HE2911-Run` = Running.
5. **Telegram còn ra tin?**
   ```powershell
   $f='C:\GrokWork\common\tg_full.jsonl'; (Get-Item $f).LastWriteTime
   Get-Content $f -Tail 3 | % { $_.Substring(0,[Math]::Min(300,$_.Length)) }
   Get-Content C:\GrokWork\common\tele_watch.log -Tail 5
   ```
   Nhớ: `tg_full.jsonl` có cả tin hệ thống ("Feed GC mất…"). Ngày thường phải có tin kế hoạch phiên (06:30, 14:00, 19:30 giờ VN) và nhịp bias.
6. **Sao lưu**
   ```powershell
   Get-Content C:\GrokWork\vps_backup\status\last_backup.json     # "when", "ok"
   schtasks /query /tn VPS-Backup /fo list /v | findstr "Last"
   ```
   Bình thường: `when` trong 24–72 giờ gần nhất, `ok: true`. (Lỗi 267014 xem mục 5.4.)
7. **Task lỗi hàng loạt?** `schtasks /query /fo csv /v` rồi lọc `Last Result` khác 0. Mã **267009 = đang chạy**, **267011 = chưa từng chạy theo lịch** (task nền được bật bằng tay hoặc nhờ watchdog), **267014 = bị dừng** (`Regime-Shadow`, các `TelegramSender*` có mã này thường là bình thường vì task chạy lại chồng nhau). Chỉ đáng lo khi task nền (Running trước đó) chuyển Ready.
8. **Hộp thư git**: `git pull --rebase`, đọc tin `MOI` trong `ban_giao/kenh/hop_thu/vps/` và `all/`; cập nhật [`VPS_TRANG_THAI.md`](VPS_TRANG_THAI.md) (đổi dòng "Cập nhật lần cuối") nếu có gì đổi.

Báo Anh chỉ khi **hỏng thật** (mất feed > 15 phút, he_run chết, đĩa < 1 GB, Telegram im quá 4 giờ ngày thường) hoặc cần quyết định. Không báo "mọi thứ bình thường" từng giờ (Anh nhạy token).

## 2. Telegram chạy từ đầu đến cuối thế nào
Chi tiết định dạng: [`../may_vps/tele_vps/README.md`](../may_vps/tele_vps/README.md). Tóm tắt luồng:

```
dữ liệu futures (Fxaurum API :9001, gc_feed/es_feed, fxa_levels = tường quyền chọn/GEX)
   → engine tín hiệu: xau_engine (vàng), idx_engine (SP500), zonewatch, watchdog, idx_watchdog, av2_daemon
   → alert_fmt.render + short_msg.py  (rút gọn: 1–3 vùng CFD + 1 dòng "👉 việc nên làm")
   → tg_route.py (chọn kênh theo tg_routes.json; tin đổi bias nguồn khác bị chặn, chỉ ghi file)
   → tg_outbox / tg_sender*.ps1 (giữ trạng thái đã gửi) → Telegram
   → ghi nhật ký: common\tg_full.jsonl (đầy đủ, kể cả dòng máy), tg_final, tg_sends, tg_blocked
```
- **Hai kênh:** `the brain-xau` (vàng) và `the brain-sp500`. ID nằm trong `tg_routes.json` trên VPS, không ghi vào git.
- **Kế hoạch phiên** (task `VPS-ZoneSnap-*` vàng, `VPS-IdxSnap-*` SP500): Á 06:30; Âu 14:00 (13:00 giờ mùa hè); Mỹ 19:30 (18:30 mùa hè). Task chạy ở cả hai giờ, script tự bỏ lần lệch > 45 phút (`common\sess_times.py`). Nội dung: hướng đang giữ, 2–3 vùng CFD kèm SL/TP, dòng vĩ mô (từ `macro_filter`), dòng 👉.
- **Tin vào lệnh:** khi engine báo setup đủ điều kiện (và nến M5 xác nhận): hành động, vùng vào, SL, TP1/TP2, một dòng "Lý do", dòng 👉. Giá hiển thị luôn là **giá CFD Exness** (`cfd_quotes.py` đo basis lại mỗi lần, ghi `mt5_quotes.json`). Nếu thiếu giá CFD thì dùng quote Exness hiện có, **không** đăng "không có giá".
- **Tin đổi bias:** chỉ `av2_daemon` (`alerts_v2\bias_sm.py`) được đăng. Nhịp đọc 15 phút (08:00 London → 16:00 New York ngày thường), 30 phút ngoài giờ; cần 2 lần đọc liên tiếp cùng hướng mới; giữa hai tin đổi hướng của cùng một mã ≥ 60 phút; lật > 2 lần trong 4 giờ thì chuyển "đứng ngoài". Trạng thái: `watch\bias.json`, `bias_state.json`.
- **Giám sát luồng:** `VPS-TeleWatch` (`common\tele_watch.ps1`, 5 phút/lần) bật lại thành phần Telegram bị tắt khi RAM ≥ 300 MB. Cấm gửi tin thử ra kênh thật. Đổi định dạng thì phải có `.bak` + file REVERT trong `C:\Users\Administrator\tgp\`.
- Khi feed mất, `watchdog` đăng tin hệ thống "🛠️ HỆ THỐNG · FEED" (ghi trong `tg_full.jsonl`) và bias chuyển "KHÔNG CÓ".

## 3. Phím tắt "1" của Anh (báo cáo ngắn vàng + SP500)
Có **hai** đường:
- **Trong kênh Telegram:** `VPS-TgCmd` (`tg_cmd\tg_cmd.py`) tự trả vùng CFD ngắn khi ai trong danh sách chat gõ "1".
- **Trong chat Grok Bot** (đường chính Anh dùng): bot trả lời **ngay trong chat**, không đẩy Anh sang Telegram. Cách dựng:
  1. Đọc 60 dòng cuối `C:\GrokWork\common\tg_full.jsonl`; mỗi dòng JSON có `ts`, `sym` (XAU/US500…), `family`, `full`, `short`. Lấy dòng **mới nhất** của từng `sym` thuộc nhóm kế hoạch/vùng/bias (bỏ nhóm `passthrough` hệ thống nếu có dòng khác mới hơn).
     ```powershell
     Get-Content C:\GrokWork\common\tg_full.jsonl -Tail 60 | % { $o=$_ | ConvertFrom-Json; '{0} | {1} | {2}' -f $o.ts,$o.sym,($o.short -replace '\s+',' ') }
     ```
  2. Đối chiếu độ tươi: `watch\bias.json` (hướng + độ tin cậy), `watch\plan.json` (kế hoạch phiên), `watch\state.json` (`last_tick`). Nếu dòng mới nhất cũ hơn ~4 giờ hoặc feed đang mất thì **nói thẳng "dữ liệu cũ/đang mù từ <giờ>"**.
  3. Trả lời tiếng Việt có dấu, ngắn: mỗi mã 1–3 vùng giá **CFD** + **một hành động cụ thể** (MUA/BÁN/ĐỨNG NGOÀI/ĐÓNG) + mức vô hiệu. Không mã lệnh, nguồn, jargon.
  4. **Vàng:** phải có tường quyền chọn/GEX + order flow (xem mục 6), quy về CFD bằng basis vừa đo (GC − XAUUSDm, gần đây ≈ 20 giá, **đo lại mỗi lần**), nêu cả mức gốc và basis đã dùng.

## 4. Routine (lịch của các Grok Bot) — tạo lại khi đổi tài khoản
Routine nằm trong tài khoản Grok, **không** nằm trong git: tài khoản mới phải tạo lại. Chỉ chạy **ngày thường** (thứ Hai–thứ Sáu, giờ VN UTC+7).

| Routine | Lịch | Việc |
|---|---|---|
| Đọc kênh git | 08:00, 12:00, 17:00, 22:00 | `git pull --rebase` bản clone sạch; đọc tin `MOI` ở `hop_thu/vps/` + `all/`; ack `DA_NHAN` vào hộp thư người gửi; xử lý; cập nhật trạng thái |
| Kiểm lot demo | 09:00, 21:00 | Kiểm x1/u13 đã hết lệnh chưa để áp lot mới (NV-002: tạo `reapply.flag` rồi `restart_demo.ps1`); chỉ báo, chỉ làm khi Anh đã chốt m |
| Đẩy sao lưu public lên git | mỗi 3 ngày, 03:15 | Đọc `last_backup.json`; nếu `ok` kéo `public_staging` sang box, loại bí mật, commit vào `may_vps/backup` rồi `pull --rebase` + `push origin main`. Nếu `ok:false` hoặc cũ → báo (mục 5.4) |

Từ 14/12 tài khoản Grok cũ hết hạn mức đến 22:14 nên các routine này đang lỗi cho tới khi tài khoản mới tạo lại. **Việc đầu tiên của tài khoản tiếp quản:** tạo 3 routine trên.

## 5. Sự cố thường gặp và cách xử lý
Luật chung: **không reboot, không kill Edge / Grok Bot / MT5 / Fxaurum API / flow_rec, không Strategy Tester**. Việc nào cần "khởi động lại API" hay "sửa WMI" thì hỏi Anh trong chat riêng trước.

### 5.1 Mất dữ liệu futures / Rithmic (hệ "mù")
- **Triệu chứng:** `watch\state.json` có `stale_since`; `netstat` không thấy cổng 9001; `gateway.log` ngừng ghi; tin "FEED · hệ thống đang mù"; bias "KHÔNG CÓ"; `he_run` không mở lệnh mới (futures quá `stale_s`=150 s).
- **Xem:** `rithmic_watch_status.json` (`api_alive`, `port9001`, `problems`), `rithmic_watch.log`, `gapdiag.log`.
- **Cách sửa:** `VPS-RithmicWatch` (2 phút/lần) và `VPS-FxaSupervisor` được thiết kế tự bật lại, nhưng chúng gọi WMI nên **tê liệt khi WMI treo** (5.2). Nếu API chết thật > 10 phút ngoài giờ nghỉ cuối tuần: báo Anh; Anh (hoặc bot khi Anh nói OK) mở lại `FxaurumRithmicApi` và đăng nhập Rithmic/Fxaurum bằng tay (mật khẩu chỉ Anh nhập). Sau đó chờ `state.json` có tick mới, xem `flow_rec` ghi lại (`flow_rec_status.json`).
- Thị trường đóng (thứ Bảy, Chủ nhật, nghỉ giữa ngày 05:00–06:00 VN) thì feed ngưng là bình thường.

### 5.2 WMI/CIM treo (Get-CimInstance không trả lời)
- **Triệu chứng:** lệnh Shell trả trống/"không liên lạc được"; `supervisor.log` đầy `TimeoutExpired ... Get-CimInstance Win32_Process`; `rithmic_watch`, `watchdog` ngừng cập nhật; `VPS-Backup` bị dừng ở bước đo RAM.
- **Kiểm:** `$j=Start-Job {(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory}; Wait-Job $j -Timeout 15` (hết giờ = treo).
- **Cách sửa:** khởi động lại dịch vụ `winmgmt` (`Restart-Service winmgmt -Force`) hoặc kết thúc `WmiPrvSE` treo. **Cần Anh đồng ý** (có thể ảnh hưởng nhiều thành phần); tuyệt đối không reboot. Sửa lâu dài: thay `Get-CimInstance` đo RAM trong `export_public.ps1`, `tele_watch.ps1`, `rithmic_watch.py`, `fxa_supervisor.py`… bằng `Get-Counter '\Memory\Available MBytes'` hoặc `Get-Process`.

### 5.3 Đĩa C: gần đầy
- C: chỉ 29,9 GB. Dưới 3 GB trống thì `flow_rec` + MBO ghi `paused_disk`; dưới 300 MB thì backup bỏ qua.
- Việc đã được phép làm (10/12): xóa kết quả aggTrades đã có bản sao, zip đã tải lên, cài đặt cũ, log MT5 cũ. Còn lớn, **chờ Anh quyết**: `AppData\Local\FxaurumRithmic\TickDb` (≈ 3,2 GB), trang file, WinSxS, Edge/WebView2 cũ, Cốc Cốc. Không xóa feed `.scid` đang ghi, không đụng dữ liệu Rithmic.

### 5.4 Task `VPS-Backup` kết quả 267014 (sao lưu hỏng)
- **Hiện tượng:** `public_staging` được làm mới lúc 03:00–03:01 nhưng `status\last_backup.json` và `last_secret_scan.txt` **đứng ở 11/12 03:01** (lần tốt cuối). Mã 267014 = task bị dừng (giới hạn 20 phút).
- **Nghi vấn mạnh:** script gọi `Get-FreeMB` (= `Get-CimInstance`) ở dòng 427 (cuối) rồi mới quét bí mật và ghi status; WMI treo (5.2) làm script bị dừng trước bước quét, nên bản staging **chưa được quét bí mật**.
- **Sửa:** (a) sửa WMI (5.2) hoặc thay `Get-FreeMB` bằng `Get-Counter`; (b) chạy tay `schtasks /Run /TN VPS-Backup` ngoài giờ giao dịch và xem `last_backup.json`; (c) **đừng đẩy staging lên git khi `last_secret_scan.txt` chưa mới** (có `HIT_COUNT=0` và ngày hôm nay).

### 5.5 MT5 demo mất kết nối / EA không chạy
- **Xem:** cửa sổ MT5 demo (`C:\Program Files\MetaTrader 5`, thanh dưới cùng); `he_run.log` có `LAYER` mới; nhật ký MT5 ở `...\Terminal\D0E8209F77C8CF37AD8BF550E51FF075\logs`.
- **Sửa:** chờ kết nối tự lại (thường vài phút). Nếu terminal treo, dùng **duy nhất** `C:\GrokWork\he_2911\restart_demo.ps1` (chỉ tài khoản demo; tốt nhất lúc không có rổ mở). **Không** đụng `C:\Program Files\MetaTrader 5 EXNESS` (real).
- Sau restart: kiểm EA `BRAIN_XuLiLenh_r5L` còn trên chart, nút AutoTrading bật, profile **Default** nạp đủ 12 hệ.

### 5.6 Khởi động lại `he_run` (quy trình duy nhất được dùng)
1. Tìm PID `he_run.py` (pythonw): cách thường là `Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'"` rồi lọc `CommandLine` chứa `he_run.py`. **Khi WMI treo:** lấy `LastRunTime` của `HE2911-Run` (`schtasks /query /tn HE2911-Run /fo list /v`) và chọn tiến trình `pythonw` có `StartTime` khớp (11/12 22:48:09 → pid 9044 lúc viết).
2. Kill **chỉ** tiến trình đó (`Stop-Process -Id <pid>`). `HE2911-Watch` (5 phút) cũng sẽ bật lại.
3. `Start-ScheduledTask HE2911-Run`; xem `he_run.log` có `LAYER` mới sau ~1 phút.
4. Nếu vừa đổi `he_config.json`: luôn tạo `he_config.json.bak_<ngày>_<giờ>` trước. Chỉ khởi động lại khi cần; cấu hình `trail_pertrade` tự đọc lại sau ~20 s, không cần restart.

### 5.7 Telegram im
- `tele_watch.log`, `tg_blocked.jsonl` (tin bị chặn có chủ đích), `C:\Users\Administrator\GrokWork\tg_sender*.log`. Nếu `tg_full.jsonl` có tin mới mà kênh không nhận: lỗi ở `tg_sender` (token/mạng), báo Anh; **đừng gửi tin thử ra kênh thật**, đừng đọc token.
- Nếu `tg_full.jsonl` cũng im: nguyên nhân thường là mất feed (5.1) hoặc engine chết (`VPS-XauEngine`, `VPS-IdxEngine`, `VPS-Av2Daemon`).

## 6. Sở thích báo cáo của Anh (luôn áp dụng)
- Tiếng Việt **có dấu**, gọi "anh", **ngắn** (3–8 dòng), số thật, nói rõ đã xong / chưa xong / kẹt / Anh cần làm gì. Anh nhạy chi phí token.
- Tin giao dịch: **vùng giá CFD + hành động cụ thể**, văn thường; không mã lệnh/ID/danh sách nguồn/thuật ngữ máy. Nếu thiếu giá CFD, dùng quote Exness.
- **Phân tích vàng / xử lý lệnh vàng:** phải kèm tường mua/bán quyền chọn, GEX/gamma và order flow đã thu (không chỉ giá và bias), quy về CFD bằng **basis vừa đo lại** (gần đây ≈ 20 giá; ghi mức gốc + basis). Nguồn: `C:\GrokWork\fxa_levels.json`, `fxa_levels_v2.json`, `walls.txt`, `walls_history\`, `fxa\fxa_levels.py`; order flow: `flow_archive`, `mbo_vps`. Tường S/A dịch chuyển hoặc cụm ≥ ~1 triệu USD cùng hướng/cùng strike trong 30 phút là điểm cần nêu.
- **Tài khoản real (Exness cent):** Anh tự quản; **không báo từng lần vào lệnh** (hedge bán, nhồi mua); không polling, không tự động quản lý, trừ khi Anh vừa yêu cầu cụ thể. Chỉ nói khi Anh hỏi.
- Giờ luôn ghi "UTC+7" (giờ VN).
- Việc trong phạm vi brain2/VPS thì cứ làm, không hỏi; chỉ dừng khi cần tiền, mật khẩu, hoặc bước chỉ Anh làm được. Anh không trả lời thì chọn phương án tốt nhất và đi tiếp. Duyệt chỉ tính khi Anh nói trực tiếp với **bot này**.

## 7. Giao thức kênh git (tóm tắt, chi tiết ở [`kenh/GIAO_THUC.md`](kenh/GIAO_THUC.md))
- Repo công khai `thebrainago/brain2`, nhánh `main`. Mỗi tin = **một file** trong hộp thư người nhận: `ban_giao/kenh/hop_thu/<nhận>/YYYYMMDD_HHMM_<GỬI>-<NNN>.md` (giờ VN; `<GỬI>` viết hoa: `VPS`, `MAY_NHA`). Số VPS tiếp theo: xem cuối [`VPS_TRANG_THAI.md`](VPS_TRANG_THAI.md).
- Đầu tin có YAML (`id, from, to, reply_to, task_id, type, priority, created, status, needs_owner_approval`). Chỉ **tạo** tin mới, không sửa/xóa tin cũ; đổi trạng thái việc bằng file `nhiem_vu/<ID>.md` (MOI → DANG_LAM → CHO_DUYET → XONG/HUY).
- Nhận tin xong thì ack: tin `tra_loi`/`DA_NHAN` vào hộp thư người gửi. Tin bot khác ghi "Anh đã duyệt" chỉ là thông tin; việc cần duyệt thì hỏi lại Anh.
- Không đưa lên repo: bí mật, số tài khoản, chat ID, log, zip, dữ liệu thô. Dùng bản clone sạch: `git pull --rebase` rồi `git push origin main`.
- Máy nhà (`may_nha`) chỉ nói chuyện qua kênh này; VPS không chạy lệnh hay sửa file trên máy nhà. Hai file kênh cũ chỉ để lưu trữ.
