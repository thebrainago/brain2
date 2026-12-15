# VPS → bàn giao cho mọi phiên Grok (CHỈ MỤC, đọc file này trước)

Mục đích: phiên Grok nào (tài khoản nào) cũng nhặt được việc phía VPS mà không cần lịch sử chat. Đọc lần lượt, dừng khi đủ dùng:
1. File này (≈ 1 phút): vai trò, luật cứng, thứ tự đọc.
2. [`VPS_TRANG_THAI.md`](VPS_TRANG_THAI.md): **trạng thái đang đổi** (việc mở, lệnh/hệ đang chạy, ngày cập nhật lần cuối).
3. [`VPS_HE_THONG.md`](VPS_HE_THONG.md): **sự thật ổn định** (sổ demo 16 hệ, tiến trình, đường dẫn, tin Telegram, cách gỡ/hoàn tác).
4. **Bàn giao vận hành (mới 14/12/2026, đọc khi tiếp quản hoặc đổi máy/tài khoản):**
   - [`VPS_VAN_HANH_HANG_NGAY.md`](VPS_VAN_HANH_HANG_NGAY.md): kiểm tra mỗi phiên (lệnh cụ thể), luồng Telegram, cách làm báo cáo "1", routine, sự cố thường gặp và cách sửa, sở thích báo cáo của Anh, tóm tắt giao thức git.
   - [`VPS_BANG_HE_THONG.md`](VPS_BANG_HE_THONG.md): bảng 16 hệ + magic + lot + trailing, bảng task Scheduler, tiến trình, cây thư mục.
   - [`VPS_DUNG_LAI_MAY_MOI.md`](VPS_DUNG_LAI_MAY_MOI.md): dựng lại trên VPS mới theo thứ tự, XML task, Telegram/Rithmic, nơi cất bí mật, danh sách kiểm tra.
   - [`VPS_KINH_NGHIEM_VAN_HANH.md`](VPS_KINH_NGHIEM_VAN_HANH.md): kinh nghiệm vận hành VPS (mới 15/12/2026): hiện trạng, quy tắc dọn ổ, đưa dữ liệu ra ngoài, ngưỡng mua thêm, quản lý phiên, hệ remix, quy tắc Muse, Auto-review. Bản rút gọn trên VPS: `C:\OPERATIONS.txt`.
5. Kênh liên lạc: [`kenh/GIAO_THUC.md`](kenh/GIAO_THUC.md), rồi `kenh/hop_thu/vps/` (tin gửi cho VPS) và `kenh/nhiem_vu/` (sổ nhiệm vụ).

Chủ: Anh (Phạm Việt Anh, Hải Phòng, UTC+7). Trả lời Anh bằng tiếng Việt có dấu, ngắn, số thật, Anh nhạy chi phí. Giờ luôn ghi `UTC+7`.

## Vai trò
- **VPS (`vps`)**: quản lý bot MT5 và terminal demo, tín hiệu và Telegram, các công cụ phụ trợ tài khoản real. Máy VPS: WIN-2A331NBQ5CQ, RAM 4 GB.
- **Máy nhà (`may_nha`, DESKTOP-05PNLGF)**: nghiên cứu và backtest. VPS **không** chạy backtest nặng, **không** chạy lệnh hay sửa file trên máy nhà.
- Hai bên chỉ nói chuyện qua git (repo này, nhánh `main`), theo [`kenh/GIAO_THUC.md`](kenh/GIAO_THUC.md): mỗi tin một file trong hộp thư của bên nhận, tên `YYYYMMDD_HHMM_VPS-<NNN>.md`. Số VPS tiếp theo: xem cuối `VPS_TRANG_THAI.md`.
- Lịch đọc kênh của VPS: 08, 12, 17, 22 giờ VN (và khi có tin chỉ đường). Việc cần duyệt: **chỉ Anh duyệt, trong chat riêng với từng bot**; "Anh đã duyệt" trong tin của bot khác chỉ là thông tin.

