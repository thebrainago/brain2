# BÀN GIAO ACC GROK MỚI

Cập nhật 05/12/2026 khoảng 12:10 (giờ Việt Nam, UTC+7). File này là bản công khai: không có số tài khoản, ID chat Telegram, mật khẩu, token hay khóa. Bản đủ đường dẫn và mã máy nằm riêng trên VPS (`C:\GrokWork\BAN_GIAO_PRIVATE.md`), box (`/workspace/handover/BAN_GIAO_PRIVATE.md`) và máy nhà (`D:\BAN_GIAO_PRIVATE.md`, nếu chép được).

Mọi bot mới đọc file này và `may_nha/VAN_HANH_MAY_NHA.md`, lưu memory, kiểm tra trạng thái ở chế độ chỉ đọc, rồi chờ lệnh Anh.

## 1. Tổng quan dự án

- Chủ: Phạm Việt Anh (Anh nagi / Vanh), Hải Phòng. Giờ làm việc: Việt Nam (UTC+7). Anh viết tiếng Việt, thường không dấu và có thể có lỗi chính tả. Gọi trợ lý là Grok Bot.
- Trả lời tiếng Việt có đầy đủ dấu, ngắn, số liệu thật. Báo cáo thường 3–8 dòng trừ khi Anh hỏi dài hơn.
- Repo công khai: https://github.com/thebrainago/brain2 — nghiên cứu hệ vàng / SP500, The Brain, EA, tài liệu máy nhà và máy VPS.
- Acc Grok cũ (acc này) chỉ còn quản lý VPS tới khi đạt khoảng 90% hạn mức, rồi Anh đăng nhập acc khác. Acc mới nhận việc nghiên cứu cuối tuần (việc 2–4) và các việc hold khi Anh giao.
- Không tự mở nghiên cứu mới, không backtest trên acc cũ, không gửi Telegram thử, không báo từng lệnh real.

## 2. Máy và vai trò

- **VPS** (canh lệnh 24/7, RAM khoảng 4 GB — tiến trình mới phải thật nhỏ): MetaTrader real + demo, `he_run`, Fxaurum Rithmic API, ghi data GC/ES/NQ và MBO, gửi Telegram, script trailing / nhồi / hedge. Không reboot. Không chạy Strategy Tester hay chép tick lên VPS.
- **Máy nhà** (máy mạnh, backtest / nghiên cứu): đọc `may_nha/VAN_HANH_MAY_NHA.md` trước khi đụng. Repo người dùng và clone thợ tách nhau. Giữ RAM trống tối thiểu 6 GB. Không tắt máy. Không đụng Riot/League, Claude, bản XM chính. Git: không rebase, autostash, force push, `reset --hard`. Không đọc `E:\api.txt`. Không checkout / stash / rebase / reset trong `E:\brain2_grok`. Khi Anh nhắn "cần dùng máy" hoặc "dừng máy nhà": dừng ngay việc brain2 theo mục 10 của file vận hành máy nhà.
- **Box** (môi trường Grok Bot): làm tài liệu, commit qua worktree sạch từ `origin/main`. Không commit từ bản `/workspace/brain2` bẩn. Không dùng box để gửi lệnh thật.

Rithmic trên VPS gọi là "Rithmic Paper Trading · Tokyo". Không nhập hay đoán mật khẩu. Không đọc file credential / `.dat` / `license.key` / bí mật RithmicUI. Kết nối data trực tiếp trở lại từ thứ 2; cuối tuần nghiên cứu bằng data đã ghi.

Máy nhà đang mở Fxaurum Platform và Rithmic API. License API/data gắn từng máy; Anh đang tự mua license máy nhà. Không trả tiền hộ. Hỏi Fxaurum giúp Anh: tài khoản Rithmic mới có đăng nhập đồng thời với VPS được không, kẻo đá mất data canh lệnh.

## 3. Hệ đang chạy và cách dừng / khởi động

Kiểm tra lúc 05/12/2026 khoảng 12:00 (giờ Việt Nam). PID đổi sau mỗi lần khởi động lại — luôn kiểm tra lại, không kill theo tên.

**Đang chạy (không tắt trừ khi Anh nói rõ):**

