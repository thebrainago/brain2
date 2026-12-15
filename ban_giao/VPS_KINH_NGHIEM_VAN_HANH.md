# VPS_KINH_NGHIEM_VAN_HANH — Kinh nghiệm vận hành VPS cho người tiếp quản

Lập: 15/12/2026 khoảng 16:10 (UTC+7), phiên Grok Bot phía VPS. Dành cho người/phiên tiếp quản VPS **WIN-2A331NBQ5CQ** sau hôm nay.
Chỉ mục: [\`VPS_BAN_GIAO.md\`](VPS_BAN_GIAO.md). Bản rút gọn đặt ngay trên VPS: \`C:\OPERATIONS.txt\`.
Repo brain2 **công khai**: file này không chứa mật khẩu, token, email, link gist, số tài khoản hay chat ID; chỗ cất bí mật chỉ ghi bằng đường dẫn.

---

## 1. Hiện trạng (đo lại 15/12/2026 16:09 UTC+7, sau khi dọn)

| Mục | 16:01 (ảnh chụp giao việc) | 16:09 (đo lại) |
|---|---|---|
| CPU | ≈ 48% | ≈ 36% |
| RAM | 4.095 MB, trống 797 MB | trống **594 MB** |
| Ổ C: | còn ≈ 1,0 GB (đã dùng 31 GB theo ảnh chụp; đo lại: đã dùng ≈ 29 GB) | còn **1,17 GB** |
| Tiến trình | 166 | 171 |
| Python (pythonw) | 17 | 17 |

- 17 tiến trình pythonw: \`gc_feed\`, \`es_feed\`, \`xau_engine\`, \`idx_engine\`, \`fxa_supervisor\`, \`shadow_engine\` ×2 (GC, ES), \`mbo_upload\`, \`zonewatch\`, \`watchdog\`, \`idx_watchdog\`, \`tg_cmd\`, \`av2_daemon\`, \`flow_rec\`, \`he_run\`, \`fxa_levels\`, \`mbo_rec\`.
- Bộ nhớ các ứng dụng lớn (16:09): Grok Bot 9 tiến trình ≈ 382 MB; FxaurumRithmicApi ≈ 225 MB; 2 × \`terminal64\` (demo + Exness real chỉ xem) ≈ 138 MB; WebView2 19 tiến trình ≈ 292 MB.
- **\`flow_rec\` và \`mbo_rec\` đang \`paused_disk\`** (16:10 vẫn vậy). Ngưỡng trong mã: \`flow_rec\` tạm dừng khi C: < 3,0 GB, ghi lại khi ≥ 3,5 GB; \`mbo_rec\` tạm dừng khi C: < 5,0 GB, ghi lại khi ≥ 5,5 GB. Dữ liệu order-flow/MBO cuối cùng là 12/12 00:00.
- \`he_run\` vẫn sống (dòng \`LAYER\` 16:08).
- Nhận xét: máy **căng nhưng chưa quá tải**. Nút thắt chính là **ổ C:**, không phải CPU. RAM trống đã xuống 594 MB, sát ngưỡng theo dõi.

Thư mục lớn nhất trên C: (16:04): \`C:\Windows\` ≈ 20,5 GB (riêng \`WinSxS\` ≈ 11,1 GB); \`C:\Program Files (x86)\Microsoft\` ≈ 10,1 GB (Edge, EdgeCore, EdgeWebView, nhiều bản song song); \`C:\Users\` ≈ 8,6 GB; \`pagefile.sys\` ≈ 3,8 GB; \`C:\Program Files\` ≈ 3,2 GB; \`C:\GrokWork\` ≈ 1,9 GB; \`C:\ProgramData\` ≈ 1,2 GB.

## 2. Quy tắc dọn ổ

### 2.1 Kết quả dọn 15/12/2026 16:08–16:09 UTC+7
- C: trống **trước: 0,94 GB → sau: 1,17 GB** (giải phóng ≈ 0,23 GB).
- Đã xoá:
  - Cache Edge của hồ sơ \`Default\` (Edge **không chạy** lúc dọn): \`...\Edge\User Data\Default\Cache\` 188,5 MB, \`Code Cache\` 90,8 MB, \`GPUCache\` 1,6 MB.
  - 3 file \`.tmp\` cũ hơn 2 ngày trong \`%TEMP%\` và \`%TEMP%\2\`: ≈ 0,4 MB.
  - \`Dism /Online /Cleanup-Image /StartComponentCleanup\`: chạy xong, không cần khởi động lại, nhưng **không giải phóng đáng kể** (WinSxS vẫn ≈ 11,1 GB).
  - Thùng rác: trống sẵn (0 MB). File \`*.dmp\`: không có.
  - Log pipeline cũ hơn 14 ngày: không xoá (các log cũ tìm thấy đều nhỏ và nằm trong bản sao lưu staging).

### 2.2 Được xoá an toàn
- File tạm Windows (\`C:\Windows\Temp\`) và \`%TEMP%\` (\`C:\Users\Administrator\AppData\Local\Temp\`) **cũ hơn 2 ngày**, trừ thư mục giải nén \`.net\` của FxaurumRithmicApi và file dữ liệu \`.csv\`.
- Cache của Edge/WebView thuộc hồ sơ **không đang chạy** (chỉ thư mục \`Cache\`, \`Code Cache\`, \`GPUCache\`; không đụng dữ liệu hồ sơ). Kiểm tra trước: Edge/ứng dụng đó không có tiến trình.
- Bộ nhớ đệm Windows Update qua \`Dism /Online /Cleanup-Image /StartComponentCleanup\` (không dùng \`/ResetBase\` nếu chưa hỏi Anh; không khởi động lại).
- Thùng rác; file crash dump \`*.dmp\`.
- Log pipeline **đã xoay vòng**, cũ hơn 14 ngày, **và chỉ khi** đã xác nhận có bản sao ngoài VPS (git hoặc kênh Telegram lưu trữ).

### 2.3 Không bao giờ xoá
- Dữ liệu tick, MBO, flow, FlowDb: \`C:\Users\Administrator\AppData\Local\FxaurumRithmic\TickDb\` (≈ 3,3 GB), \`...\FxaurumRithmic\FlowDb\` (≈ 0,6 GB), \`C:\GrokWork\data\flow_archive\`, \`C:\GrokWork\mbo_vps\data\`, \`C:\GrokWork\feeds\*.scid\` (≈ 280 MB, đang ghi).
- Log tín hiệu CSV/JSONL, gồm \`C:\GrokWork\common\tg_full.jsonl\` và các \`tg_*.jsonl\`, \`trail_pertrade.jsonl\`.
- Trạng thái \`he_run\` (\`C:\GrokWork\he_2911\`, \`state\\\`), thư mục EA và dữ liệu MT5 (\`C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\` ≈ 1,9 GB, \`C:\Program Files\MetaTrader 5*\`).
- Script, cấu hình, \`C:\GrokWork\vps_backup\*.ps1\`.
- Thư mục giải nén \`C:\Users\Administrator\AppData\Local\Temp\.net\FxaurumRithmicApi_v1.13.5\` (≈ 124 MB): API đang chạy dùng nó.
- Bất cứ thứ gì chưa chắc.

### 2.4 Chưa chắc — chờ Anh quyết (kích thước đo 15/12)
| Mục | Kích thước | Ghi chú |
|---|---|---|
| \`C:\Users\Administrator\AppData\Local\FxaurumRithmic\TickDb\` | ≈ 3,3 GB | dữ liệu tick, chờ Anh quyết từ 10/12 |
| Bản Edge cũ \`Edge\Application\158.0.4370.45\` | ≈ 1.163 MB | có nhiều bản song song; để trình cập nhật tự dọn |
| Bản Edge cũ \`Edge\Application\158.0.4370.61\` | ≈ 1.163 MB | như trên |
| Bản WebView2 cũ \`EdgeWebView\Application\158.0.4370.45\` | ≈ 1.151 MB | WebView2 đang được dùng bởi MT5, RithmicUI, Windows |
| Bản EdgeCore cũ (158.0.4370.45 / .61) | ≈ 978 MB mỗi bản | như trên |
| \`C:\GrokWork\tmp_b2\` | ≈ 825 MB | bản clone git brain2 ngày 11/12, sạch, đã có trên GitHub; có thể xoá nếu Anh đồng ý |
| \`C:\GrokWork\vps_backup\public_staging\` | ≈ 716 MB | vùng dựng sao lưu public; task \`VPS-Backup\` đang lỗi 267014, chưa quét bí mật từ 11/12 |
| \`C:\Users\Administrator\AppData\Local\CocCoc\Browser\` | ≈ 881 MB | Cốc Cốc không chạy; có bộ cài |
| \`C:\Users\Administrator\AppData\Local\CocCoc\CocCocUpdater\crx_cache\` | ≈ 162 MB | cache bộ cập nhật |
| \`C:\Users\Administrator\AppData\Local\Temp\2\sand-update-cDFF1g\` | ≈ 125 MB | bộ cài cập nhật Grok Bot 1.11.3 tải 15/12 07:48; app đang chạy bản 1.6.0 |
| \`C:\Users\Administrator\AppData\Local\sand-updater\installer.exe\` | ≈ 123 MB | bộ cài Grok Bot cũ 02/12 |
| \`Edge\User Data\Default\Service Worker\CacheStorage\` | ≈ 115 MB | dữ liệu trang web, không phải cache thuần |
| \`pagefile.sys\` | ≈ 3,8 GB | không đụng (RAM 4 GB) |
| \`C:\Windows\SoftwareDistribution\Download\` | ≈ 28 MB | nhỏ |

Để đưa C: lên ≥ 3,5 GB (flow_rec ghi lại) cần giải phóng thêm ≈ 2,3 GB; lên ≥ 5,5 GB (MBO ghi lại) cần thêm ≈ 4,3 GB. Chỉ đạt được nếu Anh duyệt các mục lớn ở trên (ví dụ TickDb + \`tmp_b2\` + bản Edge/WebView2 cũ).

## 3. Đưa dữ liệu ra ngoài VPS (Telegram / GitHub)

Nguyên tắc: **brain2 là repo công khai → không đưa dữ liệu thô** (tick, MBO, flow, log, feed, zip) lên brain2. Dữ liệu thô đi lên **kênh Telegram lưu trữ riêng tư** (kênh MBO) qua bộ tải có sẵn. Git chỉ nhận bản sao lưu public đã quét bí mật (\`may_vps/backup/\`).

Các bước theo tài liệu hiện có ([\`VPS_HE_THONG.md\`](VPS_HE_THONG.md) mục 6, [\`VPS_VAN_HANH_HANG_NGAY.md\`](VPS_VAN_HANH_HANG_NGAY.md) mục 5.3–5.4):
1. **Ghi**: \`flow_rec.py\` (task \`VPS-FlowRec\`) ghi iceberg/liquidity GC/ES vào \`C:\GrokWork\data\flow_archive\<YYYYMMDD>\\\`; \`mbo_rec.py\` (task \`VPS-MboRec\`) ghi MBO, các mảnh đã đóng chuyển sang \`C:\GrokWork\mbo_vps\data\ready\\\`. Hiện cả hai đang \`paused_disk\`.
2. **Nén hằng ngày**: task \`VPS-FlowDailyZip\` lúc 00:30 UTC+7 chạy \`flow_daily_zip.py\`, nén ngày hôm trước thành \`FLOW_ARCHIVE_<YYYYMMDD>_v<N>.zip\` (mỗi gói ≤ 17 MB) vào \`mbo_vps\data\ready\\\`.
3. **Tải lên Telegram**: \`mbo_upload.py\` (task \`VPS-MboUpload\`) gửi im lặng lên kênh lưu trữ riêng tư, ghi \`index.csv\`, rồi chuyển gói sang \`mbo_vps\sent\\\` (tự giữ 3 ngày). Không chạy bản \`mbo_upload.py\` thứ hai. \`STOP_UP\` dừng cả MBO lẫn FLOW.
4. **Kiểm tra**: \`findstr "UPLOAD_ FAIL" C:\GrokWork\flow_archive\flow_daily.log\` (tìm \`UPLOAD_OK\`). Gửi lại một ngày: xoá khoá ngày đó trong \`flow_daily_state.json\` rồi \`schtasks /Run /TN VPS-FlowDailyZip\`.
5. **Khôi phục**: tải các gói của ngày từ kênh lưu trữ (tên file và id ghi trong \`index.csv\`), giải nén, rồi giải nén \`.gz\`.
6. **Sao lưu public lên git**: task \`VPS-Backup\` (03:00) dựng \`vps_backup\public_staging\` và đẩy \`may_vps/backup/\` (script đã loại chat ID, log, feed). **Chưa đẩy staging khi \`last_secret_scan.txt\` chưa mới**; hiện task lỗi 267014, lần tốt cuối 11/12 03:01.
7. Chỉ xoá dữ liệu trên VPS **sau khi** đối chiếu bản sao ngoài VPS (như lần dọn 10/12: so MD5 với zip trong \`mbo_vps\sent\`).

## 4. Khi nào nên mua thêm tài nguyên thay vì dọn

VPS hiện tốn 160.000đ/tháng (RAM 4 GB, ổ C: ≈ 30 GB). Tài liệu [\`VPS_DUNG_LAI_MAY_MOI.md\`](VPS_DUNG_LAI_MAY_MOI.md) khuyến nghị VPS mới có **ổ ≥ 60 GB**. Giá gói nâng cấp: tài liệu không ghi.

Đề nghị báo Anh cân nhắc mua thêm khi:
- **Ổ C:** sau khi dọn vẫn còn < 3 GB (mức \`flow_rec\` tạm dừng; MBO cần ≥ 5,5 GB để ghi lại). Hiện tại **đã chạm**: sau dọn còn 1,17 GB. (Mức cảnh báo tối thiểu 2 GB là quá thấp so với ngưỡng 3–5 GB của bộ ghi.)
- **RAM** trống < 500 MB kéo dài; dưới 300 MB thì các watchdog ngừng bật lại thành phần. Hiện 594 MB → theo dõi sát.
- **CPU** > 80% liên tục 15 phút. Hiện 36–48% → chưa chạm.

## 5. Quản lý phiên

- **Chỉ chạy MỘT phiên Grok Bot trên VPS.** Mỗi phiên desktop thêm tốn khoảng 300–380 MB RAM và dễ làm các bộ ghi thiếu bộ nhớ (14/12 từng hết bộ nhớ khi nhiều PowerShell/python treo).
- Phần suy nghĩ và thực thi của Grok Bot chạy **trên cloud**, không chạy trên VPS; VPS chỉ chạy ứng dụng desktop và các pipeline.
- **Không kill/tắt**: Edge, Grok Bot, MT5 (\`terminal64\`), FxaurumRithmicApi, \`flow_rec\` và mọi pipeline python đang chạy (\`gc_feed\`, \`es_feed\`, \`xau_engine\`, \`idx_engine\`, \`fxa_supervisor\`, \`shadow_engine\`, \`mbo_upload\`, \`mbo_rec\`, \`zonewatch\`, \`watchdog\`, \`idx_watchdog\`, \`tg_cmd\`, \`av2_daemon\`, \`he_run\`, \`fxa_levels\`). Không reboot. Không Strategy Tester. Không đụng tài khoản Exness real.
- **Khởi động lại \`he_run\`** (chỉ khi cần, quy trình duy nhất): kết thúc đúng tiến trình \`he_run.py\`, rồi \`Start-ScheduledTask HE2911-Run\`, sau ~1 phút xem \`he_run.log\` có dòng \`LAYER\` mới. Chi tiết khi WMI treo: [\`VPS_VAN_HANH_HANG_NGAY.md\`](VPS_VAN_HANH_HANG_NGAY.md) mục 5.6.
- WMI/CIM (\`Get-CimInstance\`) có thể treo; đo đĩa bằng \`[System.IO.DriveInfo]\`, đo RAM bằng \`Get-Counter '\Memory\Available MBytes'\`.

## 6. Hệ dữ liệu remix (rà 15/12/2026 16:02 giờ VN)

**16 hệ và nguồn dữ liệu**
- Feed GC/ES chạy lại từ ~00:05 15/12; fxa_levels/walls cập nhật liên tục; FxaurumRithmicApi chạy.
- flow_rec (iceberg/tường) và MBO đang `paused_disk` vì C: chỉ còn ~0,94 GB; dữ liệu cuối 12/12 00:00. Recorder sweeps/stops/absorption hỏng từ 04/12. `regime` chỉ thử, không hệ live nào dùng.
- Hệ ít/không lệnh: IBS vàng 0 lệnh từ 25/11; xs7 cuối 05/12; up2 07/12; xs2 09/12; xs10 10/12. US500 u2/u12/up1/up2 bị trần lot chặn 116 lần từ 12/12 (10,02 lot hedge u13 chiếm trần 11,4).
- Phí: Rithmic ~350.000đ/tháng. Ngày hết hạn, giá license Fxaurum API, chi phí kích hoạt lại: không thấy dữ liệu.

**Tín hiệu Telegram**
- 07–14/12: 37 lệnh, thắng 49%, +31,4 điểm (+6,7R); phiên Âu +35,2; phiên Mỹ −5,8 (vàng Mỹ −15,8).
- 01–15/12: 61 lệnh, thắng 52%, +64,8 điểm. Riêng 15/12: 3 lệnh SL, −9,5 điểm.
- Demo 16 hệ: 01–07/12 +2.191 USD (113 lệnh, 83%); 08–15/12 −533 USD (55 lệnh); thả nổi ~−2.391 USD (u13 −2.289). Balance 11.677, equity 9.286.
- Đánh giá: lãi chưa đủ bù 350k/tháng theo số hiện có, nhưng mất feed thì he_run và tín hiệu mất nguồn.

**Ứng viên cải tiến**
1. Bỏ/giảm vàng phiên Mỹ (−15,8 điểm, 15 lệnh, thắng 33%).
2. Ưu tiên tín hiệu vào vùng ⭐ (+45,4 điểm/25 lệnh) hơn phá mức (+16,4/31).
3. Sửa lỗi tin đóng SL/BE (4 lệnh M1 chạm TP trước): +27,3 → +56,9 điểm.
4. Giải trần lot US500 bị u13 chiếm (cần anh quyết).
5. Giữ trailing REC (45.461 vs 32.923 USD không trailing).
6. Thử x1 TP 5 điểm limit trên server (chưa demo; trễ 5 giây thì thua REC).
7. Iceberg/tường làm tín hiệu vào: chưa kiểm chứng (6 phiên, recorder dừng vì đầy ổ). Fade tường GEX đã bác (PF 0,93).


## 7. Quy tắc dự án Muse (nhà máy sách)

Nguồn: [\`grok_tiep_quan/MUSE_VAN_HANH.md\`](grok_tiep_quan/MUSE_VAN_HANH.md), sổ hàng đợi \`/home/box/muse_factory/launchers/QUEUE.md\`, \`/home/box/muse_factory/launchers/MODULE2_MSGS.md\` (hai file sau chỉ trên box).

**Tài khoản**
- 9 tài khoản muse01–muse09, tất cả ở gói Miễn phí. Mỗi tài khoản còn 1 tỷ token phụ không hết hạn.
- Hạn mức tuần: muse01 reset 21/12; muse02–muse09 reset 22/12.
- Tài khoản dùng một lần (≈ 5.000đ, bảo hành 7 ngày). Mua thêm phải có lời Anh.

**VPN**
- **Không bao giờ vào Muse từ IP Việt Nam** (tài khoản bị ban).
- Trước mỗi lần: \`/workspace/vpn/vpn_check.sh\`; nước thoát rỗng hoặc VN thì \`/workspace/vpn/vpn_up.sh\`. Không tắt killswitch.
- Chỉ mở Muse bằng \`/workspace/vpn/browser_vpn.sh <url> <profile>\`, mỗi alias một profile: \`vpn-us\` cho muse01, \`muse02\`…\`muse09\` cho các tài khoản còn lại. Không dùng Chrome thường của box cho Muse.

**GitHub và bí mật**
- Không bấm nút GitHub "Connect" trong Muse. Quyền git đi qua deploy key riêng của từng tài khoản.
- Không đưa token chính thebrainago, không đưa thông tin broker thật lên Muse (chỉ demo).
- Muse không đăng nhập Scribd. Sổ và bí mật chỉ trên box: \`/home/box/muse_factory/\` (kể cả \`secrets/\`), chỉ tham chiếu bằng đường dẫn.

**Chia việc theo tài khoản**
- muse01–muse05 nhận luồng khóa / clone / push.
- muse06–muse09 từ chối luồng khóa, clone, push → chỉ giao việc nguồn công khai bằng cách **dán thẳng đề** vào chat (bỏ dòng khóa, clone, push). Đề dán ở \`/workspace/muse_paste/\`. Kết quả của chúng nằm trong workspace riêng (\`/work/out/<job>/\`), thu về **một lần mỗi ngày**.

**Giao việc**
- Giao theo chuỗi: một tin nhắn chứa cả hàng đợi của tài khoản.
- Mọi đề phải ghi rõ **đẩy kết quả không cần xác nhận**.
- Muse hỏi quyền mạng: chọn "Always allow". Cài đặt Muse: Outbound SSH và Other TCP bật.
- Cài đặt Muse (kiểm 15/12/2026, cả 9 tài khoản Free): KHÔNG có chế độ tăng tốc, dung lượng, context hay chọn model nào để bật (không fast mode, extended thinking, model picker). General chỉ có Usage + Appearance; Data controls chỉ có "Help improve our AI models" (để nguyên). Không bấm Upgrade.
- Chỉ cần đảm bảo Outbound SSH và Other TCP đang BẬT (đã bật sẵn ở cả 9 tài khoản).
- Nút thắt thật là hạn mức tuần (reset 21–22/12): khi usage 100% job bị chặn hoặc báo Interrupted. Chia job theo % usage còn lại; tài khoản gần 100% thì không giao thêm.

**Chấm điểm**
- Các tài khoản chấm chéo nhau. Điểm ≥ 80 → đạt mức bóc tách (dùng làm bước bóc tách đầu); 65–79 → bản nháp, Grok rà lại; < 65 → chỉ dùng OCR thô.

**Bản đồ mã job**
- J0004–J0033: bóc tách sách.
- J0034–J0051: cổ thư (Brihat Jataka ×2, Jataka Parijata tập 1 và tập 2), chia phần ≤ 120 trang.
- J0052–J0063: Tượng pháp thực chiến; đề mẫu (pilot) J0052, J0053.
- J0064–J0067: dữ liệu Bính Ngọ / tương quan thế sự (muse06–09).
- J0068: gộp lý thuyết chung, muse04 (luồng khóa).
- J0069–J0072: Module 2 nghiệm lý thực chứng, muse06–muse09 (dán trực tiếp).
- **Mã job tiếp theo: J0073.**

## 8. Auto-review

- Anh muốn việc dự án được **tự duyệt**, không đứng chờ thẻ duyệt (mỗi thẻ có thể làm đứng việc ~20 phút).
- Bot **không tự lưu được quy tắc** từ khung chat. Chỉ **Anh tự đổi** trong **Settings > Permissions > Auto-review > Custom rules** (mục Allow).
- Quy tắc đề xuất đã gửi Anh: "Cho phép Grok Bot tự soạn, giao và chạy mọi job, đề, subagent và triển khai của dự án nhà máy Muse (muse-inbox, thebrainago/muse, huyen-hoc) mà không cần hỏi."
- Bị chặn thì không lách bằng cách đổi hay mã hóa lệnh; tìm cách an toàn hơn hoặc để Anh duyệt đúng hành động đó.