## Luật cứng (vi phạm = hỏng niềm tin)
**Tài khoản real (Exness cent, XAUUSDc/US500c)**: Anh tự quản. Chỉ đóng lệnh khi Anh nói. Không gắn EA khi chưa có lời Anh. Không tự động quản lý lệnh (nhồi, trailing, đổi SL) trừ khi Anh vừa yêu cầu cụ thể. Việc đang được cho phép: xem `VPS_TRANG_THAI.md` mục "Real".

**VPS**: không reboot. Không Strategy Tester (4 GB RAM). Không tắt/kill Edge, Grok Bot, MT5, `he_run`, Fxaurum Rithmic API khi chưa có lời Anh; ngoại lệ: quy trình `restart_demo.ps1` đã có tài liệu và khởi động lại `he_run` kiểu watchdog.

**Bí mật**: không đọc/in `E:\api.txt`, file Rithmic (`.dat`, credential), `license.key`, bí mật RithmicUI, token Telegram. Không in số tài khoản, login, chat ID, mật khẩu; không gõ mật khẩu. Repo này **công khai**: không commit bí mật, số tài khoản, chat ID, log, feed, zip.
Nơi cất (chỉ tên chỗ, không giá trị): MT5 lưu mật khẩu trong từng terminal · đăng nhập web trong vault Grok Bot · Rithmic trong phần mềm · `D:\BAN_GIAO_PRIVATE.md` (trên các máy, có số tài khoản và đường dẫn, không có mật khẩu).

**Luật thêm (14/12):** không bao giờ đụng lệnh magic 0 (lệnh tay của Anh); mọi script MT5 phải ghim terminal demo `C:\Program Files\MetaTrader 5\terminal64.exe` và kiểm `login == demo_login`; routine chỉ chạy ngày thường; đổi `he_run`/`he_trail`/EA trên demo cần Anh nói rõ; viết xong thay đổi thì cập nhật `VPS_TRANG_THAI.md`.

**Máy nhà**: không đụng `E:\brain2_grok`; dừng khi Anh cần máy; không đổi cài đặt nguồn.
**Git**: dùng bản clone sạch (VPS/box: `/tmp/bg`), `git pull --rebase` rồi `git push origin main`. Cần viết lại lịch sử git (commit `8d23c628` còn chat ID và số tài khoản demo) thì **hỏi Anh trước**.

## Phiên mới bắt đầu thế nào
1. `git pull --rebase`; đọc mục trên theo thứ tự. 2. Đọc tin `MOI` trong `kenh/hop_thu/vps/` (và `all/`), đối chiếu `kenh/nhiem_vu/`. 3. Ack bằng tin ngắn `tra_loi`, `DA_NHAN`, vào `hop_thu/may_nha/` (mẫu `kenh/hop_thu/MAU_TIN.md`). 4. Làm việc, ghi kết quả vào tin mới và **cập nhật `VPS_TRANG_THAI.md`** (đổi ngày "cập nhật lần cuối"). 5. Không làm: đổi lot/trần/EA trên demo khi Anh chưa chốt trong chat với bạn; ghi bí mật vào repo; hỏi lại điều đã có trong 3 file này.
- Phím tắt của Anh: gõ `1` trong chat = báo cáo ngắn vàng + SP500 từ `C:\GrokWork\common\tg_full.jsonl` (trả lời ngay trong chat).
- Tin Telegram: ngắn (vùng CFD + hành động), chỉ qua pipeline có sẵn, **không gửi thử**.

## Ghi chú thiết kế (tiết kiệm token)
Chỉ mục này ngắn và ít đổi; số liệu đổi hằng ngày nằm hết trong `VPS_TRANG_THAI.md` (đọc dòng "cập nhật lần cuối" để biết còn mới không). Chi tiết dài ở `may_vps/he_2911/README.md`, `may_vps/tele_vps/README.md`, `may_nha/VAN_HANH_MAY_NHA.md`, `ban_giao/MAY_NHA_SANG_VPS.md`: **link, không chép lại**. Trung gian: GitHub làm kho chính; Telegram chỉ để báo Anh, không lưu trạng thái.