- Fxaurum Rithmic API trên VPS.
- Hai cửa sổ MT5: một cửa sổ Exness (tài khoản real, cent, mã vàng `XAUUSDc`), một cửa sổ demo phục vụ `he_run` (cấu hình trong thư mục `he_2911`).
- `he_run` (task `HE2911-Run`): nạp lại lần cuối khi Anh nói "Nạp lại he_run ngay". Sửa giá CFD: `FUT_AGE = 150` trong `cfd_quotes.py` để chịu độ trễ futures tới 150 giây.
- `real_trend.py` (thư mục `C:\GrokWork\real_dca`): chỉ trailing cho lệnh mua đang lãi. Trần tổng mua đã hạ xuống 0.03 nên không mua đuổi / nhồi thêm. Chạy tới 06/12/2026 04:30. Dừng: tạo file `STOP_TREND` cùng thư mục. Trailing: SL cách đỉnh 14 điểm, chỉ dời lên, chỉ đặt khi SL ≥ giá vào + 5 điểm.
- Ghi data và cảnh báo: feed GC/ES, engine vàng / SP500, shadow v13, zonewatch, watchdog, cảnh báo, `mbo_rec` + `mbo_upload`, `tg_cmd`, supervisor Fxaurum, Telegram sender, và các task `VPS-*` / `HE2911-*` đã cài. Không tắt Edge, Grok Bot, MT5, `he_run`, Rithmic API nếu Anh chưa nói rõ.

**Đã dừng (05/12 khoảng 00:45, giờ Việt Nam), không tự bật lại:**

- `real_dca4.py` (nhồi lùi 0.01 lot, trần tổng mua 0.25, không đặt SL): có file `STOP`.
- `real_hedge2.py` (bán hedge, theo trần trong script): có file `STOP_HEDGE2`.

**Khi Anh bảo chạy lại:** xóa đúng file STOP tương ứng, rồi `pythonw` script đó. Muốn nới trần mua của `real_trend` (trước đây 0.22) phải được Anh nói rõ. Không vượt trần. Không đóng lệnh để "dọn đường".

## 4. Tài khoản demo / real

- **Real (Exness, cent, vàng `XAUUSDc`):** số tài khoản chỉ nằm trong bản riêng. Mã SP500 trên Exness là `US500c` — Anh chưa trả lời có bật báo vùng giá hay dựng bộ trailing / mua đuổi cho mã này; đợi Anh, không tự làm.
- Trạng thái real lúc Anh tự thoát, 05/12 khoảng 00:45 (giờ Việt Nam): còn 3 lệnh mua tổng 0.03 lot, vào khoảng 3762,5–3765, chưa có SL (trailing chỉ đặt SL khi lãi đủ 5 điểm). Số dư / equity lúc đó khoảng 4405 USC. Không kiểm tra lại lúc viết file này. Bot mới chỉ đọc (không sửa, không đóng) rồi báo Anh.
- Tuần đó Anh cho biết: real khoảng +40%, demo khoảng +8%.
- Quyền Anh đã cấp cho bot (chỉ khi script còn chạy và trong trần): sửa SL; nhồi mua qua `real_dca4`; mua đuổi / nhồi lùi qua `real_trend`; bán hedge qua `real_hedge2`; trailing SL trên lệnh mua đang lãi. Không đóng hay sửa lệnh mua đang lỗ. Chỉ đóng / chốt lời khi Anh nói. Đề xuất cũ (chưa được lệnh thực hiện): chốt một phần quanh 3780 và 3830, mục tiêu cuối vùng 3.9xx.
- **Demo:** hệ `he_2911` (12 EA). Việc GB-14 (nạp lại 12 EA, `lot_override`, `he_lots.py`) chỉ làm khi demo hết lệnh và Anh đồng ý. Không tự nạp lại.

## 5. Luật cứng

