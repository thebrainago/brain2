# AI_README – Lối vào cho AI trên máy nhà (Claude Code, Grok, …)

Bạn đang ở máy nhà của anh Vanh (Windows, user DUNG). Đây là hệ thống **cảnh báo + nghiên cứu giao dịch Vàng (XAU) và SP500**, chạy 24/5 bằng Task Scheduler. **Hệ thống đang live gửi tin Telegram thật. Không có lệnh giao dịch tự động.**

## 1. Đọc theo thứ tự (trong `C:\GrokWork\HANDOFF\`)
1. `05_rang_buoc_an_toan.md` ← **bắt buộc trước khi chạy bất cứ lệnh nào**
2. `06_viec_con_mo.md` – việc tiếp theo
3. `02_he_thong.md` – kiến trúc, task, backup/rollback
4. `03_he_giao_dich.md` – sách giao dịch đã chốt, mẫu tin
5. `04_quy_trinh_nghien_cuu.md` – cách làm nghiên cứu
6. `01_lich_su_phien.md` – lịch sử, các định chính của anh
Bản sao: `E:\GrokWork\HANDOFF\`. Git: `thebrainago/brain2` nhánh `grok/handoff-20261129` (thư mục `grok_handoff/`).

## 2. Luật an toàn tóm tắt
- KHÔNG đặt lệnh thật. KHÔNG gửi Telegram thử. KHÔNG in token/key/mật khẩu/biến môi trường. KHÔNG đọc `E:\api.txt`.
- KHÔNG sửa template/credential/exe của FXAURUM, Sierra, gateway. KHÔNG chạy `syncTicks`/`syncHistory`; không đụng `XAU-FxaHistSync`.
- KHÔNG kill `claude.exe`, Sierra, MT5 XM (`C:\Program Files\XM Global MT5\terminal64.exe`), gateway `FxaurumRithmicApi_v1.13.5.exe`.
- KHÔNG git trong `C:\Users\DUNG\brain2`, `E:\brain2_grok`; không đụng `main`. Không đụng `quet_tin_hieu_dem.py`.
- Giữ ≥6GB RAM trống. MT5 tester chỉ slot `E:\mt5_tester\p4`, `p6`. Output ra E:.
- Thay đổi live: backup → rollback script → dry-run → chỉ restart đúng task → kiểm log.
- Trả lời anh bằng tiếng Việt, ngắn, giờ UTC+7, số thật; thiếu ghi KHÔNG CÓ.

## 3. Đường dẫn chính
| Gì | Ở đâu |
|---|---|
| Code live | `C:\GrokWork\` (engine, engine_ES, engine_NQ, watch, zonewatch, idx_alerts, roll, fxa, sysentry, shadow_*, common…) |
| Gửi Telegram | `C:\Users\DUNG\GrokWork\tg_sender*.ps1`; định tuyến `C:\GrokWork\common\tg_route.py`, `tg_routes.json` |
| Gateway dữ liệu | `ws://127.0.0.1:9001/` (JSON-RPC); dữ liệu `C:\Users\DUNG\AppData\Local\FxaurumRithmic\` (TickDb, BarDb, FlowDb, OptionsDb→E) |
| Hợp đồng đang dùng | `C:\GrokWork\roll\gc_active.json`; `roll\es_active.py`, `nq_active.py` |
| Log phá IB | `C:\GrokWork\idx_alerts\ib_events.jsonl` |
| Bộ lọc vĩ mô / DCA (LOG-ONLY) | `E:\GrokWork\macro_filter\latest.json`, `FOR_REPORT_1.txt`; tắt dòng: `C:\GrokWork\macro_filter\MACRO_OFF` |
| Chi tiết vĩ mô + bảng DCA | `HANDOFF\07_vi_mo_va_dca.md` |
| Công cụ RPC recorder | `E:\GrokWork\fxa_rec\fxa_rec_rpc.py` |
| Helper lưu trữ E→D→C | `C:\GrokWork\common\storage_root.py` |
| Sao lưu tick Sierra | `E:\GrokWork\sierra_archive_20261129` |
| Backup thay đổi 29/11 | `C:\GrokWork\backup_20261129_*` (mỗi thư mục có rollback .ps1) |
| Kill-switch | `C:\GrokWork\watch\EXT_RULES_OFF`, `C:\GrokWork\idx_alerts\IB_OFF`, `C:\GrokWork\macro_filter\MACRO_OFF`, `E:\GrokWork\mbo_data\STOP` |
| Nhật ký bàn giao cũ (thời Sierra) | `C:\GrokWork\HANDOFF_XAU-System.md` |

## 4. Kiểm tra sức khoẻ (chỉ đọc)
```powershell
# Task XAU-*: trạng thái + lần chạy cuối
Get-ScheduledTask | ? TaskName -like 'XAU-*' | % { $i=$_|Get-ScheduledTaskInfo; '{0} {1} {2:MM-dd HH:mm} rc={3}' -f $_.TaskName,$_.State,$i.LastRunTime,$i.LastTaskResult }
# Tiến trình live (python/ps chạy từ task)
Get-CimInstance Win32_Process -Filter "name='pythonw.exe'" | select ProcessId,CommandLine
# Gateway + MT5 còn sống
Get-Process FxaurumRithmicApi*,terminal64 | select Id,Name,StartTime
# RAM / ổ đĩa
$os=Get-CimInstance Win32_OperatingSystem; '{0:N1} GB RAM trống' -f ($os.FreePhysicalMemory/1MB)
Get-PSDrive C,D,E | % { '{0}: {1:N1} GB trống' -f $_.Name,($_.Free/1GB) }
# Platform recorder (thị trường mở thì syms phải có GCG7/ESZ6, written tăng)
cd E:\GrokWork\fxa_rec; python fxa_rec_rpc.py '[[\"recStats\", {}]]'
# Log gateway gần nhất (không in dòng có token)
Get-Content $env:LOCALAPPDATA\FxaurumRithmic\gateway.log -Tail 20
```
Dấu hiệu bất thường: task live ở trạng thái Ready mà lẽ ra Running, log không cập nhật >15 phút trong giờ thị trường, RAM trống <6GB, E <15GB, gateway không chạy. Cuối tuần (thứ Bảy–sáng thứ Hai 06:00) feed im lặng là bình thường; tin "status_stale" bị chặn gửi.

## 5. Kết luận công cụ (anh xác nhận 29/11, t203u)
Fxaurum Platform đủ dùng. **Không cần ATAS, Sierra, Bookmap, Deepchart.** Ngoại lệ duy nhất: **CL** còn lấy từ Sierra → làm `cl_feed` trước khi hủy Sierra.