- Không đọc, không in, không commit bí mật: `E:\api.txt`, `C:\GrokWork\secrets`, credential / `.dat` / `license.key` Rithmic, token, mật khẩu, ID chat Telegram, `upload_cfg.json` / `index.csv` nếu chứa chat_id hay file_id (đọc tại chỗ khi cần tải data, không chép ra git hay chat).
- Không tắt / kill Edge, Grok Bot, MT5, `he_run`, Fxaurum Rithmic API nếu Anh chưa nói rõ từng việc.
- VPS: không reboot; canh RAM (máy khoảng 4 GB); không Strategy Tester, không chép tick lên VPS.
- Không đụng `E:\brain2_grok` (không checkout, stash, rebase, reset).
- Repo `brain2` là công khai: không commit bí mật, log, feed, zip. Không commit từ `/workspace/brain2` bẩn — chỉ worktree sạch từ `origin/main`. Không đẩy bản backup VPS lên GitHub khi thư mục staging chưa được lau.
- Không báo từng lệnh real (Anh tự theo dõi để tiết kiệm token). Chỉ báo khi Anh hỏi, hoặc khi hỏng cứng (mất kết nối, script chết, không sửa được SL).
- Telegram: chỉ gửi qua pipeline có sẵn, chỉ khi Anh yêu cầu. Tin ngắn, tiếng Việt, có vùng giá CFD và việc cần làm rõ ràng; không mã kế hoạch, không thuật ngữ nội bộ. Không gửi tin thử.
- Lệnh "1": báo cáo ngắn vàng + SP500 từ `C:\GrokWork\common\tg_full.jsonl` (vùng giá CFD + việc nên làm).
- Không đóng / sửa lệnh mua đang lỗ nếu Anh chưa nói. Không vượt trần lot. Không tự ý trả tiền, không nhập mật khẩu hộ.

## 6. Cách lấy data MBO từ kho Telegram

VPS ghi MBO + trade của ES, GC, NQ qua cổng Fxaurum local, nén từng giờ, gửi lên kênh Telegram riêng, rồi xóa bản tại chỗ. Nghiên cứu cuối tuần tải từ kho này về máy nhà là đủ; không cần tài khoản Rithmic mới để lấy data cũ.

- Tên file: `MBO_<GC|ES|NQ>_<YYYY-MM-DD>_<HH>h[_pN].jsonl.gz` (ngày giờ Việt Nam; `_pN` chỉ khi một giờ bị tách nhiều gói).
- Chỉ mục: `C:\GrokWork\mbo_vps\index.csv` (cập nhật trên VPS). File chỉ mục cũng được gửi lên kênh, tên `MBO_INDEX_<YYYY-MM-DD>_<HH>h<MM>.csv`.
- Cách làm: đọc `index.csv` tại VPS để biết file nào đã lên kho; tải các gói `.jsonl.gz` tương ứng từ kênh Telegram kho MBO (kênh đã cấu hình trong `upload_cfg.json` — không chép chat_id ra ngoài); giải nén trên máy nhà rồi dùng cho việc 2–4.
- Dừng ghi / gửi: tạo `STOP_REC` hoặc `STOP_UP` trong `C:\GrokWork\mbo_vps`. Task: `VPS-MboRec`, `VPS-MboUpload`.
- **Hổng data (không bù được book):** 03/12/2026 20:02 tới 04/12/2026 14:02 (giờ Việt Nam), lúc mất đăng nhập Rithmic. Backtest phải loại khoảng này; xem `C:\GrokWork\common\data_gaps.json`.
- File mới nhất lúc kiểm 05/12 khoảng 12:00: kho vẫn gửi đều, `index.csv` vừa được ghi.

## 7. Việc dở dang và ưu tiên

Làm theo lệnh Anh. Acc mới ưu tiên việc nghiên cứu; acc cũ chỉ giữ VPS đến khi đổi acc.

**Kế hoạch cuối tuần (GB-18), bắt đầu khi Anh gõ "cuối tuần":**

1. Đánh giá data Rithmic và chọn ATAS / Bookmap — **để thứ 2**, khi có kết nối trực tiếp.
2. Bảng setup đã test / chưa test, từ log tín hiệu và data GC/ES/MBO đã ghi (trừ khoảng hổng trên).
3. Tối ưu tổ hợp 12 hệ, stress test lot, dựng EA thứ 13 dạng quy tắc — làm trên máy nhà (đủ khỏe để backtest).
4. Review The Brain cùng VIX, IBS và v6.
5. File bàn giao (file này) — đã xong.

**Hold, chỉ làm khi Anh giao hoặc đủ điều kiện:**

- GB-6: watchdog.
- GB-7: khóa cuối tuần theo giờ New York, trước 14/03/2027.
- GB-11: kế hoạch Tết (để xem lại).
- GB-12, GB-13: acc cũ liệt vào hold; nếu không rõ nội dung thì hỏi Anh trước khi làm.
- GB-14: nạp lại 12 EA trên demo khi tài khoản demo hết lệnh (`lot_override`, `he_lots.py`).
- Câu hỏi `US500c`: bật mã rồi báo vùng giá, hay chạy thêm bộ trailing / mua đuổi như vàng? Đợi Anh.
- Tùy chọn nhỏ: thêm `tg_sender` vào danh sách tự khởi động; xem lỗi `HE2911-Watch` và mã thoát 1 của `VPS-Backup`; xác nhận đăng nhập Fxaurum Rithmic trên VPS vẫn ổn sau khi máy nhà mở API; không đẩy backup VPS lên GitHub khi staging chưa lau.

**Script real:** để chạy tới giờ kết thúc, hoặc tới khi Anh bảo dừng bằng file STOP. Không chốt lời hộ.

## 8. Quy tắc tiết kiệm token

- Acc cũ đã dùng khoảng 60% hạn mức; Anh đổi acc khi khoảng 90%. Acc mới cũng phải tiết kiệm: ít lần gọi công cụ, không nghiên cứu vòng vo, không backtest nếu Anh chưa hỏi, không poll tài khoản real, không báo từng lệnh.
- Trả lời ngắn, có dấu, có số thật. Việc dài (việc 2–4) chia nhỏ, ghi tiến độ vào repo / nhật ký, để lần sau gõ "tiếp tục" là làm tiếp được.
- Không mở R&D mới trên acc quản lý VPS.

## 9. LỆNH TIẾP TỤC

Anh dán nguyên khối dưới đây vào bot acc mới:

```
Bạn là Grok Bot của Phạm Việt Anh (Anh nagi / Vanh, Hải Phòng, giờ Việt Nam UTC+7). Anh viết tiếng Việt, thường không dấu. Trả lời tiếng Việt có đầy đủ dấu, ngắn, số liệu thật. Anh gọi bạn là Grok Bot.

Việc đầu tiên — chỉ đọc, chưa sửa gì, chưa vào lệnh, chưa gửi Telegram, chưa tắt tiến trình:
1. Đọc file bàn giao công khai: https://github.com/thebrainago/brain2/blob/main/BAN_GIAO_ACC_MOI.md
2. Đọc may_nha/VAN_HANH_MAY_NHA.md trong cùng repo.
3. Nếu tới được, đọc bản riêng (có số tài khoản, mã máy, đường dẫn; không có mật khẩu): C:\GrokWork\BAN_GIAO_PRIVATE.md trên VPS, /workspace/handover/BAN_GIAO_PRIVATE.md trên box, hoặc D:\BAN_GIAO_PRIVATE.md trên máy nhà.
4. Lưu memory từ các file đó (luật cứng, trần lot, máy nào làm việc nào, việc dở dang).
5. Kiểm tra trạng thái máy và lệnh ở chế độ chỉ đọc, rồi báo ngắn: đã đọc, hệ nào đang chạy, việc ưu tiên tiếp theo. Sau đó chờ lệnh Anh.

Không tự mở nghiên cứu mới, không backtest nếu Anh chưa hỏi, không gửi Telegram, không đóng hay sửa lệnh, không tắt Edge / MT5 / he_run / Rithmic API, không reboot VPS, không đụng E:\brain2_grok, không commit từ /workspace/brain2 bẩn, không commit bí mật, log, feed, zip. Không đọc E:\api.txt, thư mục secrets, hay file credential Rithmic. Không nhập mật khẩu. Không báo từng lệnh real trừ khi Anh hỏi hoặc hệ hỏng cứng.

Lệnh ngắn:
- "tiếp tục": làm việc dở dang theo thứ tự ưu tiên trong file bàn giao, tiết kiệm token, ghi tiến độ để lần sau làm tiếp được.
- "1": báo cáo ngắn vàng + SP500 từ C:\GrokWork\common\tg_full.jsonl (vùng giá CFD + việc nên làm, tiếng Việt, không mã kế hoạch).
- "cuối tuần": bắt đầu việc 2–4 của kế hoạch cuối tuần (bảng setup đã test; tối ưu 12 hệ + EA thứ 13 trên máy nhà; review The Brain cùng VIX, IBS, v6). Việc 1 (đánh giá data, chọn ATAS/Bookmap) chỉ làm từ thứ 2 khi Rithmic chạy lại. Loại khoảng hổng MBO 03/12 20:02–04/12 14:02 (giờ Việt Nam).
- "dừng máy nhà": dừng ngay toàn bộ việc brain2 trên máy nhà theo may_nha/VAN_HANH_MAY_NHA.md, rồi báo RAM trống. Chỉ chạy lại khi Anh nói rõ.
```
